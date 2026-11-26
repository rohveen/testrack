# TODO

## Next
- M2: signal analysis (RMS, peak, peak-to-peak) with analytical tests

## Later
- Additional waveforms (square and others), optional DC offset
- Wrap the generator in the common instrument interface

## Known issues
- Version string is defined in both pyproject.toml and src/testrack/__init__.py
- num_samples is not capped. Very large values allocate large arrays (8 bytes per sample).
