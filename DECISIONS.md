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
