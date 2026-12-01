import sys

import numpy as np
import pytest

pytest.importorskip("matplotlib")

from testrack.experiment import (
    MEASUREMENTS,
    ExperimentDefinition,
    ExperimentResult,
    ExperimentStatus,
    run_experiment,
)
from testrack.oscilloscope import OscilloscopeConfig
from testrack.plotting import plot_result
from testrack.signal_generator import SineConfig


def make_result():
    definition = ExperimentDefinition(
        name="sine plot check",
        source=SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=5000.0),
        scope=OscilloscopeConfig(sample_rate_hz=5000.0, record_length=500),
        measurements=("rms", "peak", "peak_to_peak"),
    )
    return run_experiment(definition)


def figure_text(ax):
    return " ".join(t.get_text() for t in ax.texts)


def test_plot_has_one_axes_with_the_waveform_line():
    result = make_result()
    fig = plot_result(result)
    assert len(fig.axes) == 1
    ax = fig.axes[0]
    assert len(ax.lines) == 1
    np.testing.assert_array_equal(ax.lines[0].get_ydata(), result.waveform.samples)


def test_time_axis_is_in_milliseconds():
    result = make_result()
    ax = plot_result(result).axes[0]
    np.testing.assert_allclose(
        ax.lines[0].get_xdata(), result.waveform.times() * 1000.0
    )


def test_labels_and_title():
    ax = plot_result(make_result()).axes[0]
    assert "Time" in ax.get_xlabel() and "ms" in ax.get_xlabel()
    assert "Voltage" in ax.get_ylabel() and "V" in ax.get_ylabel()
    assert ax.get_title() == "sine plot check"


def test_measurements_are_annotated():
    text = figure_text(plot_result(make_result()).axes[0])
    for name in ("rms", "peak", "peak_to_peak"):
        assert name in text
    assert "2.121" in text


def test_figure_saves_as_png(tmp_path):
    path = tmp_path / "plot.png"
    plot_result(make_result()).savefig(path)
    assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_failed_result_with_waveform_is_plotted_and_labelled(monkeypatch):
    def broken_measurement(samples):
        raise ValueError("analysis fault")

    monkeypatch.setitem(MEASUREMENTS, "rms", broken_measurement)
    result = make_result()
    assert result.status is ExperimentStatus.FAILED
    ax = plot_result(result).axes[0]
    text = figure_text(ax)
    assert "FAILED" in text
    assert "analysis fault" in text
    assert len(ax.lines) == 1


def test_result_without_waveform_is_rejected():
    result = ExperimentResult(
        definition=make_result().definition,
        status=ExperimentStatus.FAILED,
        waveform=None,
        measurements={},
        error="ValueError: instrument fault",
    )
    with pytest.raises(ValueError):
        plot_result(result)


def test_non_result_is_rejected():
    with pytest.raises(ValueError):
        plot_result("not a result")


def test_missing_matplotlib_gives_a_helpful_error(monkeypatch):
    result = make_result()
    monkeypatch.setitem(sys.modules, "matplotlib.figure", None)
    with pytest.raises(ImportError, match="pip install"):
        plot_result(result)
