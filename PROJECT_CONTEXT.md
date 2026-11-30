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
  Waveform record type, ideal simulated oscilloscope, and the experiment engine
  (ExperimentDefinition, run_experiment, ExperimentResult). The vertical slice
  runs end to end in memory. All components validate their inputs.
- Tests: 99 passing (1 smoke, 22 generator, 22 analysis, 13 waveform,
  18 oscilloscope, 23 experiment).

## Stack
Python, NumPy, pytest. Matplotlib is added when plotting is first needed.
Standard library first. No other dependencies without a documented reason.

## Next task
M5: save and reproduce an experiment. Serialise an ExperimentDefinition and its
result to a file, load the definition back, rerun it and check that the new
result matches the saved one.

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
