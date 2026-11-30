# Project Context

Last updated: 2026-11-30

## Objective
Build TESTRACK, a software-defined laboratory and experimental automation platform
in Python, as a tested and documented portfolio project.

## Current state
- Repository: https://github.com/rohveen/testrack (public, branch main)
- Local path: C:\dev\testrack
- Environment: Windows 11, Python 3.13, virtual environment in .venv
- Implemented: sine signal generator, signal analysis (rms, peak, peak_to_peak),
  Waveform record type, ideal simulated oscilloscope, the experiment engine, and
  the data manager (save, load, reproduce, JSON schema version 1). The first
  vertical slice is complete and runs from Python code.
- Tests: 136 passing (1 smoke, 22 generator, 22 analysis, 13 waveform,
  18 oscilloscope, 23 experiment, 37 data manager).
- Not yet available: command-line interface, example script, plots, FFT.

## Stack
Python, NumPy, pytest. Matplotlib is added when plotting is first needed.
Standard library first. No other dependencies without a documented reason.

## Next task
M6: usability. A runnable example script, a README usage section, and the first
plot (adds Matplotlib as the first optional dependency).

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
