# Decisions

## D-001: Python as the implementation language (2026-11-26)
Best ecosystem for numerical work, plotting, testing and instrument control
(PyVISA, pyserial). Performance is not a constraint for simulated signals.
A C++ port is a possible future step. It will only be considered once the
architecture and test suite are stable, since the tests would define the behaviour.

## D-002: src layout with pyproject.toml (2026-11-26)
Tests import the installed package, which avoids accidental imports from the
working directory. pyproject.toml is the single project definition.

## D-003: Standard library first, minimal dependencies (2026-11-26)
Only NumPy at runtime and pytest for development to start with.
Matplotlib is added when plotting is first needed.

## D-004: MIT license, public repository (2026-11-26)
Public for portfolio visibility. MIT so that others may legally reuse the code.

## D-005: Venv invoked by path, not activated (2026-11-26)
PowerShell execution policy can block Activate.ps1. Calling
.venv\Scripts\python.exe directly works regardless.

## D-006: Immutable, self-validating configuration objects (2026-11-26)
Configurations are frozen dataclasses validated in __post_init__. An invalid
configuration cannot exist, and a configuration fully determines its output,
which is the basis for reproducible experiments and for saving them later.

## D-007: Frequency must be strictly below Nyquist (2026-11-26)
At exactly sample_rate / 2 the sampled amplitude depends on phase (a zero-phase
sine samples to all zeros). Such configurations are rejected instead of
producing a misleading signal.

## D-008: Sample times computed from integer indices (2026-11-26)
t = n / sample_rate with n from an integer range. np.arange with a floating-point
step has an ambiguous length and accumulates rounding error.

## D-009: Plain ValueError for invalid input (2026-11-26)
No custom exception hierarchy until there is a concrete need to distinguish errors.

## D-010: Analysis measures exactly the samples given (2026-11-27)
No windowing, trimming or periodicity assumption. A record that does not span
whole cycles gives a different RMS than the underlying sine, and that is a
property of the record. Integer-period measurement may be added later as an
explicit option.

## D-011: RMS is true RMS (2026-11-27)
rms = sqrt(mean(x**2)) and includes DC, like a true-RMS meter in DC-coupled mode.
An AC-only variant (mean removed) would be a separate function.

## D-012: Peak means largest magnitude (2026-11-27)
peak = max(|x|). Peak-to-peak = max(x) - min(x). Fixed here because "peak" is
ambiguous between maximum and largest magnitude.

## D-013: Strict record validation, plain float results (2026-11-27)
Records must be 1-D, non-empty and finite, otherwise ValueError, because a NaN
would silently corrupt max, mean and every derived value. Results are Python
floats so they serialise consistently when saved.

## D-014: The oscilloscope samples a continuous-time source (2026-11-30)
A source is a plain callable mapping times in seconds to volts. The scope chooses
its own sample times, as a real scope does, which makes aliasing real and
testable. No base class until a second kind of source exists.

## D-015: Waveform is a separate immutable module (2026-11-30)
Analysis, data management and reporting will all use Waveform, and none of them
should depend on the oscilloscope. Samples are copied and read-only. Equality is
by identity because dataclass equality on NumPy arrays raises an error.

## D-016: SineConfig.voltage_at, with generate_sine delegating to it (2026-11-30)
One copy of the formula. The existing generator tests verified the refactor.
It exposes a tension: sample_rate_hz describes the generator's digital output but
is ignored by voltage_at. Recorded in TODO.md and to be resolved with the
instrument core, not patched now.

## D-017: Ideal oscilloscope, aliasing allowed (2026-11-30)
No noise, quantisation, bandwidth limit, vertical range or trigger. The scope does
not enforce Nyquist, because real scopes alias. A test pins the aliasing behaviour.

## D-018: Experiment definitions are pure data, measurements referenced by name (2026-11-30)
A definition holds configs and measurement names, never function objects, so it
can be written to a file and rerun in M5. The MEASUREMENTS registry maps names
to analysis functions. Its names are a file-format contract and must not change
without a migration.

