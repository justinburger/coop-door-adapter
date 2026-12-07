"""Check that every puck can go in and slide down its keyhole, wherever the door's hole row is.

    ../.venv/bin/python check_fit.py

For each of the 6 keyholes, in the front-plate piece that holds it, and for:
  * every hole-row height from y_est - ROW_TOL to y_est + ROW_TOL, in 1 mm steps;
  * the puck 0.5 mm left, centred, or 0.5 mm right (all the side play the channel allows);
  * a gap of 2.5, 3.0, 3.5, 4.0 or 4.5 mm between the puck and the back of the door;
it builds the space the puck and its screw sweep through when the door is pressed flat with its
bottom edge at the notches (Y = SLIDE) and then slid down onto the shelf, and measures how much
of that space the plastic occupies. Every case must come out at zero. Writes out/fit_check.json.
"""
import json
from pathlib import Path

import numpy as np

import adapter as A
from params import *

OUT = Path(__file__).resolve().parent / "out"
SCREW_D = 3.0
GAPS = (2.5, 3.0, 3.5, 4.0, 4.5)


def swept(xc, y_row, g):
    """Puck and screw: pushed in at y_row + SLIDE, then slid down to y_row."""
    r = PUCK_D / 2
    z_top, z_bot = -g, -g - PUCK_H
    push = A.cyl(xc, y_row + SLIDE, z_bot, 5.0, PUCK_D)                                     # door pressed flat
    slide = A.prism(A.stadium_cs(xc, PUCK_D, y_row - r, y_row + SLIDE + r), z_bot, z_top)    # puck sliding down
    shank = A.prism(A.stadium_cs(xc, SCREW_D, y_row - SCREW_D / 2, y_row + SLIDE + SCREW_D / 2), z_top - 0.01, 0.5)
    return push + slide + shank


def main():
    asm, _ = A.build()
    holder = {0: lambda sx: asm["front_bottom"], 2: lambda sx: asm["front_top"],
              1: lambda sx: asm["front_leg_left" if sx < 0 else "front_leg_right"]}
    worst, cases, rows = 0.0, 0, []
    for row, y_est in enumerate(ROW_Y_EST):
        for sx in (-1, 1):
            piece = holder[row](sx)
            row_worst = 0.0
            for y_row in np.arange(y_est - ROW_TOL, y_est + ROW_TOL + 1e-9, 1.0):
                for dx in (-0.5, 0.0, 0.5):
                    for g in GAPS:
                        v = float((piece ^ swept(sx * HOLE_X + dx, float(y_row), g)).volume())
                        row_worst = max(row_worst, v)
                        cases += 1
            rows.append({"row": ["bottom", "middle", "top"][row], "side": "left" if sx < 0 else "right",
                         "accepts_row_height_mm": [round(y_est - ROW_TOL, 1), round(y_est + ROW_TOL, 1)],
                         "largest_interference_mm3": round(row_worst, 4)})
            worst = max(worst, row_worst)
    result = {"cases": cases, "largest_interference_mm3": round(worst, 4), "pass": worst < 1e-3, "keyholes": rows}
    OUT.mkdir(exist_ok=True)
    (OUT / "fit_check.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    if not result["pass"]:
        raise SystemExit("a puck hits the plastic: see out/fit_check.json")


if __name__ == "__main__":
    main()
