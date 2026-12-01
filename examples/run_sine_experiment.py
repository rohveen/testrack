"""Run, save, reload and reproduce a simulated experiment, then plot it.

Usage:
    python examples/run_sine_experiment.py [--output-dir DIR]

Requires the plotting extra: pip install -e ".[plot]"
All instruments are simulated.
"""

import argparse
from pathlib import Path

from testrack.data_manager import load_experiment, reproduce_experiment, save_experiment
from testrack.experiment import ExperimentDefinition, run_experiment
from testrack.oscilloscope import OscilloscopeConfig
from testrack.plotting import plot_result
from testrack.signal_generator import SineConfig


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a simulated sine experiment.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "output",
        help="where to write the JSON file and the plot (default: examples/output)",
    )
    args = parser.parse_args()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    # 500 samples at 5 kHz is 0.1 s, which is exactly 5 whole cycles of 50 Hz,
    # so the measured RMS is amplitude / sqrt(2) = 2.1213 V.
    definition = ExperimentDefinition(
        name="50 Hz sine, 3 V amplitude",
        source=SineConfig(amplitude_v=3.0, frequency_hz=50.0, sample_rate_hz=5000.0),
        scope=OscilloscopeConfig(sample_rate_hz=5000.0, record_length=500),
        measurements=("rms", "peak", "peak_to_peak"),
    )

    result = run_experiment(definition)
    print(f"Experiment: {definition.name}")
    print(f"Status: {result.status.value}")
    if result.error is not None:
        print(f"Error: {result.error}")
        return 1
    for name, value in result.measurements.items():
        print(f"  {name} = {value:.4f} V")

    json_path = output_dir / "sine_experiment.json"
    save_experiment(result, json_path, overwrite=True)
    print(f"Saved: {json_path}")

    loaded = load_experiment(json_path)
    report = reproduce_experiment(loaded)
    print("Reproduction: MATCH" if report.matches else "Reproduction: MISMATCH")
    for difference in report.differences:
        print(f"  {difference}")

    png_path = output_dir / "sine_experiment.png"
    plot_result(loaded).savefig(png_path, dpi=150)
    print(f"Plot: {png_path}")
    return 0 if report.matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
