# Architecture

Status: planned. Only the package skeleton exists (src/testrack).

## Layout
- src/testrack/: the package (src layout)
- tests/: pytest tests

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Signal generator: deterministic waveforms with validated parameters
- Oscilloscope: simulated acquisition (sampling frequency, record length)
- Experiment engine: experiment definitions, execution, status, reproducibility
- Signal analysis: RMS, peak, peak-to-peak, frequency estimate, FFT
- Data manager: configurations, measurement records, metadata, export/import
- Reporting: summaries, graphs, reports

Component boundaries and interfaces will be documented here as each is implemented.
