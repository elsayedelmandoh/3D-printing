"""Three meal shapes, each a radius as a function of height.

A shape is (radius_mm, height_mm) pairs from the plate up, so the slicer can walk it
without knowing what the meal is.
"""
import math


def flat_portion(radius=50.0, height=20.0):
    """A single flat portion: a cylinder, the simplest thing a printer can lay down."""
    return {"name": "flat portion", "height": height, "profile": [(radius, height)]}


def dome(radius=50.0, height=40.0):
    """A dome, the shape that makes printing worth the trouble over a mould."""
    steps = 24
    profile = []
    for i in range(steps):
        z = height * (i + 1) / steps
        r = radius * math.sqrt(max(0.0, 1.0 - (z / height) ** 2))
        profile.append((r, z))
    return {"name": "dome", "height": height, "profile": profile}


def two_tier(base_radius=50.0, top_radius=30.0, height=20.0):
    """Two tiers, the way a printed dessert is usually modelled."""
    return {"name": "two tier", "height": height,
            "profile": [(base_radius, height / 2), (top_radius, height)]}


def radius_at(shape, z):
    """Radius of the shape at height z, interpolated between the profile points."""
    prev_z = 0.0
    prev_r = shape["profile"][0][0]
    for r, pz in shape["profile"]:
        if z <= pz:
            if pz == prev_z:
                return r
            t = (z - prev_z) / (pz - prev_z)
            return prev_r + t * (r - prev_r)
        prev_z, prev_r = pz, r
    return shape["profile"][-1][0]


SHAPES = [flat_portion(), dome(), two_tier()]
