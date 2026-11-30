import numpy as np
import pytest

import testrack.experiment as experiment_module
from testrack.experiment import (
    MEASUREMENTS,
    ExperimentDefinition,
    ExperimentStatus,
    run_experiment,
)
from testrack.oscilloscope import OscilloscopeConfig
from testrack.signal_analysis import rms
from testrack.signal_generator import SineConfig


def make_definition(**overrides):
    params = dict(
        name="sine amplitude check",
        source=SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=1000.0),
        scope=OscilloscopeConfig(sample_rate_hz=1000.0, record_length=1000),
        measurements=("rms", "peak", "peak_to_peak"),
    )
    params.update(overrides)
    return ExperimentDefinition(**params)


def test_measurement_registry_names():
    assert set(MEASUREMENTS) == {"rms", "peak", "peak_to_peak"}


def test_definition_normalises_measurements_to_tuple():
    d = make_definition(measurements=["rms", "peak"])
    assert d.measurements == ("rms", "peak")
    assert isinstance(d.measurements, tuple)


def test_definition_is_immutable():
    d = make_definition()
    with pytest.raises(AttributeError):
        d.name = "other"


def test_equal_definitions_compare_equal():
    assert make_definition() == make_definition()
    assert make_definition() != make_definition(name="different")


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": ""},
        {"name": "   "},
        {"name": 5},
        {"measurements": []},
        {"measurements": ["rms", "rms"]},
        {"measurements": ["median"]},
        {"measurements": "rms"},
        {"source": "not a config"},
        {"scope": None},
    ],
)
def test_invalid_definition_is_rejected(overrides):
    with pytest.raises(ValueError):
        make_definition(**overrides)


def test_run_completes_with_analytical_measurements():
    result = run_experiment(make_definition())
    assert result.status is ExperimentStatus.COMPLETED
    assert result.error is None
    assert result.measurements["rms"] == pytest.approx(3.0 / np.sqrt(2.0), rel=1e-9)
    assert result.measurements["peak"] == pytest.approx(3.0, rel=1e-9)
    assert result.measurements["peak_to_peak"] == pytest.approx(6.0, rel=1e-9)


def test_result_carries_definition_and_waveform():
    definition = make_definition()
    result = run_experiment(definition)
    assert result.definition == definition
    assert result.waveform.num_samples == 1000
    assert result.waveform.sample_rate_hz == 1000.0


def test_measurement_keys_match_request_in_order():
    result = run_experiment(make_definition(measurements=["peak_to_peak", "rms"]))
    assert list(result.measurements) == ["peak_to_peak", "rms"]


def test_only_requested_measurements_are_computed():
    result = run_experiment(make_definition(measurements=["peak"]))
    assert list(result.measurements) == ["peak"]


def test_measurements_equal_direct_analysis_of_the_waveform():
    result = run_experiment(make_definition())
    assert result.measurements["rms"] == rms(result.waveform.samples)


def test_run_is_deterministic():
    definition = make_definition()
    a = run_experiment(definition)
    b = run_experiment(definition)
    assert a.status == b.status
    assert a.definition == b.definition
    assert dict(a.measurements) == dict(b.measurements)
    assert np.array_equal(a.waveform.samples, b.waveform.samples)


def test_result_is_immutable():
    result = run_experiment(make_definition())
    with pytest.raises(AttributeError):
        result.status = ExperimentStatus.FAILED
    with pytest.raises(TypeError):
        result.measurements["rms"] = 0.0


def test_acquisition_failure_is_captured(monkeypatch):
    def broken_acquire(*args, **kwargs):
        raise ValueError("instrument fault")

    monkeypatch.setattr(experiment_module, "acquire", broken_acquire)
    result = run_experiment(make_definition())
    assert result.status is ExperimentStatus.FAILED
    assert "ValueError" in result.error
    assert "instrument fault" in result.error
    assert result.waveform is None
    assert len(result.measurements) == 0


def test_analysis_failure_is_captured_and_keeps_waveform(monkeypatch):
    def broken_measurement(samples):
        raise ValueError("analysis fault")

    monkeypatch.setitem(MEASUREMENTS, "rms", broken_measurement)
    result = run_experiment(make_definition())
    assert result.status is ExperimentStatus.FAILED
    assert "analysis fault" in result.error
    assert result.waveform is not None
    assert len(result.measurements) == 0


def test_run_experiment_rejects_non_definition():
    with pytest.raises(ValueError):
        run_experiment("not a definition")
