"""Chart style shared by the notebooks."""

import matplotlib.pyplot as plt

from hotel_cancellation import config

BLUE = "#257de0"
GRAY = "#c2c2c2"
MUTED = "#666666"


def set_style():
    plt.rcParams.update(
        {
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
            "axes.labelcolor": MUTED,
            "grid.color": "#e7e7e7",
        }
    )


def rate_bars(ax, rates, title, average=None):
    """Horizontal bars with percentages."""
    bars = ax.barh(rates.index.astype(str), rates * 100, color=BLUE, height=0.6)
    ax.bar_label(bars, fmt="%.0f%%", padding=4, backgroundcolor="white", fontsize=9)
    if average:
        ax.axvline(average * 100, color=MUTED, linewidth=1, linestyle="--", zorder=0)
        ax.set_xlabel(f"Dashed line: average, {average:.0%}")
    ax.set(title=title, xticks=[])
    ax.invert_yaxis()
    ax.margins(x=0.12)


def save(fig, name):
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / f"{name}.png", dpi=150, bbox_inches="tight")
