"""Waveform record: sampled voltages together with their sample rate."""

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, eq=False)
class Waveform:
    """An immutable record of voltage samples taken at a fixed sample rate.

    Attributes:
        samples: 1-D, non-empty, finite voltages in volts. Copied on construction
            and stored read-only.
        sample_rate_hz: Sampling rate in hertz. Must be finite and > 0.

    Two Waveform objects compare by identity, not by content.
    """

    samples: np.ndarray
    sample_rate_hz: float

    def __post_init__(self) -> None:
        x = np.array(self.samples, dtype=np.float64)  # np.array copies its input
        if x.ndim != 1:
            raise ValueError(f"samples must be 1-D, got {x.ndim}-D")
        if x.size == 0:
            raise ValueError("samples must not be empty")
        if not np.all(np.isfinite(x)):
            raise ValueError("samples must all be finite")
        if not math.isfinite(self.sample_rate_hz) or self.sample_rate_hz <= 0:
            raise ValueError(
                f"sample_rate_hz must be finite and > 0, got {self.sample_rate_hz!r}"
            )
        x.flags.writeable = False
        # A frozen dataclass blocks normal assignment, so the validated copy is
        # stored with object.__setattr__.
        object.__setattr__(self, "samples", x)

    @property
    def num_samples(self) -> int:
        """Number of samples in the record."""
        return int(self.samples.size)

    @property
    def duration_s(self) -> float:
        """Record duration in seconds: num_samples / sample_rate_hz."""
        return self.num_samples / self.sample_rate_hz

    def times(self) -> np.ndarray:
        """Sample times in seconds, n / sample_rate_hz, starting at 0."""
        return np.arange(self.num_samples, dtype=np.float64) / self.sample_rate_hz
