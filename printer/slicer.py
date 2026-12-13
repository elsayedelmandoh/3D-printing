"""Slice a shape into layers and walk the path the nozzle would follow.

The path is a spiral that fills each layer, spaced one bead apart, which is how a paste
printer fills an area. Its length times the bead's cross-section is the paste volume.
"""
import math

ASSUMPTIONS = {
    "nozzle_mm": 1.2,          # bead width, a typical food-printing nozzle
    "layer_mm": 0.8,           # layer height
    "feed_mm_s": 30.0,         # travel speed while extruding
    "layer_change_s": 2.0,     # lift, retract, move to the next layer
    "paste_density_g_ml": 1.05,  # a rehydrated fruit and vegetable paste
    "solids_fraction": (0.20, 0.25, 0.30),  # dry powder share of the paste, as a range
}


def spiral_path(radius, nozzle_mm):
    """Points along a spiral that fills a disc of this radius, one bead apart."""
    if radius <= 0:
        return [(0.0, 0.0)]
    turns = max(1.0, radius / nozzle_mm)
    steps = max(24, int(turns * 36))
    pts = []
    for i in range(steps + 1):
        t = i / steps
        theta = 2 * math.pi * turns * t
        r = radius * t
        pts.append((r * math.cos(theta), r * math.sin(theta)))
    return pts


def path_length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def slice_shape(shape, a=None):
    a = a or ASSUMPTIONS
    layers = max(1, int(round(shape["height"] / a["layer_mm"])))
    out = []
    for i in range(layers):
        z = (i + 1) * a["layer_mm"]
        from .shapes import radius_at
        r = radius_at(shape, z)
        pts = spiral_path(r, a["nozzle_mm"])
        out.append({"z": round(z, 2), "radius": round(r, 2), "points": pts,
                    "length": path_length(pts)})
    return out


def estimate(shape, a=None):
    a = a or ASSUMPTIONS
    layers = slice_shape(shape, a)
    total_length = sum(l["length"] for l in layers)
    paste_mm3 = total_length * a["nozzle_mm"] * a["layer_mm"]
    paste_ml = paste_mm3 / 1000.0
    paste_g = paste_ml * a["paste_density_g_ml"]
    powder = {f"{int(s * 100)}%": round(paste_g * s, 1) for s in a["solids_fraction"]}
    water = {f"{int(s * 100)}%": round(paste_g * (1 - s), 1) for s in a["solids_fraction"]}
    seconds = total_length / a["feed_mm_s"] + len(layers) * a["layer_change_s"]
    shape_volume_ml = sum(math.pi * l["radius"] ** 2 * a["layer_mm"] for l in layers) / 1000.0
    return {
        "shape": shape["name"],
        "height_mm": shape["height"],
        "layers": len(layers),
        "path_m": round(total_length / 1000.0, 2),
        "paste_ml": round(paste_ml, 1),
        "shape_volume_ml": round(shape_volume_ml, 1),
        "volume_error_pct": round((paste_ml - shape_volume_ml) / shape_volume_ml * 100.0, 2),
        "paste_g": round(paste_g, 1),
        "powder_g": powder,
        "water_g": water,
        "print_seconds": round(seconds, 1),
        "print_minutes": round(seconds / 60.0, 1),
        "layers_detail": layers,
    }
