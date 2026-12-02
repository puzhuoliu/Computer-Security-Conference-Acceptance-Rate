"""Render the README's reported rates. Run: python scripts/plot_acceptance.py"""
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
SERIES = [
    ("Oakland", "Oakland S&P", "#2864B4", "o"),
    ("CCS", "ACM CCS", "#B75C21", "s"),
    ("SEC", "USENIX Security", "#248476", "D"),
    ("NDSS", "NDSS", "#8956AD", "^"),
]


def read_rates():
    """Use the percentage column as published, without recomputing counts."""
    source = (ROOT / "README.md").read_text(encoding="utf-8")
    rows = re.findall(
        r"^\|\s*(Oakland|CCS|SEC|NDSS)'(\d{2})\s*\|\s*([\d.]+)%\s*\|",
        source, re.MULTILINE,
    )
    data = {key: {} for key, *_ in SERIES}
    for key, year, rate in rows:
        year, rate = 2000 + int(year), float(rate)
        if year in data[key] or not 0 <= rate <= 100:
            raise ValueError(f"Invalid or duplicate row: {key} {year}")
        data[key][year] = rate
    if not all(data.values()):
        raise ValueError("Missing conference data in README.md")
    return data


def main():
    data = read_rates()
    years = sorted(set().union(*(values.keys() for values in data.values())))
    first, last = years[0], years[-1]
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11,
        "svg.fonttype": "none", "axes.titleweight": "bold",
    })
    fig, ax = plt.subplots(figsize=(15, 7.6), facecolor="#F8FAFC")
    fig.subplots_adjust(left=.065, right=.805, top=.76, bottom=.16)
    ax.set_facecolor("#F8FAFC")
    fig.text(.065, .923, "SECURITY CONFERENCES", fontsize=10,
             weight="bold", color="#64748B")
    fig.text(.065, .858, "Acceptance rates", fontsize=29,
             weight="bold", color="#172B45")
    fig.text(.065, .806, f"{first}–{last}  /  Annual rates across four leading security venues",
             fontsize=12, color="#64748B")
    ax.axvspan(last - .28, last + .22, color="#E8EEF6", zorder=0)
    ax.text(last - .03, 31.2, str(last), ha="center", fontsize=10,
            weight="bold", color="#64748B")

    # Spread labels in display order, keeping nearby endpoints readable.
    latest = sorted((values[last], key) for key, values in data.items() if last in values)
    positions = {}
    for value, key in latest:
        positions[key] = max(value, max(positions.values(), default=value - 1.45) + 1.45)
    if latest:
        shift = (max(positions.values()) - latest[-1][0]) / 2
        positions = {key: value - shift for key, value in positions.items()}

    for key, label, color, marker in SERIES:
        values = data[key]
        # NaNs break lines at missing years rather than implying observations.
        rates = [values.get(year, float("nan")) for year in years]
        ax.plot(years, rates, color=color, linewidth=2.3, marker=marker,
                markersize=5, markeredgecolor="#F8FAFC", markeredgewidth=.7,
                label=label, zorder=3)
        if last not in values:
            continue
        rate = values[last]
        ax.scatter([last], [rate], s=76, color=color, marker=marker,
                   edgecolor="#F8FAFC", linewidth=1.3, zorder=5)
        y = positions[key]
        ax.annotate("", xy=(last + .08, rate), xytext=(last + .44, y),
                    arrowprops={"arrowstyle": "-", "color": color, "lw": 1.1})
        ax.text(last + .5, y, f"{label}  {rate:g}%", color=color,
                fontsize=11, weight="bold", va="center", clip_on=False)

    ax.set_xlim(first - .2, last + .35)
    ax.set_ylim(10, max(32, max(max(v.values()) for v in data.values()) + 3))
    ax.set_xticks(years)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.tick_params(axis="both", length=0, colors="#64748B", pad=10)
    ax.grid(axis="y", color="#DDE4EE", linewidth=.8, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.015), ncol=4,
              frameon=False, borderaxespad=0, columnspacing=2, fontsize=10)
    fig.text(.065, .067, "Source: repository README tables • Percentages as reported; historical figures may be approximate.",
             fontsize=9, color="#64748B")
    destination = ROOT / "assets"
    destination.mkdir(exist_ok=True)
    for extension in ("png", "svg"):
        fig.savefig(destination / f"acceptance-rate.{extension}", dpi=180,
                    facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Rendered {sum(map(len, data.values()))} observations, {first}–{last}.")


if __name__ == "__main__":
    main()
