import copy
import json

import numpy as np
import pytest

import testrack
import testrack.experiment as experiment_module
from testrack.data_manager import (
    definition_from_dict,
    definition_to_dict,
    experiment_from_dict,
    experiment_to_dict,
    load_experiment,
    reproduce_experiment,
    save_experiment,
)
from testrack.experiment import (
    MEASUREMENTS,
    ExperimentDefinition,
    ExperimentResult,
    ExperimentStatus,
    run_experiment,
)
from testrack.oscilloscope import OscilloscopeConfig
from testrack.signal_generator import SineConfig


def make_definition(name="sine amplitude check"):
    return ExperimentDefinition(
        name=name,
        source=SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=1000.0),
        scope=OscilloscopeConfig(sample_rate_hz=1000.0, record_length=1000),
        measurements=("rms", "peak", "peak_to_peak"),
    )


def failed_result():
    return ExperimentResult(
        definition=make_definition(),
        status=ExperimentStatus.FAILED,
        waveform=None,
        measurements={},
        error="ValueError: instrument fault",
    )


def completed_document():
    return copy.deepcopy(experiment_to_dict(run_experiment(make_definition())))


def failed_document():
    return copy.deepcopy(experiment_to_dict(failed_result()))


def drop(data, *keys):
    node = data
    for key in keys[:-1]:
        node = node[key]
    del node[keys[-1]]


def put(data, value, *keys):
    node = data
    for key in keys[:-1]:
        node = node[key]
    node[keys[-1]] = value


def tampered(mutate):
    data = completed_document()
    mutate(data)
    return experiment_from_dict(data)


def nudge_sample(delta):
    def mutate(d):
        sample = d["result"]["waveform"]["samples"][3]
        put(d, sample + delta, "result", "waveform", "samples", 3)

    return mutate


def test_definition_dict_round_trip():
    d = make_definition()
    assert definition_from_dict(definition_to_dict(d)) == d


def test_definition_dict_survives_json_text():
    d = make_definition()
    text = json.dumps(definition_to_dict(d), allow_nan=False)
    assert definition_from_dict(json.loads(text)) == d


def test_completed_result_round_trips_through_file(tmp_path):
    original = run_experiment(make_definition())
    path = tmp_path / "experiment.json"
    save_experiment(original, path)
    loaded = load_experiment(path)
    assert loaded.definition == original.definition
    assert loaded.status is ExperimentStatus.COMPLETED
    assert loaded.error is None
    assert loaded.waveform.sample_rate_hz == original.waveform.sample_rate_hz
    assert np.array_equal(loaded.waveform.samples, original.waveform.samples)
    assert dict(loaded.measurements) == dict(original.measurements)


def test_failed_result_without_waveform_round_trips(tmp_path, monkeypatch):
    def broken_acquire(*args, **kwargs):
        raise ValueError("instrument fault")

    monkeypatch.setattr(experiment_module, "acquire", broken_acquire)
    original = run_experiment(make_definition())
    path = tmp_path / "failed.json"
    save_experiment(original, path)
    loaded = load_experiment(path)
    assert loaded.status is ExperimentStatus.FAILED
    assert loaded.error == original.error
    assert loaded.waveform is None
    assert len(loaded.measurements) == 0


def test_failed_result_with_waveform_round_trips(tmp_path, monkeypatch):
    def broken_measurement(samples):
        raise ValueError("analysis fault")

    monkeypatch.setitem(MEASUREMENTS, "rms", broken_measurement)
    original = run_experiment(make_definition())
    path = tmp_path / "failed.json"
    save_experiment(original, path)
    loaded = load_experiment(path)
    assert loaded.status is ExperimentStatus.FAILED
    assert "analysis fault" in loaded.error
    assert np.array_equal(loaded.waveform.samples, original.waveform.samples)
    assert len(loaded.measurements) == 0


def test_non_ascii_name_round_trips(tmp_path):
    original = run_experiment(make_definition(name="Test \u03a9 sweep"))
    path = tmp_path / "unicode.json"
    save_experiment(original, path)
    assert load_experiment(path).definition.name == "Test \u03a9 sweep"


