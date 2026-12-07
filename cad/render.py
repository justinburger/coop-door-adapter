"""Pictures of the adapter, written to out/ (numpy z-buffer renders, no OpenGL needed).

    ../.venv/bin/python render.py

  01_front_door_side.png    the four front pieces and the shelf, from the door side
  02_front_mesh_side.png    the same from the mesh side: the clamp-insert holes
  03_back_mesh_side.png     the two back pieces, mesh side, with the sill rim
  04_exploded.png           back frame | cut mesh | front plate and shelf | door
  05_assembled.png          on the mesh, with the door shown translucent
  06_joint.png              where the bottom U meets a leg: the tongue and its recess
  07_section_keyhole.png    section through a keyhole column, pucks at the estimated row heights
"""
from pathlib import Path

import numpy as np
from manifold3d import Manifold
from PIL import Image, ImageDraw, ImageFont

import adapter as A
from params import *
from raster import render

OUT = Path(__file__).resolve().parent / "out"
GREYS = {"front_bottom": "#d7dbdd", "front_leg_left": "#b9c3c9", "front_leg_right": "#b9c3c9", "front_top": "#cdd3d6",
         "back_lower": "#5d6d7e", "back_upper": "#71828f", "shelf": "#f0b429"}
RED, BLK, STEEL = "#c0392b", "#2b2b2b", "#8a9aa5"


def item(m, hexcol, alpha=1.0):
    mm = m.to_mesh()
    h = hexcol.lstrip("#")
    return (np.asarray(mm.vert_properties)[:, :3].astype(float), np.asarray(mm.tri_verts).astype(int),
            tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), alpha)


def mesh_panel(x0=-215, x1=215, y0=-70, y1=430, wire=1.8):
    """The welded wire, registered to the screw grid, with the doorway cut out (17 x 11 openings)."""
    z = -FRONT_T - MESH_GAP / 2
    vx = [x for x in ((k + 0.5) * MESH_PX for k in range(-40, 40)) if x0 <= x <= x1]
    hy = [y for y in (8.0 + MESH_PY / 2 + k * MESH_PY for k in range(-10, 30)) if y0 <= y <= y1]
    cutx, cuty0, cuty1 = 107.95, 20.7, 300.1
    bars = []
    for x in vx:
        for a, b in ([(y0, cuty0), (cuty1, y1)] if abs(x) < cutx - 1e-6 else [(y0, y1)]):
            bars.append(Manifold.cube([wire, b - a, wire]).translate([x - wire / 2, a, z]))
    for y in hy:
        for a, b in ([(x0, -cutx), (cutx, x1)] if cuty0 + 1e-6 < y < cuty1 - 1e-6 else [(x0, x1)]):
            bars.append(Manifold.cube([b - a, wire, wire]).translate([a, y - wire / 2, z - wire]))
    return Manifold.batch_boolean(bars, A.m3d.OpType.Add)


def door_model():
    door = (Manifold.cube([DOOR_W, DOOR_H, 1.2]).translate([-DOOR_W / 2, 0, 0.0])
            - Manifold.cube([OPEN_W, 254.0, 4]).translate([-OPEN_W / 2, WIN_Y0, -1]))
    housing = Manifold.cube([DOOR_W - 4, 66, 33]).translate([-DOOR_W / 2 + 2, 284, 1.2])
    return door, housing


def label(img, text, size=34):
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        f = ImageFont.load_default()
    d.text((24, 18), text, fill=(30, 30, 30), font=f)
    return img


