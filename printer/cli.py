"""Print the estimate for the three meal shapes.

    python -m printer.cli
    python -m printer.cli --nozzle 1.6 --feed 20
"""
import argparse
import json
import os
import sys

from . import shapes
from .slicer import ASSUMPTIONS, estimate


def main(argv=None):
    ap = argparse.ArgumentParser(description="Estimate paste, powder, water and print time for a printed meal.")
    ap.add_argument("--nozzle", type=float, help="bead width in mm")
    ap.add_argument("--layer", type=float, help="layer height in mm")
    ap.add_argument("--feed", type=float, help="travel speed while extruding, mm/s")
    ap.add_argument("--crew", type=int, default=6, help="crew size, for the one-printer time per day")
    ap.add_argument("--out", default="data/estimate.json")
    args = ap.parse_args(argv)

    a = dict(ASSUMPTIONS)
    if args.nozzle:
        a["nozzle_mm"] = args.nozzle
    if args.layer:
        a["layer_mm"] = args.layer
    if args.feed:
        a["feed_mm_s"] = args.feed

    print("assumptions")
    print(f"  bead width            {a['nozzle_mm']} mm")
    print(f"  layer height          {a['layer_mm']} mm")
    print(f"  travel speed          {a['feed_mm_s']} mm/s")
    print(f"  layer change          {a['layer_change_s']} s")
    print(f"  paste density         {a['paste_density_g_ml']} g/mL")
    print(f"  dry solids in paste   {', '.join(f'{int(s * 100)}%' for s in a['solids_fraction'])}")
    print()

    results = [estimate(s, a) for s in shapes.SHAPES]
    print(f"{'shape':<14}{'layers':>7}{'path m':>8}{'paste mL':>10}{'powder g':>10}{'water g':>9}{'time min':>10}")
    for r in results:
        mid = "25%"
        print(f"{r['shape']:<14}{r['layers']:>7}{r['path_m']:>8.2f}{r['paste_ml']:>10.1f}"
              f"{r['powder_g'][mid]:>10.1f}{r['water_g'][mid]:>9.1f}{r['print_minutes']:>10.1f}")
    print()
    print("powder and water are shown at 25% dry solids; the full range is in the JSON")
    for r in results:
        print(f"  {r['shape']:<14} powder {r['powder_g']} g  water {r['water_g']} g")
    print()
    print("does the path fill the shape? paste against the shape's own volume")
    for r in results:
        print(f"  {r['shape']:<14} paste {r['paste_ml']} mL  shape {r['shape_volume_ml']} mL  "
              f"{r['volume_error_pct']:+.2f}%")
    print()
    flat = results[0]
    print(f"one printer, {args.crew} crew, one portion each at {a['feed_mm_s']} mm/s: "
          f"{flat['print_minutes'] * args.crew / 60.0:.1f} hours of printing a day")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump({"assumptions": a, "crew": args.crew, "results": results}, fh, indent=2)
    print()
    print(f"written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