def test_saved_file_structure(tmp_path):
    path = tmp_path / "experiment.json"
    save_experiment(run_experiment(make_definition()), path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema_version"] == 1
    assert data["metadata"]["testrack_version"] == testrack.__version__
    assert data["definition"]["source"]["type"] == "sine"
    assert data["definition"]["measurements"] == ["rms", "peak", "peak_to_peak"]
    assert data["result"]["status"] == "completed"
    assert len(data["result"]["waveform"]["samples"]) == 1000


def test_save_refuses_to_overwrite_unless_asked(tmp_path):
    result = run_experiment(make_definition())
    path = tmp_path / "experiment.json"
    save_experiment(result, path)
    with pytest.raises(FileExistsError):
        save_experiment(result, path)
    save_experiment(result, path, overwrite=True)


def test_load_rejects_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("not json {", encoding="utf-8")
    with pytest.raises(ValueError):
        load_experiment(path)


def test_load_missing_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_experiment(tmp_path / "missing.json")


MALFORMED = [
    pytest.param("completed", lambda d: put(d, 2, "schema_version"), id="wrong-schema-version"),
    pytest.param("completed", lambda d: drop(d, "schema_version"), id="missing-schema-version"),
    pytest.param("completed", lambda d: drop(d, "definition"), id="missing-definition"),
    pytest.param("completed", lambda d: drop(d, "result"), id="missing-result"),
    pytest.param("completed", lambda d: put(d, "square", "definition", "source", "type"), id="unknown-source-type"),
    pytest.param("completed", lambda d: put(d, ["median"], "definition", "measurements"), id="unknown-measurement"),
    pytest.param("completed", lambda d: put(d, "unknown", "result", "status"), id="unknown-status"),
    pytest.param("completed", lambda d: drop(d, "result", "measurements", "rms"), id="completed-missing-measurement"),
    pytest.param("completed", lambda d: put(d, None, "result", "waveform"), id="completed-without-waveform"),
    pytest.param("completed", lambda d: put(d, "oops", "result", "error"), id="completed-with-error"),
    pytest.param("completed", lambda d: put(d, float("nan"), "result", "measurements", "rms"), id="nan-measurement"),
    pytest.param("completed", lambda d: put(d, float("nan"), "result", "waveform", "samples", 3), id="nan-sample"),
    pytest.param("failed", lambda d: put(d, {"rms": 1.0}, "result", "measurements"), id="failed-with-measurements"),
    pytest.param("failed", lambda d: put(d, None, "result", "error"), id="failed-without-error"),
]


@pytest.mark.parametrize("base, mutate", MALFORMED)
def test_malformed_documents_are_rejected(base, mutate):
    data = completed_document() if base == "completed" else failed_document()
    mutate(data)
    with pytest.raises(ValueError):
        experiment_from_dict(data)


def test_experiment_from_dict_rejects_non_mapping():
    with pytest.raises(ValueError):
        experiment_from_dict([1, 2, 3])


def test_reproduce_matches_unmodified_result():
    saved = run_experiment(make_definition())
    report = reproduce_experiment(saved)
    assert report.matches is True
    assert report.differences == ()
    assert report.result.status is ExperimentStatus.COMPLETED


def test_reproduce_matches_after_save_and_load(tmp_path):
    path = tmp_path / "experiment.json"
    save_experiment(run_experiment(make_definition()), path)
    report = reproduce_experiment(load_experiment(path))
    assert report.matches is True


def test_reproduce_detects_tampered_sample():
    report = reproduce_experiment(tampered(nudge_sample(1e-3)))
    assert report.matches is False
    assert any("waveform" in text for text in report.differences)


def test_reproduce_detects_tampered_measurement():
    def mutate(d):
        rms_value = d["result"]["measurements"]["rms"]
        put(d, rms_value + 0.1, "result", "measurements", "rms")

    report = reproduce_experiment(tampered(mutate))
    assert report.matches is False
    assert any("rms" in text for text in report.differences)


def test_reproduce_tolerates_tiny_floating_point_difference():
    assert reproduce_experiment(tampered(nudge_sample(1e-15))).matches is True


def test_reproduce_with_zero_tolerance_is_exact():
    report = reproduce_experiment(tampered(nudge_sample(1e-15)), rtol=0.0, atol=0.0)
    assert report.matches is False


def test_reproduce_reports_status_mismatch():
    report = reproduce_experiment(failed_result())
    assert report.matches is False
    assert any("status" in text for text in report.differences)
    assert report.result.status is ExperimentStatus.COMPLETED


def test_reproduce_rejects_non_result():
    with pytest.raises(ValueError):
        reproduce_experiment("not a result")


@pytest.mark.parametrize(
    "kwargs",
    [{"rtol": -1.0}, {"atol": -1.0}, {"rtol": float("nan")}, {"atol": float("inf")}],
)
def test_reproduce_rejects_invalid_tolerances(kwargs):
    with pytest.raises(ValueError):
        reproduce_experiment(run_experiment(make_definition()), **kwargs)
