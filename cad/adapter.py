"""The adapter's parts, modelled in their installed position (see params.py for the coordinates).

  BACK FRAME (6 mm, 2 pieces)  |  mesh  |  FRONT PLATE (13 mm, 4 pieces)  |  door

* 12 clamp screws go from the back frame, through mesh openings, into heat-set inserts in the
  back of the front plate.
* The door hangs on 6 keyhole T-slots. An M3 screw through each door hole threads into a round
  puck with an insert; the pucks drop into the entry pockets, the door slides down onto the shelf
  and the screws are tightened, clamping the slot lips. Each puck can sit anywhere within
  +/-ROW_TOL of its estimated height, so the door's hole rows do not need to be known exactly.

build() returns the pieces in their installed position and turned to their print orientation.
"""
import numpy as np
import manifold3d as m3d
from manifold3d import Manifold, CrossSection, JoinType

from params import *

m3d.set_circular_segments(64)


# --- helpers -------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect_cs(x0, x1, y0, y1, r):
    cs = CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])
    return cs.offset(-r, JoinType.Miter).offset(r, JoinType.Round) if r > 0 else cs


def prism(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def cyl(x, y, z0, z1, d):
    return Manifold.cylinder(z1 - z0, d / 2).translate([x, y, z0])


def stadium_cs(xc, w, y0, y1):
    """Upright slot of width w from y0 to y1, round ends included."""
    r = w / 2
    return rrect_cs(xc - r, xc + r, y0, y1, r - 1e-3)


def wedge_yz(x0, x1, pts_yz):
    """Prism along X of a polygon given in the (Y, Z) plane."""
    pts = [(float(p[0]), float(p[1])) for p in pts_yz]
    area = 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]                                  # CrossSection wants counter-clockwise outlines
    m = Manifold.extrude(CrossSection([pts]), x1 - x0)
    return m.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))   # (u,v,w) -> (X=w+x0, Y=u, Z=v)


