# TODO

## Next
- M5: save and reproduce an experiment

## Later
- Additional waveforms (square and others), optional DC offset
- AC-coupled RMS as a separate function (true RMS currently includes DC)
- Common instrument interface for generator and oscilloscope, designed after the
  M5 vertical slice is complete
- Separate waveform definition from generator output rate (see known issues)
- Oscilloscope realism, only if justified: vertical range, quantisation, noise, trigger
- Content equality for Waveform and ExperimentResult, if M5 needs it

## Known issues
- SineConfig.sample_rate_hz is meaningless for voltage_at, which is analog
- ExperimentResult does not validate that status, waveform and error agree
- Version string is defined in both pyproject.toml and src/testrack/__init__.py
- num_samples and record_length are not capped. Very large values allocate large
  arrays (8 bytes per sample).
