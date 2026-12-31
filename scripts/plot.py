#!/usr/bin/env python3
"""Draws the graphs in docs/ from the raw output in docs/results/."""
import re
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


def fastest(name, label, key=lambda header: header):
    """Shortest time in ms printed as [label], over all launches sharing a key."""
    times = {}
    for header, body in sections(name):
        for match in re.finditer(rf"\[{label}\]:\s+\[([\d.]+)\] ms", body):
            group = key(header)
            times[group] = min(times.get(group, float("inf")), float(match.group(1)))
    return times


def speedups(name, label):
    """Fastest serial time of the same view divided by fastest parallel time.

    Other load on the machine can only slow a run down, so taking the minimum
    over every launch, with one serial baseline per view, resists noise better
    than averaging the ratios printed by each launch.
    """
    view = lambda header: re.search(r"view=(\d+)", header).group(1)
    serial = fastest(name, "mandelbrot serial", view)
    parallel = fastest(name, label)
    return {header: serial[view(header)] / ms for header, ms in parallel.items()}


def save(figure, name):
    figure.tight_layout()
    figure.savefig(DOCS / name, dpi=150)
    plt.close(figure)


def prog1():
    speedup = speedups("prog1.txt", "mandelbrot thread")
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
    used = {
        header: float(re.search(r"Vector Utilization:\s+([\d.]+)%", body).group(1))
        for header, body in sections("prog2.txt")
    }
    widths = [h.split("=")[1] for h in used]
    figure, axis = plt.subplots(figsize=(6, 4))
    axis.bar(widths, list(used.values()), color=BLUE)
    axis.set(xlabel="vector width", ylabel="lane utilization (%)", ylim=(0, 100))
    save(figure, "prog2_utilization.png")


def prog3():
    speedup = speedups("prog3.txt", "mandelbrot multicore ispc")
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
