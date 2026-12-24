"""Where the data and results live in this repository."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODES = ROOT / "data" / "v1.0"
V02 = ROOT / "data" / "v0.2"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
