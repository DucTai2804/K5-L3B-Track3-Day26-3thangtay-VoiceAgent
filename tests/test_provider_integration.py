"""Regressions for a Responses-only gateway and VieNeu PCM synthesis."""

from __future__ import annotations

import importlib.util
import json

import httpx
import pytest

from voice_agent.config import ConfigError, load_config
from voice_agent.services import build_llm, build_tts


def test_online_check_uses_responses_gateway_not_openai_models(base_env, monkeypatch):
    from voice_agent.cli import ping_provider

    cfg = load_config({
        **base_env, "LLM_API": "responses", "LLM_BASE_URL": "https://gateway.example/v1",
    })

    def respond(url, **kwargs):
        assert url == "https://gateway.example/v1/responses"
        assert kwargs["json"]["model"] == "gpt-4.1-mini"
        return httpx.Response(200)

    monkeypatch.setattr(httpx, "post", respond)
    assert ping_provider(cfg, "openai")[0]


def test_online_check_authenticates_vieneu_without_synthesis(base_env, monkeypatch):
    from voice_agent.cli import ping_provider

    cfg = load_config({**base_env, "VIENEU_API_KEY": "test-vieneu-key"})

    def respond(url, **kwargs):
        assert url == "https://api.vieneu.io/api/v1/audio/voices?engine=v4"
        assert kwargs["headers"]["Authorization"] == "Bearer test-vieneu-key"
        return httpx.Response(200)

    monkeypatch.setattr(httpx, "get", respond)
    assert ping_provider(cfg, "vieneu")[0]


def test_responses_gateway_uses_http_instead_of_openai_websocket(base_env):
    cfg = load_config({**base_env, "LLM_API": "responses", "LLM_MODEL": "grok-test"})
    llm = build_llm(cfg, "Use search_knowledge before answering.")
    assert type(llm).__name__ == "OpenAIResponsesHttpLLMService"
    assert llm._settings.max_completion_tokens == 300


def test_unknown_llm_api_is_rejected(base_env):
    with pytest.raises(ConfigError, match="LLM_API"):
        load_config({**base_env, "LLM_API": "unsupported"}).validate()


def test_vieneu_requires_its_own_key_and_voice(base_env):
    with pytest.raises(ConfigError) as exc:
        load_config({**base_env, "TTS_PROVIDER": "vieneu", "TTS_VOICE": ""}).validate()
    assert "VIENEU_API_KEY" in str(exc.value)
    assert "TTS_VOICE" in str(exc.value)


def test_vieneu_configuration_builds_independent_service(base_env):
    cfg = load_config({
        **base_env,
        "TTS_PROVIDER": "vieneu",
        "VIENEU_API_KEY": "test-vieneu-key",
        "TTS_VOICE": "dang-quan",
    })
    cfg.validate()
    assert type(build_tts(cfg)).__name__ == "VieNeuTTSService"


async def collect_speech(response):
    assert importlib.util.find_spec("voice_agent.vieneu") is not None
    from voice_agent.vieneu import VieNeuTTSService

    requests = []

    def handler(request):
        requests.append(request)
        return response

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        service = VieNeuTTSService(
            api_key="test-vieneu-key", voice="dang-quan", http_client=client
        )
        frames = [frame async for frame in service.run_tts("Xin chào.", "turn-1")]
    return requests, frames


async def test_vieneu_stream_uses_pcm_rate_and_own_credentials():
    from pipecat.frames.frames import TTSAudioRawFrame

    requests, frames = await collect_speech(httpx.Response(
        200, content=b"\x01\x00\x02\x00", headers={"X-Sample-Rate": "24000"}
    ))
    body = json.loads(requests[0].content)
    assert str(requests[0].url) == "https://api.vieneu.io/api/v1/audio/speech"
    assert requests[0].headers["Authorization"] == "Bearer test-vieneu-key"
    assert body["voice"] == "dang-quan"
    assert body["stream_format"] == "audio"
    assert body["response_format"] == "pcm"
    assert body["sample_rate"] == 24000
    audio = [f for f in frames if isinstance(f, TTSAudioRawFrame)]
    assert b"".join(f.audio for f in audio) == b"\x01\x00\x02\x00"
    assert all(f.sample_rate == 24000 and f.context_id == "turn-1" for f in audio)


@pytest.mark.parametrize("response", [
    httpx.Response(403, text="request included test-vieneu-key"),
    httpx.Response(200, content=b"\0\0", headers={"X-Sample-Rate": "48000"}),
    httpx.Response(200, content=b"\0"),
])
async def test_vieneu_rejects_bad_audio_or_errors_without_echoing_secrets(response):
    from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame

    _, frames = await collect_speech(response)
    assert any(isinstance(f, ErrorFrame) for f in frames)
    assert not any(isinstance(f, TTSAudioRawFrame) for f in frames)
    assert "test-vieneu-key" not in str(frames)
