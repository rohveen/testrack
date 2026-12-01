"""Plotting of experiment results.

Requires the optional matplotlib dependency: pip install -e ".[plot]"
Figures are built with matplotlib.figure.Figure directly, not pyplot, so no
global state or GUI window is involved and saving to a file works headlessly.
"""

import textwrap

from testrack.experiment import ExperimentResult, ExperimentStatus


def plot_result(result: ExperimentResult):
    """Plot an experiment's waveform with its measurements annotated.

    Voltage is plotted against time in milliseconds, with the experiment name as
    the title. A failed result that still has a waveform is plotted and clearly
    labelled FAILED with its error.

    Returns:
        A matplotlib Figure. Save it with fig.savefig(path).

    Raises:
        ValueError: if result is not an ExperimentResult or has no waveform.
        ImportError: if matplotlib is not installed.
    """
    if not isinstance(result, ExperimentResult):
        raise ValueError(f"expected an ExperimentResult, got {result!r}")
    if result.waveform is None:
        raise ValueError("result has no waveform to plot")
    try:
        from matplotlib.figure import Figure
    except ImportError as exc:
        raise ImportError(
            "plotting needs matplotlib. Install it with: "
            'pip install -e ".[plot]"'
        ) from exc

    waveform = result.waveform
    fig = Figure(figsize=(8.0, 4.5), layout="constrained", facecolor="white")
    ax = fig.subplots(subplot_kw={"facecolor": "white"})
    ax.plot(waveform.times() * 1000.0, waveform.samples, linewidth=1.2)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Voltage (V)")
    ax.set_title(result.definition.name)
    ax.grid(True, alpha=0.3)
    ax.margins(x=0.0, y=0.4)  # headroom so the text box stays clear of the trace

    if result.status is ExperimentStatus.COMPLETED:
        label = "\n".join(
            f"{name} = {value:.3f} V" for name, value in result.measurements.items()
        )
        box_color = "white"
    else:
        label = "FAILED\n" + textwrap.fill(result.error or "", width=60)
        box_color = "#ffd6d6"
    ax.text(
        0.02,
        0.97,
        label,
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=9,
        family="monospace",
        bbox=dict(boxstyle="round", facecolor=box_color, alpha=0.9),
    )
    return fig
