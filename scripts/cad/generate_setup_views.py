"""Views of the speedrun chassis for the setup drawing (scripts/generate_setup_drawing.py).

The views are projected from the assembly STEP file with hidden line removal, as in the assembly drawing. They show
the parts of the assembly picture (generate_speedrun_assembly.picture_parts) and the battery. Not in the views:
* the velcro straps of the battery (they cover the label of the battery in the plan view),
* the spur gear (the setup drawing draws the spur gear, the motor pinion and the motor from the setup sheet),
* the wheels (not modelled; the setup drawing draws them with the toe and camber of the setup sheet).

The motor and the ESC are not part of the CAD model. The views contain them as simplified bodies, so that they hide
the parts below them:
* motor: cylinder of the motor size of the latest setup sheet (for example 3660: diameter 36 mm, length 60 mm), from
  the face of the motor mount toward End A; axis at the height of the axis of the spur gear and at the centre
  distance of the spur gear and the pinion of the latest setup sheet (48 dp). After a change of the motor size in a
  setup sheet, run this script again.
* ESC (Hobbywing QuicRun WP 10BL120 G2, 52.8 x 39.8 x 38.2 mm with the fan shroud): crosswise behind the motor on the
  right side, at the position of the electronics picture of the dual motor study
  (cad/studies/dual_motor/generate_dual_motor_electronics.py: "as on the car").

Views (all coordinates in mm in the frame of the chassis plate: x to the right side of the car, y toward End A
(front), z up from the bottom face of the chassis plate):
* side: from the left side of the car, points (y, z)
* plan: from above, points (y, x)
* front: from End A, parts in the half of End A (centre of the bounding box in front of the middle between the axles)
  and the chassis plate, points (x, z)
* rear: from End B, parts in the half of End B and the chassis plate, points (x, z)

The setup drawing needs only the Python standard library and PyYAML (GitHub workflow), so the views are written to a
JSON file: cad/assembly/speedrun_chassis_T410R_setup_views.json, together with the reference values of the model
(wheel centres, wheel radius, axle heights, positions of the components named in the setup sheet).

Usage (from the root directory of the repository, after generate_speedrun_assembly.py):
    python scripts/cad/generate_setup_views.py

Requires the packages cadquery, numpy and pyyaml.
"""
import json
import os
import sys

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_assembly_drawing as G  # noqa: E402
import technical_drawing as TD  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import generate_setup_drawing as SD  # noqa: E402

OUT = f"{G.FOLDER}/{G.STEM}_setup_views.json"
TOLERANCE = 0.05            # mm: simplification of the polylines (0.025 mm on the sheet of the setup drawing, 1:2)
MIN_LENGTH = 0.3            # mm: shorter polylines are left out
NOT_IN_VIEWS = ("velcro_straps", "spur_gear")
BATTERY = "battery_"
GEAR_PITCH_DP = 48
PLATE_TOP = 2.0
ESC = (52.8, 39.8, 38.2)    # Hobbywing QuicRun WP 10BL120 G2: length (x), width (y), height (z), manufacturer data
ESC_X0, ESC_Y0 = 9.5, 129.4  # inner end beside the top brace, face toward the motor (dual motor electronics picture)
FAN = 36.0, 8.2             # fan shroud on the top of the ESC: square side, height

# View: direction toward the viewer, paper x axis, and the map from the paper coordinates (u, v) to the stored
# coordinates of the frame of the chassis plate
VIEWS = {
    "side": ((-1, 0, 0), (0, -1, 0), lambda u, v: (-u, v)),     # (y, z)
    "plan": ((0, 0, 1), (0, -1, 0), lambda u, v: (-u, v)),      # (y, x)
    "front": ((0, 1, 0), (-1, 0, 0), lambda u, v: (-u, v)),     # (x, z)
    "rear": ((0, -1, 0), (1, 0, 0), lambda u, v: (u, v)),       # (x, z)
}


