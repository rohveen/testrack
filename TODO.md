# TODO

## Next
- M3: simulated oscilloscope acquisition and waveform record type

## Later
- Additional waveforms (square and others), optional DC offset
- AC-coupled RMS as a separate function (true RMS currently includes DC)
- Wrap the generator in the common instrument interface

## Known issues
- Version string is defined in both pyproject.toml and src/testrack/__init__.py
- num_samples is not capped. Very large values allocate large arrays (8 bytes per sample).
