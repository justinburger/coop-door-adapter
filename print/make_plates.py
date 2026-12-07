"""Lay out and slice every print for the Bambu Lab P2S into ONE Bambu Studio project.

    python3 make_plates.py            # check the layout, then slice: writes coop_door_adapter.3mf
    python3 make_plates.py --check    # only check the layout (no Bambu Studio needed)

Reads the print-oriented STLs in ../cad/out/ and writes coop_door_adapter.3mf here: one project
with a named plate per print job (see PLATES). Open it in Bambu Studio, pick a plate, and press
Slice plate, then Print plate. It also writes a preview picture of each plate and plates.json
with the slicer's own time and filament figures.

Printer, process and filament are Bambu Studio's built-in presets, flattened into settings/ so
the command line can load them, with the few changes listed in COMMON. APP and PRESETS below are
where Bambu Studio lives on macOS; change them for another system.

Layout. Every part has a fixed place: its centre on its plate in millimetres and its turn in
degrees. The P2S keeps the strip PROBE at the back of the plate for nozzle clumping detection,
which Bambu Studio recommends for ASA. With it on, the app refuses a plate when a part's outline
(a rubber band stretched around it) reaches the strip, and prints a small detection tower in the
back left corner (TOWER). Before slicing, check_layout() makes that same rubber-band check from
the STLs, and also keeps every part and its brim on the bed, off the tower and off each other.
Slicing then runs with clumping detection on, so Bambu Studio makes its own check as well, and
plates.json records how near each plate's printed lines come to the strip.

Settings. Bambu Studio only takes a setting from a project file when the file lists it as
changed from the stock preset; anything not listed is silently reset to stock when the project
is opened, and the command line leaves that list empty. stamp_project() fills it in after
slicing. Without it the app would re-slice with 2 classic walls, 15% grid infill and clumping
detection off. A setting that only some parts need (the pucks use the automatic brim) is stored
on those parts, which the app keeps. The one filament change (FILAMENT_CHANGES: the bed at 100 C,
as in Bambu's own ASA preset for this printer, where the generic ASA preset says 90) is listed
the same way.
"""
import json
import math
import re
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STL = ROOT.parent / "cad" / "out"
APP = "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"
PRESETS = "/Applications/BambuStudio.app/Contents/Resources/profiles/BBL"
DATADIR = Path(sys.argv[sys.argv.index("--datadir") + 1]) if "--datadir" in sys.argv else ROOT / ".bbl-data"

PROJECT = "coop_door_adapter"
MACHINE = "Bambu Lab P2S 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL P2S"
FILAMENT = "Generic ASA @BBL P2S"       # swap for "Bambu ASA @BBL P2S 0.4 nozzle" if that is the spool

# changes from the stock 0.20 mm profile
COMMON = {
    "wall_generator": "arachne",
    "wall_loops": "4",                  # 1.8 mm of solid wall around every insert hole, slot and keyhole channel
    "top_shell_layers": "5",
    "bottom_shell_layers": "5",         # the keyhole lips are the first 2.4 mm on the bed: this makes them solid
    "sparse_infill_density": "30%",     # firmer backing under the faces that bear on the mesh wires
    "sparse_infill_pattern": "gyroid",
    "enable_support": "0",
    "brim_type": "outer_only",          # big flat ASA parts: a 5 mm brim on the outside edges holds the corners down
    "brim_width": "5",
    "brim_object_gap": "0.1",
    "curr_bed_type": "Textured PEI Plate",
    "enable_wrapping_detection": "1",   # nozzle clumping detection, as Bambu Studio recommends for ASA
}

# changes from the stock Generic ASA filament preset: bed at 100 C on every plate type, the figure in
# "Bambu ASA @BBL P2S 0.4 nozzle" (Generic ASA says 90). The 244 mm parts reach within 6 mm of the plate
# edges, where the bed is coolest; a warmer bed holds them better and warms the closed chamber.
FILAMENT_CHANGES = {k: ["100"] for k in (
    "textured_plate_temp", "textured_plate_temp_initial_layer", "hot_plate_temp", "hot_plate_temp_initial_layer",
    "eng_plate_temp", "eng_plate_temp_initial_layer")}

