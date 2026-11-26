# Project Context

Last updated: 2026-11-26

## Objective
Build TESTRACK, a software-defined laboratory and experimental automation platform
in Python, as a tested and documented portfolio project.

## Current state
- Repository: https://github.com/rohveen/testrack (public, branch main)
- Local path: C:\dev\testrack
- Environment: Windows 11, Python 3.13, virtual environment in .venv
- Implemented: sine signal generator (SineConfig, generate_sine) with validation.
- Tests: 22 passing (1 smoke test, 21 signal generator tests).

## Stack
Python, NumPy, pytest. Matplotlib is added when plotting is first needed.
Standard library first. No other dependencies without a documented reason.

## Next task
M2: signal analysis (RMS, peak, peak-to-peak), validated against analytical values.

## How to resume
Run the setup steps in README.md, then run pytest. All tests must pass.
