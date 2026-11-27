# Project Context

Last updated: 2026-11-27

## Objective
Build TESTRACK, a software-defined laboratory and experimental automation platform
in Python, as a tested and documented portfolio project.

## Current state
- Repository: https://github.com/rohveen/testrack (public, branch main)
- Local path: C:\dev\testrack
- Environment: Windows 11, Python 3.13, virtual environment in .venv
- Implemented: sine signal generator (SineConfig, generate_sine) and signal
  analysis (rms, peak, peak_to_peak), both with input validation.
- Tests: 44 passing (1 smoke, 21 generator, 22 analysis).

## Stack
Python, NumPy, pytest. Matplotlib is added when plotting is first needed.
Standard library first. No other dependencies without a documented reason.

## Next task
M3: simulated oscilloscope acquisition. Introduces a waveform record type that
carries samples together with their sample rate.

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
