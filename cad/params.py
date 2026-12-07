"""Every dimension of the Run-Chicken door adapter, in millimetres.

Assembly coordinates, used everywhere in cad/:
  X right as seen from the door side, Y up, Z toward the door.
  Y = 0 is the bottom edge of the door (the top of the shelf); X = 0 is the door's centreline.
  The front plate fills Z = -FRONT_T .. 0, with the door against its front face at Z = 0.
"""

# --- The door: Run-Chicken T50 / Eternal / Eternal+ ---------------------------------------
# Width and height from the spec sheet (9.4 x 13.8 in). The hole-column spacing was measured
# from the tape photos: 223.6-224.0 mm centre to centre.
DOOR_W, DOOR_H = 238.8, 350.5
HOLE_X = 111.9                      # half the hole-column spacing
OPEN_W = 203.2                      # 8 in walk-through opening
ROW_Y_EST = (28.5, 147.0, 273.5)    # hole-row heights above the door's bottom edge, estimated from photos
ROW_TOL = 17.0                      # each keyhole accepts its row anywhere within +/- this

# --- The mesh: 1/2 in x 1 in welded wire ---------------------------------------------------
MESH_PX, MESH_PY = 12.7, 25.4       # pitch across (X) and up (Y)
MESH_GAP = 3.5                      # thickness of the mesh where the wires cross

# --- Plates --------------------------------------------------------------------------------
HALF_W = 122.0                      # plates are 244 mm wide: a 256 mm bed with a 5 mm brim each side
Y_BOT, Y_TOP = -11.0, 350.0
CORNER_R = 6.0
FRONT_T, BACK_T = 13.0, 6.0
WIN_HALF_W, WIN_Y0, WIN_Y1, WIN_R = 102.1, 28.0, 292.0, 4.0   # the doorway window through both plates

# Where the plates are cut so every piece fits the P2S bed clear of its clumping-detection strip.
# The front plate is cut at J1 and J2: a bottom U, two side legs, a top U. Each leg carries one
# middle keyhole and the two side clamp screws, so every piece is screwed to the mesh. The back
# frame is cut at BACK_SPLIT, between the front cuts, so each back piece bridges a front joint.
J1, J2 = 101.5, 247.5
BACK_SPLIT = 170.0

# --- Keyhole T-slots for the door ----------------------------------------------------------
PUCK_D, PUCK_H, PUCK_CHAMFER = 10.0, 6.2, 0.6
LIP_T, SLOT_W = 2.4, 5.0            # lip in front of the channel, and the screw slot through it
CHAN_W, CHAN_Z0 = 11.0, -11.0       # channel behind the lip: 11 wide, from Z = -11 to Z = -LIP_T
ENTRY_W = 11.2                      # entry pocket, open to the front face
CLEAR, MARGIN = 1.0, 4.0
SLIDE = 2 * ROW_TOL + PUCK_D + MARGIN   # how far the door drops after the pucks go in (48)

# --- Fasteners -----------------------------------------------------------------------------
INSERT_D = 4.0                      # hole for an M3 x 5.7 heat-set insert (insert OD about 4.6)
CLAMP_DEPTH = 8.0                   # blind depth of the clamp-insert holes, from the back face
CLEAR_D, CBORE_D, CBORE_DEPTH = 3.4, 6.6, 3.6
# 12 clamp screws, each in the middle of a mesh opening: X on the 12.7 grid, Y on 8 + 25.4 k
BOLTS = [(sx * x, y) for (x, y) in [(25.4, 8.0), (76.2, 8.0), (114.3, 109.6),
                                     (114.3, 236.6), (25.4, 312.8), (76.2, 312.8)]
         for sx in (-1, 1)]

# --- Shelf the door's bottom edge rests on -------------------------------------------------
SHELF_HALF_L, SHELF_H, SHELF_D = 75.0, 9.0, 7.0
SHELF_SCREW_X, SHELF_SCREW_Y = 60.0, -4.5

# --- Sill rim on the back frame (fills the mesh gap under the doorway) ---------------------
RIM_W, RIM_H = 4.0, 2.4

# --- Front-plate joints: a tongue on each U enters a recess in the end of a leg -------------
TONGUE_X0, TONGUE_X1, TONGUE_LEN, TONGUE_T, FIT = 104.5, 119.5, 6.0, 4.0, 0.2
