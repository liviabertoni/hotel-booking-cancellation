"""Chart style shared by the notebooks."""

import matplotlib.pyplot as plt

from hotel_cancellation import config

BLUE, ORANGE = "#257de0", "#f47230"
GRAY, INK, MUTED, GRID = "#c2c2c2", "#191919", "#666666", "#e7e7e7"


def set_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": MUTED,
            "axes.edgecolor": GRAY,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 12,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "legend.frameon": False,
        }
    )


def rate_bars(ax, rates, title: str, average: float | None = None, highlight=()) -> None:
    """Horizontal bars of percentages, labeled, with an optional average line."""
    labels = [str(label) for label in rates.index]
    colors = [BLUE if not highlight or label in highlight else GRAY for label in labels]
    ax.barh(labels, rates.to_numpy() * 100, color=colors, height=0.6)
    for i, rate in enumerate(rates):
        ax.text(
            rate * 100 + 0.8,
            i,
            f"{rate:.0%}",
            va="center",
            color=INK,
            fontsize=9,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1},
        )
    if average is not None:
        ax.axvline(average * 100, color=MUTED, linewidth=1, linestyle="--", zorder=0)
        ax.set_xlabel(f"Dashed line: average, {average:.0%}")
    ax.invert_yaxis()
    ax.set(title=title, xticks=[])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.margins(x=0.12)


def save(fig, name: str) -> None:
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / f"{name}.png", dpi=150, bbox_inches="tight", facecolor="white")