def text_cs(s, x, y, size):
    """Outline of a text string, centred on (x, y)."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    cs = CrossSection([p for p in tp.to_polygons() if len(p) >= 3], m3d.FillRule.EvenOdd)
    bx0, by0, bx1, by1 = cs.bounds()
    return cs.translate([x - (bx0 + bx1) / 2, y - (by0 + by1) / 2])


def keyhole_ranges(y_est):
    """(bottom of the lipped channel, top of the channel = bottom of the entry pocket, top of the pocket)"""
    r = PUCK_D / 2
    ch0 = y_est - ROW_TOL - r - CLEAR
    ch1 = ch0 + SLIDE
    en1 = ch1 + 2 * ROW_TOL + PUCK_D + 2 * CLEAR
    return ch0, ch1, en1


def keyhole_cuts(xc, ch0, ch1, en1):
    return [
        # channel behind the lip, the full keyhole length so the puck drops straight down
        prism(rrect_cs(xc - CHAN_W / 2, xc + CHAN_W / 2, ch0, en1, 1.0), CHAN_Z0, -LIP_T),
        # screw slot through the lip
        prism(stadium_cs(xc, SLOT_W, ch0 + 1.0, ch1 + 3.0), -LIP_T - 0.5, 0.5),
        # entry pocket, open to the front face
        prism(stadium_cs(xc, ENTRY_W, ch1, en1), CHAN_Z0, 0.5),
        # ramp on the back of the lip's top end, so a puck slides under it
        wedge_yz(xc - CHAN_W / 2, xc + CHAN_W / 2,
                 [(ch1 + 0.01, -LIP_T - 0.01), (ch1 + 0.01, -0.8), (ch1 - 2.0, -LIP_T - 0.01)]),
    ]


# --- front plate ---------------------------------------------------------------------------
def front_plate_full():
    plate = prism(rrect_cs(-HALF_W, HALF_W, Y_BOT, Y_TOP, CORNER_R), -FRONT_T, 0)
    plate -= prism(rrect_cs(-WIN_HALF_W, WIN_HALF_W, WIN_Y0, WIN_Y1, WIN_R), -FRONT_T - 1, 1)
    cuts = []
    for sx in (-1, 1):
        xc = sx * HOLE_X
        for y_est in ROW_Y_EST:
            ch0, ch1, en1 = keyhole_ranges(y_est)
            cuts += keyhole_cuts(xc, ch0, ch1, en1)
            cuts.append(cyl(xc, ch0 + 2.5, -FRONT_T - 0.5, CHAN_Z0 + 0.5, 3.0))     # drain, out the back
    for (x, y) in BOLTS:                                                            # clamp inserts, back face
        cuts.append(cyl(x, y, -FRONT_T - 0.5, -FRONT_T + CLAMP_DEPTH, INSERT_D))
    for sx in (-1, 1):                                                              # shelf inserts, front face
        cuts.append(cyl(sx * SHELF_SCREW_X, SHELF_SCREW_Y, -9.5, 0.5, INSERT_D))
    plate -= Manifold.batch_boolean(cuts, m3d.OpType.Add)
    for sx in (-1, 1):   # notches on the side edges: hold the door's bottom edge here when hooking it on
        plate -= box(sx * HALF_W - 1.2, sx * HALF_W + 1.2, SLIDE - 0.6, SLIDE + 0.6, -FRONT_T - 1, 1)
    return plate


def split_front(plate):
    """Bottom U (below J1), left and right legs (J1..J2), top U (above J2).

    Each U carries a tongue at the front face of each side bar; it enters a recess in the end of
    the leg, so the door face stays flush and the pieces line up.
    """
    bottom = plate ^ box(-200, 200, -100, J1, -50, 50)
    top = plate ^ box(-200, 200, J2, 500, -50, 50)
    legs = {-1: plate ^ box(-200, 0, J1, J2, -50, 50), 1: plate ^ box(0, 200, J1, J2, -50, 50)}
    for sx in (-1, 1):
        x0, x1 = sorted((sx * TONGUE_X0, sx * TONGUE_X1))
        bottom += box(x0 + FIT, x1 - FIT, J1 - 0.5, J1 + TONGUE_LEN, -TONGUE_T + FIT, 0)
        top += box(x0 + FIT, x1 - FIT, J2 - TONGUE_LEN, J2 + 0.5, -TONGUE_T + FIT, 0)
        legs[sx] -= box(x0, x1, J1 - 1, J1 + TONGUE_LEN + FIT, -TONGUE_T, 1)
        legs[sx] -= box(x0, x1, J2 - TONGUE_LEN - FIT, J2 + 1, -TONGUE_T, 1)
    return dict(front_bottom=bottom, front_leg_left=legs[-1], front_leg_right=legs[1], front_top=top)


# --- back frame ----------------------------------------------------------------------------
BACK_Z1 = -FRONT_T - MESH_GAP           # face against the mesh
BACK_Z0 = BACK_Z1 - BACK_T              # outer face


def back_frame_full():
    fr = prism(rrect_cs(-HALF_W, HALF_W, Y_BOT, Y_TOP, CORNER_R), BACK_Z0, BACK_Z1)
    fr -= prism(rrect_cs(-WIN_HALF_W, WIN_HALF_W, WIN_Y0, WIN_Y1, WIN_R), BACK_Z0 - 1, BACK_Z1 + 1)
    fr += box(-WIN_HALF_W, WIN_HALF_W, WIN_Y0 - RIM_W, WIN_Y0, BACK_Z1 - 0.5, BACK_Z1 + RIM_H)   # sill rim
    cuts = []
    for (x, y) in BOLTS:
        cuts.append(cyl(x, y, BACK_Z0 - 1, BACK_Z1 + 1, CLEAR_D))
        cuts.append(cyl(x, y, BACK_Z0 - 1, BACK_Z0 + CBORE_DEPTH, CBORE_D))
    return fr - Manifold.batch_boolean(cuts, m3d.OpType.Add)


def split_back(fr):
    return dict(back_lower=fr ^ box(-200, 200, -100, BACK_SPLIT, -80, 80),
                back_upper=fr ^ box(-200, 200, BACK_SPLIT, 500, -80, 80))


# --- small parts ---------------------------------------------------------------------------
def puck():
    """Round T-nut: a revolved profile, chamfered at both ends, bored for the insert. Prints as modelled."""
    r, c, h, ri = PUCK_D / 2, PUCK_CHAMFER, PUCK_H, INSERT_D / 2
    return Manifold.revolve(CrossSection([[(ri, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (ri, h)]]), 96)


def shelf():
    """Bar under the window that the door's bottom edge rests on. Z = 0 sits on the front plate."""
    s = prism(rrect_cs(-SHELF_HALF_L, SHELF_HALF_L, -SHELF_H, 0, 2.0), 0, SHELF_D)
    s -= wedge_yz(-SHELF_HALF_L - 1, SHELF_HALF_L + 1, [(0.01, SHELF_D + 0.01), (0.01, SHELF_D - 1.5), (-1.5, SHELF_D + 0.01)])
    for sx in (-1, 1):
        s -= cyl(sx * SHELF_SCREW_X, SHELF_SCREW_Y, -1, SHELF_D + 1, CLEAR_D)
        s -= cyl(sx * SHELF_SCREW_X, SHELF_SCREW_Y, SHELF_D - 3.2, SHELF_D + 1, CBORE_D)
    return s


