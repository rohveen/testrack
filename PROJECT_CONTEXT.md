# Project Context

Last updated: 2026-11-30

## Objective
Build TESTRACK, a software-defined laboratory and experimental automation platform
in Python, as a tested and documented portfolio project.

## Current state
- Repository: https://github.com/rohveen/testrack (public, branch main)
- Local path: C:\dev\testrack
- Environment: Windows 11, Python 3.13, virtual environment in .venv
- Implemented: sine signal generator (SineConfig, generate_sine, voltage_at),
  signal analysis (rms, peak, peak_to_peak), Waveform record type, ideal simulated
  oscilloscope (OscilloscopeConfig, acquire). All validate their inputs.
- Tests: 76 passing (1 smoke, 22 generator, 22 analysis, 13 waveform, 18 oscilloscope).

## Stack
Python, NumPy, pytest. Matplotlib is added when plotting is first needed.
Standard library first. No other dependencies without a documented reason.

## Next task
M4: experiment definition and execution. The first code that connects generator,
oscilloscope and analysis into one run, producing a result record.

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