def simplify(points, tol=TOLERANCE):
    """Ramer-Douglas-Peucker simplification of a polyline (array n x 2)."""
    if len(points) < 3:
        return points
    keep = np.zeros(len(points), bool)
    keep[[0, -1]] = True
    stack = [(0, len(points) - 1)]
    while stack:
        i, j = stack.pop()
        a, b = points[i], points[j]
        seg = b - a
        n = np.hypot(*seg)
        inner = points[i + 1:j]
        if not len(inner):
            continue
        if n < 1e-9:
            d = np.hypot(*(inner - a).T)
        else:
            d = np.abs(seg[0] * (inner[:, 1] - a[1]) - seg[1] * (inner[:, 0] - a[0])) / n
        k = int(np.argmax(d))
        if d[k] > tol:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return points[keep]


def view_lines(shapes, name):
    """Visible lines of a view as lists of [a, b] points, simplified and rounded to 0.01 mm."""
    d, xdir, to_frame = VIEWS[name]
    vis, _ = TD.hlr(cq.Compound.makeCompound(shapes), G.View(d, xdir, (0, 0), scale=1.0))
    out = []
    for line in vis:
        q = np.array([to_frame(u, v) for u, v in line], float)
        if np.hypot(*np.diff(q, axis=0).T).sum() < MIN_LENGTH:
            continue
        q = simplify(q)
        out.append([[round(float(a), 2), round(float(b), 2)] for a, b in q])
    return out


def box(parts, prefix):
    """Bounding box of the parts whose names start with prefix (a name ending in "$" must match exactly):
    [xmin, ymin, zmin, xmax, ymax, zmax]."""
    b = np.array([G.bbox(s) for n, s in parts
                  if (n == prefix[:-1] if prefix.endswith("$") else n.startswith(prefix))])
    if not len(b):
        raise SystemExit(f"no part {prefix}")
    return [round(float(v), 2) for v in np.concatenate([b[:, :3].min(axis=0), b[:, 3:].max(axis=0)])]


def setup_motor():
    """Motor size and gear centre distance of the latest setup sheet: (type, diameter, length, centre distance)."""
    setup = SD.load_setup_sheets()[-1]
    drive, elec = "drivetrain", "electronics_and_control"
    kind = str(setup.value(elec, "motor_type") or "3660").strip()
    diameter, length = float(kind[:2]), float(kind[2:])
    pinion, spur = setup.number_value(drive, "pinion_gear_t"), setup.number_value(drive, "spur_gear_t")
    return kind, diameter, length, (pinion + spur) / 2 / GEAR_PITCH_DP * 25.4, setup.path.name


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    solid = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).edges("|Z").fillet(r)
    return solid.translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)).val()