BED = 256.0
PLATE_STEP = BED * 1.2                  # Bambu Studio lays plates out in a grid, this far apart
PROBE = (153.0, 235.0, 216.0, 256.0)    # clumping-detection strip on the P2S plate: x0, y0, x1, y1 (wrapping_exclude_area)
TOWER = (15.0, 220.0, 50.0, 256.0)      # where the detection tower goes: wipe_tower_x/y 15/220, up to 35 mm wide
MIN_PROBE_GAP = 10.0                    # keep each part's outline at least this far from the strip
BRIM = 5.0                              # brim_width; parts on the automatic brim are allowed AUTO_BRIM_EST
AUTO_BRIM_EST = 3.0

# The pucks are too small for the wide brim.
AUTO_BRIM = {"brim_type": "auto_brim"}

# One entry per plate, in the order to print them: (plate name, parts).
# A part is (name, x, y, turn) or (name, x, y, turn, settings for that part only).
# Every part is placed near the front of the plate: the strip and the tower are both at the back.
PLATES = [
    # print first: one real keyhole and one clamp-insert hole, and two pucks to try in it
    ("Fit test", [
        ("test_coupon", 100, 110, 0), ("puck", 145, 95, 0, AUTO_BRIM), ("puck", 145, 125, 0, AUTO_BRIM)]),
    ("Front plate: bottom and legs", [
        ("front_bottom", 128, 65.25, 0), ("front_leg_left", 128, 147, 90), ("front_leg_right", 128, 180, 90)]),
    ("Front plate: top, shelf, pucks", [
        ("front_top", 128, 60.25, 0), ("shelf", 128, 132, 0)]
        + [("puck", 83 + 18 * i, 158, 0, AUTO_BRIM) for i in range(6)]),
    ("Back frame: lower", [
        ("back_lower", 128, 96.5, 0)]),
    ("Back frame: upper", [
        ("back_upper", 128, 96, 0)]),
]


# --- layout check (plain Python: runs before Bambu Studio is involved) ----------------------
def stl_points(path):
    """Distinct (x, y) of the vertices of a binary STL."""
    data = Path(path).read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + 50 * n:
        raise SystemExit(f"{path.name}: not a binary STL")
    pts = set()
    for i in range(n):
        v = struct.unpack_from("<12f", data, 84 + 50 * i)
        for k in (3, 6, 9):
            pts.add((round(v[k], 4), round(v[k + 1], 4)))
    return list(pts)


