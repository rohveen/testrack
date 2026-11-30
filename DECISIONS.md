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
