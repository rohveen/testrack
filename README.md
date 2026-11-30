# TESTRACK

Software-defined laboratory and experimental automation platform, written in Python.

TESTRACK aims to be an extensible tool for designing experiments, driving simulated
(and later physical) laboratory instruments, acquiring measurements, analysing the
data and producing reproducible results.

## Status

The first vertical slice works end to end with simulated instruments. An experiment
definition (a sine source, an oscilloscope setting and a list of measurements) can be
run, saved to a JSON file, loaded back, and reproduced by rerunning the saved
definition and comparing the result with the saved one.

Implemented:
- Sine signal generator
- Simulated oscilloscope (ideal sampler)
- RMS, peak and peak-to-peak measurements
- Experiment definition and execution
- Saving, loading and reproducing experiments (JSON)

Not yet implemented: FFT and frequency estimation, other waveforms, reports and
plots, physical instruments and a user interface. There is no command-line
interface or example script yet. See ROADMAP.md.

## Workflow

1. Configure a simulated signal generator.
2. Connect it to a simulated oscilloscope.
3. Run an experiment and acquire a signal.
4. Analyse the signal (RMS, peak and peak-to-peak so far; frequency and FFT planned).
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
- ARCHITECTURE.md: components, responsibilities and the file format
- ROADMAP.md: milestones and progress
- DECISIONS.md: architectural decisions and rationale
- TODO.md: outstanding tasks and known issues
- CHANGELOG.md: notable changes

## Limitations

All instruments are simulated. Simulated behaviour is not validated against
physical instruments and must not be treated as physically accurate. The
oscilloscope is an ideal sampler: no noise, quantisation, bandwidth limit or trigger.

## License

MIT. See LICENSE.
