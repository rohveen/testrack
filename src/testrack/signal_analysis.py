"""Basic amplitude measurements on a sampled voltage record.

Every function measures exactly the samples it is given. Nothing is windowed,
trimmed or corrected, and the record is not assumed to span whole cycles.
"""

import numpy as np
from numpy.typing import ArrayLike


def _as_record(samples: ArrayLike) -> np.ndarray:
    """Convert input to a validated 1-D float64 array (non-empty, all finite).

    Raises:
        ValueError: if the input is not 1-D, is empty, or contains NaN/infinity.
    """
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError(f"samples must be 1-D, got {x.ndim}-D")
    if x.size == 0:
        raise ValueError("samples must not be empty")
    if not np.all(np.isfinite(x)):
        raise ValueError("samples must all be finite")
    return x


def rms(samples: ArrayLike) -> float:
    """Return the true RMS value in volts: sqrt(mean(x**2)).

    Includes any DC component. For a sine of amplitude A the result is
    A / sqrt(2) only when the record spans a whole number of cycles.
    """
    x = _as_record(samples)
    return float(np.sqrt(np.mean(x * x)))


def peak(samples: ArrayLike) -> float:
    """Return the largest magnitude, max(|x|), in volts."""
    x = _as_record(samples)
    return float(np.max(np.abs(x)))


def peak_to_peak(samples: ArrayLike) -> float:
    """Return max(x) - min(x) in volts."""
    x = _as_record(samples)
    return float(np.max(x) - np.min(x))
