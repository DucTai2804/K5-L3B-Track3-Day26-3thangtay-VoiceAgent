"""Measure synthetic speech over local WebRTC against four tuning profiles.

Run from the repository root with .venv/Scripts/python.exe. This calls the APIs
configured in .env and may consume their credits. Raw audio/logs stay in logs/.
The browser server at port 7860 is not modified or stopped.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path

import av
import httpx
import numpy as np
from aiortc import AudioStreamTrack, RTCConfiguration, RTCPeerConnection, RTCSessionDescription

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = [
    "Voice agent là cái gì vậy? Trả lời một câu thôi.",
    "STT dùng để làm gì? Trả lời một câu thôi.",
    "Làm sao giảm độ trễ của bot? Trả lời một câu thôi.",
    "Ngắt lời bot nghĩa là gì? Trả lời một câu thôi.",
    "Giá vàng hôm nay bao nhiêu? Trả lời một câu thôi.",
]
QUESTION_SETS = {
    "baseline": QUESTIONS,
    "vincoffee": [
        "Mấy giờ quán mở cửa với đóng cửa vậy? Trả lời một câu thôi.",
        "Ở đây có món gì ngon bán chạy nhất? Trả lời một câu thôi.",
        "Sinh viên có được giảm giá không bạn? Trả lời một câu thôi.",
        "Nhóm sáu người muốn đặt bàn họp nhóm trước được không? Trả lời một câu thôi.",
        "Giá vàng hôm nay bao nhiêu tiền một lượng? Trả lời một câu thôi.",
    ],
}


@dataclass
class AudioTiming:
    """Use one monotonic clock, a PCM16 threshold, and first received audio only."""

    speech_end: float | None = None
    first_audio: float | None = None
    threshold: int = 400

    def sent(self, samples: np.ndarray, rate: int, timestamp: float) -> None:
        voiced = np.flatnonzero(np.abs(samples.astype(np.int32)) > self.threshold)
        if len(voiced):
            self.speech_end = timestamp + (int(voiced[-1]) + 1) / rate

    def received(self, samples: np.ndarray, timestamp: float) -> None:
        if self.first_audio is None and np.any(np.abs(samples.astype(np.int32)) > self.threshold):
            self.first_audio = timestamp

    @property
    def cutoff(self) -> bool:
        return (
            self.first_audio is not None
            and self.speech_end is not None
            and self.first_audio < self.speech_end
        )

    @property
    def latency(self) -> float | None:
        if self.first_audio is None or self.speech_end is None or self.cutoff:
            return None
        return self.first_audio - self.speech_end


class QuestionTrack(AudioStreamTrack):
    def __init__(self):
        super().__init__()
        self.position = 0
        self.clock_start = None
        self.samples = np.empty(0, dtype=np.int16)
        self.cursor = 0
        self.timing: AudioTiming | None = None
        self.finished = asyncio.Event()

    def ask(self, pcm: bytes, timing: AudioTiming) -> None:
        self.samples = np.frombuffer(pcm, dtype=np.int16)
        self.cursor = 0
        self.timing = timing
        self.finished.clear()

    async def recv(self):
        if self.clock_start is None:
            self.clock_start = time.monotonic()
        target = self.clock_start + self.position / 24000
        await asyncio.sleep(max(0, target - time.monotonic()))
        chunk = self.samples[self.cursor : self.cursor + 480]
        if len(chunk):
            if self.timing:
                self.timing.sent(chunk, 24000, time.monotonic())
            self.cursor += len(chunk)
            if self.cursor >= len(self.samples):
                self.finished.set()
        if len(chunk) < 480:
            chunk = np.pad(chunk, (0, 480 - len(chunk)))
        frame = av.AudioFrame.from_ndarray(chunk.reshape(1, -1), format="s16", layout="mono")
        frame.sample_rate = 24000
        frame.pts = self.position
        frame.time_base = Fraction(1, 24000)
        self.position += 480
        return frame


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


async def prepare_audio(questions: list[str]) -> list[bytes]:
    from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame

    from voice_agent.config import load_config
    from voice_agent.services import build_tts

    cfg = load_config()
    cfg.validate()
    cache = ROOT / "logs" / "benchmark-question-audio"
    cache.mkdir(exist_ok=True)
    service = build_tts(cfg)
    audio = []
    for question in questions:
        fingerprint = hashlib.sha256(
            (
                cfg.tts_provider
                + cfg.tts_base_url
                + cfg.model_for("tts")
                + cfg.tts_voice
                + str(cfg.tts_speed)
                + cfg.tts_instructions
                + question
            ).encode()
        ).hexdigest()[:20]
        path = cache / f"{fingerprint}.pcm"
        if not path.exists():
            pcm = bytearray()
            async for frame in service.run_tts(question, "benchmark-question"):
                if isinstance(frame, ErrorFrame):
                    raise RuntimeError(frame.error)
                if isinstance(frame, TTSAudioRawFrame):
                    pcm.extend(frame.audio)
            if not pcm:
                raise RuntimeError("Question synthesis returned no audio")
            path.write_bytes(pcm)
        audio.append(path.read_bytes())
    return audio


async def wait_for_server(port: int, process: subprocess.Popen) -> None:
    async with httpx.AsyncClient(timeout=2) as client:
        for _ in range(60):
            if process.poll() is not None:
                raise RuntimeError("Benchmark server exited before becoming ready")
            try:
                response = await client.get(f"http://127.0.0.1:{port}/client/")
                if response.status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            await asyncio.sleep(0.5)
    raise TimeoutError("Benchmark server startup timed out")


async def benchmark_profile(
    name: str,
    settings: dict,
    audio: list[bytes],
    output: Path,
    port: int,
    questions: list[str],
):
    stdout_path = output / f"{name}.server.log"
    process = None
    peer = None
    receivers = []
    rows = []
    with stdout_path.open("w", encoding="utf-8") as log:
        try:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "voice_agent.bot",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port),
                ],
                cwd=ROOT,
                env={**os.environ, **settings, "PYTHONIOENCODING": "utf-8"},
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            await wait_for_server(port, process)
            peer = RTCPeerConnection(RTCConfiguration(iceServers=[]))
            track = QuestionTrack()
            peer.addTrack(track)
            channel = peer.createDataChannel("rtvi-ai")
            ready = asyncio.Event()
            greeting_done = asyncio.Event()
            active_timing: AudioTiming | None = None
            last_audible = 0.0

            @channel.on("open")
            def opened():
                channel.send(
                    json.dumps(
                        {
                            "label": "rtvi-ai",
                            "type": "client-ready",
                            "id": name,
                            "data": {"version": "2.0.0", "about": {"library": "tuning-benchmark"}},
                        }
                    )
                )

            @channel.on("message")
            def on_message(data):
                try:
                    message = json.loads(data)
                    if message.get("type") == "bot-ready":
                        ready.set()
                    if message.get("type") == "bot-stopped-speaking":
                        greeting_done.set()
                except (ValueError, TypeError):
                    pass

            @peer.on("track")
            def received_track(remote):
                async def consume():
                    nonlocal last_audible
                    try:
                        while True:
                            frame = await remote.recv()
                            now = time.monotonic()
                            samples = frame.to_ndarray()
                            if np.any(np.abs(samples.astype(np.int32)) > 400):
                                last_audible = now
                            if active_timing:
                                active_timing.received(samples, now)
                    except Exception:
                        return

                receivers.append(asyncio.create_task(consume()))

            await peer.setLocalDescription(await peer.createOffer())
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"http://127.0.0.1:{port}/api/offer",
                    json={
                        "sdp": peer.localDescription.sdp,
                        "type": peer.localDescription.type,
                    },
                )
                response.raise_for_status()
                answer = response.json()
            await peer.setRemoteDescription(
                RTCSessionDescription(sdp=answer["sdp"], type=answer["type"])
            )
            await asyncio.wait_for(ready.wait(), 25)
            await asyncio.wait_for(greeting_done.wait(), 30)
            await asyncio.sleep(1)
            session = re.search(r"Session ([0-9a-f]{8})", stdout_path.read_text(encoding="utf-8"))
            if not session:
                raise RuntimeError("Cannot identify benchmark session transcript")
            transcript = ROOT / "logs" / f"transcript-{session[1]}.jsonl"

            def records():
                if not transcript.exists():
                    return []
                return [
                    json.loads(line) for line in transcript.read_text(encoding="utf-8").splitlines()
                ]

            for index, (question, pcm) in enumerate(zip(questions, audio, strict=True), 1):
                while time.monotonic() - last_audible < 1:
                    await asyncio.sleep(0.1)
                offset = len(records())
                timing = AudioTiming()
                active_timing = timing
                track.ask(pcm, timing)
                await asyncio.wait_for(track.finished.wait(), 20)
                deadline = time.monotonic() + 50
                new_records = []
                while time.monotonic() < deadline:
                    new_records = records()[offset:]
                    replied = any(
                        r["role"] == "assistant" and not r.get("interrupted") for r in new_records
                    )
                    if (
                        replied
                        and timing.first_audio is not None
                        and time.monotonic() - last_audible > 1
                    ):
                        break
                    await asyncio.sleep(0.1)
                else:
                    raise TimeoutError(f"No completed response for question {index}")
                active_timing = None
                row = {
                    "profile": name,
                    "question_id": index,
                    "question": question,
                    "latency_s": round(timing.latency, 3) if timing.latency is not None else None,
                    "cutoff": timing.cutoff,
                    "speech_end_monotonic": timing.speech_end,
                    "first_audio_monotonic": timing.first_audio,
                    "transcript_file": transcript.name,
                    "heard": [r["text"] for r in new_records if r["role"] == "user"],
                    "replies": [r["text"] for r in new_records if r["role"] == "assistant"],
                    "correct": None,
                    "observer_latencies_s": [
                        r["latency_seconds"] for r in new_records if r["role"] == "latency"
                    ],
                }
                rows.append(row)
                write_json(output / f"{name}.json", rows)
                print(
                    json.dumps(
                        {
                            "profile": name,
                            "question": index,
                            "latency_s": row["latency_s"],
                            "cutoff": row["cutoff"],
                        }
                    ),
                    flush=True,
                )
        finally:
            if peer:
                await peer.close()
            for receiver in receivers:
                receiver.cancel()
            if process and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
    return rows


async def main(args):
    from importlib.metadata import version

    from loguru import logger

    from voice_agent.config import load_config

    logger.remove()
    cfg = load_config()
    cfg.validate()
    definitions = json.loads((ROOT / "configs/tuning/profiles.json").read_text(encoding="utf-8"))
    questions = QUESTION_SETS[args.question_set]
    output = ROOT / "logs" / ("benchmark-" + datetime.now(UTC).strftime("%Y%m%d-%H%M%S"))
    output.mkdir()
    summary = {k: v for k, v in cfg.summary().items() if not k.endswith("API_KEY")}
    manifest = {
        "started_at": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "pipecat": version("pipecat-ai"),
        "os": platform.platform(),
        "cpu": platform.processor(),
        "cpu_threads": os.cpu_count(),
        "config": summary,
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)),
        "kb_sha256": hashlib.sha256(cfg.knowledge_path.read_bytes()).hexdigest(),
        "method": (
            "synthetic PCM input last sample above abs(400); first received WebRTC PCM frame "
            "above abs(400); monotonic clock; 20ms input and receiver jitter buffer apply"
        ),
        "question_set": args.question_set,
        "questions": questions,
        "profiles": definitions,
        "limitations": (
            "one five-question session per profile; fixed order; no human pauses; "
            "not microphone, speaker, or barge-in quality evaluation"
        ),
    }
    write_json(output / "manifest.json", manifest)
    print(f"Results: {output}", flush=True)
    audio = await prepare_audio(questions)
    all_rows = []
    try:
        for index, name in enumerate(args.profiles or list(definitions["profiles"])):
            settings = {**definitions["common"], **definitions["profiles"][name]}
            rows = await benchmark_profile(
                name, settings, audio, output, args.port + index, questions
            )
            all_rows.extend(rows)
            write_json(output / "results.json", all_rows)
    except Exception as exc:
        # Never serialize request headers or environment.
        write_json(output / "failure.json", {"error_type": type(exc).__name__})
        print(
            f"Benchmark stopped: {type(exc).__name__}. "
            "Inspect local server logs; completed rows are preserved.",
            flush=True,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profiles", nargs="+", choices=["baseline", "vad-balanced", "vad-patient", "concise"]
    )
    parser.add_argument("--port", type=int, default=7870)
    parser.add_argument("--question-set", choices=list(QUESTION_SETS), default="vincoffee")
    raise SystemExit(asyncio.run(main(parser.parse_args())))
