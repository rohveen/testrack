# TODO

## Next
- M7: frequency estimation and FFT (functions that take a Waveform)

## Later
- Additional waveforms (square and others), optional DC offset
- AC-coupled RMS as a separate function (true RMS currently includes DC)
- Common instrument interface for generator and oscilloscope, designed from the
  two concrete uses that now exist
- Separate waveform definition from generator output rate (see known issues)
- Oscilloscope realism, only if justified: vertical range, quantisation, noise, trigger
- Compact storage for long records: indent=2 puts every sample on its own line,
  and JSON text costs about 20 bytes per sample. Consider compact arrays or a
  binary sidecar file
- Atomic saves (write a temporary file, then rename) so a crash cannot leave a
  half-written experiment file
- Content equality for Waveform and ExperimentResult, if a use appears
- Plotting: several traces, spectra, interactive display, experiment reports

## Known issues
- SineConfig.sample_rate_hz is meaningless for voltage_at, which is analog
- ExperimentResult does not validate that status, waveform and error agree. The
  file loader does, the constructor does not
- Reproduction tolerances (rtol 1e-9, atol 1e-12) come from reasoning about
  last-bit floating-point differences. Reproduction on a different machine or
  NumPy version has not been tested
- The metadata block in saved files is written but not read
- Plot tests check the data and the text, not the look. The appearance has only
  been checked by eye on one machine
- The example tests start Matplotlib and a subprocess, which adds several seconds
  to the test run
- Version string is defined in both pyproject.toml and src/testrack/__init__.py
- num_samples and record_length are not capped. Very large values allocate large
  arrays (8 bytes per sample)
