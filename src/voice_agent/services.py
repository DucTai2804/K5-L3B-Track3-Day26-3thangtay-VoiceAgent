"""Factory tạo service STT / LLM / TTS / VAD từ AgentConfig.

Muốn thêm provider mới: thêm nhánh trong hàm tương ứng, thêm tên vào
``*_PROVIDERS`` trong config.py, thêm API key vào ``API_KEY_ENV`` và viết test.
Constructor của Pipecat không mở kết nối mạng, nên test được với key giả.
"""

from __future__ import annotations

from types import SimpleNamespace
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

        cls = _OpenAIResponsesLLMService if cfg.llm_api == "responses" else OpenAILLMService
        return cls(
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
        from pipecat.services.openai.tts import OpenAITTSService

        return _VieNeuTTSService(
            api_key=cfg.api_key("vieneu"),
            base_url=cfg.tts_base_url or "https://api.vieneu.io/api/v1",
            settings=OpenAITTSService.Settings(
                **_drop_empty(
                    model=model,
                    voice=cfg.tts_voice,
                    language=_language(cfg.language),
                    speed=cfg.tts_speed,
                    instructions=cfg.tts_instructions,
                )
            ),
        )
    raise ValueError(f"TTS provider không hỗ trợ: {cfg.tts_provider}")


def build_vad(cfg: AgentConfig):
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.audio.vad.vad_analyzer import VADParams

    return SileroVADAnalyzer(
        params=VADParams(confidence=cfg.vad_confidence, stop_secs=cfg.vad_stop_secs)
    )


def _to_responses_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Chuyển danh sách message chuẩn Chat Completions sang input của OpenAI Responses API."""
    items: list[dict[str, Any]] = []
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content")
        if role == "tool":
            items.append(
                {
                    "type": "function_call_output",
                    "call_id": msg.get("tool_call_id", ""),
                    "output": content if isinstance(content, str) else str(content or ""),
                }
            )
            continue
        if role == "assistant":
            if content:
                items.append({"role": "assistant", "content": content})
            for tc in msg.get("tool_calls") or []:
                fn = tc.get("function", {})
                items.append(
                    {
                        "type": "function_call",
                        "call_id": tc.get("id", ""),
                        "name": fn.get("name", ""),
                        "arguments": fn.get("arguments", "{}"),
                    }
                )
            continue
        if role in ("system", "developer", "user") and content is not None:
            items.append({"role": "developer" if role == "system" else role, "content": content})
    return items


def _to_responses_tools(tools: Any) -> list[dict[str, Any]] | None:
    if not tools or not isinstance(tools, list):
        return None
    out: list[dict[str, Any]] = []
    for tool in tools:
        if tool.get("type") == "function" and "function" in tool:
            fn = tool["function"]
            out.append(
                {
                    "type": "function",
                    "name": fn["name"],
                    "description": fn.get("description", ""),
                    "parameters": fn.get("parameters", {"type": "object", "properties": {}}),
                }
            )
        else:
            out.append(tool)
    return out


class _ResponsesChunkStream:
    """Bọc stream của Responses API thành chunk tương thích BaseOpenAILLMService."""

    def __init__(self, stream: Any, model: str):
        self._stream = stream
        self._model = model

    async def close(self) -> None:
        if hasattr(self._stream, "close"):
            await self._stream.close()

    async def __aiter__(self):
        func_idx = -1
        async for ev in self._stream:
            etype = getattr(ev, "type", "")
            if etype == "response.output_text.delta":
                yield self._chunk(content=ev.delta)
            elif etype == "response.output_item.added":
                item = getattr(ev, "item", None)
                if getattr(item, "type", "") == "function_call":
                    func_idx += 1
                    yield self._chunk(
                        tool_calls=[
                            SimpleNamespace(
                                index=func_idx,
                                id=getattr(item, "call_id", ""),
                                function=SimpleNamespace(
                                    name=getattr(item, "name", ""),
                                    arguments="",
                                ),
                            )
                        ]
                    )
            elif etype == "response.function_call_arguments.delta":
                yield self._chunk(
                    tool_calls=[
                        SimpleNamespace(
                            index=max(func_idx, 0),
                            id=None,
                            function=SimpleNamespace(name=None, arguments=ev.delta),
                        )
                    ]
                )

    def _chunk(self, content: str | None = None, tool_calls: list[Any] | None = None):
        return SimpleNamespace(
            model=self._model,
            usage=None,
            choices=[
                SimpleNamespace(delta=SimpleNamespace(content=content, tool_calls=tool_calls))
            ],
        )


try:
    from pipecat.services.openai.llm import OpenAILLMService as _BaseOpenAILLM
except ImportError:  # cho phép import services ở môi trường tối giản
    _BaseOpenAILLM = object  # type: ignore[assignment,misc]


class _OpenAIResponsesLLMService(_BaseOpenAILLM):
    """Adapter gọi ``/v1/responses`` cho các gateway chặn ``/v1/chat/completions``."""

    async def get_chat_completions(self, context):
        adapter = self.get_llm_adapter()
        self._log_llm_response(context)
        params_from_context = await adapter.get_llm_invocation_params(
            context,
            system_instruction=self._settings.system_instruction,
            convert_developer_to_user=not self.supports_developer_role,
        )
        params = self.build_chat_completion_params(params_from_context)
        kwargs: dict[str, Any] = {
            "model": params["model"],
            "input": _to_responses_input(params.get("messages", [])),
            "stream": True,
        }
        if params.get("temperature") is not None:
            kwargs["temperature"] = params["temperature"]
        max_out = params.get("max_tokens") or params.get("max_completion_tokens")
        if max_out is not None:
            kwargs["max_output_tokens"] = max_out
        tools = _to_responses_tools(params.get("tools"))
        if tools:
            kwargs["tools"] = tools
        stream = await self._client.responses.create(**kwargs)
        return _ResponsesChunkStream(stream, params["model"])


try:
    from pipecat.services.openai.tts import OpenAITTSService as _BaseOpenAITTS
except ImportError:
    _BaseOpenAITTS = object  # type: ignore[assignment,misc]


class _VieNeuTTSService(_BaseOpenAITTS):
    """Adapter gọi VieNeu TTS không bị chặn bởi danh sách ``VALID_VOICES`` của OpenAI."""

    async def run_tts(self, text: str, context_id: str):
        from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame
        from pipecat.utils.tracing.service_decorators import traced_tts  # noqa: F401

        voice = self._settings.voice
        if not voice:
            yield ErrorFrame(error="Thiếu TTS_VOICE cho VieNeu")
            return
        create_params: dict[str, Any] = {
            "input": text,
            "model": self._settings.model,
            "voice": voice,
            "response_format": "pcm",
        }
        if self._settings.instructions:
            create_params["instructions"] = self._settings.instructions
        if self._settings.speed:
            create_params["speed"] = self._settings.speed

        try:
            async with self._client.audio.speech.with_streaming_response.create(
                **create_params
            ) as r:
                if r.status_code != 200:
                    error = await r.text()
                    yield ErrorFrame(error=f"VieNeu TTS lỗi {r.status_code}: {error}")
                    return
                await self.start_tts_usage_metrics(text)
                async for chunk in r.iter_bytes(self.chunk_size):
                    if chunk:
                        await self.stop_ttfb_metrics()
                        yield TTSAudioRawFrame(chunk, self.sample_rate, 1, context_id=context_id)
        except Exception as exc:
            yield ErrorFrame(error=f"VieNeu TTS lỗi: {exc}")
