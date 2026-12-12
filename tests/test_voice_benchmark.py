"""Timing must use transmitted speech and received audio, not transcript timestamps."""

from __future__ import annotations

import importlib.util

import numpy as np
import pytest


def timing_class():
    assert importlib.util.find_spec("scripts.benchmark_voice") is not None
    from scripts.benchmark_voice import AudioTiming

    return AudioTiming


def test_latency_uses_last_speech_sample_and_first_received_audio():
    timing = timing_class()()
    timing.sent(np.array([0, 1000, 1000, 0], dtype=np.int16), 4, 10.0)
    timing.received(np.array([0, 0], dtype=np.int16), 10.8)
    timing.received(np.array([1000, 1000], dtype=np.int16), 11.2)
    timing.received(np.array([1000, 1000], dtype=np.int16), 12.0)
    assert timing.latency == pytest.approx(0.45)
    assert timing.cutoff is False


def test_bot_speaking_before_question_finishes_is_a_cutoff():
    timing = timing_class()()
    timing.sent(np.array([1000, 1000], dtype=np.int16), 2, 10.0)
    timing.received(np.array([1000, 1000], dtype=np.int16), 10.8)
    timing.sent(np.array([1000, 1000], dtype=np.int16), 2, 11.0)
    assert timing.cutoff is True
    assert timing.latency is None


def test_missing_audio_is_not_recorded_as_zero_latency():
    timing = timing_class()()
    timing.sent(np.array([1000, 1000], dtype=np.int16), 2, 10.0)
    assert timing.latency is None
