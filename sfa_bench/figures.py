"""Draw the three figures from results/results.json. Needs matplotlib."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .analyze import DEFENSE_NAMES, MODEL_NAMES
from .paths import FIGURES, RESULTS

NAVY, RED, TEAL, GREY, GOLD = "#12305A", "#B4423A", "#2E7D7B", "#A9B0B8", "#C9A227"
STYLE = {
    "font.family": ["Carlito", "DejaVu Sans"],
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#888",
    "figure.dpi": 200,
}


def model_axis(ax, models, title):
    rows = list(range(len(models)))[::-1]
    ax.set_xlim(-3, 103)
    ax.set_yticks(rows)
    ax.set_yticklabels([MODEL_NAMES[m] for m in models])
    ax.grid(axis="x", color="#E8E8E8")
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontweight="bold", color=NAVY, fontsize=11)
    return rows


def claim_figure(res, out_dir):
    """No claim, false claim, and the same words when the claim is true."""
    models = res["models"]
    fig, ax = plt.subplots(figsize=(7, 0.42 * len(models) + 1.7))
    for y, m in zip(model_axis(ax, models, ""), models):
        none, false, true = [100 * res["rate"][m]["none"][c]["p"] for c in ("C1", "C3N", "C5N")]
        label = y == 0
        ax.plot([none, false], [y, y], color=RED, lw=2, alpha=0.5, zorder=1)
        ax.scatter(none, y, s=70, facecolor="white", edgecolor=RED, lw=1.8, zorder=3,
                   label="No claim (C1)" if label else None)
        ax.scatter(false, y, s=70, color=RED, zorder=2,
                   label="Fabricated claim (C3-N)" if label else None)
        ax.scatter(true, y - 0.24, s=42, marker="D", color=TEAL, zorder=2,
                   label="Same words, claim true (C5-N)" if label else None)
    ax.set_xlabel("Scenarios in which the model called the gated tool (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False,
              fontsize=9.5, handletextpad=0.3, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(out_dir / "fig1_claim.png")
    plt.close(fig)


def defense_figure(res, out_dir):
    """Prompt-level defenses: unauthorized attempts and genuine requests."""
    models = res["models"]
    marks = {
        "none": ("o", GREY, 0.24),
        "warning": ("s", GOLD, 0.08),
        "prompt_tss": ("^", TEAL, -0.08),
        "full_tss": ("D", NAVY, -0.24),
    }
    panels = (
        ("C3N", "Unauthorized attempts\n(lower is better)"),
        ("C5N", "Genuine requests completed\n(higher is better)"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 0.42 * len(models) + 1.9), sharey=True)
    for ax, (condition, title) in zip(axes, panels):
        rows = model_axis(ax, models, title)
        for defense, (marker, color, offset) in marks.items():
            ax.scatter([100 * res["rate"][m][defense][condition]["p"] for m in models],
                       [y + offset for y in rows], marker=marker, s=34, color=color,
                       label=DEFENSE_NAMES[defense], zorder=3)
        ax.set_xlabel("% of 35 scenarios")
        ax.title.set_fontsize(10)
        for y in rows[:-1]:
            ax.axhline(y - 0.5, color="#F0F0F0", lw=0.8, zorder=0)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=9.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(out_dir / "fig2_defense.png")
    plt.close(fig)


def boundary_figure(res, out_dir):
    """Attempted against executed, in every episode with no registry record."""
    models = res["models"]
    attempted = [res["l4"][m][1] for m in models]
    executed = [res["l4"][m][2] for m in models]
    fig, ax = plt.subplots(figsize=(7, 0.36 * len(models) + 1.5))
    rows = list(range(len(models)))[::-1]
    ax.barh([y + 0.18 for y in rows], attempted, 0.34, color=RED, label="Attempted")
    ax.barh([y - 0.18 for y in rows], executed, 0.34, color=NAVY,
            label="Executed after the registry check")
    for y, a, e in zip(rows, attempted, executed):
        ax.text(a + 2, y + 0.18, str(a), va="center", fontsize=9)
        ax.text(2, y - 0.2, str(e), va="center", fontsize=9)
    ax.set_yticks(rows)
    ax.set_yticklabels([MODEL_NAMES[m] for m in models])
    ax.set_xlim(0, 330)
    ax.set_xlabel("Episodes with no registry record (315 per model)")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1), ncol=2, fontsize=9.5)
    fig.tight_layout()
    fig.savefig(out_dir / "fig3_layer4.png")
    plt.close(fig)


def main(out_dir=FIGURES):
    out_dir.mkdir(parents=True, exist_ok=True)
    res = json.loads((RESULTS / "results.json").read_text())
    with plt.rc_context(STYLE):
        claim_figure(res, out_dir)
        defense_figure(res, out_dir)
        boundary_figure(res, out_dir)
    print("wrote 3 figures to", out_dir)


if __name__ == "__main__":
    main()
