"""Deterministic sine waveform generation for the simulated signal generator."""

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike


@dataclass(frozen=True)
class SineConfig:
    """Complete description of a sine waveform.

    Attributes:
        amplitude_v: Peak amplitude in volts. Must be finite and >= 0.
        frequency_hz: Frequency in hertz. Must satisfy 0 < f < sample_rate_hz / 2.
        sample_rate_hz: Sampling rate in hertz. Must be finite and > 0.
        phase_rad: Initial phase in radians. Must be finite.
    """

    amplitude_v: float
    frequency_hz: float
    sample_rate_hz: float
    phase_rad: float = 0.0

    def __post_init__(self) -> None:
        for name in ("amplitude_v", "frequency_hz", "sample_rate_hz", "phase_rad"):
            value = getattr(self, name)
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite, got {value!r}")
        if self.amplitude_v < 0:
            raise ValueError(f"amplitude_v must be >= 0, got {self.amplitude_v!r}")
        if self.sample_rate_hz <= 0:
            raise ValueError(f"sample_rate_hz must be > 0, got {self.sample_rate_hz!r}")
        if self.frequency_hz <= 0:
            raise ValueError(f"frequency_hz must be > 0, got {self.frequency_hz!r}")
        nyquist_hz = self.sample_rate_hz / 2.0
        if self.frequency_hz >= nyquist_hz:
            raise ValueError(
                f"frequency_hz must be below the Nyquist frequency "
                f"({nyquist_hz} Hz), got {self.frequency_hz!r}"
            )

    def voltage_at(self, t: ArrayLike) -> np.ndarray:
        """Return the instantaneous voltage in volts at times t (seconds).

        amplitude * sin(2 * pi * frequency * t + phase). Evaluates the waveform
        at any times and does not use sample_rate_hz.
        """
        t = np.asarray(t, dtype=np.float64)
        phase = 2.0 * math.pi * self.frequency_hz * t + self.phase_rad
        return self.amplitude_v * np.sin(phase)


def generate_sine(config: SineConfig, num_samples: int) -> np.ndarray:
    """Return num_samples voltage samples of the configured sine wave.

    Sample n is amplitude * sin(2 * pi * frequency * (n / sample_rate) + phase).
    The result is a 1-D float64 array. Identical inputs give identical output.

    Raises:
        ValueError: if num_samples is not an integer >= 1.
    """
    if isinstance(num_samples, bool) or not isinstance(num_samples, (int, np.integer)):
        raise ValueError(f"num_samples must be an integer, got {num_samples!r}")
    if num_samples < 1:
        raise ValueError(f"num_samples must be >= 1, got {num_samples!r}")

    n = np.arange(num_samples, dtype=np.float64)
    return config.voltage_at(n / config.sample_rate_hz)
