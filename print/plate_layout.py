"""Draw each plate of coop_door_adapter.3mf with the P2S clumping-detection strip and the corner the
detection tower uses. Needs matplotlib and numpy:

    ../.venv/bin/python plate_layout.py           # what each plate actually prints on its first layer -> plate_layout.png
    ../.venv/bin/python plate_layout.py --plan    # before slicing, from the STLs and PLATES -> plate_plan.png
"""
import math
import re
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

import make_plates as mp

ROOT = Path(__file__).resolve().parent


def first_layer(gcode):
    """Extruding moves of the first layer as ((x0, y0, x1, y1), is_brim)."""
    x = y = None
    layer, feature, started, out = 0, "", False, []
    for ln in gcode.splitlines():
        if ln.startswith("; Z_HEIGHT"):
            started = True
        elif ln.startswith("; CHANGE_LAYER"):
            layer += 1
            if layer > 1:
                break
        elif ln.startswith("; FEATURE:"):
            feature = ln[10:].strip()
        elif started and ln.startswith("G1 "):
            mx, my, me = (re.search(rf"{c}(-?[\d.]+)", ln) for c in "XYE")
            nx = float(mx.group(1)) if mx else x
            ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and None not in (x, y, nx, ny):
                out.append(((x, y, nx, ny), feature == "Brim"))
            x, y = nx, ny
    return out


def section(name, z=0.1):
    """Line segments where the plane at height z cuts a part's STL, in the part's own XY."""
    tri = np.fromfile(mp.STL / f"{name}.stl", dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]),
                      offset=84)["v"].reshape(-1, 3, 3).astype(float)
    d = tri[:, :, 2] - z
    segs = []
    for t, dd in zip(tri, d):
        pts = [t[i] + (t[j] - t[i]) * dd[i] / (dd[i] - dd[j]) for i, j in ((0, 1), (1, 2), (2, 0)) if (dd[i] < 0) != (dd[j] < 0)]
        if len(pts) == 2:
            segs.append((pts[0][:2], pts[1][:2]))
    return segs


def grown(outline, r):
    """A convex outline grown by r all round (the brim), as a convex outline."""
    return mp.hull([(x + r * math.cos(a), y + r * math.sin(a)) for x, y in outline
                    for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)])


def frame(ax, title):
    p, t = mp.PROBE, mp.TOWER
    ax.add_patch(Rectangle((p[0], p[1]), p[2] - p[0], p[3] - p[1], facecolor="none", edgecolor="#c0392b", hatch="////"))
    ax.add_patch(Rectangle((t[0], t[1]), t[2] - t[0], t[3] - t[1], facecolor="none", edgecolor="#e67e22", hatch="\\\\", lw=0.8))
    ax.set_xlim(0, mp.BED)
    ax.set_ylim(0, mp.BED)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)


def axes_grid(n):
    cols = min(3, n)
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(4.6 * cols, 4.9 * rows))
    axes = np.atleast_1d(axes).ravel()
    for ax in axes[n:]:
        ax.axis("off")
    return fig, axes


def plan():
    layout, _ = mp.check_layout()
    fig, axes = axes_grid(len(mp.PLATES))
    cuts = {}
    for i, (ax, placed) in enumerate(zip(axes, mp.footprints())):
        for (name, outline, brim), part in zip(placed, mp.PLATES[i][1]):
            _, x, y, turn, *_ = part
            ax.add_patch(Polygon(grown(outline, brim), closed=True, facecolor="#8ec5d6", edgecolor="none", alpha=0.6))
            if name not in cuts:
                cuts[name] = section(name)
            # same centring and turn as make_plates.footprints()
            hx = [q[0] for q in mp.hull(mp.stl_points(mp.STL / f"{name}.stl"))]
            hy = [q[1] for q in mp.hull(mp.stl_points(mp.STL / f"{name}.stl"))]
            cx, cy = (min(hx) + max(hx)) / 2, (min(hy) + max(hy)) / 2
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            for a, b in cuts[name]:
                pa = (x + c * (a[0] - cx) - s * (a[1] - cy), y + s * (a[0] - cx) + c * (a[1] - cy))
                pb = (x + c * (b[0] - cx) - s * (b[1] - cy), y + s * (b[0] - cx) + c * (b[1] - cy))
                ax.plot([pa[0], pb[0]], [pa[1], pb[1]], color="#3a9d5d", linewidth=0.7)
        row = layout[i]
        frame(ax, f"Plate {i + 1}: {mp.PLATES[i][0]}\noutline {row['outline_to_strip_mm']} mm clear of the strip")
    fig.suptitle(f"{mp.PROJECT}: planned plates before slicing. First-layer outline (green), brim allowance (blue),\n"
                 "clumping-detection strip (red), detection-tower corner (orange)", fontsize=11)
    fig.tight_layout()
    fig.savefig(ROOT / "plate_plan.png", dpi=110)


def sliced():
    with zipfile.ZipFile(ROOT / f"{mp.PROJECT}.3mf") as z:
        fig, axes = axes_grid(len(mp.PLATES))
        for i, (ax, (name, _)) in enumerate(zip(axes, mp.PLATES), 1):
            gcode = z.read(f"Metadata/plate_{i}.gcode").decode(errors="ignore")
            for (x0, y0, x1, y1), brim in first_layer(gcode):
                ax.plot([x0, x1], [y0, y1], color="#8ec5d6" if brim else "#3a9d5d", linewidth=0.6)
            frame(ax, f"Plate {i}: {name}\n{mp.probe_gap(gcode)} mm clear of the strip")
        fig.suptitle(f"{mp.PROJECT}.3mf, first layer (green), brim (blue), clumping-detection strip (red)", fontsize=11)
        fig.tight_layout()
        fig.savefig(ROOT / "plate_layout.png", dpi=110)


if __name__ == "__main__":
    plan() if "--plan" in sys.argv else sliced()
