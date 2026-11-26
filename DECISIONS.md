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
