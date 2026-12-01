"""Dev-plot matplotlib styling for momcap benchmark figures (MATLAB-aligned palette)."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.axes import Axes

FIGSIZE = (11, 5)
TITLE_SIZE = 17
LABEL_SIZE = 13
TICK_SIZE = 10
LINEWIDTH_MAIN = 4.0
LINEWIDTH_SECONDARY = 3.0
GRID_ALPHA = 0.35

PRIMARY_BLUE = "#0033cc"
SECONDARY_RED = "#cc0000"
ACCENT_PURPLE = "#7f3fbf"
ORANGE = "#e67300"
DARK_GREEN = "#006400"
BAR_EDGE = "#002080"
PURPLE_CYCLE = ["#7f3fbf", "#9b59b6", "#6a1b9a", "#4a148c"]


def apply_rcparams() -> None:
    """Configure bold sans-serif typography for repo benchmark figures."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "Liberation Sans", "DejaVu Sans"]
    plt.rcParams["font.weight"] = "bold"
    plt.rcParams["axes.labelweight"] = "bold"
    plt.rcParams["axes.titleweight"] = "bold"


def apply_style(ax: Axes) -> None:
    """Apply dev-plot grid, tick, and thick full-spine styling to an Axes."""
    ax.grid(alpha=GRID_ALPHA, linewidth=1.1)
    ax.tick_params(axis="both", labelsize=TICK_SIZE)
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)

