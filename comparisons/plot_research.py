"""Render the public figure from the committed results with matplotlib."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

bg, ink, acc, aux = ("#faf6ee", "#29241b", "#904d17", "#32635d")
with Path(__file__).with_name("forecast-updates.csv").open() as fp:
    rows = list(csv.DictReader(fp))
plt.rcParams.update(
    {
        "font.size": 12,
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
    }
)
fig, ax = plt.subplots(figsize=(10.5, 4.05), facecolor=bg)
fig.subplots_adjust(left=0.09, right=0.95, top=0.77, bottom=0.2)
ax.set_facecolor(bg)
fig.text(0.055, 0.92, "Five Apple fiscal years".upper(), fontsize=10, fontweight="bold", color=acc)
fig.text(0.055, 0.83, "Absolute error in the closing share count", fontsize=20, fontweight="bold")
ax.spines[:].set_visible(False)
xx = np.arange(len(rows))
for k, c, label, xoff in [
    ("annual_error_million", aux, "Annual bridge", -0.24),
    ("q3_hold_error_million", "#b1a384", "Q3 hold", 0),
    ("q3_bridge_error_million", acc, "Q3 bridge", 0.24),
]:
    ax.bar(xx + xoff, [float(r[k]) for r in rows], width=0.22, color=c, label=label)
ax.set_xticks(xx, [r["target_fy"] for r in rows])
ax.set_ylabel("Million shares")
ax.legend(frameon=False, ncol=3, loc="upper right", fontsize=10)
fig.savefig(Path(__file__).resolve().parents[1] / "showcase/comparison.png", dpi=125, facecolor=bg)
plt.close(fig)