def main():
    raw = G.read_named_solids(G.STEP)
    picture = G.picture_parts(raw)
    v = G.model_values(picture)
    parts = [(n, s) for n, s in picture + [(n, s) for n, s in raw if n.startswith(BATTERY)]
             if not n.startswith(NOT_IN_VIEWS)]
    kind, diameter, length, centre_distance, sheet = setup_motor()
    gear = box(raw, "spur_gear")
    axis_z = (gear[2] + gear[5]) / 2
    face = box(raw, "motor_mount")[4]
    motor = cq.Solid.makeCylinder(diameter / 2, length, cq.Vector(centre_distance, face, axis_z), cq.Vector(0, 1, 0))
    lx, wy, hz = ESC
    body = rounded_box(ESC_X0, ESC_X0 + lx, ESC_Y0, ESC_Y0 + wy, PLATE_TOP, PLATE_TOP + hz - FAN[1], 2.0)
    xc, yc = ESC_X0 + lx / 2, ESC_Y0 + wy / 2
    fan = rounded_box(xc - FAN[0] / 2, xc + FAN[0] / 2, yc - FAN[0] / 2, yc + FAN[0] / 2, PLATE_TOP + hz - FAN[1],
                      PLATE_TOP + hz, 3.0)
    parts += [("motor (simplified)", motor), ("ESC (simplified)", body), ("ESC fan shroud (simplified)", fan)]
    front_y = float(np.mean([v["W"]["A"][s][1] for s in G.SIDES]))
    rear_y = float(np.mean([v["W"]["B"][s][1] for s in G.SIDES]))
    middle = (front_y + rear_y) / 2

    def half(end):
        keep = []
        for n, s in parts:
            b = G.bbox(s)
            centre = (b[1] + b[4]) / 2
            if n.startswith("chassis_plate") or (centre >= middle if end == "A" else centre < middle):
                keep.append(s)
        return keep

    shapes = {"side": [s for _, s in parts], "plan": [s for _, s in parts], "front": half("A"), "rear": half("B")}
    views = {}
    for name in VIEWS:
        views[name] = view_lines(shapes[name], name)
        points = sum(len(q) for q in views[name])
        print(f"{name}: {len(shapes[name])} parts, {len(views[name])} lines, {points} points")

    wheels = {}
    for e, end in (("A", "front"), ("B", "rear")):
        w = v["W"][e]
        wheels[end] = {"y": round(float((w["right"][1] + w["left"][1]) / 2), 2),
                       "z": round(float((w["right"][2] + w["left"][2]) / 2), 2),
                       "x": round(float((w["right"][0] - w["left"][0]) / 2), 2),
                       "hub_face_x": round(float((v["H"][e]["right"][0] - v["H"][e]["left"][0]) / 2), 2)}
    k = v["K"]["left"]
    model = {
        "wheel_r": v["wheel_r"],
        "wheels": wheels,
        "wheelbase": round(float(v["wheelbase"]), 2),
        "ride_height": {"front": round(float(v["ride"]["A"]), 2), "rear": round(float(v["ride"]["B"]), 2)},
        "plate": box(raw, "chassis_plate"),
        "kingpin_left": {"y": round(float(k[1]), 2), "z": round(float(k[2]), 2)},
        "caster": round(float(v["caster"]), 2),
        # spur gear of the rear pinion shaft: axis (x = 0, z), plane of the gear (y)
        "gear": {"axis_z": round(axis_z, 2), "y": [gear[1], gear[4]]},
        "motor": {"type": kind, "setup_sheet": sheet, "axis_x": round(centre_distance, 2), "axis_z": round(axis_z, 2),
                  "y": [face, round(face + length, 2)], "diameter": diameter},
        "esc": [ESC_X0, ESC_Y0, PLATE_TOP, ESC_X0 + lx, ESC_Y0 + wy, PLATE_TOP + hz],
        "boxes": {key: box(raw, prefix) for key, prefix in (
            ("battery", BATTERY), ("battery_tray", "speedrun_battery_tray"), ("servo", "running_gear_servo$"),
            ("spool", "spool_End_A"), ("diff", "diff_case_End_B"), ("sway_bar_front", "running_gear_sway_bar_1.4_End_A"),
            ("sway_bar_rear", "running_gear_sway_bar_1.4_End_B"), ("top_brace", "speedrun_top_brace"),
            ("splitter", "speedrun_front_splitter_plate"), ("shock_tower_front", "speedrun_front_shock_tower"),
            ("shock_tower_rear", "speedrun_rear_shock_tower"), ("bulkhead_front", "upper_bulkhead_End_A"),
            ("bulkhead_rear", "upper_bulkhead_End_B"), ("centre_driveshaft", "centre_driveshaft"))},
    }
    data = {"description": __doc__.split("\n\n")[0],
            "source": G.STEP, "generated_by": "scripts/cad/generate_setup_views.py",
            "frame": "mm; x to the right side of the car, y toward End A (front), z up from the bottom face of the "
                     "chassis plate",
            "model": model, "views": views}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB); wheelbase {model['wheelbase']}, wheels {wheels}, "
          f"ride height {model['ride_height']}")


if __name__ == "__main__":
    main()
