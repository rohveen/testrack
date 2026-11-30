# Architecture

Status: early. Four components exist: sine signal generator, signal analysis,
the Waveform record type and a simulated oscilloscope. Nothing connects them yet
except tests. The experiment engine (M4) will be the first code that does.

## Layout
- src/testrack/: the package (src layout)
- src/testrack/signal_generator.py: SineConfig and generate_sine
- src/testrack/signal_analysis.py: rms, peak, peak_to_peak
- src/testrack/waveform.py: Waveform
- src/testrack/oscilloscope.py: OscilloscopeConfig and acquire
- tests/: pytest tests

## Module dependencies
- waveform, signal_generator, signal_analysis: NumPy only
- oscilloscope: waveform
- Higher-level modules import lower-level ones, never the reverse. The
  oscilloscope does not import the generator. It accepts any callable that maps
  times to volts.

## Data flow (as exercised by the tests)
SineConfig.voltage_at -> acquire(source, OscilloscopeConfig) -> Waveform ->
rms / peak / peak_to_peak applied to waveform.samples

## Implemented

### Signal generator (src/testrack/signal_generator.py)
- SineConfig: frozen dataclass with amplitude_v, frequency_hz, sample_rate_hz,
  phase_rad. Validated at construction, raises ValueError on invalid values.
- SineConfig.voltage_at(t): instantaneous voltage at times t (seconds),
  amplitude * sin(2 * pi * frequency * t + phase). Does not use sample_rate_hz.
- generate_sine(config, num_samples): 1-D float64 array of volts, sample n taken
  at t = n / sample_rate_hz. Pure function, identical inputs give identical output.
- Constraints: all values finite, amplitude >= 0, 0 < frequency < sample_rate / 2.
- Known tension: sample_rate_hz belongs to the generator's digital output, while
  voltage_at is analog and ignores it. See TODO.md.
- Not yet implemented: other waveforms, DC offset, the common instrument interface.
  The generator is a standalone function, not yet an instrument.

### Signal analysis (src/testrack/signal_analysis.py)
- rms(samples): true RMS, sqrt(mean(x**2)), includes any DC component.
- peak(samples): largest magnitude, max(|x|).
- peak_to_peak(samples): max(x) - min(x).
- Input: array-like that is 1-D, non-empty and finite, otherwise ValueError.
  Results are plain Python floats, in volts.
- Measures exactly the samples given. No windowing, trimming or periodicity
  assumption. RMS of a sine equals A / sqrt(2) only over whole cycles.
- Takes bare arrays, not Waveform. Functions that need the sample rate
  (frequency estimate, FFT) will take a Waveform.

### Waveform (src/testrack/waveform.py)
- Frozen dataclass: samples (1-D, non-empty, finite float64) and sample_rate_hz
  (finite, > 0). Invalid input raises ValueError.
- Samples are copied on construction and stored read-only, so a recorded
  measurement cannot be changed through the caller's original array.
- num_samples, duration_s (N / fs) and times() (n / fs, starting at 0).
- Equality is by identity (eq=False). Content equality is not defined yet.

### Oscilloscope (src/testrack/oscilloscope.py)
- OscilloscopeConfig: frozen dataclass with sample_rate_hz (finite, > 0) and
  record_length (integer >= 1). Validated at construction.
- acquire(source, config): builds t = n / sample_rate_hz, calls source(t) and
  returns a Waveform. A source is any callable from a times array to a volts
  array. The result must have one finite voltage per time, otherwise ValueError.
- Ideal sampler: no noise, quantisation, bandwidth limit, vertical range or
  trigger. Acquisition starts at t = 0. Aliasing is not prevented and is tested:
  900 Hz sampled at 1 kHz equals an inverted 100 Hz sine.
- Simulated only. Not validated against any physical instrument.

## Validation approach
Analytical reference cases: fs/4 sine samples, cosine from a quarter-cycle phase
shift, RMS = A / sqrt(2) over whole cycles, RMS with DC offset, a hand-calculated
5-sample partial-cycle record, aliasing of an undersampled sine.

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Experiment engine: experiment definitions, execution, status, reproducibility
- Signal analysis, remaining: frequency estimate, FFT and spectral analysis
- Data manager: configurations, measurement records, metadata, export/import
- Reporting: summaries, graphs, reports

Component boundaries and interfaces will be documented here as each is implemented.