## D-019: Failures are captured in the result (2026-11-30)
run_experiment catches Exception at the engine boundary and returns a FAILED
result recording "TypeName: message". This is the only broad catch in the
project, justified because a runner must report a failed run, and later a failed
instrument, without crashing a batch. The type is recorded so nothing is hidden,
and BaseException (Ctrl+C, SystemExit) still propagates. A failed result keeps the
waveform if acquisition succeeded and discards partial measurements. Invalid
arguments to run_experiment itself still raise, since that is a caller bug.

## D-020: No timestamps or run metadata in the result (2026-11-30)
A wall-clock time would make two runs of the same definition differ.
Determinism is a tested property. Run metadata belongs to the data manager (M5).

## D-021: Hardwired pipeline until the vertical slice is complete (2026-11-30)
M4 connects the sine source to the oscilloscope directly. A common instrument
interface is deferred until M5 completes the slice, so that the interface is
designed from two concrete uses instead of guessed.

## D-022: JSON from the standard library, pickle rejected (2026-11-30)
Experiment files are JSON. Loading a pickle can execute arbitrary code, so opening
someone else's experiment file would be unsafe. JSON can only be data, is
readable and diffs cleanly on GitHub, and needs no dependency. Python writes
floats as the shortest text that reads back identically, so samples round-trip
exactly. Files are written with allow_nan=False so they are always strict JSON.

## D-023: Files are untrusted input, validated in full on load (2026-11-30)
The loader checks structure, types, finiteness, schema version, source type,
measurement names and consistency (completed needs waveform, no error and exactly
the requested measurements, failed needs an error and no measurements). Every
failure is a ValueError. Missing keys are converted from KeyError. This puts the
result-consistency check at the file boundary instead of in the constructor.

## D-024: Reproduction compares with a tolerance, and reports mismatches (2026-11-30)
Floating-point math can differ in the last bit between machines and library
versions, so an exact comparison would reject valid reruns. Values agree if
|saved - fresh| <= atol + rtol * |fresh|, defaults rtol 1e-9 and atol 1e-12. The
absolute term covers samples near zero. Zero tolerance gives an exact comparison.
A mismatch is a finding, so it is returned in a ReproductionReport with readable
differences and not raised as an exception.

## D-025: Schema version, source type tag, provenance-only metadata (2026-11-30)
schema_version 1 lets future formats be told apart. The source carries a type tag
("sine") so other waveforms can be added without breaking old files. Metadata
records testrack, numpy and python versions for provenance. It has no timestamp,
which keeps D-020, and the loader ignores it.

## D-026: Saving never overwrites by default (2026-11-30)
save_experiment fails with FileExistsError unless overwrite=True, because a saved
experiment is a record that should not be lost by accident. The JSON text is
built before the file is opened, so a serialisation error leaves no partial file.

## D-027: Matplotlib is an optional extra, imported lazily (2026-12-01)
The core package needs only NumPy (D-003). Plotting is the extra named plot:
pip install -e ".[plot]". plot_result imports matplotlib inside the function and
raises an ImportError that names the install command. Tests that need matplotlib
skip themselves when it is absent.

## D-028: Figures are built with Figure, not pyplot (2026-12-01)
pyplot keeps global state, opens GUI windows and needs a backend. A Figure built
directly has none of that, saves a PNG headlessly and is simple to test. The cost
is no interactive window yet. Figure and axes backgrounds are set to white
explicitly, so saved images do not depend on style defaults.

## D-029: Examples are tested by running them (2026-12-01)
tests/test_example.py runs the example script as a subprocess with the same Python,
as a user would, so it cannot silently stop working. Generated files go to
examples/output, which Git ignores. The example overwrites its previous output
because it is meant to be rerun.

## D-030: Failed results are plotted but labelled FAILED (2026-12-01)
A failed result that still has a waveform is plotted with a FAILED label and its
error, so it cannot be mistaken for a valid measurement. A result with no waveform
cannot be plotted and raises ValueError.
