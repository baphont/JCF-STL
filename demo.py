"""Synthetic open gear for the README. Run from the repository root."""
from pathlib import Path
import numpy as np
from test_mesh import save


def demo():
    rings = []
    # Outer rim, upper shoulder, central bore, lower shoulder.
    for radius, z, tooth in [(36,0,1), (37,1,1), (37,15,1), (36,16,1),
                             (27,16,0), (26,15,0), (26,11,0), (17,11,0),
                             (16,12,0), (16,22,0), (15,23,0), (10,23,0),
                             (9,22,0), (9,1,0), (10,0,0)]:
        ring = []
        for i in range(24):
            for step, offset in [(0,0), (.19,5), (.52,5), (.72,0)]:
                a = (i + step) * np.pi / 12
                r = radius + tooth * offset
                ring.append([r*np.cos(a), r*np.sin(a), z])
        rings.append(ring)
    triangles = []
    for j, lower in enumerate(rings):
        upper = rings[(j + 1) % len(rings)]
        for i in range(len(lower)):
            if (j == 1 and 60 <= i <= 64) or (j == 3 and 9 <= i <= 13):
                continue
            k = (i+1) % len(lower)
            a,b,c,d = lower[i], lower[k], upper[k], upper[i]
            triangles.extend([[a,b,c],[a,c,d]])
    return np.array(triangles)


if __name__ == "__main__":
    if Path("demo-gear.stl").exists():
        raise SystemExit("Move the existing demo-gear.stl first.")
    save(Path("demo-gear.stl"), demo())
