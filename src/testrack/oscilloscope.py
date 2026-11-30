"""Idealised simulated oscilloscope.

The scope samples a continuous-time voltage source at its own sample rate and
returns a Waveform. It is an ideal sampler: no noise, quantisation, bandwidth
limit, vertical range or trigger. Acquisition starts at t = 0. It is not a model
of any real instrument and is not validated against hardware.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from testrack.waveform import Waveform

# A voltage source maps an array of times in seconds to an array of volts.
VoltageSource = Callable[[np.ndarray], np.ndarray]


@dataclass(frozen=True)
class OscilloscopeConfig:
    """Acquisition settings.

    Attributes:
        sample_rate_hz: Scope sampling rate in hertz. Must be finite and > 0.
        record_length: Number of samples per acquisition. Integer >= 1.
    """

    sample_rate_hz: float
    record_length: int

    def __post_init__(self) -> None:
        if not math.isfinite(self.sample_rate_hz) or self.sample_rate_hz <= 0:
            raise ValueError(
                f"sample_rate_hz must be finite and > 0, got {self.sample_rate_hz!r}"
            )
        if isinstance(self.record_length, bool) or not isinstance(
            self.record_length, (int, np.integer)
        ):
            raise ValueError(
                f"record_length must be an integer, got {self.record_length!r}"
            )
        if self.record_length < 1:
            raise ValueError(f"record_length must be >= 1, got {self.record_length!r}")


def acquire(source: VoltageSource, config: OscilloscopeConfig) -> Waveform:
    """Sample source at the scope's own times and return the record.

    Sample n is taken at t = n / sample_rate_hz. The scope does not prevent
    aliasing: a source above half the scope rate is sampled as an alias.

    Raises:
        ValueError: if the source does not return one voltage per requested time,
            or returns non-finite values.
    """
    n = np.arange(config.record_length, dtype=np.float64)
    t = n / config.sample_rate_hz
    volts = np.asarray(source(t), dtype=np.float64)
    if volts.shape != t.shape:
        raise ValueError(
            f"source must return one voltage per time (shape {t.shape}), "
            f"got shape {volts.shape}"
        )
    return Waveform(samples=volts, sample_rate_hz=config.sample_rate_hz)
