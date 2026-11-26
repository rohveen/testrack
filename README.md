# TESTRACK

Software-defined laboratory and experimental automation platform, written in Python.

TESTRACK aims to be an extensible tool for designing experiments, driving simulated
(and later physical) laboratory instruments, acquiring measurements, analysing the
data and producing reproducible results.

## Status

Early development. Only the project scaffold exists. No instrument, analysis or
experiment functionality is implemented yet. See ROADMAP.md for the plan.

## Planned first workflow

1. Configure a simulated signal generator.
2. Connect it to a simulated oscilloscope.
3. Run an experiment and acquire a signal.
4. Analyse the signal (RMS, peak, frequency, FFT).
5. Save the configuration and results.
6. Reproduce the experiment from the saved configuration.

## Setup (Windows, PowerShell)

Requires Python 3.10 or newer.

    git clone https://github.com/rohveen/testrack.git
    cd testrack
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
    .\.venv\Scripts\python.exe -m pytest

## Documentation

- PROJECT_CONTEXT.md: current state and essential context
- ARCHITECTURE.md: components and responsibilities
- ROADMAP.md: milestones and progress
- DECISIONS.md: architectural decisions and rationale
- TODO.md: outstanding tasks and known issues
- CHANGELOG.md: notable changes

## Limitations

All instruments are simulated. Simulated behaviour is not validated against
physical instruments and must not be treated as physically accurate.

## License

MIT. See LICENSE.
