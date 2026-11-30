import numpy as np
import pytest

from testrack.waveform import Waveform


def test_stores_samples_and_rate():
    w = Waveform(samples=[0.0, 1.0, 2.0], sample_rate_hz=1000.0)
    assert w.num_samples == 3
    assert w.sample_rate_hz == 1000.0
    assert w.samples.dtype == np.float64
    np.testing.assert_array_equal(w.samples, [0.0, 1.0, 2.0])


def test_duration_and_time_axis():
    w = Waveform(samples=np.zeros(5), sample_rate_hz=1000.0)
    assert w.duration_s == pytest.approx(0.005)
    np.testing.assert_allclose(w.times(), [0.0, 0.001, 0.002, 0.003, 0.004])


def test_waveform_does_not_alias_callers_array():
    original = np.array([1.0, 2.0, 3.0])
    w = Waveform(samples=original, sample_rate_hz=10.0)
    original[0] = 99.0
    assert w.samples[0] == 1.0


def test_samples_are_read_only():
    w = Waveform(samples=[1.0, 2.0], sample_rate_hz=10.0)
    with pytest.raises(ValueError):
        w.samples[0] = 5.0


def test_waveform_is_immutable():
    w = Waveform(samples=[1.0, 2.0], sample_rate_hz=10.0)
    with pytest.raises(AttributeError):
        w.sample_rate_hz = 20.0


@pytest.mark.parametrize(
    "bad_samples",
    [
        [],
        [[1.0, 2.0], [3.0, 4.0]],
        [1.0, float("nan")],
        [1.0, float("inf")],
    ],
)
def test_invalid_samples_are_rejected(bad_samples):
    with pytest.raises(ValueError):
        Waveform(samples=bad_samples, sample_rate_hz=1000.0)


@pytest.mark.parametrize("bad_rate", [0.0, -1.0, float("nan"), float("inf")])
def test_invalid_sample_rate_is_rejected(bad_rate):
    with pytest.raises(ValueError):
        Waveform(samples=[1.0, 2.0], sample_rate_hz=bad_rate)
