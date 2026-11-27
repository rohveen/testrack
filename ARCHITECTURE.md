# Architecture

Status: early. Two components exist: the signal generator (sine only) and basic
signal analysis. Both are plain functions over NumPy arrays.

## Layout
- src/testrack/: the package (src layout)
- src/testrack/signal_generator.py: SineConfig and generate_sine
- src/testrack/signal_analysis.py: rms, peak, peak_to_peak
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

### Signal analysis (src/testrack/signal_analysis.py)
- rms(samples): true RMS, sqrt(mean(x**2)), includes any DC component.
- peak(samples): largest magnitude, max(|x|).
- peak_to_peak(samples): max(x) - min(x).
- Input: any array-like of numbers that is 1-D, non-empty and finite, otherwise
  ValueError. All results are plain Python floats, in volts.
- Each function measures exactly the samples given. No windowing, trimming or
  periodicity assumption. RMS of a sine equals A / sqrt(2) only over whole cycles.
- Takes bare arrays. A waveform type carrying the sample rate is planned with the
  oscilloscope (M3).
- Validation: analytical cases (whole-cycle sine, constants, sine plus DC offset,
  a hand-calculated 5-sample partial-cycle record).

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Oscilloscope: simulated acquisition (sampling frequency, record length)
- Experiment engine: experiment definitions, execution, status, reproducibility
- Signal analysis, remaining: frequency estimate, FFT and spectral analysis
- Data manager: configurations, measurement records, metadata, export/import
- Reporting: summaries, graphs, reports

Component boundaries and interfaces will be documented here as each is implemented.
