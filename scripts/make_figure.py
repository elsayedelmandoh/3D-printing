"""Draw the estimate: the nozzle's path, the sliced section, and what the three shapes cost.

    python -m printer.cli            # writes data/estimate.json
    python scripts/make_figure.py    # draws docs/figures/estimate.png from it
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from printer import shapes  # noqa: E402
from printer.slicer import slice_shape  # noqa: E402

INK = "#16202b"
GREY = "#5b6773"
ACC = "#22303c"
ACC2 = "#6b8ea6"


def main():
    data = json.load(open(os.path.join(ROOT, "data/estimate.json"), encoding="utf-8"))
    results = {r["shape"]: r for r in data["results"]}

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), dpi=150,
                             gridspec_kw={"width_ratios": [1, 1, 1.1]})
    fig.patch.set_facecolor("white")

    # the path one layer would follow
    flat = [s for s in shapes.SHAPES if s["name"] == "flat portion"][0]
    layer = slice_shape(flat)[12]
    xs = [p[0] for p in layer["points"]]
    ys = [p[1] for p in layer["points"]]
    axes[0].plot(xs, ys, color=ACC, linewidth=1.0)
    axes[0].set_aspect("equal")
    axes[0].set_title(f"One layer's path, {layer['z']:.1f} mm up", fontsize=11.5, color=INK, loc="left")
    axes[0].text(0, -62, f"{layer['length'] / 1000:.2f} m of travel for this layer",
                 fontsize=9, color=GREY, ha="center")
    axes[0].set_xlim(-58, 58)
    axes[0].set_ylim(-66, 58)
    axes[0].axis("off")

    # the section the slicer works from
    dome = [s for s in shapes.SHAPES if s["name"] == "dome"][0]
    layers = slice_shape(dome)
    for l in layers:
        axes[1].add_patch(Rectangle((-l["radius"], l["z"] - 0.8), 2 * l["radius"], 0.8,
                                    facecolor=ACC2 if l["z"] < dome["height"] / 2 else ACC,
                                    edgecolor="none"))
    axes[1].set_xlim(-55, 55)
    axes[1].set_ylim(0, dome["height"] * 1.12)
    axes[1].set_title(f"The dome in {len(layers)} layers of 0.8 mm", fontsize=11.5, color=INK, loc="left")
    axes[1].set_xlabel("mm", fontsize=9, color=GREY)
    axes[1].set_ylabel("height, mm", fontsize=9, color=GREY)
    for side in ("top", "right"):
        axes[1].spines[side].set_visible(False)
    axes[1].tick_params(colors=GREY, labelsize=8.5)

    # what each shape costs
    names = list(results)
    minutes = [results[n]["print_minutes"] for n in names]
    bars = axes[2].barh(names, minutes, color=[ACC, ACC2, "#a9bccb"], height=0.55)
    for b, n in zip(bars, names):
        r = results[n]
        axes[2].text(b.get_width() + 2, b.get_y() + b.get_height() / 2,
                     f"{r['print_minutes']:.0f} min · {r['paste_ml']:.0f} mL · {r['powder_g']['25%']:.0f} g powder",
                     va="center", fontsize=9, color=GREY)
    axes[2].set_xlim(0, max(minutes) * 1.85)
    axes[2].invert_yaxis()
    axes[2].set_title("Print time per portion, one nozzle at 30 mm/s", fontsize=11.5, color=INK, loc="left")
    axes[2].set_xlabel("minutes", fontsize=9, color=GREY)
    for side in ("top", "right"):
        axes[2].spines[side].set_visible(False)
    axes[2].tick_params(colors=GREY, labelsize=9)

    crew = data.get("crew", 6)
    fig.text(0.01, 0.005,
             f"Geometry and material estimate, not a print: 1.2 mm bead, 0.8 mm layers, 30 mm/s, 2 s per layer change, "
             f"paste at 1.05 g/mL. One printer feeding {crew} crew: "
             f"{results['flat portion']['print_minutes'] * crew / 60:.1f} h a day. From data/estimate.json.",
             fontsize=7.4, color=GREY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out = os.path.join(ROOT, "docs/figures/estimate.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, facecolor="white")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
