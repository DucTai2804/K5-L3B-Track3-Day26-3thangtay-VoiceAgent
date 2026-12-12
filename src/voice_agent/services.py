"""Factory tạo service STT / LLM / TTS / VAD từ AgentConfig.

Muốn thêm provider mới: thêm nhánh trong hàm tương ứng, thêm tên vào
``*_PROVIDERS`` trong config.py, thêm API key vào ``API_KEY_ENV`` và viết test.
Constructor của Pipecat không mở kết nối mạng, nên test được với key giả.
"""

from __future__ import annotations

from typing import Any

from .config import AgentConfig


def _language(code: str):
    from pipecat.transcriptions.language import Language

    return Language(code)


def _drop_empty(**kwargs: Any) -> dict[str, Any]:
    return {k: v for k, v in kwargs.items() if v not in (None, "")}


def build_stt(cfg: AgentConfig):
    model = cfg.model_for("stt")
    if cfg.stt_provider == "openai":
        from pipecat.services.openai.stt import OpenAISTTService

        return OpenAISTTService(
            api_key=cfg.api_key("openai"),
            settings=OpenAISTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language))
            ),
        )
    if cfg.stt_provider == "deepgram":
        from pipecat.services.deepgram.stt import DeepgramSTTService

        return DeepgramSTTService(
            api_key=cfg.api_key("deepgram"),
            settings=DeepgramSTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language))
            ),
        )
    raise ValueError(f"STT provider không hỗ trợ: {cfg.stt_provider}")


def build_llm(cfg: AgentConfig, system_instruction: str):
    common = _drop_empty(
        model=cfg.model_for("llm"),
        system_instruction=system_instruction,
        temperature=cfg.llm_temperature,
        max_tokens=cfg.llm_max_tokens,
    )
    if cfg.llm_provider == "openai":
        from pipecat.services.openai.llm import OpenAILLMService

        return OpenAILLMService(
            **_drop_empty(api_key=cfg.api_key("openai"), base_url=cfg.llm_base_url),
            settings=OpenAILLMService.Settings(**common),
        )
    if cfg.llm_provider == "anthropic":
        from pipecat.services.anthropic.llm import AnthropicLLMService

        return AnthropicLLMService(
            api_key=cfg.api_key("anthropic"),
            settings=AnthropicLLMService.Settings(**common),
        )
    raise ValueError(f"LLM provider không hỗ trợ: {cfg.llm_provider}")


def build_tts(cfg: AgentConfig):
    model = cfg.model_for("tts")
    if cfg.tts_provider == "openai":
        from pipecat.services.openai.tts import OpenAIRealtimeTTSService

        return OpenAIRealtimeTTSService(
            api_key=cfg.api_key("openai"),
            settings=OpenAIRealtimeTTSService.Settings(
                **_drop_empty(
                    model=model,
                    voice=cfg.tts_voice,
                    language=_language(cfg.language),
                    speed=cfg.tts_speed,
                    instructions=cfg.tts_instructions,
                )
            ),
        )
    if cfg.tts_provider == "cartesia":
        from pipecat.services.cartesia.tts import CartesiaTTSService

        return CartesiaTTSService(
            api_key=cfg.api_key("cartesia"),
            settings=CartesiaTTSService.Settings(
                **_drop_empty(model=model, voice=cfg.tts_voice, language=_language(cfg.language))
            ),
        )
    if cfg.tts_provider == "vieneu":
        return VieNeuTTSService(
            api_key=cfg.api_key("vieneu"),
            base_url="https://api.vieneu.io/api/v1",
            settings=VieNeuTTSService.Settings(
                model=model,
                voice=cfg.tts_voice,
                speed=cfg.tts_speed,
            ),
        )
    raise ValueError(f"TTS provider không hỗ trợ: {cfg.tts_provider}")


def _build_vieneu_tts_service_class():
    """Tạo service TTS OpenAI-compatible nhưng cho phép voice ID VieNeu tùy ý."""
    from dataclasses import dataclass, field

    from openai import AsyncOpenAI, BadRequestError
    from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame
    from pipecat.services.settings import TTSSettings
    from pipecat.services.tts_service import TTSService

    @dataclass
    class VieNeuSettings(TTSSettings):
        speed: float | None = field(default=None)

    class VieNeuTTSService(TTSService):
        """VieNeu v4 qua endpoint /audio/speech tương thích OpenAI."""

        Settings = VieNeuSettings

        def __init__(self, *, api_key: str, base_url: str, settings: VieNeuSettings):
            super().__init__(sample_rate=24_000, push_start_frame=True, push_stop_frames=True,
                             settings=settings)
            self._client = AsyncOpenAI(api_key=api_key, base_url=base_url)

        async def run_tts(self, text: str, context_id: str):
            voice = self._settings.voice
            if not voice:
                yield ErrorFrame(error="VieNeu TTS cần TTS_VOICE là voice ID hợp lệ")
                return
            params = {
                "input": text,
                "model": self._settings.model,
                "voice": voice,
                "response_format": "pcm",
            }
            if self._settings.speed is not None:
                params["speed"] = self._settings.speed
            try:
                async with self._client.audio.speech.with_streaming_response.create(
                    **params
                ) as response:
                    if response.status_code != 200:
                        detail = await response.text()
                        yield ErrorFrame(
                            error=f"VieNeu TTS HTTP {response.status_code}: {detail}"
                        )
                        return
                    await self.start_tts_usage_metrics(text)
                    async for chunk in response.iter_bytes(self.chunk_size):
                        if chunk:
                            await self.stop_ttfb_metrics()
                            yield TTSAudioRawFrame(
                                chunk, self.sample_rate, 1, context_id=context_id
                            )
            except BadRequestError as exc:
                yield ErrorFrame(error=f"VieNeu TTS request không hợp lệ: {exc}")

    return VieNeuTTSService


VieNeuTTSService = _build_vieneu_tts_service_class()


def build_vad(cfg: AgentConfig):
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.audio.vad.vad_analyzer import VADParams

    return SileroVADAnalyzer(
        params=VADParams(confidence=cfg.vad_confidence, stop_secs=cfg.vad_stop_secs)
    )
