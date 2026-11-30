import math

import numpy as np
import pytest

from testrack.signal_generator import SineConfig, generate_sine


def make_config(**overrides):
    params = dict(
        amplitude_v=1.0,
        frequency_hz=250.0,
        sample_rate_hz=1000.0,
        phase_rad=0.0,
    )
    params.update(overrides)
    return SineConfig(**params)


def test_output_shape_and_dtype():
    x = generate_sine(make_config(), num_samples=8)
    assert x.shape == (8,)
    assert x.dtype == np.float64


def test_quarter_rate_sine_matches_known_samples():
    # f = fs/4, phase 0: sin(0), sin(pi/2), sin(pi), sin(3pi/2), ...
    x = generate_sine(make_config(), num_samples=8)
    expected = np.array([0.0, 1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0])
    np.testing.assert_allclose(x, expected, atol=1e-12)


def test_quarter_cycle_phase_shift_gives_cosine():
    x = generate_sine(make_config(phase_rad=math.pi / 2), num_samples=8)
    expected = np.array([1.0, 0.0, -1.0, 0.0, 1.0, 0.0, -1.0, 0.0])
    np.testing.assert_allclose(x, expected, atol=1e-12)


def test_amplitude_scales_output():
    x = generate_sine(make_config(amplitude_v=2.5), num_samples=8)
    assert np.max(x) == pytest.approx(2.5)
    assert np.min(x) == pytest.approx(-2.5)


def test_zero_amplitude_gives_zeros():
    x = generate_sine(make_config(amplitude_v=0.0), num_samples=8)
    assert np.all(x == 0.0)


def test_rms_over_whole_cycles_is_amplitude_over_sqrt2():
    cfg = make_config(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=1000.0)
    # 1000 samples at 1 kHz = 1 s = exactly 50 whole cycles of 50 Hz
    x = generate_sine(cfg, num_samples=1000)
    rms = math.sqrt(np.mean(x**2))
    assert rms == pytest.approx(3.0 / math.sqrt(2.0), rel=1e-9)


def test_generation_is_deterministic():
    cfg = make_config(frequency_hz=123.4)
    a = generate_sine(cfg, num_samples=500)
    b = generate_sine(cfg, num_samples=500)
    assert np.array_equal(a, b)


def test_config_is_immutable():
    cfg = make_config()
    with pytest.raises(AttributeError):
        cfg.amplitude_v = 2.0


@pytest.mark.parametrize(
    "overrides",
    [
        {"amplitude_v": -1.0},
        {"amplitude_v": float("nan")},
        {"frequency_hz": 0.0},
        {"frequency_hz": -10.0},
        {"frequency_hz": float("nan")},
        {"frequency_hz": 500.0},
        {"frequency_hz": 600.0},
        {"sample_rate_hz": 0.0},
        {"sample_rate_hz": -1000.0},
        {"phase_rad": float("inf")},
    ],
)
def test_invalid_config_is_rejected(overrides):
    with pytest.raises(ValueError):
        make_config(**overrides)


@pytest.mark.parametrize("n", [0, -5, 2.5])
def test_invalid_num_samples_is_rejected(n):
    with pytest.raises(ValueError):
        generate_sine(make_config(), num_samples=n)


def test_voltage_at_evaluates_at_arbitrary_times():
    # f = 250 Hz: quarter cycle at t = 1 ms, half cycle at t = 2 ms
    x = make_config(amplitude_v=2.0).voltage_at([0.0, 0.001, 0.002])
    np.testing.assert_allclose(x, [0.0, 2.0, 0.0], atol=1e-12)
