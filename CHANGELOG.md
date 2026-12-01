# Changelog

## Unreleased
- Example script examples/run_sine_experiment.py: run, save, reproduce and plot an experiment
- Plotting: plot_result (optional matplotlib extra named plot)
- Data manager: save_experiment, load_experiment and reproduce_experiment
  (JSON, schema version 1, strict validation on load)
- Experiment engine: ExperimentDefinition, run_experiment, ExperimentResult
- Simulated oscilloscope: OscilloscopeConfig and acquire (ideal sampler)
- Waveform record type: immutable samples plus sample rate
- SineConfig.voltage_at: evaluate the sine at arbitrary times
- Signal analysis: rms, peak and peak_to_peak with input validation
- Sine signal generator: SineConfig (immutable, validated) and generate_sine
- Project scaffold: src layout, pyproject.toml, LICENSE, documentation set, smoke test
