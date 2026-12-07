"""Build every part, check it, and export the print-oriented STLs.

    ../.venv/bin/python build.py

Writes out/<part>.stl (turned to its print orientation and sitting on the bed, which is what
print/make_plates.py loads) and out/report.json with sizes, volumes and the checks below:

* every part is one closed, valid solid;
* the four front pieces and the two back pieces do not overlap when assembled;
* together they are the whole plate, less only the fit clearance at the joints;
* the joints keep their minimum wall to the keyholes and insert holes.
"""
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

import adapter as A
from params import *

OUT = Path(__file__).resolve().parent / "out"


def to_trimesh(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=True)


def union(ms):
    return Manifold.batch_boolean(list(ms), A.m3d.OpType.Add)


def split_check(full, pieces):
    """Overlap between pieces, and how much of the whole plate the pieces leave out or add."""
    overlap = max((float((a ^ b).volume()) for a, b in combinations(pieces, 2)), default=0.0)
    u = union(pieces)
    return {"largest_overlap_mm3": round(overlap, 3),
            "missing_mm3": round(float((full - u).volume()), 1),
            "extra_mm3": round(float((u - full).volume()), 3)}


def joint_walls():
    """Smallest material left between each joint and its neighbouring features, mm."""
    rows = [A.keyhole_ranges(y) for y in ROW_Y_EST]
    (_, _, en_bot), (ch_mid, _, en_mid), (ch_top, _, _) = rows
    side = [y for (x, y) in BOLTS if x > 0 and 100 < y < 250]           # the two side clamp screws per leg
    return {
        "J1_to_bottom_keyhole": round(J1 - en_bot, 2),
        "leg_recess_to_middle_keyhole_bottom": round(ch_mid - (J1 + TONGUE_LEN + FIT), 2),
        "leg_recess_to_middle_keyhole_top": round((J2 - TONGUE_LEN - FIT) - en_mid, 2),
        "J2_to_top_keyhole": round(ch_top - J2, 2),
        "J1_to_leg_insert_hole": round(min(side) - INSERT_D / 2 - J1, 2),
        "J2_to_leg_insert_hole": round(J2 - (max(side) + INSERT_D / 2), 2),
        "recess_floor_to_insert_hole_bottom_z": round((FRONT_T - CLAMP_DEPTH) - TONGUE_T, 2),
        "back_split_to_nearest_screw": round(min(abs(y - BACK_SPLIT) for (_, y) in BOLTS) - CBORE_D / 2, 2),
    }


def main():
    OUT.mkdir(exist_ok=True)
    asm, P = A.build()
    report = {"parts": {}}
    for name, m in P.items():
        t = to_trimesh(m)
        assert t.is_watertight and t.is_winding_consistent and t.is_volume, f"{name}: not a closed solid"
        assert m.status() == A.m3d.Error.NoError, name
        t.export(OUT / f"{name}.stl")
        x0, y0, z0, x1, y1, z1 = m.bounding_box()
        report["parts"][name] = {"size_mm": [round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1)],
                                 "volume_cm3": round(m.volume() / 1000, 1), "triangles": len(t.faces),
                                 "genus": m.genus()}
    front = [asm[k] for k in ("front_bottom", "front_leg_left", "front_leg_right", "front_top")]
    back = [asm[k] for k in ("back_lower", "back_upper")]
    report["front_split"] = split_check(A.front_plate_full(), front)
    report["back_split"] = split_check(A.back_frame_full(), back)
    # the front and back assemblies must not touch each other or the shelf
    report["front_vs_back_overlap_mm3"] = round(float((union(front) ^ union(back)).volume()), 3)
    report["shelf_vs_front_overlap_mm3"] = round(float((asm["shelf"] ^ union(front)).volume()), 3)
    report["joint_walls_mm"] = joint_walls()

    ok = (report["front_split"]["largest_overlap_mm3"] < 0.01 and report["back_split"]["largest_overlap_mm3"] < 0.01
          and report["front_split"]["extra_mm3"] < 0.01 and report["back_split"]["extra_mm3"] < 0.01
          and report["back_split"]["missing_mm3"] < 0.1
          and report["front_vs_back_overlap_mm3"] < 0.01 and report["shelf_vs_front_overlap_mm3"] < 0.01
          and min(report["joint_walls_mm"].values()) >= 0.9)
    report["all_checks_pass"] = ok
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    if not ok:
        raise SystemExit("a check failed: see out/report.json")


if __name__ == "__main__":
    main()