def hull(points):
    """Convex hull, counter-clockwise (monotone chain)."""
    p = sorted(set(points))
    if len(p) < 3:
        return p

    def half(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (q[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(q)
        return out
    lo, hi = half(p), half(reversed(p))
    return lo[:-1] + hi[:-1]


def _seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay or 1e-12)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def _overlap(P, Q):
    """Separating-axis test for two convex polygons."""
    for poly in (P, Q):
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = a[1] - b[1], b[0] - a[0]
            p = [nx * x + ny * y for x, y in P]
            q = [nx * x + ny * y for x, y in Q]
            if max(p) < min(q) or max(q) < min(p):
                return False
    return True


def gap(P, Q):
    """Shortest distance between two convex polygons (0 if they touch or overlap)."""
    if _overlap(P, Q):
        return 0.0
    d = min(_seg_dist(p, Q[i], Q[(i + 1) % len(Q)]) for p in P for i in range(len(Q)))
    return min(d, min(_seg_dist(q, P[i], P[(i + 1) % len(P)]) for q in Q for i in range(len(P))))


def rect(r):
    return [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]


def footprints():
    """Each plate's parts as placed: (name, outline on the plate, brim width) per part."""
    cache, plates = {}, []
    for _, parts in PLATES:
        placed = []
        for part in parts:
            name, x, y, turn, *more = part
            if name not in cache:
                h = hull(stl_points(STL / f"{name}.stl"))
                xs, ys = [p[0] for p in h], [p[1] for p in h]
                cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2      # Bambu Studio turns a part about its box centre
                cache[name] = [(px - cx, py - cy) for px, py in h]
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            outline = [(x + c * px - s * py, y + s * px + c * py) for px, py in cache[name]]
            brim = AUTO_BRIM_EST if more and more[0].get("brim_type") == "auto_brim" else BRIM
            placed.append((name, outline, brim))
        plates.append(placed)
    return plates


def check_layout():
    """Every outline clear of the strip, every brim on the bed and off the tower and the other parts."""
    report, problems = [], []
    for pi, placed in enumerate(footprints()):
        name = PLATES[pi][0]
        probe = min(gap(o, rect(PROBE)) for _, o, _ in placed)
        tower = min(gap(o, rect(TOWER)) - b for _, o, b in placed)
        edge = min(min(min(x, BED - x, y, BED - y) for x, y in o) - b for _, o, b in placed)
        between = min((gap(o1, o2) - b1 - b2 for i, (_, o1, b1) in enumerate(placed)
                       for (_, o2, b2) in placed[i + 1:]), default=None)
        row = {"plate": pi + 1, "name": name, "outline_to_strip_mm": round(probe, 1),
               "brim_to_tower_area_mm": round(tower, 1), "brim_to_bed_edge_mm": round(edge, 1),
               "brim_to_brim_mm": None if between is None else round(between, 1)}
        report.append(row)
        if probe < MIN_PROBE_GAP:
            problems.append(f"plate {pi + 1} ({name}): a part is {probe:.1f} mm from the clumping-detection strip")
        if tower < 0:
            problems.append(f"plate {pi + 1} ({name}): a part or its brim reaches the detection-tower corner")
        if edge < 0:
            problems.append(f"plate {pi + 1} ({name}): a brim runs off the plate")
        if between is not None and between < 1.0:
            problems.append(f"plate {pi + 1} ({name}): two parts' brims are {between:.1f} mm apart")
    return report, problems


# --- slicing -------------------------------------------------------------------------------
def flatten(kind, name):
    """Resolve a built-in preset's 'inherits' and 'include' chain into one standalone dict."""
    d = json.load(open(f"{PRESETS}/{kind}/{name}.json"))
    out = flatten(kind, d["inherits"]) if d.get("inherits") else {}
    for inc in d.get("include", []):
        t = json.load(open(f"{PRESETS}/{kind}/{inc}.json"))
        out.update({k: v for k, v in t.items() if k not in ("name", "instantiation")})
    out.update({k: v for k, v in d.items() if k != "include"})
    return out


def write_settings():
    sdir = ROOT / "settings"
    sdir.mkdir(exist_ok=True)
    files = {}
    for kind, name, over in (("machine", MACHINE, {}), ("process", PROCESS, COMMON), ("filament", FILAMENT, FILAMENT_CHANGES)):
        d = flatten(kind, name)
        d.update(over)
        d["inherits"] = ""
        d["from"] = "system"
        files[kind] = sdir / f"{kind}.json"
        files[kind].write_text(json.dumps(d, indent=1))
    return files


def studio(args):
    r = subprocess.run([APP, "--datadir", str(DATADIR), "--debug", "2", "--orient", "0"] + [str(a) for a in args],
                       capture_output=True, text=True, timeout=3000)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def plate_origin(index, count):
    """Where Bambu Studio puts plate `index` (from 0) of `count`: a grid, filled row by row."""
    root = math.sqrt(count)
    cols = round(root) + 1 if root > round(root) else round(root)
    return (index % cols) * PLATE_STEP, -(index // cols) * PLATE_STEP


def place_parts(src, dst):
    """Copy a project file, giving it one plate per PLATES entry and putting every part in its place."""
    with zipfile.ZipFile(src) as z:
        files = {n: z.read(n) for n in z.namelist()}
    cfg = files["Metadata/model_settings.config"].decode()
    names = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"', cfg))
    slots = {}
    for pi, (_, parts) in enumerate(PLATES):
        for part in parts:
            slots.setdefault(f"{part[0]}.stl", []).append((pi,) + tuple(part[1:]))
    plate_of, extra = {}, {}

    def move(m):
        oid = m.group(2)
        pi, x, y, turn, *more = slots[names[oid]].pop(0)
        plate_of[oid] = pi
        if more:
            extra[oid] = more[0]
        ox, oy = plate_origin(pi, len(PLATES))
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        z0 = m.group(3).split()[-1]
        return f'{m.group(1)}{c:.9g} {s:.9g} 0 {-s:.9g} {c:.9g} 0 0 0 1 {x + ox:.6g} {y + oy:.6g} {z0}{m.group(4)}'
    model, n = re.subn(r'(<item objectid="(\d+)"[^>]*transform=")([^"]*)(")', move, files["3D/3dmodel.model"].decode())
    if any(slots.values()) or n != sum(len(p) for _, p in PLATES):
        raise SystemExit(f"placed {n} parts; unplaced: { {k: len(v) for k, v in slots.items() if v} }")
    files["3D/3dmodel.model"] = model.encode()

    # settings that belong to single parts
    for oid, settings in extra.items():
        lines = "".join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in settings.items())
        cfg, n = re.subn(rf'(  <object id="{oid}">\n    <metadata key="name" value="[^"]*"/>\n)', lambda m: m.group(1) + lines, cfg)
        assert n == 1, oid

    # one plate block per plate, each listing its own parts
    inst = {m.group(1): m.group(0) for m in re.finditer(
        r'    <model_instance>\s*<metadata key="object_id" value="(\d+)"/>.*?</model_instance>\n', cfg, re.S)}
    blocks = re.findall(r"  <plate>.*?  </plate>\n", cfg, re.S)
    bare = re.sub(r"    <model_instance>.*?</model_instance>\n", "", blocks[0], flags=re.S)
    new = ""
    for pi, (name, _) in enumerate(PLATES):
        blk = re.sub(r'(key="plater_id" value=")\d+', rf"\g<1>{pi + 1}", bare)
        blk = re.sub(r'(key="plater_name" value=")[^"]*', lambda m: m.group(1) + name, blk)
        blk = re.sub(r"_1\.(png|gcode)", rf"_{pi + 1}.\1", blk)
        mine = "".join(inst[o] for o in names if plate_of[o] == pi)
        new += blk.replace("  </plate>\n", mine + "  </plate>\n")
    first = cfg.index(blocks[0])
    for blk in blocks:
        cfg = cfg.replace(blk, "")
    files["Metadata/model_settings.config"] = (cfg[:first] + new + cfg[first:]).encode()
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            # leave out the preview pictures of the automatic layout: Bambu Studio keeps a picture it is
            # given and only draws the missing ones, so the first plates would show the wrong parts
            if not re.fullmatch(r"Metadata/.*\.png", name):
                z.writestr(name, data)


def probe_gap(gcode):
    """How near anything printed on a plate (brim and the detection tower included) comes to the probe strip, mm."""
    x = y = None
    best = 1e9
    started = False
    for ln in gcode.splitlines():
        if ln.startswith("; Z_HEIGHT"):
            started = True
        elif started and ln.startswith(("G1 ", "G2 ", "G3 ")):
            mx, my, me = (re.search(rf"{c}(-?[\d.]+)", ln) for c in "XYE")
            nx = float(mx.group(1)) if mx else x
            ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and nx is not None and ny is not None:
                dx = max(PROBE[0] - nx, 0, nx - PROBE[2])
                dy = max(PROBE[1] - ny, 0, ny - PROBE[3])
                best = min(best, (dx * dx + dy * dy) ** 0.5)
            x, y = nx, ny
    return round(best, 1)


NOT_PRESET = {"curr_bed_type"}          # belongs to the plate, not to the process preset

# Lines Bambu Studio logs as errors on every clean slice: the stock P2S end G-code selects "no tool",
# and the concentric-fill pass reports its own bookkeeping. Neither changes the output.
BENIGN = ("Invalid T command (T65535)", "ZFiller: encounter idx from clip")


def stamp_project(path):
    """Mark the changed process and filament settings as changed, and make sure every plate carries its name."""
    stock = flatten("process", PROCESS)
    keys = sorted(k for k, v in COMMON.items() if k not in NOT_PRESET and stock.get(k) != v)
    stock_filament = flatten("filament", FILAMENT)
    filament_keys = sorted(k for k, v in FILAMENT_CHANGES.items() if stock_filament.get(k) != v)
    with zipfile.ZipFile(path) as z:
        files = [(i, z.read(i.filename)) for i in z.infolist()]
    tmp = Path(path).with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in files:
            if info.filename == "Metadata/project_settings.config":
                ps = json.loads(data)
                diff = ps.get("different_settings_to_system") or ["", "", ""]
                diff[0] = ";".join(keys)          # first entry is the process; then one per filament; last the printer
                for i in range(1, len(diff) - 1):
                    diff[i] = ";".join(filament_keys)
                ps["different_settings_to_system"] = diff
                data = json.dumps(ps, indent=4).encode()
            elif info.filename == "Metadata/model_settings.config":
                cfg = data.decode()
                for pi, (name, _) in enumerate(PLATES):
                    cfg = re.sub(rf'(key="plater_id" value="{pi + 1}"/>\s*<metadata key="plater_name" value=")[^"]*',
                                 lambda m: m.group(1) + name, cfg)
                data = cfg.encode()
            z.writestr(info.filename, data)
    tmp.replace(path)
    return keys + filament_keys


def build():
    layout, problems = check_layout()
    if problems:
        raise SystemExit("layout check failed:\n  " + "\n  ".join(problems))
    f = write_settings()
    out = ROOT / f"{PROJECT}.3mf"
    DATADIR.mkdir(parents=True, exist_ok=True)
    # 1. let Bambu Studio build a project from the STLs (clumping detection off, so its own arrange cannot fail);
    # 2. give it our plates and put every part in its place; 3. slice that layout with detection on
    arrange = DATADIR / "arrange_process.json"
    arrange.write_text(json.dumps({**json.loads(f["process"].read_text()), "enable_wrapping_detection": "0"}))
    rough, laid = DATADIR / f"{PROJECT}_rough.3mf", DATADIR / f"{PROJECT}_laid.3mf"
    for tmp in (rough, laid):
        tmp.unlink(missing_ok=True)
    stls = [STL / f"{part[0]}.stl" for _, parts in PLATES for part in parts]
    code, log = studio(["--arrange", "1", "--load-settings", f"{f['machine']};{arrange}", "--load-filaments", f["filament"],
                        "--export-3mf", rough] + stls)
    if not rough.exists():
        raise SystemExit("\n".join(log[-15:]))
    place_parts(rough, laid)
    sliced = DATADIR / f"{PROJECT}_sliced.3mf"
    sliced.unlink(missing_ok=True)
    code, log = studio(["--arrange", "0", "--load-settings", f"{f['machine']};{f['process']}", "--load-filaments", f["filament"],
                        "--slice", "0", "--export-3mf", sliced, laid])
    if "--keep" not in sys.argv:
        for tmp in (rough, laid, arrange):
            tmp.unlink(missing_ok=True)
    notes = [ln for ln in log if re.search(r"error|conflict|floating|collision|outside|fail|unprintable|empty layer|too close", ln, re.I)
             and not any(b in ln for b in BENIGN)]
    info = {"project": PROJECT, "exit": code, "file": None, "notes": notes[-12:], "layout_check": layout}
    if code == 0 and sliced.exists():
        info["changed_from_stock"] = stamp_project(sliced)
        sliced.replace(out)                      # only a clean slice replaces the project file
        info["file"] = out.name
        with zipfile.ZipFile(out) as z:
            names = z.namelist()
            cfg = z.read("Metadata/slice_info.config").decode()
            info["plates"] = []
            for blk in re.findall(r"<plate>(.*?)</plate>", cfg, re.S):
                i = int(re.search(r'key="index" value="(\d+)"', blk).group(1))
                sec = re.search(r'key="prediction" value="(\d+)"', blk)
                grams = re.search(r'key="weight" value="([\d.]+)"', blk)
                sup = re.search(r'key="support_used" value="(\w+)"', blk)
                info["plates"].append({
                    "plate": i,
                    "name": PLATES[i - 1][0],
                    "hours": round(int(sec.group(1)) / 3600, 2) if sec else None,
                    "grams": float(grams.group(1)) if grams else None,
                    "support_used": sup.group(1) if sup else None,
                    "objects": sorted(re.findall(r'<object [^>]*name="([^"]+)"', blk)),
                    "expected": sorted(f"{p[0]}.stl" for p in PLATES[i - 1][1]),
                    "probe_strip_gap_mm": probe_gap(z.read(f"Metadata/plate_{i}.gcode").decode(errors="ignore")),
                })
            for n in names:
                if re.fullmatch(r"Metadata/(plate|top)_\d+\.png", n):
                    (ROOT / f"{PROJECT}_{Path(n).name}").write_bytes(z.read(n))
        info["plates_as_planned"] = len(info["plates"]) == len(PLATES) and all(p["objects"] == p["expected"] for p in info["plates"])
    return info


if __name__ == "__main__":
    if "--check" in sys.argv:
        layout, problems = check_layout()
        print(json.dumps({"layout_check": layout, "problems": problems}, indent=1))
        sys.exit(1 if problems else 0)
    result = build()
    print(json.dumps(result, indent=1))
    (ROOT / "plates.json").write_text(json.dumps(result, indent=1))
