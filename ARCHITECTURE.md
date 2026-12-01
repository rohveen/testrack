# Architecture

Status: early. The first vertical slice is complete. An experiment definition
drives a simulated sine source, a simulated oscilloscope and the analysis
functions, and produces a result that can be saved to a file, loaded back and
reproduced by rerunning the definition.

## Layout
- src/testrack/: the package (src layout)
- src/testrack/signal_generator.py: SineConfig and generate_sine
- src/testrack/signal_analysis.py: rms, peak, peak_to_peak
- src/testrack/waveform.py: Waveform
- src/testrack/oscilloscope.py: OscilloscopeConfig and acquire
- src/testrack/experiment.py: ExperimentDefinition, ExperimentResult, run_experiment
- src/testrack/data_manager.py: save, load and reproduce experiments
- src/testrack/plotting.py: plot_result (optional matplotlib extra)
- examples/run_sine_experiment.py: runnable end-to-end example
- tests/: pytest tests

## Module dependencies
- waveform, signal_generator, signal_analysis: NumPy only
- oscilloscope: waveform
- experiment: signal_generator, oscilloscope, signal_analysis, waveform
- data_manager: experiment, signal_generator, oscilloscope, waveform
- plotting: experiment (matplotlib is imported lazily and is an optional extra)
- Higher-level modules import lower-level ones, never the reverse. The
  oscilloscope does not import the generator. It accepts any callable that maps
  times to volts. Only the experiment module knows which source is used.

## Data flow
ExperimentDefinition (SineConfig + OscilloscopeConfig + measurement names)
-> run_experiment
-> acquire(SineConfig.voltage_at, OscilloscopeConfig) -> Waveform
-> MEASUREMENTS[name](waveform.samples) for each requested name
-> ExperimentResult (definition, status, waveform, measurements, error)
-> save_experiment -> JSON file -> load_experiment -> ExperimentResult
-> reproduce_experiment: rerun the saved definition and compare with the saved result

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
- Equality is by identity (eq=False). Content equality is not defined.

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
  analysis functions. The names are part of the file format.
- run_experiment(definition) -> ExperimentResult. Failures in acquisition or
  analysis do not raise. They produce a FAILED result with error recorded as
  "TypeName: message". A failed result keeps the waveform if acquisition
  succeeded and has no measurements.
- ExperimentResult: frozen, identity equality, read-only measurements mapping.
  Contains no timestamps, so identical definitions give identical results.
  The constructor does not check that status, waveform and error agree. The file
  loader does.
- The pipeline is hardwired (sine -> oscilloscope -> analysis). There is no common
  instrument interface yet.

### Data manager (src/testrack/data_manager.py)
- File format: one JSON document per experiment, UTF-8, written with the standard
  library json module in strict form (no NaN or infinity). Top-level keys:
  schema_version (currently 1), metadata, definition and result.
- metadata: testrack, numpy and python versions. Provenance only, ignored by the
  loader. It contains no timestamp.
- definition: name; source (type "sine", amplitude_v, frequency_hz,
  sample_rate_hz, phase_rad); scope (sample_rate_hz, record_length);
  measurements (list of names).
- result: status ("completed" or "failed"); error (string or null); waveform
  (sample_rate_hz and samples, or null); measurements (name to value).
- Floats are written as the shortest text that reads back to the same value, so
  samples survive a save and load bit for bit.
- definition_to_dict, definition_from_dict, experiment_to_dict,
  experiment_from_dict convert between objects and plain data.
- save_experiment(result, path, overwrite=False): refuses to replace an existing
  file unless asked. The text is built before the file is opened, so a
  serialisation error leaves no partial file.
- load_experiment(path): FileNotFoundError if missing, ValueError for anything
  invalid. The file is treated as untrusted input. The loader checks structure,
  types, finiteness, the schema version, known source type and measurement names,
  and consistency: a completed result needs a waveform, no error and exactly the
  requested measurements. A failed result needs an error and no measurements.
- reproduce_experiment(saved, rtol=1e-9, atol=1e-12): reruns the saved definition
  and compares status, error, waveform and measurements. Values agree if
  |saved - fresh| <= atol + rtol * |fresh|. Returns a ReproductionReport with
  matches, differences (readable text) and the fresh result. A disagreement is
  reported, not raised. rtol=0 and atol=0 gives an exact comparison.
- Samples are stored as JSON text, roughly 20 bytes each, so very long records
  produce large files.

### Plotting (src/testrack/plotting.py)
- plot_result(result) returns a matplotlib Figure: voltage (V) against time (ms),
  the experiment name as the title, and the measurements in a text box.
- A failed result that has a waveform is plotted and labelled FAILED with its error.
  A result without a waveform, or a non-result, raises ValueError. Missing
  matplotlib raises an ImportError that names the install command.
- Figures are built with matplotlib.figure.Figure, not pyplot, so there is no global
  state or GUI window. Save with fig.savefig(path).
- examples/run_sine_experiment.py exercises the whole chain: run, save, load,
  reproduce and plot. tests/test_example.py runs it as a subprocess.

## Validation approach
Analytical reference cases: fs/4 sine samples, cosine from a quarter-cycle phase
shift, RMS = A / sqrt(2) over whole cycles, RMS with DC offset, a hand-calculated
5-sample partial-cycle record, aliasing of an undersampled sine, and an
end-to-end experiment with known RMS, peak and peak-to-peak. Failure paths are
tested by replacing functions with ones that raise. The file format is tested by
round trips, by 14 deliberately damaged documents, and by tampering with saved
values and checking that reproduction detects it.

## Planned components
- Instrument core: common interface, identification, connect/disconnect, configuration, errors
- Signal analysis, remaining: frequency estimate, FFT and spectral analysis
- Data manager, remaining: compact storage for long records, other export formats
- Plotting, remaining: spectra, several traces, interactive display
- Reporting: summaries and experiment reports

Component boundaries and interfaces will be documented here as each is implemented.