def section(asm):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path as MPath
    x = HOLE_X + 3.8                                     # through the lip, beside the screw slot
    T = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0]], float)   # (X, Y, Z) -> (-Z, Y, X), then cut at X = x
    fig, axs = plt.subplots(1, 3, figsize=(15, 9))
    views = [(0, 110, "Bottom keyhole and joint J1"), (115, 230, "Middle keyhole (leg)"), (235, 352, "Joint J2 and top keyhole")]
    for ax, (ylo, yhi, title) in zip(axs, views):
        for name in ("front_bottom", "front_leg_right", "front_top", "back_lower", "back_upper"):
            polys = asm[name].transform(T).slice(x).to_polygons()
            if not polys:
                continue
            verts, codes = [], []
            for poly in polys:
                p = np.array(poly)
                p = np.c_[-p[:, 0], p[:, 1]]
                verts += list(p) + [p[0]]
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(p) - 1) + [MPath.CLOSEPOLY]
            ax.add_patch(PathPatch(MPath(verts, codes), fc=GREYS[name], ec="k", lw=0.6))
        ax.add_patch(Rectangle((0, -12), 1.2, 400, fc=RED, alpha=0.6))          # door frame
        for ye in ROW_Y_EST:                                                     # pucks, 3.5 mm behind the door
            ax.add_patch(Rectangle((-3.5 - PUCK_H, ye - PUCK_D / 2), PUCK_H, PUCK_D, fc="#f0b429", ec="k"))
            ax.plot([1.7, -3.5 - PUCK_H + 0.3], [ye, ye], color="k", lw=3)       # M3 screw
        ax.add_patch(Rectangle((-FRONT_T - MESH_GAP, -12), MESH_GAP, 400, fc="none", ec="#888", ls="--"))
        for j in (J1, J2, BACK_SPLIT):
            ax.axhline(j, color="#2471a3", lw=0.6, ls=":")
        ax.set_xlim(-25, 6)
        ax.set_ylim(ylo, yhi)
        ax.set_aspect("equal")
        ax.set_title(title)
        ax.set_xlabel("Z, mm:  back frame | mesh | front plate | door")
        ax.set_ylabel("Y above the door's bottom edge, mm")
        ax.grid(alpha=0.3)
    fig.suptitle(f"Section at X = {x:.1f} mm (beside the screw slot). Dotted lines: the joints.")
    fig.tight_layout()
    fig.savefig(OUT / "07_section_keyhole.png", dpi=100)


def main():
    OUT.mkdir(exist_ok=True)
    asm, _ = A.build()
    front = ["front_bottom", "front_leg_left", "front_leg_right", "front_top"]
    door, housing = door_model()
    PX = 1300

    im = render([item(asm[k], GREYS[k]) for k in front + ["shelf"]], azim=-24, elev=16, px=PX)
    label(im, "Front plate, door side: bottom U, two legs, top U, shelf").save(OUT / "01_front_door_side.png")

    im = render([item(asm[k], GREYS[k]) for k in front], azim=180 + 24, elev=16, px=PX)
    label(im, "Front plate, mesh side: 12 clamp-insert holes").save(OUT / "02_front_mesh_side.png")

    im = render([item(asm[k], GREYS[k]) for k in ("back_lower", "back_upper")], azim=-24, elev=20, px=PX)
    label(im, "Back frame, mesh side: sill rim at the bottom").save(OUT / "03_back_mesh_side.png")

    ex = 100
    mesh = mesh_panel(x0=-190, x1=190, y0=-50, y1=410)
    items = ([item(asm[k].translate([0, 0, -2 * ex]), GREYS[k]) for k in ("back_lower", "back_upper")]
             + [item(mesh.translate([0, 0, -ex]), STEEL)]
             + [item(asm[k], GREYS[k]) for k in front]
             + [item(asm["shelf"].translate([0, 0, ex * 0.45]), GREYS["shelf"]),
                item(door.translate([0, 0, ex * 1.25]), RED, 0.5), item(housing.translate([0, 0, ex * 1.25]), BLK, 0.5)])
    im = render(items, azim=-62, elev=14, px=1500)
    label(im, "Exploded: back frame | cut mesh | front plate + shelf | door").save(OUT / "04_exploded.png")

    items = ([item(mesh_panel(), STEEL)] + [item(asm[k], GREYS[k]) for k in ("back_lower", "back_upper") + tuple(front) + ("shelf",)]
             + [item(door.translate([0, 0, 0.05]), RED, 0.85), item(housing.translate([0, 0, 0.05]), BLK, 0.9)])
    im = render(items, azim=-32, elev=14, px=1500)
    label(im, "Assembled (door shown translucent)").save(OUT / "05_assembled.png")

    # joint close-up: right side bar of the bottom U, and the right leg lifted 25 mm
    clip = A.box(95, 130, J1 - 40, J1 + 40, -20, 5)
    items = [item(asm["front_bottom"] ^ clip, GREYS["front_bottom"]),
             item((asm["front_leg_right"] ^ A.box(95, 130, J1 - 40, J1 + 45, -20, 5)).translate([0, 25, 0]), GREYS["front_leg_right"])]
    im = render(items, azim=-35, elev=25, px=1000)
    label(im, "Joint J1: tongue on the bottom U, recess in the leg", size=26).save(OUT / "06_joint.png")

    section(asm)
    print("pictures written to", OUT)


if __name__ == "__main__":
    main()
