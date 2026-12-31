#!/usr/bin/env python3
"""Draws the graphs in docs/ from the raw output in docs/results/."""
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOCS = Path(__file__).resolve().parent.parent / "docs"
BLUE, ORANGE = "#2a78d6", "#d9622b"


def sections(name):
    """Yields (header, body) for every '## header' block in a results file."""
    text = (DOCS / "results" / name).read_text(errors="replace")
    for block in text.split("## ")[1:]:
        header, _, body = block.partition("\n")
        yield header.strip(), body


def best(name, pattern):
    """Highest value of `pattern` across the repeated runs of each header."""
    values = defaultdict(float)
    for header, body in sections(name):
        match = re.search(pattern, body)
        if match:
            values[header] = max(values[header], float(match.group(1)))
    return values


def save(figure, name):
    figure.tight_layout()
    figure.savefig(DOCS / name, dpi=150)
    plt.close(figure)


def prog1():
    speedup = best("prog1.txt", r"\(([\d.]+)x speedup from \d+ threads\)")
    figure, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for view, axis in zip((1, 2), axes):
        for name, color in (("block", ORANGE), ("interleaved", BLUE)):
            points = sorted(
                (int(h.rsplit("=", 1)[1]), v)
                for h, v in speedup.items()
                if h.startswith(f"{name} view={view} ")
            )
            axis.plot(*zip(*points), marker="o", color=color, label=name)
        axis.set(title=f"View {view}", xlabel="threads")
        axis.grid(alpha=0.3)
    axes[0].set_ylabel("speedup over serial")
    axes[0].legend()
    save(figure, "prog1_speedup.png")


def prog2():
    used = best("prog2.txt", r"Vector Utilization:\s+([\d.]+)%")
    widths = [h.split("=")[1] for h in used]
    figure, axis = plt.subplots(figsize=(6, 4))
    axis.bar(widths, list(used.values()), color=BLUE)
    axis.set(xlabel="vector width", ylabel="lane utilization (%)", ylim=(0, 100))
    save(figure, "prog2_utilization.png")


def prog3():
    speedup = best("prog3.txt", r"\(([\d.]+)x speedup from task ISPC\)")
    figure, axis = plt.subplots(figsize=(7, 4))
    for view, color in ((1, BLUE), (2, ORANGE)):
        points = sorted(
            (int(h.split()[0].split("=")[1]), v)
            for h, v in speedup.items()
            if h.endswith(f"view={view}")
        )
        axis.plot(*zip(*points), marker="o", color=color, label=f"view {view}")
    axis.set(xlabel="tasks (log scale)", ylabel="speedup over serial", xscale="log")
    axis.grid(alpha=0.3)
    axis.legend()
    save(figure, "prog3_tasks.png")


if __name__ == "__main__":
    prog1()
    prog2()
    prog3()
