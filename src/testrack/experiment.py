"""Experiment definition and execution.

An experiment is pure data: a sine source, an oscilloscope setting and the names
of the measurements to take. run_experiment executes it and returns a
self-describing result. All instruments are simulated.

The pipeline is hardwired (sine source -> oscilloscope -> analysis). There is no
common instrument interface yet.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType

from testrack.oscilloscope import OscilloscopeConfig, acquire
from testrack.signal_analysis import peak, peak_to_peak, rms
from testrack.signal_generator import SineConfig
from testrack.waveform import Waveform

# Measurement names are part of the saved-experiment format. Do not rename them.
MEASUREMENTS = {
    "rms": rms,
    "peak": peak,
    "peak_to_peak": peak_to_peak,
}


class ExperimentStatus(Enum):
    """Outcome of running an experiment."""

    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class ExperimentDefinition:
    """Complete, serialisable description of an experiment.

    Attributes:
        name: Non-empty label for the experiment.
        source: Sine waveform the signal generator produces.
        scope: Oscilloscope acquisition settings.
        measurements: Names from MEASUREMENTS, non-empty, no duplicates. Any
            sequence of names is accepted and stored as a tuple.

    Invalid input, including values of the wrong type, raises ValueError.
    """

    name: str
    source: SineConfig
    scope: OscilloscopeConfig
    measurements: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError(f"name must be a non-empty string, got {self.name!r}")
        if not isinstance(self.source, SineConfig):
            raise ValueError(f"source must be a SineConfig, got {self.source!r}")
        if not isinstance(self.scope, OscilloscopeConfig):
            raise ValueError(f"scope must be an OscilloscopeConfig, got {self.scope!r}")
        if isinstance(self.measurements, str):
            raise ValueError("measurements must be a sequence of names, not one string")
        try:
            names = tuple(self.measurements)
        except TypeError:
            raise ValueError("measurements must be a sequence of names") from None
        if not names:
            raise ValueError("measurements must not be empty")
        if not all(isinstance(n, str) for n in names):
            raise ValueError("measurement names must be strings")
        if len(set(names)) != len(names):
            raise ValueError(f"measurements must not contain duplicates, got {names!r}")
        unknown = [n for n in names if n not in MEASUREMENTS]
        if unknown:
            raise ValueError(
                f"unknown measurements {unknown!r}, available: {sorted(MEASUREMENTS)}"
            )
        object.__setattr__(self, "measurements", names)


@dataclass(frozen=True, eq=False)
class ExperimentResult:
    """Outcome of one run. Produced by run_experiment, not built by hand.

    Attributes:
        definition: The definition that was run.
        status: COMPLETED or FAILED.
        waveform: The acquired record, or None if acquisition failed.
        measurements: Read-only mapping of measurement name to value in volts.
            Empty when the run failed.
        error: "TypeName: message" for a failed run, otherwise None.

    Results compare by identity, not by content.
    """

    definition: ExperimentDefinition
    status: ExperimentStatus
    waveform: Waveform | None
    measurements: Mapping[str, float]
    error: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "measurements", MappingProxyType(dict(self.measurements))
        )


def run_experiment(definition: ExperimentDefinition) -> ExperimentResult:
    """Run an experiment and return its result.

    Failures during acquisition or analysis do not raise. They produce a FAILED
    result with the error recorded. If acquisition succeeded, the waveform is
    kept. Partial measurements are discarded.

    Raises:
        ValueError: if definition is not an ExperimentDefinition.
    """
    if not isinstance(definition, ExperimentDefinition):
        raise ValueError(f"definition must be an ExperimentDefinition, got {definition!r}")

    waveform = None
    try:
        waveform = acquire(definition.source.voltage_at, definition.scope)
        values = {
            name: MEASUREMENTS[name](waveform.samples)
            for name in definition.measurements
        }
    except Exception as exc:
        return ExperimentResult(
            definition=definition,
            status=ExperimentStatus.FAILED,
            waveform=waveform,
            measurements={},
            error=f"{type(exc).__name__}: {exc}",
        )
    return ExperimentResult(
        definition=definition,
        status=ExperimentStatus.COMPLETED,
        waveform=waveform,
        measurements=values,
    )
