# Architecture

Status: early. One component exists: the signal generator (sine only).

## Layout
- src/testrack/: the package (src layout)
- src/testrack/signal_generator.py: SineConfig and generate_sine
- tests/: pytest tests

## Implemented

### Signal generator (src/testrack/signal_generator.py)
- SineConfig: frozen dataclass with amplitude_v, frequency_hz, sample_rate_hz,
  phase_rad. Validated at construction, raises ValueError on invalid values.
- generate_sine(config, num_samples): returns a 1-D float64 array of volts.
  Sample n = amplitude * sin(2 * pi * frequency * n / sample_rate + phase).
  Pure function with no hidden state. Same inputs give identical output.
- Constraints: all values finite, amplitude >= 0, 0 < frequency < sample_rate / 2.
- Validation: analytical cases (fs/4 sine, cosine via phase shift, RMS = A / sqrt(2)).
- Not yet implemented: other waveforms, DC offset, the common instrument interface.
  The generator is currently a standalone function, not yet an instrument.
- Simulated output only. Nothing is validated against physical hardware.

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Oscilloscope: simulated acquisition (sampling frequency, record length)
- Experiment engine: experiment definitions, execution, status, reproducibility
- Signal analysis: RMS, peak, peak-to-peak, frequency estimate, FFT
- Data manager: configurations, measurement records, metadata, export/import
- Reporting: summaries, graphs, reports

Component boundaries and interfaces will be documented here as each is implemented.
