"""Quick picture of a binary STL, no viewer needed:  .venv/bin/python models/preview.py
Writes models/preview_<n>.png so the shape can be checked.
"""
import struct
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

path = sys.argv[1] if len(sys.argv) > 1 else "models/bowl_tilted.stl"
out = sys.argv[2] if len(sys.argv) > 2 else "models/preview"

with open(path, "rb") as fh:
    fh.read(80)
    count = struct.unpack("<I", fh.read(4))[0]
    data = np.frombuffer(fh.read(count * 50), dtype=np.uint8).reshape(count, 50)
tris = data[:, 12:48].copy().view("<f4").reshape(count, 3, 3).astype(float)

light = np.array([0.45, -0.55, 0.70])
light /= np.linalg.norm(light)

VIEWS = [(14, -45), (2, -45), (0, 90)]


def render(tris, elev_deg, azim_deg, fname):
    e, a = np.radians(elev_deg), np.radians(azim_deg)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])  # to camera
    right = np.cross([0, 0, 1.0], view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)

    xy = np.stack([tris @ right, tris @ up], axis=2)   # (n, 3, 2) screen coords
    depth = tris @ view
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    facing = n @ view > 0.02                            # cull back faces
    shade = np.clip(n @ light, 0, 1) * 0.7 + 0.28

    order = np.argsort(depth.mean(axis=1))              # far first
    keep = order[facing[order]]
    colors = np.stack(
        [shade[keep] * 0.80, shade[keep] * 0.50, shade[keep] * 0.95, np.ones(len(keep))], axis=1
    )
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.add_collection(PolyCollection(xy[keep], facecolors=colors, edgecolors=colors, linewidths=0.15))
    lo, hi = xy.reshape(-1, 2).min(0), xy.reshape(-1, 2).max(0)
    pad = 0.04 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad)
    ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal")
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(fname, dpi=120)
    plt.close()


for i, (elev, azim) in enumerate(VIEWS):
    render(tris, elev, azim, f"{out}_{i}.png")
print("wrote", ", ".join(f"{out}_{i}.png" for i in range(len(VIEWS))))
