# Coop Door Adapter

A 3D-printed ASA adapter that mounts a Run-Chicken automatic door (T50 / Eternal / Eternal+) on a run whose walls are 1/2 x 1 in welded wire.

The adapter clamps the mesh between a 13 mm front plate and a 6 mm back frame with 12 M3 screws in heat-set inserts. The door hangs on six keyhole slots in the front plate, so the door's mounting holes only need to be known to within 17 mm up or down. Loosen six screws and the door lifts off.

The door's solar panel has a mount of its own, built the same way: [coop-solar-mount](https://github.com/justinburger/coop-solar-mount).

<p align="center">
  <img src="docs/img/assembled.png" width="420" alt="The adapter on the welded wire with the door outline fitted">
  <img src="docs/img/exploded.png" width="420" alt="Exploded view: back frame, cut mesh, front plate and shelf, door">
</p>

> [!NOTE]
> **Status on 6 December 2026: designed and sliced. So far only the fit test (plate 1) has been printed.** The door's hole rows were estimated from photos, which is why the door hangs on keyholes. The models pass every check under [What was checked](#what-was-checked). Print the fit test first.

## At a glance

| | |
|---|---|
| **Made for** | The Run-Chicken T50 / Eternal / Eternal+ door frame: 238.8 x 350.5 mm, 6 mounting holes in two columns 223.8 mm apart. Mesh: 1/2 x 1 in welded wire, about 3.5 mm thick where the wires cross |
| **Size** | 244 x 361 mm. Front plate 13 mm thick, back frame 6 mm |
| **Door mounting** | 6 keyhole T-slots. Each one takes its hole row anywhere in a 34 mm band and allows 0.5 mm of play to either side |
| **Mesh clamp** | 12 M3 x 12 screws from the back frame, each through the middle of a mesh opening, into heat-set inserts in the front plate |
| **Printing** | ASA, no supports, 5 plates in one Bambu Studio project for the P2S: fit test 1 h 11 min and 25 g, front bottom and legs 5 h 14 min and 119 g, front top with shelf and pucks 4 h 52 min and 104 g, back lower 2 h 32 min and 57 g, back upper 2 h 58 min and 68 g. That is 16 h 46 min and 373 g in all. The front plate prints in 4 pieces and the back frame in 2 |
| **Hardware** | 20 M3 x 5.7 heat-set inserts, 20 M3 x 12 socket-head screws, 6 M3 washers |

## How it works

- **The mesh clamp.** Cut a doorway 17 openings wide by 11 tall out of the mesh. The front plate goes on the door side and the back frame on the other side. The 12 clamp screws pass from the back frame through mesh openings into heat-set inserts in the back of the front plate, so the cut wire ends are trapped between the plates. A rim on the back frame fills the mesh gap under the doorway, so the sill is closed.
- **The door keyholes.** An M3 screw goes through each of the door's 6 holes into a round puck that carries a heat-set insert. Press the door against the plate so the pucks drop into the 6 entry pockets, slide it 48 mm down onto the shelf, and tighten the screws. Each slot's lip is clamped between its puck and the door.

<p align="center">
  <img src="docs/img/section.png" width="820" alt="Section through a keyhole column: the channel behind the lip, a puck in each channel, the joints marked">
</p>

### Why keyholes instead of fixed inserts for the door

Measured from the tape photos (in `reference/photos/`) with perspective correction:

| Item | Value |
|---|---|
| Door frame width | 238.6–239.5 mm (spec 9.4 in = 238.8 mm) |
| Hole columns, centre to centre | 223.6–224.0 mm |
| Hole-row heights above the door's bottom edge | 27–30, 145–158 and 261–286 mm, depending on the method |
| Mesh pitch | 1/2 in across, 1 in up |

The photos fix the hole rows only to within several millimetres. Fixed inserts would need about 0.5 mm, because the door's holes are about 4 mm and the screws are M3. So each keyhole takes its row anywhere in a band:

| Row | Accepted height above the door's bottom edge |
|---|---|
| Bottom | 11.5–45.5 mm |
| Middle | 130–164 mm |
| Top | 256.5–290.5 mm |

## The parts

<p align="center">
  <img src="docs/img/front.png" width="360" alt="The front plate from the door side: bottom U, two legs, top U, shelf">
  <img src="docs/img/joint.png" width="300" alt="Close-up of a joint: the tongue on the bottom U and the recess in the end of a leg">
</p>

