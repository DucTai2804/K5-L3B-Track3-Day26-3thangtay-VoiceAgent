"""Tests cho ghép mốc thời gian và tổng hợp latency từ transcript."""

from __future__ import annotations

import json

from voice_agent.latency import LatencyTracker, load_latency_samples, summarize_latencies


def test_latency_tracker_pairs_each_user_stop_with_next_bot_start():
    tracker = LatencyTracker()

    tracker.user_stopped(10.0)
    first = tracker.bot_started(11.25)
    tracker.user_stopped(20.0)
    second = tracker.bot_started(22.0)

    assert first == 1.25
    assert second == 2.0


def test_bot_start_without_pending_user_stop_is_ignored():
    assert LatencyTracker().bot_started(11.0) is None


def test_latency_tracker_emits_timestamps_and_duration():
    measurements = []
    tracker = LatencyTracker(measurements.append)
    tracker.user_stopped(10.0)

    assert tracker.bot_started(11.5) == 1.5
    assert measurements == [
        {
            "user_stopped_monotonic": 10.0,
            "bot_started_monotonic": 11.5,
            "latency_seconds": 1.5,
        }
    ]


async def test_pipecat_observer_writes_one_latency_row_per_turn(tmp_path):
    from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    from voice_agent.bot import TranscriptLatencyObserver
    from voice_agent.transcript import TranscriptLogger

    transcript = TranscriptLogger("latency-test", tmp_path)
    observer = TranscriptLatencyObserver(transcript)
    user_stopped = UserStoppedSpeakingFrame()
    bot_started = BotStartedSpeakingFrame()

    await observer.on_push_frame(
        FramePushed(None, None, user_stopped, FrameDirection.DOWNSTREAM, 1_000_000_000)
    )
    await observer.on_push_frame(
        FramePushed(None, None, user_stopped, FrameDirection.DOWNSTREAM, 1_000_000_000,
                    first_push=False)
    )
    await observer.on_push_frame(
        FramePushed(None, None, bot_started, FrameDirection.DOWNSTREAM, 2_250_000_000)
    )
    await observer.on_push_frame(
        FramePushed(
            None, None, UserStoppedSpeakingFrame(), FrameDirection.DOWNSTREAM, 3_000_000_000
        )
    )
    await observer.on_push_frame(
        FramePushed(None, None, BotStartedSpeakingFrame(), FrameDirection.DOWNSTREAM, 4_000_000_000)
    )

    rows = [json.loads(line) for line in transcript.path.read_text(encoding="utf-8").splitlines()]
    assert [row["latency_seconds"] for row in rows] == [1.25, 1.0]
    assert all(row["role"] == "latency" for row in rows)


def test_load_and_summarize_latency_events(tmp_path):
    path = tmp_path / "transcript-test.jsonl"
    path.write_text(
        "\n".join(
            json.dumps({"role": "latency", "latency_seconds": value})
            for value in (1.0, 2.0, 3.0, 4.0)
        ),
        encoding="utf-8",
    )

    samples = load_latency_samples([path])
    summary = summarize_latencies(samples)

    assert samples == [1.0, 2.0, 3.0, 4.0]
    assert summary == {"count": 4, "average_seconds": 2.5, "p90_seconds": 4.0}


def test_load_latency_ignores_non_latency_rows_and_invalid_values(tmp_path):
    path = tmp_path / "transcript-test.jsonl"
    path.write_text(
        '\n'.join(
            [
                json.dumps({"role": "user", "text": "hello"}),
                json.dumps({"role": "latency", "latency_seconds": "bad"}),
                json.dumps({"role": "latency", "latency_seconds": -1}),
            ]
        ),
        encoding="utf-8",
    )

    assert load_latency_samples([path]) == []
    assert summarize_latencies([]) is None


def test_latency_cli_prints_average_and_p90(tmp_path, capsys):
    from voice_agent.cli import main

    path = tmp_path / "transcript-test.jsonl"
    path.write_text(
        '\n'.join(
            json.dumps({"role": "latency", "latency_seconds": value})
            for value in (1.0, 2.0, 3.0, 4.0)
        ),
        encoding="utf-8",
    )

    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    output = capsys.readouterr().out
    assert "Số lượt đo: 4" in output
    assert "Trung bình: 2.50 giây" in output
    assert "P90: 4.00 giây" in output
