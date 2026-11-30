# TODO

## Next
- M4: experiment definition and execution

## Later
- Additional waveforms (square and others), optional DC offset
- AC-coupled RMS as a separate function (true RMS currently includes DC)
- Wrap the generator and oscilloscope in the common instrument interface
- Separate waveform definition from generator output rate (see known issues)
- Oscilloscope realism, only if justified: vertical range, quantisation, noise, trigger
- Content equality for Waveform, if saving and comparing records needs it

## Known issues
- SineConfig.sample_rate_hz is meaningless for voltage_at, which is analog
- Version string is defined in both pyproject.toml and src/testrack/__init__.py
- num_samples and record_length are not capped. Very large values allocate large
  arrays (8 bytes per sample).