| Part | Print | What it does |
|---|---|---|
| **Front bottom** | 1 | Bottom of the front plate: the two bottom keyholes, 4 clamp inserts, the 2 shelf inserts, and a tongue up into each leg |
| **Front leg L, R** | 1 each | The side bars: one middle keyhole and 2 clamp inserts each. A recess at each end takes a tongue |
| **Front top** | 1 | Top of the front plate: the two top keyholes, 4 clamp inserts, and a tongue down into each leg |
| **Back lower, back upper** | 1 each | The back frame, with counterbored holes for the 12 clamp screws. The lower piece carries the sill rim |
| **Shelf** | 1 | Bar under the doorway that the door's bottom edge rests on |
| **Puck** | 6, plus 2 spare | Round T-nut with an insert, one per door screw |
| **Test coupon** | 1 | A short length of real front plate for the fit test |

**Why six pieces.** No piece can be both 244 mm wide and deeper than about 225 mm on the P2S plate, because the printer keeps a strip at the back of the plate clear for nozzle clumping detection. The front plate's doorway leaves only the two side bars between its bottom and top, so it comes apart naturally as a bottom U, two legs and a top U. The joints sit 101.5 and 247.5 mm above the door's bottom edge, where each leg keeps two of the clamp screws, so every front piece is screwed to the mesh. The back frame is cut at 170 mm, between the front joints, so each back piece bridges a front joint. The tongues keep the door face flush across the joints.

The legs are labelled L and R as seen from the door side. Swapped, a keyhole moves 0.3 mm sideways, which the slot absorbs.

## What you need

- About 373 g of ASA for all five plates as sliced, so a 1 kg spool is enough. The slicer's figure for each plate is in `print/plates.json`.
- 20 M3 x 5.7 mm heat-set inserts plus 2 spare (Ruthex RX-M3x5.7 or the CNC Kitchen standard size): 12 clamp, 2 shelf, 6 pucks. The holes are 4.0 mm.
- 20 M3 x 12 socket-head screws (DIN 912, stainless): 12 clamp, 6 door, 2 shelf.
- 6 M3 flat washers (DIN 125), under the door screws.
- A soldering iron with an insert tip, wire cutters and a 2.5 mm hex key.

Screw lengths, checked:

- **Clamp:** 5.1–6.6 mm into the insert for mesh 3.0–4.5 mm thick at the crossings.
- **Door:** 7–8 mm into the puck for a door frame 1–2 mm thick. The tip stays inside the channel.

## Print it

