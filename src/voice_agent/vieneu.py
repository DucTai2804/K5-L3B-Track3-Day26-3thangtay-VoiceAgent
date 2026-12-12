"""VieNeu Cloud PCM streaming adapter for Pipecat.

The speech endpoint accepts Vietnamese catalogue voice IDs, unlike the OpenAI
voice allowlist. Request an explicit PCM rate so WebRTC plays at the right speed.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack

import httpx
from pipecat.frames.frames import ErrorFrame, Frame, TTSAudioRawFrame
from pipecat.services.settings import TTSSettings
from pipecat.services.tts_service import TTSService


class VieNeuTTSService(TTSService):
    def __init__(
        self,
        *,
        api_key: str,
        voice: str,
        base_url: str = "https://api.vieneu.io/api/v1",
        model: str = "vieneu-v4",
        speed: float = 1.0,
        instructions: str = "",
        http_client: httpx.AsyncClient | None = None,
        **kwargs,
    ):
        super().__init__(
            sample_rate=24000,
            push_start_frame=True,
            push_stop_frames=True,
            settings=TTSSettings(model=model, voice=voice),
            **kwargs,
        )
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._speed = speed
        self._instructions = instructions
        self._http_client = http_client

    def can_generate_metrics(self) -> bool:
        return True

    async def run_tts(self, text: str, context_id: str) -> AsyncGenerator[Frame, None]:
        rate = self.sample_rate or 24000
        payload = {
            "model": self._settings.model,
            "voice": self._settings.voice,
            "input": text,
            "response_format": "pcm",
            "stream_format": "audio",
            "sample_rate": rate,
            "speed": self._speed,
        }
        if self._instructions:
            payload["instructions"] = self._instructions
        try:
            await self.start_ttfb_metrics()
            async with AsyncExitStack() as stack:
                client = self._http_client or await stack.enter_async_context(
                    httpx.AsyncClient(timeout=httpx.Timeout(45.0, connect=10.0))
                )
                async with client.stream(
                    "POST",
                    self._base_url + "/audio/speech",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json=payload,
                ) as response:
                    if response.status_code != 200:
                        yield ErrorFrame(error=f"VieNeu TTS HTTP {response.status_code}")
                        return
                    response_rate = response.headers.get("X-Sample-Rate", str(rate))
                    if response_rate != str(rate):
                        yield ErrorFrame(error="VieNeu TTS returned an unexpected sample rate")
                        return
                    output_format = response.headers.get("X-Output-Format", "pcm")
                    content_type = response.headers.get("Content-Type", "")
                    if output_format != "pcm" or "json" in content_type or "text/" in content_type:
                        yield ErrorFrame(error="VieNeu TTS did not return PCM audio")
                        return
                    await self.start_tts_usage_metrics(text)
                    pending = b""
                    produced = False
                    async for chunk in response.aiter_bytes():
                        pending += chunk
                        # PCM16 samples must stay aligned even across odd HTTP chunks.
                        aligned = len(pending) - len(pending) % 2
                        if aligned:
                            await self.stop_ttfb_metrics()
                            yield TTSAudioRawFrame(
                                pending[:aligned], rate, 1, context_id=context_id
                            )
                            pending = pending[aligned:]
                            produced = True
                    if pending or not produced:
                        yield ErrorFrame(error="VieNeu TTS returned empty or truncated PCM audio")
        except httpx.HTTPError as exc:
            # Never echo a provider response or exception URL: they may contain credentials.
            yield ErrorFrame(error=f"VieNeu TTS connection failed ({type(exc).__name__})")
        finally:
            await self.stop_ttfb_metrics()
