# TESTRACK

Software-defined laboratory and experimental automation platform, written in Python.

TESTRACK aims to be an extensible tool for designing experiments, driving simulated
(and later physical) laboratory instruments, acquiring measurements, analysing the
data and producing reproducible results.

## Status

The first vertical slice works end to end with simulated instruments. An experiment
definition (a sine source, an oscilloscope setting and a list of measurements) can be
run, saved to a JSON file, loaded back, reproduced by rerunning the saved definition
and comparing the result with the saved one, and plotted.

Implemented:
- Sine signal generator
- Simulated oscilloscope (ideal sampler)
- RMS, peak and peak-to-peak measurements
- Experiment definition and execution
- Saving, loading and reproducing experiments (JSON)
- Plotting of experiment results (optional matplotlib extra)
- A runnable example script

Not yet implemented: FFT and frequency estimation, other waveforms, experiment
reports, physical instruments and a user interface. There is no command-line
interface beyond the example script. See ROADMAP.md.

## Usage

Install with the plotting extra, then run the example. It defines an experiment,
runs it, saves it to JSON, reloads it, reproduces it and writes a plot:

    .\.venv\Scripts\python.exe -m pip install -e ".[dev,plot]"
    .\.venv\Scripts\python.exe examples\run_sine_experiment.py

Output goes to examples/output/, which Git ignores. The console shows:

    Experiment: 50 Hz sine, 3 V amplitude
    Status: completed
      rms = 2.1213 V
      peak = 3.0000 V
      peak_to_peak = 6.0000 V
    Saved: ...\examples\output\sine_experiment.json
    Reproduction: MATCH
    Plot: ...\examples\output\sine_experiment.png

![Example plot: 50 Hz sine, 3 V amplitude](docs/images/sine_experiment.png)

The same steps from Python:

    from testrack.data_manager import load_experiment, reproduce_experiment, save_experiment
    from testrack.experiment import ExperimentDefinition, run_experiment
    from testrack.oscilloscope import OscilloscopeConfig
    from testrack.signal_generator import SineConfig

    definition = ExperimentDefinition(
        name="50 Hz sine",
        source=SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=5000.0),
        scope=OscilloscopeConfig(sample_rate_hz=5000.0, record_length=500),
        measurements=("rms", "peak", "peak_to_peak"),
    )
    result = run_experiment(definition)
    print(result.measurements["rms"])    # 2.1213... volts
    save_experiment(result, "experiment.json")
    report = reproduce_experiment(load_experiment("experiment.json"))
    print(report.matches)                # True

The RMS equals amplitude divided by the square root of 2 only when the record spans
a whole number of cycles. This example records exactly 5 cycles.

## Setup (Windows, PowerShell)

Requires Python 3.10 or newer. Plotting needs the optional matplotlib extra.

    git clone https://github.com/rohveen/testrack.git
    cd testrack
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
    .\.venv\Scripts\python.exe -m pytest

Add the plotting extra with ".[dev,plot]". Without it, the tests that need
matplotlib are skipped.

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
