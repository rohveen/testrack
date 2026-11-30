"""Saving, loading and reproducing experiments.

Experiments are stored as JSON using only the standard library. JSON was chosen
over pickle because loading a pickle can execute arbitrary code, while JSON can
only ever be data. A file holds the experiment definition and its result.

Loading treats the file as untrusted input and validates all of it. Samples are
stored as JSON text, which is simple and diff-friendly but large: roughly 20
bytes per sample.
"""

import json
import math
import platform
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from testrack import __version__
from testrack.experiment import (
    ExperimentDefinition,
    ExperimentResult,
    ExperimentStatus,
    run_experiment,
)
from testrack.oscilloscope import OscilloscopeConfig
from testrack.signal_generator import SineConfig
from testrack.waveform import Waveform

SCHEMA_VERSION = 1


def _require(data: object, key: str, where: str) -> object:
    """Return data[key], or raise ValueError if data is not an object or lacks key."""
    if not isinstance(data, Mapping):
        raise ValueError(f"{where} must be an object, got {type(data).__name__}")
    if key not in data:
        raise ValueError(f"{where} is missing required key {key!r}")
    return data[key]


def _number(value: object, where: str) -> float:
    """Return value as a float, rejecting bools, non-numbers, NaN and infinity."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{where} must be a number, got {value!r}")
    if not math.isfinite(value):
        raise ValueError(f"{where} must be finite, got {value!r}")
    return float(value)


def _field(data: object, key: str, where: str) -> float:
    return _number(_require(data, key, where), f"{where}.{key}")


def definition_to_dict(definition: ExperimentDefinition) -> dict:
    """Convert a definition to plain JSON-compatible data."""
    if not isinstance(definition, ExperimentDefinition):
        raise ValueError(f"expected an ExperimentDefinition, got {definition!r}")
    source = definition.source
    scope = definition.scope
    return {
        "name": definition.name,
        "source": {
            "type": "sine",
            "amplitude_v": source.amplitude_v,
            "frequency_hz": source.frequency_hz,
            "sample_rate_hz": source.sample_rate_hz,
            "phase_rad": source.phase_rad,
        },
        "scope": {
            "sample_rate_hz": scope.sample_rate_hz,
            "record_length": int(scope.record_length),
        },
        "measurements": list(definition.measurements),
    }


def definition_from_dict(data: object) -> ExperimentDefinition:
    """Build a definition from plain data, validating everything.

    Raises:
        ValueError: if the data is malformed or describes an invalid experiment.
    """
    name = _require(data, "name", "definition")
    source = _require(data, "source", "definition")
    scope = _require(data, "scope", "definition")
    measurements = _require(data, "measurements", "definition")

    source_type = _require(source, "type", "definition.source")
    if source_type != "sine":
        raise ValueError(f"unknown source type {source_type!r}, supported: 'sine'")
    source_config = SineConfig(
        amplitude_v=_field(source, "amplitude_v", "definition.source"),
        frequency_hz=_field(source, "frequency_hz", "definition.source"),
        sample_rate_hz=_field(source, "sample_rate_hz", "definition.source"),
        phase_rad=_field(source, "phase_rad", "definition.source"),
    )
    scope_config = OscilloscopeConfig(
        sample_rate_hz=_field(scope, "sample_rate_hz", "definition.scope"),
        record_length=_require(scope, "record_length", "definition.scope"),
    )
    if not isinstance(measurements, list):
        raise ValueError("definition.measurements must be a list of names")
    return ExperimentDefinition(
        name=name,
        source=source_config,
        scope=scope_config,
        measurements=measurements,
    )


def _waveform_to_dict(waveform: Waveform) -> dict:
    return {
        "sample_rate_hz": waveform.sample_rate_hz,
        "samples": waveform.samples.tolist(),
    }


def _waveform_from_dict(data: object) -> Waveform:
    rate = _field(data, "sample_rate_hz", "result.waveform")
    raw = _require(data, "samples", "result.waveform")
    if not isinstance(raw, list):
        raise ValueError("result.waveform.samples must be a list")
    samples = [_number(value, "result.waveform.samples element") for value in raw]
    return Waveform(samples=samples, sample_rate_hz=rate)


def experiment_to_dict(result: ExperimentResult) -> dict:
    """Convert a result, with its definition, to a JSON-compatible document."""
    if not isinstance(result, ExperimentResult):
        raise ValueError(f"expected an ExperimentResult, got {result!r}")
    waveform = None if result.waveform is None else _waveform_to_dict(result.waveform)
    return {
        "schema_version": SCHEMA_VERSION,
        "metadata": {
            "testrack_version": __version__,
            "numpy_version": np.__version__,
            "python_version": platform.python_version(),
        },
        "definition": definition_to_dict(result.definition),
        "result": {
            "status": result.status.value,
            "error": result.error,
            "waveform": waveform,
            "measurements": {
                name: float(value) for name, value in result.measurements.items()
            },
        },
    }


def experiment_from_dict(data: object) -> ExperimentResult:
    """Rebuild a result from a document, validating all of it.

    The metadata block is provenance only and is ignored. A completed result must
    have a waveform, no error and exactly the requested measurements. A failed
    result must have an error and no measurements.

    Raises:
        ValueError: if the document is malformed or internally inconsistent.
    """
    version = _require(data, "schema_version", "document")
    if type(version) is not int or version != SCHEMA_VERSION:
        raise ValueError(
            f"unsupported schema_version {version!r}, expected {SCHEMA_VERSION}"
        )
    definition = definition_from_dict(_require(data, "definition", "document"))
    result = _require(data, "result", "document")

    status = ExperimentStatus(_require(result, "status", "result"))
    error = _require(result, "error", "result")
    raw_waveform = _require(result, "waveform", "result")
    raw_measurements = _require(result, "measurements", "result")

    waveform = None if raw_waveform is None else _waveform_from_dict(raw_waveform)
    if not isinstance(raw_measurements, Mapping):
        raise ValueError("result.measurements must be an object")
    measurements = {
        name: _number(value, f"result.measurements[{name!r}]")
        for name, value in raw_measurements.items()
    }

    if status is ExperimentStatus.COMPLETED:
        if error is not None:
            raise ValueError("a completed result must have error null")
        if waveform is None:
            raise ValueError("a completed result must include a waveform")
        if set(measurements) != set(definition.measurements):
            raise ValueError(
                f"a completed result must contain exactly the measurements "
                f"{list(definition.measurements)!r}, got {list(measurements)!r}"
            )
        measurements = {name: measurements[name] for name in definition.measurements}
    else:
        if not isinstance(error, str) or not error:
            raise ValueError("a failed result must have a non-empty error message")
        if measurements:
            raise ValueError("a failed result must not contain measurements")

    return ExperimentResult(
        definition=definition,
        status=status,
        waveform=waveform,
        measurements=measurements,
        error=error,
    )


def save_experiment(
    result: ExperimentResult, path: str | Path, *, overwrite: bool = False
) -> None:
    """Write a result and its definition to a JSON file.

    The text is produced before the file is opened, so a serialisation error
    never leaves a partial file behind.

    Raises:
        FileExistsError: if path exists and overwrite is False.
        ValueError: if result is not an ExperimentResult or holds non-finite values.
    """
    text = json.dumps(experiment_to_dict(result), indent=2, allow_nan=False)
    mode = "w" if overwrite else "x"
    with open(path, mode, encoding="utf-8", newline="\n") as file:
        file.write(text + "\n")


def load_experiment(path: str | Path) -> ExperimentResult:
    """Read and validate an experiment file.

    Raises:
        FileNotFoundError: if path does not exist.
        ValueError: if the file is not valid JSON or not a valid experiment.
    """
    with open(path, encoding="utf-8") as file:
        text = file.read()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from exc
    return experiment_from_dict(data)


@dataclass(frozen=True)
class ReproductionReport:
    """Outcome of rerunning a saved experiment.

    Attributes:
        matches: True if the rerun agrees with the saved result within tolerance.
        differences: Human-readable description of each disagreement.
        result: The fresh result from the rerun.
    """

    matches: bool
    differences: tuple[str, ...]
    result: ExperimentResult


def _close(saved: float, fresh: float, rtol: float, atol: float) -> bool:
    return abs(saved - fresh) <= atol + rtol * abs(fresh)


def _compare_waveforms(
    saved: Waveform | None, fresh: Waveform | None, rtol: float, atol: float
) -> list[str]:
    if saved is None and fresh is None:
        return []
    if saved is None:
        return ["waveform: missing from saved result, present in reproduced result"]
    if fresh is None:
        return ["waveform: present in saved result, missing from reproduced result"]
    found = []
    if not _close(saved.sample_rate_hz, fresh.sample_rate_hz, rtol, atol):
        found.append(
            f"waveform sample rate: saved {saved.sample_rate_hz!r}, "
            f"reproduced {fresh.sample_rate_hz!r}"
        )
    if saved.num_samples != fresh.num_samples:
        found.append(
            f"waveform length: saved {saved.num_samples}, "
            f"reproduced {fresh.num_samples}"
        )
        return found
    deviation = np.abs(saved.samples - fresh.samples)
    outside = deviation > atol + rtol * np.abs(fresh.samples)
    if np.any(outside):
        found.append(
            f"waveform samples: {int(np.count_nonzero(outside))} of "
            f"{saved.num_samples} differ beyond tolerance, largest deviation "
            f"{float(np.max(deviation)):.3g} V, first at index "
            f"{int(np.argmax(outside))}"
        )
    return found


def _compare_measurements(
    saved: Mapping[str, float], fresh: Mapping[str, float], rtol: float, atol: float
) -> list[str]:
    found = []
    for name in saved:
        if name not in fresh:
            found.append(f"measurement {name}: missing from reproduced result")
        elif not _close(saved[name], fresh[name], rtol, atol):
            found.append(
                f"measurement {name}: saved {saved[name]!r}, "
                f"reproduced {fresh[name]!r}"
            )
    for name in fresh:
        if name not in saved:
            found.append(f"measurement {name}: missing from saved result")
    return found


def reproduce_experiment(
    saved: ExperimentResult, *, rtol: float = 1e-9, atol: float = 1e-12
) -> ReproductionReport:
    """Rerun a saved experiment's definition and compare with the saved result.

    Values agree if |saved - fresh| <= atol + rtol * |fresh|. The default
    tolerance allows for last-bit differences in floating-point math between
    machines or library versions. Use rtol=0 and atol=0 for an exact comparison.
    A disagreement is reported, not raised.

    Raises:
        ValueError: if saved is not an ExperimentResult, or a tolerance is not a
            finite number >= 0.
    """
    if not isinstance(saved, ExperimentResult):
        raise ValueError(f"expected an ExperimentResult, got {saved!r}")
    for name, value in (("rtol", rtol), ("atol", atol)):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"{name} must be a finite number >= 0, got {value!r}")

    fresh = run_experiment(saved.definition)
    differences = []
    if saved.status is not fresh.status:
        differences.append(
            f"status: saved {saved.status.value}, reproduced {fresh.status.value}"
        )
    if saved.error != fresh.error:
        differences.append(
            f"error: saved {saved.error!r}, reproduced {fresh.error!r}"
        )
    differences.extend(_compare_waveforms(saved.waveform, fresh.waveform, rtol, atol))
    differences.extend(
        _compare_measurements(saved.measurements, fresh.measurements, rtol, atol)
    )
    return ReproductionReport(
        matches=not differences, differences=tuple(differences), result=fresh
    )