Everything is in one Bambu Studio project, [`print/coop_door_adapter.3mf`](print/coop_door_adapter.3mf), with a named plate for each job. Open it, choose your ASA spool, pick a plate, press **Slice plate** and then **Print plate**. The project is written by `print/make_plates.py`, which needs Bambu Studio on the Mac (see [Rebuild from source](#rebuild-from-source)).

| Plate | Name in the file | What is on it | Time | ASA |
|---|---|---|---|---|
| 1 | Fit test | The test coupon and 2 pucks. **Print first** | 1 h 11 min | 25 g |
| 2 | Front plate: bottom and legs | Front bottom, front legs L and R | 5 h 14 min | 119 g |
| 3 | Front plate: top, shelf, pucks | Front top, shelf, 6 pucks | 4 h 52 min | 104 g |
| 4 | Back frame: lower | Back lower | 2 h 32 min | 57 g |
| 5 | Back frame: upper | Back upper | 2 h 58 min | 68 g |

<p align="center">
  <img src="docs/img/plates.png" width="820" alt="The five plates as sliced: the first layer and brim of each, the clumping-detection strip and the detection-tower corner">
</p>

The project is set up for a **Bambu Lab P2S** with a 0.4 mm nozzle, the stock 0.20 mm Standard profile and Generic ASA on the textured PEI plate, with these changes:

| Setting | Value | Why |
|---|---|---|
| Wall generator | Arachne | |
| Wall loops | 4 | 1.8 mm of solid wall around every insert hole, slot and keyhole channel |
| Top and bottom layers | 5 | The keyhole lips are the first 2.4 mm on the bed, so they print almost solid |
| Infill | 30% gyroid | Firmer backing under the faces that bear on the mesh wires |
| Brim | 5 mm, outside edges only | Holds the corners of the big flat ASA parts down. The pucks use the automatic brim, which gives them none |
| Supports | Off | Every part is drawn to print without them |
| Nozzle clumping detection | On | Bambu Studio recommends it for ASA |
| Temperatures | Nozzle 260 C, bed 100 C | The Generic ASA profile, with the bed raised from its 90 C to the 100 C of Bambu's own ASA profile for this printer. The 244 mm parts reach the edges of the plate, where it is coolest |

**On a P2S,** every part sits near the front of the plate, clear of the strip at the back that the printer probes for nozzle clumps and of the back-left corner where it prints the detection tower. Bambu Studio refuses a plate when a part's outline reaches the strip. As sliced, nothing printed on plates 1 to 5, brim included, comes nearer the strip than 75.3, 40.6, 72.2, 45.6 and 49.4 mm. The 244 mm parts leave about 1 mm between their brim and the edge of the plate.

**On another printer,** use the STLs in [`cad/out/`](cad/out/). Each one is already turned to its print orientation and sitting on the bed:

| File | Prints on |
|---|---|
| `front_bottom`, `front_leg_left`, `front_leg_right`, `front_top`, `test_coupon` | The door face. The lips, slots and channels print without supports |
| `back_lower`, `back_upper` | The outer face, with the sill rim facing up |
| `shelf` | The face that sits against the front plate |
| `puck` | Either end |

Close the printer's door, keep the part cooling low, and let the chamber warm up for about 10 minutes before the big plates: large flat ASA parts lift at the corners when started cold. Each big piece has its name and an UP arrow cut into the face that is up on the bed.

## The fit test

Plate 1 checks the two fits that decide whether the adapter works:

1. Melt an insert into the coupon and into a puck.
2. The puck must drop into the pocket and slide freely to the bottom of the slot.
3. With an M3 x 12 through a scrap of 1 mm sheet into the puck, the screw must pull the puck tight against the lip.

If the puck is tight, raise `CHAN_W` and `ENTRY_W` by 0.2–0.4 mm. If the inserts are loose or tight, change `INSERT_D`. Then rebuild and re-slice.

## Put it together

1. **Inserts** (iron set for ASA, about 240–260 C; press square, finish flush):
   - 12 in the flat back faces of the front pieces: 4 in the bottom, 2 in each leg, 4 in the top.
   - 2 in the front face of the bottom piece, below the doorway, for the shelf.
   - 1 in each puck. The end the insert went into faces the door.
2. **Pick the spot, then cut the mesh.**
   - The door's sliding panel rises up to 12 in (305 mm) above the door's top edge. With the adapter's 361 mm height, that is about 666 mm of clear travel above the adapter's bottom edge.
   - The run's lower mesh panel measured about 27 in (686 mm) between the bottom and middle rails. If the frame tubes stand proud of the mesh on the door side, mount the adapter at the very bottom of that panel, or the middle rail will stop the sliding panel. Where the mesh is flush on the door side, this limit does not apply.
   - The doorway sill sits 39 mm above the adapter's bottom edge.
   - Cut out a block 17 openings wide by 11 openings tall, cutting flush against the wires that stay. File off the burrs.
3. **Back frame** on the side opposite the door: the lower piece with its sill rim inside the cut-out, resting on the bottom wire, and the upper piece butted on top of it. Centre the doorway side to side, about 6 mm from the wires each side. Tape or clamp them in place.
4. **Front plate** on the door side: the bottom piece first, then the legs dropped onto its tongues, then the top piece with its tongues down into the legs.
5. **Clamp.** Start all 12 M3 x 12 screws from the back frame, then tighten them once the front face is flush across the joints.
   - Each screw lands in the middle of a mesh opening. If one hits a wire, nudge or snip that wire.
   - Tighten snug, so the ASA bites the wires. Do not crush.
6. **Shelf.** 2 x M3 x 12 into the inserts under the doorway.
7. **Door.**
   1. Take the drive unit off first (4 screws), as the door's manual says.
   2. Put a washer on each M3 x 12, pass it through a door hole and thread a puck on, insert end first. Leave a 3–4 mm gap between the puck and the back of the door frame. Under 2.5 mm the puck cannot slide under the lip; over 4.5 mm it hits the bottom of the channel.
   3. Hold the door with its bottom edge at the small notches in the plate's side edges, 48 mm above the shelf.
   4. Press the door flat so the 6 pucks drop into their pockets, and slide it down onto the shelf.
   5. Tighten the 6 screws snug. Check that the panel slides freely, then refit the drive unit.
   6. Keep 12 in of clear travel above the door for the sliding panel, as the manual asks.

To take the door off, loosen the 6 screws 2 turns, lift it 48 mm and pull it away.

## What was checked

The scripts are in `cad/` and `print/`, and anyone can rerun them. Of the five plates, only the fit test has been printed so far.

| Check | Script | Result |
|---|---|---|
| Every part is one closed, valid solid | `cad/build.py` | All 9 |
| The pieces do not overlap and make up the whole plate | `cad/build.py` | 0 mm³ of overlap anywhere. The back pieces are exactly the back frame. The front pieces are the front plate less 156.5 mm³, which is the 0.2 mm fit clearance around the four tongues |
| The joints leave enough plastic | `cad/build.py` | At least 2.0 mm between a joint and a keyhole, and 1.0 mm between a recess floor and the end of an insert hole |
| Every puck goes in and slides down | `cad/check_fit.py` | 3,150 cases: 6 keyholes, 35 row heights, 3 sideways positions, 5 puck gaps. 0 mm³ of interference. Cases outside the stated limits do collide, so the check can fail |
| The plates clear the P2S strip, the tower corner and the plate edges | `print/make_plates.py --check` | Outlines 45.1 mm or more from the strip, every brim on the plate and off the tower corner |
| The project slices with clumping detection on | `print/make_plates.py` | Bambu Studio 2.9.2 slices all five plates with no warning and no supports. Printed lines stay 40.6 mm or more from the strip |

## Change the design

Every dimension lives in [`cad/params.py`](cad/params.py), with a comment on each. Change a number, rebuild, and every part follows. The ones most likely to matter:

| Name | Value | What it sets |
|---|---|---|
| `ROW_Y_EST` | 28.5, 147, 273.5 | The three hole-row heights above the door's bottom edge. Measure your door and set exact values; `ROW_TOL` can then drop to about 5 |
| `ROW_TOL` | 17 | How far each hole row may be from its estimate |
| `HOLE_X` | 111.9 | Half the centre-to-centre spacing of the door's hole columns |
| `INSERT_D` | 4.0 | Insert hole size |
| `CHAN_W`, `ENTRY_W` | 11.0, 11.2 | Keyhole clearances |
| `MESH_GAP` | 3.5 | Mesh thickness at the crossings |
| `WIN_*` | | Doorway size and position |
| `J1`, `J2`, `BACK_SPLIT` | 101.5, 247.5, 170 | Where the plates are cut. `build.py` reports the walls these leave |

After a change, run `build.py` and `check_fit.py`, then `make_plates.py --check`, then slice.

## Rebuild from source

The models are written in Python with [manifold3d](https://github.com/elalish/manifold). Everything here was run with Python 3.13, and again with 3.11, which rebuilt the same STLs byte for byte.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Then, from `cad/`:

```bash
../.venv/bin/python build.py        # every part: STL in out/, sizes and checks in out/report.json
../.venv/bin/python check_fit.py    # the puck paths, out/fit_check.json
../.venv/bin/python render.py       # the pictures in out/
```

And from `print/`, to slice (needs [Bambu Studio](https://bambulab.com/en/download/studio) installed):

```bash
python3 make_plates.py --check           # the layout check alone, no Bambu Studio needed
python3 make_plates.py                   # writes coop_door_adapter.3mf and plates.json
../.venv/bin/python plate_layout.py      # draws each plate's first layer (--plan draws the plan before slicing)
```

`make_plates.py` is the same pipeline as the [PoE extender rain box](https://github.com/justinburger/poe-extender-rain-box)'s: it drives Bambu Studio's command line (written against Bambu Studio 2.9 on macOS; `APP` and `PRESETS` at the top of the file point at the app), places every part at a fixed position and turn, slices with clumping detection on, and records the changed settings in the project file so the app does not reset them to the stock profile. It runs on the system `python3`, with no packages.

### What is where

```
cad/
  params.py          every dimension, commented
  adapter.py         the parts, modelled in their installed position
  build.py           builds, checks and exports the parts
  check_fit.py       puck paths through every keyhole
  render.py          pictures (raster.py draws them)
  out/               STL for each part, report.json, fit_check.json (render.py writes its pictures here too)
print/
  make_plates.py     lays out, checks and slices the five plates into one project
  plate_layout.py    first-layer drawing of each plate
  coop_door_adapter.3mf   the print project
  plates.json        the slicer's times and weights
docs/img/            the pictures in this README
reference/photos/    the photos the door and mesh were measured from
```

## License

[MIT](LICENSE).
