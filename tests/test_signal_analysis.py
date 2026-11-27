import math

import numpy as np
import pytest

from testrack.signal_analysis import peak, peak_to_peak, rms
from testrack.signal_generator import SineConfig, generate_sine


def whole_cycle_sine(amplitude_v=3.0):
    # 50 Hz sampled at 1 kHz for 1000 samples = exactly 50 whole cycles
    cfg = SineConfig(amplitude_v=amplitude_v, frequency_hz=50.0, sample_rate_hz=1000.0)
    return generate_sine(cfg, num_samples=1000)


def test_rms_of_whole_cycle_sine_is_amplitude_over_sqrt2():
    assert rms(whole_cycle_sine(3.0)) == pytest.approx(3.0 / math.sqrt(2.0), rel=1e-9)


def test_rms_of_constant_is_its_magnitude():
    assert rms(np.full(100, -3.0)) == pytest.approx(3.0)


def test_rms_includes_dc_component():
    # true RMS: sqrt(offset^2 + A^2 / 2) for a whole-cycle sine
    x = whole_cycle_sine(3.0) + 2.0
    assert rms(x) == pytest.approx(math.sqrt(2.0**2 + 3.0**2 / 2.0), rel=1e-9)


def test_rms_describes_the_record_not_the_underlying_sine():
    # 5 samples of a fs/4 sine = 1.25 cycles: samples 0, 1, 0, -1, 0
    cfg = SineConfig(amplitude_v=1.0, frequency_hz=250.0, sample_rate_hz=1000.0)
    x = generate_sine(cfg, num_samples=5)
    assert rms(x) == pytest.approx(math.sqrt(0.4), rel=1e-9)


def test_peak_is_largest_magnitude():
    assert peak([-3.0, 1.0, 2.0]) == 3.0
    assert peak([-1.0, 4.0, 2.0]) == 4.0


def test_peak_of_sine_is_amplitude():
    cfg = SineConfig(amplitude_v=2.5, frequency_hz=250.0, sample_rate_hz=1000.0)
    x = generate_sine(cfg, num_samples=8)
    assert peak(x) == pytest.approx(2.5)


def test_peak_to_peak_is_max_minus_min():
    assert peak_to_peak([-3.0, 1.0, 2.0]) == 5.0


def test_peak_to_peak_of_sine_is_twice_amplitude():
    assert peak_to_peak(whole_cycle_sine(3.0)) == pytest.approx(6.0)


def test_peak_to_peak_of_constant_is_zero():
    assert peak_to_peak(np.full(10, 1.5)) == 0.0


def test_results_are_python_floats():
    for fn in (rms, peak, peak_to_peak):
        assert type(fn([1.0, -2.0])) is float


@pytest.mark.parametrize("fn", [rms, peak, peak_to_peak])
@pytest.mark.parametrize(
    "bad",
    [
        [],
        [[1.0, 2.0], [3.0, 4.0]],
        [1.0, float("nan")],
        [1.0, float("inf")],
    ],
)
def test_invalid_input_is_rejected(fn, bad):
    with pytest.raises(ValueError):
        fn(bad)
