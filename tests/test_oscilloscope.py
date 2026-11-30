import math

import numpy as np
import pytest

from testrack.oscilloscope import OscilloscopeConfig, acquire
from testrack.signal_analysis import rms
from testrack.signal_generator import SineConfig
from testrack.waveform import Waveform

QUARTER_RATE_SINE = [0.0, 1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0]


def test_acquire_samples_source_at_scope_times():
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=5)
    wave = acquire(lambda t: 2.0 * t, cfg)
    np.testing.assert_allclose(
        wave.samples, [0.0, 0.002, 0.004, 0.006, 0.008], atol=1e-15
    )


def test_acquire_returns_waveform_with_scope_settings():
    cfg = OscilloscopeConfig(sample_rate_hz=2000.0, record_length=16)
    wave = acquire(lambda t: np.zeros_like(t), cfg)
    assert isinstance(wave, Waveform)
    assert wave.sample_rate_hz == 2000.0
    assert wave.num_samples == 16


def test_acquired_sine_matches_known_samples():
    source = SineConfig(amplitude_v=1.0, frequency_hz=250.0, sample_rate_hz=1000.0)
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=8)
    wave = acquire(source.voltage_at, cfg)
    np.testing.assert_allclose(wave.samples, QUARTER_RATE_SINE, atol=1e-12)


def test_scope_rate_is_independent_of_generator_rate():
    # generator configured at 10 kHz, scope samples at 1 kHz
    source = SineConfig(amplitude_v=1.0, frequency_hz=250.0, sample_rate_hz=10000.0)
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=8)
    wave = acquire(source.voltage_at, cfg)
    np.testing.assert_allclose(wave.samples, QUARTER_RATE_SINE, atol=1e-12)


def test_measured_rms_of_whole_cycle_acquisition():
    source = SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=1000.0)
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=1000)
    wave = acquire(source.voltage_at, cfg)
    assert rms(wave.samples) == pytest.approx(3.0 / math.sqrt(2.0), rel=1e-9)


def test_undersampled_signal_aliases():
    # 900 Hz sampled at 1 kHz is indistinguishable from an inverted 100 Hz sine
    source = SineConfig(amplitude_v=1.0, frequency_hz=900.0, sample_rate_hz=10000.0)
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=20)
    wave = acquire(source.voltage_at, cfg)
    n = np.arange(20)
    expected = -np.sin(2.0 * math.pi * 100.0 * n / 1000.0)
    np.testing.assert_allclose(wave.samples, expected, atol=1e-9)


def test_acquisition_is_deterministic():
    source = SineConfig(amplitude_v=1.0, frequency_hz=123.4, sample_rate_hz=10000.0)
    cfg = OscilloscopeConfig(sample_rate_hz=5000.0, record_length=300)
    a = acquire(source.voltage_at, cfg)
    b = acquire(source.voltage_at, cfg)
    assert np.array_equal(a.samples, b.samples)


def test_source_with_wrong_output_length_is_rejected():
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=5)
    with pytest.raises(ValueError):
        acquire(lambda t: t[:-1], cfg)


def test_source_returning_non_finite_values_is_rejected():
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=5)
    with pytest.raises(ValueError):
        acquire(lambda t: np.full_like(t, np.nan), cfg)


def test_config_is_immutable():
    cfg = OscilloscopeConfig(sample_rate_hz=1000.0, record_length=5)
    with pytest.raises(AttributeError):
        cfg.record_length = 10


@pytest.mark.parametrize("rate", [0.0, -1.0, float("nan"), float("inf")])
def test_invalid_sample_rate_is_rejected(rate):
    with pytest.raises(ValueError):
        OscilloscopeConfig(sample_rate_hz=rate, record_length=5)


@pytest.mark.parametrize("length", [0, -5, 2.5, True])
def test_invalid_record_length_is_rejected(length):
    with pytest.raises(ValueError):
        OscilloscopeConfig(sample_rate_hz=1000.0, record_length=length)
