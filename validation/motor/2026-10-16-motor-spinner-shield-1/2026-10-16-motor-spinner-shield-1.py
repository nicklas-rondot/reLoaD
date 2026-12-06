from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


SOURCE = Path(__file__).resolve().with_suffix(".txt")
NUMBER = r"[+-]?\d+\.\d{4}"
TIMED_PAIR = re.compile(
    rf"^(\d{{2}}):(\d{{2}}):(\d{{2}}\.\d{{3}})\s+({NUMBER})\s+({NUMBER})\s*$"
)


def main():
    rows = []
    for line in SOURCE.read_text().splitlines():
        match = TIMED_PAIR.fullmatch(line)
        if match:
            hours, minutes, seconds, target, actual = map(float, match.groups())
            rows.append((hours * 3600 + minutes * 60 + seconds,
                         target * 9.5493, actual * 9.5493))
    if not rows:
        raise ValueError("No complete timestamped monitoring pairs found")

    time, target, actual = np.array(rows).T
    time = time - time[0]
    if not np.all(np.diff(time) > 0):
        raise ValueError("Timestamps must increase strictly within this capture")
    if not np.all(np.isfinite(np.r_[time, target, actual])):
        raise ValueError("Nonfinite plot data")
    plot_indices = np.unique(np.r_[np.arange(0, len(rows), 5), len(rows) - 1])

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 14}):
        fig, ax = plt.subplots(figsize=(11.5, 7.22), dpi=200)
        ax.step(time, target, where="post", color="blue", linewidth=1.5,
                label="Target Velocity")
        ax.plot(time[plot_indices], actual[plot_indices], color="green", linewidth=1.4,
                label="Current Velocity")
        ax.set_xlabel("Time (s)", fontsize=17)
        ax.set_ylabel("Velocity (rpm)", fontsize=17)
        ax.set_xlim(-1, float(time[-1]) + 1)
        ax.set_ylim(-200, 3100)
        ax.set_yticks(np.arange(0, 3001, 500))
        ax.grid(True, color="#b0b0b0", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.legend(loc="upper right", fontsize=14, frameon=True, facecolor="white")
        fig.tight_layout()
        fig.savefig(SOURCE.with_suffix(".png"), dpi=200)
        fig.savefig(SOURCE.with_suffix(".svg"))
        for line in ax.lines:
            line.set_xdata(np.asarray(line.get_xdata()) - 770.0)
        ax.set_xlim(0, float(time[-1]) - 770.0 + 1)
        fig.tight_layout()
        fig.savefig(SOURCE.with_name(SOURCE.stem + "-detail.png"), dpi=200)
        fig.savefig(SOURCE.with_name(SOURCE.stem + "-detail.svg"))
        plt.close(fig)


if __name__ == "__main__":
    main()
