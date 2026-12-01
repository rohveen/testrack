# Project Context

Last updated: 2026-12-01

## Objective
Build TESTRACK, a software-defined laboratory and experimental automation platform
in Python, as a tested and documented portfolio project.

## Current state
- Repository: https://github.com/rohveen/testrack (public, branch main)
- Local path: C:\dev\testrack
- Environment: Windows 11, Python 3.13, virtual environment in .venv
- Implemented: sine signal generator, signal analysis (rms, peak, peak_to_peak),
  Waveform record type, ideal simulated oscilloscope, the experiment engine, the
  data manager (save, load, reproduce, JSON schema version 1), plotting of results
  (optional matplotlib extra named plot) and a runnable example script.
- Tests: 147 passing (1 smoke, 22 generator, 22 analysis, 13 waveform,
  18 oscilloscope, 23 experiment, 37 data manager, 9 plotting, 2 example).
- Not yet available: FFT and frequency estimation, other waveforms, reports,
  physical instruments, user interface.

## Stack
Python, NumPy, pytest. Matplotlib is an optional extra: pip install -e ".[dev,plot]".
Standard library first. No other dependencies without a documented reason.

## Next task
M7: frequency estimation and FFT, as functions that take a Waveform (they need the
sample rate), validated against analytical cases.

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
