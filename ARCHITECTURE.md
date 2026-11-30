# Architecture

Status: early. The first vertical slice runs end to end in memory: an experiment
definition drives a simulated sine source, a simulated oscilloscope and the
analysis functions, and produces a result. Nothing is saved to disk yet (M5).

## Layout
- src/testrack/: the package (src layout)
- src/testrack/signal_generator.py: SineConfig and generate_sine
- src/testrack/signal_analysis.py: rms, peak, peak_to_peak
- src/testrack/waveform.py: Waveform
- src/testrack/oscilloscope.py: OscilloscopeConfig and acquire
- src/testrack/experiment.py: ExperimentDefinition, ExperimentResult, run_experiment
- tests/: pytest tests

## Module dependencies
- waveform, signal_generator, signal_analysis: NumPy only
- oscilloscope: waveform
- experiment: signal_generator, oscilloscope, signal_analysis, waveform
- Higher-level modules import lower-level ones, never the reverse. The
  oscilloscope does not import the generator. It accepts any callable that maps
  times to volts. Only the experiment module knows which source is used.

## Data flow
ExperimentDefinition (SineConfig + OscilloscopeConfig + measurement names)
-> run_experiment
-> acquire(SineConfig.voltage_at, OscilloscopeConfig) -> Waveform
-> MEASUREMENTS[name](waveform.samples) for each requested name
-> ExperimentResult (definition, status, waveform, measurements, error)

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
- Samples are copied on construction and stored read-only.
- num_samples, duration_s (N / fs) and times() (n / fs, starting at 0).
- Equality is by identity (eq=False). Content equality is not defined yet.

### Oscilloscope (src/testrack/oscilloscope.py)
- OscilloscopeConfig: frozen dataclass with sample_rate_hz (finite, > 0) and
  record_length (integer >= 1). Validated at construction.
- acquire(source, config): builds t = n / sample_rate_hz, calls source(t) and
  returns a Waveform. A source is any callable from a times array to a volts
  array. The result must have one finite voltage per time, otherwise ValueError.
- Ideal sampler: no noise, quantisation, bandwidth limit, vertical range or
  trigger. Acquisition starts at t = 0. Aliasing is not prevented and is tested.
- Simulated only. Not validated against any physical instrument.

### Experiment engine (src/testrack/experiment.py)
- ExperimentDefinition: frozen dataclass with name, source (SineConfig), scope
  (OscilloscopeConfig) and measurements (tuple of names). Pure data. Validated at
  construction (non-empty name, known and unique measurement names, correct
  types), ValueError on invalid input. Equal definitions compare equal.
- MEASUREMENTS: registry mapping the names rms, peak and peak_to_peak to the
  analysis functions. The names are a file-format contract for M5.
- run_experiment(definition) -> ExperimentResult. Failures in acquisition or
  analysis do not raise. They produce a FAILED result with error recorded as
  "TypeName: message". A failed result keeps the waveform if acquisition
  succeeded and has no measurements.
- ExperimentResult: frozen, identity equality, read-only measurements mapping.
  Contains no timestamps, so identical definitions give identical results.
  Constructed by run_experiment only. The constructor does not check that status,
  waveform and error are consistent with each other.
- The pipeline is hardwired (sine -> oscilloscope -> analysis). There is no common
  instrument interface yet.

## Validation approach
Analytical reference cases: fs/4 sine samples, cosine from a quarter-cycle phase
shift, RMS = A / sqrt(2) over whole cycles, RMS with DC offset, a hand-calculated
5-sample partial-cycle record, aliasing of an undersampled sine, and an
end-to-end experiment with known RMS, peak and peak-to-peak. Failure paths are
tested by replacing functions with ones that raise.

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Signal analysis, remaining: frequency estimate, FFT and spectral analysis
- Data manager: configurations, measurement records, metadata, export/import (M5)
- Reporting: summaries, graphs, reports

Component boundaries and interfaces will be documented here as each is implemented.