def test_coupon():
    """A short length of the real front plate: one keyhole and one clamp-insert hole."""
    ch0, ch1, en1 = keyhole_ranges(25.0)
    y1 = en1 + 14.0
    blk = prism(rrect_cs(-17, 17, 0, y1, 3.0), -FRONT_T, 0)
    cuts = keyhole_cuts(0, ch0, ch1, en1) + [cyl(0, y1 - 7.0, -FRONT_T - 0.5, -FRONT_T + CLAMP_DEPTH, INSERT_D)]
    return blk - Manifold.batch_boolean(cuts, m3d.OpType.Add)


# --- print orientation and labels ----------------------------------------------------------
def drop(m):
    """Centre on X and Y, bottom at Z = 0."""
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    return m.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])


def face_down(m):
    """Front-plate pieces print door face down: turn over about Y, (X, Y, Z) -> (-X, Y, -Z)."""
    return drop(m.rotate([0, 180, 0]))


def deboss(m, text, x, y, size=6.5, depth=0.6, z_top=None):
    """Cut text into the top face (print orientation)."""
    z1 = m.bounding_box()[5] if z_top is None else z_top
    return m - prism(text_cs(text, x, y, size), z1 - depth, z1 + 1)


# Label positions in assembly Y, on the face that is up when printing (it faces the mesh in use).
LABELS = {
    "front_bottom": ("FRONT BOTTOM  ^ UP", 19.0),
    "front_leg_left": ("L ^", 118.0),
    "front_leg_right": ("R ^", 118.0),
    "front_top": ("FRONT TOP  ^ UP", 328.0),
    "back_lower": ("BACK LOWER  ^ UP", 19.0),
    "back_upper": ("BACK UPPER  ^ UP", 328.0),
}


def build():
    """(installed pieces, print-oriented pieces), each a dict of name -> Manifold."""
    asm = {**split_front(front_plate_full()), **split_back(back_frame_full()), "shelf": shelf()}
    P = {}
    for name, m in asm.items():
        if name.startswith("front_"):
            p, z_top = face_down(m), None
        elif name.startswith("back_"):
            p, z_top = drop(m), BACK_T          # outer face down; label in the mesh face, not the sill rim
        else:
            continue
        if name in LABELS:
            text, y_asm = LABELS[name]
            p = deboss(p, text, 0, y_asm - (m.bounding_box()[1] + m.bounding_box()[4]) / 2, z_top=z_top)
        P[name] = p
    P["shelf"] = drop(asm["shelf"])
    P["puck"] = puck()
    P["test_coupon"] = face_down(test_coupon())
    return asm, P
