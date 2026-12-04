"""Generate the speedrun front splitter (End A): 2 flat carbon plates.

Speedrun part, designed in this project for the speedruns. The car runs without the front foam bumper: the front
splitter takes its place. Owner (2026-12-04): a closed plate under the whole front of the body, 2D parts for carbon
plates.

* Splitter plate: as thick as the chassis plate and in its plane (bottom face flush with the bottom face of the
  chassis plate). Outer form: the edge of the body (top view photo of the owner with the body on the car) offset
  outward, 10 mm at the front and 4 mm at the sides, around the corners of the body; straight rear edge in front of the
  front tyres, so the plate is closed under the body and no gap shows between the body and the plate. A notch with a
  gap takes the front end of the chassis plate.
* Mounting plate: lies on the top faces of the chassis plate and of the splitter plate and joins them. Holes H34, H35
  and H36 of the chassis plate, the holes of the body posts (positions of the former body post mount) and the holes of
  the joints to the splitter plate.
* Screws: countersunk screws M3 from below with hex nuts M3 on the mounting plate (owner), in the countersinks of the
  chassis plate and of the splitter plate. The screws of the body posts pass through both plates into the posts.

All values with their source: cad/speedrun_parts/front_splitter/front_splitter_parameters.json.

Usage (from the root directory of the repository):
    python scripts/cad/generate_front_splitter.py [--no-check]

Outputs (chassis plate coordinates; directory cad/speedrun_parts/front_splitter):
* front_splitter_plate_geometry.json, front_splitter_plate_end_a.step, .stl and .dxf
* front_splitter_mounting_plate_geometry.json, front_splitter_mounting_plate_end_a.step, .stl and .dxf
  (geometry data, STEP and STL in the position in the car; the DXF files for the order in the frame of the plate,
  lower left corner of the outline at (0, 0), with the extents in the header)
* photos/cad_front_splitter_drawing.png

Checks: overlap of the plates with each other, with the chassis plate and with the screws, clearance to the front
tyres over the steering angle (static ride height and with droop; also the droop up to which the plate stays clear),
overlap with the parts of the assembly at End A (cad/assembly/speedrun_chassis_T410R.step). The option --no-check
skips the tyre check and the assembly check.

Requires the packages cadquery, ezdxf and matplotlib.
"""
import argparse
import json
import math
import os
import sys
import textwrap

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_bulkhead_lower import cyl_z, load_params  # noqa: E402
from generate_solid import plate_solid  # noqa: E402

PARAMS = "cad/speedrun_parts/front_splitter/front_splitter_parameters.json"
PLATE_GEOM = "cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json"
PLATE_STEP = "cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_T410R_speedrun_wide_motor10.step"
ASSEMBLY = "cad/assembly/speedrun_chassis_T410R.step"
OUT = "cad/speedrun_parts/front_splitter"
SPLITTER_STEM = f"{OUT}/front_splitter_plate_end_a"
MOUNT_STEM = f"{OUT}/front_splitter_mounting_plate_end_a"
SPLITTER_GEOM = f"{OUT}/front_splitter_plate_geometry.json"
MOUNT_GEOM = f"{OUT}/front_splitter_mounting_plate_geometry.json"
DRAWING = "photos/cad_front_splitter_drawing.png"
PLATE_T = 2.0
PLATE_END = 325.62                                                             # front end of the chassis plate (y)
OWN_PREFIXES = ("speedrun_front_splitter", "front_splitter", "body_post")    # names of these parts in the assembly


# ------------------------------------------------------------------ helpers
def plate_geometry():
    with open(PLATE_GEOM, encoding="utf-8") as f:
        return json.load(f)


def plate_holes(geom=None):
    geom = geom or plate_geometry()
    return {h["id"]: (h["x"], h["y"]) for h in geom["holes"]}


def hex_z(af, z0, z1, x, y):
    """Hexagon prism along z (across flats af, two flats parallel to x)."""
    rc = af / math.sqrt(3)
    pts = [cq.Vector(x + rc * math.cos(math.radians(a)), y + rc * math.sin(math.radians(a)), z0)
           for a in range(0, 360, 60)]
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon(pts, close=True), [], cq.Vector(0, 0, z1 - z0))


def arc_samples(prim, step=0.5):
    """Points of an arc primitive from the start (end excluded)."""
    c = np.array(prim["center"])
    a0, am, a1 = (math.atan2(q[1] - c[1], q[0] - c[0]) for q in (prim["start"], prim["mid"], prim["end"]))
    ccw = (am - a0) % (2 * math.pi) < (a1 - a0) % (2 * math.pi)
    sweep = (a1 - a0) % (2 * math.pi) if ccw else -((a0 - a1) % (2 * math.pi))
    n = max(2, int(math.ceil(abs(sweep) * prim["r"] / step)))
    return [c + prim["r"] * np.array([math.cos(a0 + sweep * k / n), math.sin(a0 + sweep * k / n)]) for k in range(n)]


def arc_prim(start, end, centre, r):
    """Arc primitive (the shorter arc from start to end around centre)."""
    start, end, centre = (np.asarray(v, float) for v in (start, end, centre))
    m = (start + end) / 2 - centre
    mid = centre + r * m / np.linalg.norm(m)
    return {"type": "arc", "start": start.round(4).tolist(), "mid": mid.round(4).tolist(), "end": end.round(4).tolist(),
            "center": centre.round(4).tolist(), "r": float(r)}


def line_prim(start, end):
    return {"type": "line", "start": np.asarray(start, float).round(4).tolist(),
            "end": np.asarray(end, float).round(4).tolist()}


def filleted_polygon(V, radii):
    """Outline primitives (lines and arcs, counterclockwise) of the polygon V with a fillet of radius radii[i] at
    each vertex, in the format of the geometry data of the chassis plates."""
    V = [np.asarray(v, float) for v in V]
    n = len(V)
    corners = []
    for i in range(n):
        a, b, c = V[i - 1], V[i], V[(i + 1) % n]
        din, dout = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        r = radii[i]
        theta = math.acos(max(-1.0, min(1.0, float(din @ dout))))
        t = r * math.tan(theta / 2)
        left = din[0] * dout[1] - din[1] * dout[0] > 0
        nrm = np.array([-din[1], din[0]]) if left else np.array([din[1], -din[0]])
        t1, t2 = b - din * t, b + dout * t
        centre = t1 + nrm * r
        mid = centre + r * (b - centre) / np.linalg.norm(b - centre) if r > 0 else b
        corners.append((t1, t2, centre, mid, r, t))
    prims = []
    for i in range(n):
        t1, t2, centre, mid, r, t = corners[i]
        nxt = corners[(i + 1) % n]
        if t + nxt[5] > np.linalg.norm(V[(i + 1) % n] - V[i]) + 1e-9:
            raise ValueError(f"radii at the vertices {i} and {(i + 1) % n} of the outline do not fit on the edge")
        if r > 0:
            prims.append({"type": "arc", "start": t1.round(4).tolist(), "mid": mid.round(4).tolist(),
                          "end": t2.round(4).tolist(), "center": centre.round(4).tolist(), "r": float(r)})
        prims.append({"type": "line", "start": t2.round(4).tolist(), "end": nxt[0].round(4).tolist()})
    return prims


def prim_points(prims, step=0.5):
    """Points along an outline of lines and arcs (for drawings and checks)."""
    pts = []
    for prim in prims:
        pts += [np.array(prim["start"], float)] if prim["type"] == "line" else arc_samples(prim, step)
    return np.array(pts)


def dense_points(prims, step=0.2):
    """Points every step along an outline of lines and arcs (closed)."""
    P = prim_points(prims, step)
    P = np.vstack([P, P[:1]])
    out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


def full_polygon(half):
    """Vertices and radii of a symmetric polygon (counterclockwise) from its right half: (x, y, radius) from the rear
    to the front; a vertex with x = 0 lies on the centre line and is used once."""
    right = [tuple(v) for v in half if v[0] > 0]
    centre = [tuple(v) for v in half if v[0] == 0]
    seq = right + centre + [(-x, y, r) for x, y, r in reversed(right)]
    return [(x, y) for x, y, _ in seq], [r for _, _, r in seq]


# ------------------------------------------------------------------ outlines and holes
def notch_prims(p, geom=None):
    """Notch of the splitter plate around the front end of the chassis plate: the contour of the plate offset outward
    by the gap notch[0], from the rear edge of the splitter plate on the left side to the rear edge on the right side,
    with the corner radius notch[1] at both ends. Returns (primitives, x of the ends on the rear edge)."""
    geom = geom or plate_geometry()
    gap, rc = p["notch"]
    y0 = p["rear_y"]
    nose = [pr for pr in geom["outline"] if min(pr["start"][1], pr["end"][1]) > y0 - 30.0
            and max(abs(pr["start"][0]), abs(pr["end"][0])) < 25.0]
    first, last = nose[0], nose[-1]
    assert first["type"] == "line" and abs(first["start"][0] - first["end"][0]) < 1e-6 and first["start"][0] > 0, \
        "front end of the chassis plate: the contour does not start with the right side edge"
    assert last["type"] == "line" and abs(last["start"][0] - last["end"][0]) < 1e-6, "front end of the chassis plate"
    out = []
    for pr in nose:                                           # counterclockwise on the chassis plate: right to left
        s, e = np.array(pr["start"], float), np.array(pr["end"], float)
        if pr["type"] == "line":
            d = (e - s) / np.linalg.norm(e - s)
            nrm = np.array([d[1], -d[0]]) * gap               # outward normal of a counterclockwise contour
            out.append(line_prim(s + nrm, e + nrm))
        else:
            c, r = np.array(pr["center"], float), pr["r"]
            out.append(arc_prim(c + (s - c) * (r + gap) / r, c + (e - c) * (r + gap) / r, c, r + gap))
    xs = out[0]["start"][0]                                   # side of the notch (x > 0)
    out[0]["start"] = [xs, y0 + rc]
    out[-1]["end"] = [-xs, y0 + rc]
    rev = []                                                  # left to right, as the rear edge of the splitter plate
    for pr in reversed(out):
        q = dict(pr)
        q["start"], q["end"] = pr["end"], pr["start"]
        rev.append(q)
    left = arc_prim((-xs - rc, y0), (-xs, y0 + rc), (-xs - rc, y0 + rc), rc)
    right = arc_prim((xs, y0 + rc), (xs + rc, y0), (xs + rc, y0 + rc), rc)
    return [left] + rev + [right], xs + rc


def splitter_prims(p, geom=None):
    """Outline of the splitter plate (lines and arcs, counterclockwise): the filleted polygon splitter_outline with
    the notch for the front end of the chassis plate in its rear edge."""
    V, R = full_polygon(p["splitter_outline"])
    prims = filleted_polygon(V, R)
    rear = prims.pop()                                        # rear edge in the middle, from left to right
    notch, xe = notch_prims(p, geom)
    return prims + [line_prim(rear["start"], (-xe, p["rear_y"]))] + notch + [line_prim((xe, p["rear_y"]), rear["end"])]


def mount_prims(p):
    """Outline of the mounting plate (lines and arcs, counterclockwise)."""
    return filleted_polygon(*full_polygon(p["mount_outline"]))


def both_sides(points):
    return [(sx * x, y) for x, y in points for sx in ((1, -1) if x > 0 else (1,))]


def holes_of(p, geom=None):
    """Holes of the plates: dict id -> (x, y, plates). M1 to M3: chassis plate and mounting plate (H34, H35, H36);
    P1, P2: body posts; J1...: joints of the splitter plate and the mounting plate (P and J: both plates)."""
    ph = plate_holes(geom)
    out = {f"M{k + 1}": (*ph[h], ("mount",)) for k, h in enumerate(p["mount_holes"])}
    ex, ey = p["body_post_holes"]
    out.update({f"P{k + 1}": (x, y, ("splitter", "mount")) for k, (x, y) in enumerate(both_sides([(ex, ey)]))})
    out.update({f"J{k + 1}": (x, y, ("splitter", "mount")) for k, (x, y) in enumerate(both_sides(p["joint_holes"]))})
    return out


def geometry(p, which, geom=None):
    """Geometry data of a plate (format of the chassis plates: outline of lines and arcs, holes, thickness)."""
    hd, csk_d, csk_a = p["holes"]
    splitter = which == "splitter"
    holes = [{"id": k, "x": round(x, 3), "y": round(y, 3)} for k, (x, y, on) in holes_of(p, geom).items() if which in on]
    return {"basis": ("Speedrun front splitter plate (End A): in the plane of the chassis plate, countersinks on the "
                      "bottom face" if splitter else "Mounting plate of the speedrun front splitter (End A): on the top "
                      "faces of the chassis plate and of the splitter plate (z = 2.0 to 4.0 in the car), no countersinks"),
            "units": "mm", "thickness": p["plate_t"] if splitter else p["mount_t"], "hole_d": hd,
            "csk_d": csk_d if splitter else 0.0, "csk_angle": csk_a, "csk_side": "bottom",
            "outline": splitter_prims(p, geom) if splitter else mount_prims(p), "cutouts": {}, "holes": holes}


def body_edge(p):
    """Edge of the body in the top view (both halves, from left to right): photo of the owner."""
    half = np.array(p["body_edge"], float)
    return np.vstack([np.c_[-half[:0:-1, 0], half[:0:-1, 1]], half])


def peek_out(p, geom=None):
    """Distance of the body edge to the outline of the splitter plate: on the centre line, at the rear end of the
    sides, smallest and largest value up to the start of the blend (offsets[2])."""
    outline = dense_points(splitter_prims(p, geom), 0.1)
    be = np.array(p["body_edge"], float)
    be = be[be[:, 1] >= p["splitter_outline"][1][1] + 6.0]
    d = np.array([np.linalg.norm(outline - q, axis=1).min() for q in be])
    front = d[be[:, 0] < p["offsets"][2]]
    return float(d[0]), float(d[-1]), float(front.min()), float(front.max())


# ------------------------------------------------------------------ parts
def splitter_solid(p, geom=None):
    return plate_solid(geometry(p, "splitter", geom)).val()


def mount_solid(p, geom=None):
    return plate_solid(geometry(p, "mount", geom)).val().translate(cq.Vector(0, 0, PLATE_T))


def posts(p):
    """Body posts (stock parts, assembly only): hexagon section on the mounting plate, round post above it."""
    pd, af, hl, pl, pb = p["body_post"]
    z0 = PLATE_T + p["mount_t"]
    out = []
    for x, y in both_sides([tuple(p["body_post_holes"])]):
        s = hex_z(af, z0, z0 + hl, x, y).fuse(cyl_z(pd / 2, z0 + hl - 0.5, z0 + hl + pl, x, y))
        out.append(s.cut(cyl_z(pb / 2, z0 - 1, z0 + hl + pl + 1, x, y)).clean())
    return out


def fasteners(p, geom=None):
    """Countersunk screws M3 from below and hex nuts M3 on the mounting plate (one solid, assembly only). The screws
    of the body posts end in the posts (no nut)."""
    length, d, head_d, nut_af, nut_h = p["screws"]
    z_top = PLATE_T + p["mount_t"]
    k = (head_d - d) / 2                                      # height of the 90 degree head
    out = None
    for hid, (x, y, _) in holes_of(p, geom).items():
        s = cq.Solid.makeCone(head_d / 2, d / 2, k, cq.Vector(x, y, 0), cq.Vector(0, 0, 1))
        s = s.fuse(cyl_z(d / 2, k - 0.1, length, x, y))
        if not hid.startswith("P"):
            s = s.fuse(hex_z(nut_af, z_top, z_top + nut_h, x, y))
        out = s if out is None else out.fuse(s)
    for q in posts(p):
        out = out.cut(q)
    return out.clean()


def car_parts_in_plate(p=None):
    """Front splitter with its screws and the body posts, in chassis plate coordinates: list of (name, kind, solid)."""
    p = p or load_params(PARAMS)
    geom = plate_geometry()
    out = [("speedrun front splitter plate End A", "splitter", splitter_solid(p, geom)),
           ("speedrun front splitter mounting plate End A", "splitter_mount", mount_solid(p, geom)),
           ("front splitter screws M3 and hex nuts End A", "splitter_screws", fasteners(p, geom))]
    out += [(f"body post End A {side}", "bodypost", s) for side, s in zip(("right", "left"), posts(p))]
    return out


# ------------------------------------------------------------------ checks
def kingpin():
    """Front right kingpin: point at the height of the axle and direction (running gear)."""
    import generate_running_gear as G
    rg = G.load_params(G.PARAMS)
    c = G.corners(rg, G.load_params(G.LOWER))["front"]
    R, J = G.kingpin_frame(rg, c)
    return rg, J, R[:, 2]


def tyre_clearance(p, solids, droops=None):
    """Smallest distance of each solid to the front right tyre (cylinder) turned about the kingpin axis, at the
    static ride height and with droop: dict name -> (distance, angle, droop)."""
    rg, J, kd = kingpin()
    width, droop, _, a_max = p["tyre_check"]
    res = {}
    for dz in ((0.0, droop) if droops is None else droops):
        Jd = J - np.array([0, 0, dz])
        tyre = cq.Solid.makeCylinder(rg["wheel_r"], width, cq.Vector(rg["wheel_centre_x"] - width / 2, Jd[1], Jd[2]),
                                     cq.Vector(1, 0, 0))
        for ang in np.arange(-a_max, a_max + 0.01, 2.5):
            t = tyre.rotate(cq.Vector(*Jd), cq.Vector(*(Jd + kd)), float(ang))
            for name, s in solids:
                d = s.distance(t)
                if name not in res or d < res[name][0]:
                    res[name] = (d, float(ang), dz)
    return res, (rg, J, kd)


def droop_limit(p, solid):
    """Clearance of the splitter plate to the front tyre (whole steering range) for increasing droop of the wheel:
    list of (droop, distance)."""
    out = []
    for dz in (0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0):
        res, _ = tyre_clearance(p, [("s", solid)], droops=(dz,))
        out.append((dz, res["s"][0]))
    return out


def assembly_front_parts(path=ASSEMBLY, y_min=295.0):
    """Parts of the assembly STEP file with their name (without the parts of this script) that reach y >= y_min."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.TDF import TDF_LabelSequence
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.ReadFile(path)
    reader.Transfer(doc)
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    labels = TDF_LabelSequence()
    tool.GetFreeShapes(labels)
    out = []

    def walk(lab):
        if tool.IsAssembly_s(lab):
            comps = TDF_LabelSequence()
            tool.GetComponents_s(lab, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i))
            return
        name = TDataStd_Name()
        nm = name.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), name) else ""
        s = cq.Shape.cast(tool.GetShape_s(lab))
        if not nm.startswith(OWN_PREFIXES) and s.BoundingBox().ymax >= y_min:
            out.append((nm, s))
    for i in range(1, labels.Length() + 1):
        walk(labels.Value(i))
    return out


# ------------------------------------------------------------------ drawing
def drawing(p, parts, plate, notes, tyre, path=DRAWING):
    """Picture: top view with the front tyres and the edge of the body, 3D views (assembled and exploded), sections
    through a screw of the chassis plate and through a joint of the 2 plates, check results."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MPoly
    from mesh_views import draw_mesh, iso_basis, subdivide
    import palette as P                                      # colour scheme of the CAD pictures: blue and grey

    def tris(s, tol=0.03, edge=1.0):
        v, idx = s.tessellate(tol, 0.2)
        return subdivide(np.array([[q.x, q.y, q.z] for q in v])[np.array(idx)], edge)
    sp, mp, fs, post_list = parts
    c_sp, c_mp, c_fs, c_post = P.rgb("splitter"), P.rgb("splitter_mount"), P.rgb("splitter_screws"), P.rgb("steer")
    light = (0.86, 0.87, 0.89)
    geom = plate_geometry()
    holes = holes_of(p, geom)
    fig = plt.figure(figsize=(16, 13.2))
    fig.suptitle("Speedrun front splitter (End A): splitter plate and mounting plate, flat carbon plates", fontsize=13,
                 y=0.985)
    # top view
    ax = fig.add_axes([0.03, 0.42, 0.6, 0.53])
    ax.add_patch(MPoly(prim_points(geom["outline"]), closed=True, fc="#d9dce1", ec="#55595f", lw=0.8, zorder=1))
    ax.add_patch(MPoly(prim_points(splitter_prims(p, geom), 0.3), closed=True, fc="#3a3d42", ec="black", lw=1.0,
                       alpha=0.88, zorder=3))
    ax.add_patch(MPoly(prim_points(mount_prims(p), 0.3), closed=True, fc=P.hexcolor("splitter_mount"), ec="black",
                       lw=1.0, alpha=0.8, zorder=4))
    for hid, (x, y, on) in holes.items():
        post = hid.startswith("P")
        ax.add_patch(Circle((x, y), p["body_post"][0] / 2 if post else p["screws"][3] / 2,
                            fc=P.hexcolor("steer") if post else "#e6e8eb", ec="black", lw=0.6, zorder=6))
        ax.text(x, y + (5.4 if y > 325 else -5.6), hid, fontsize=7, ha="center", va="center", zorder=7)
    rg, J, kd = tyre
    width, droop = p["tyre_check"][:2]
    zt = p["plate_t"]
    hz = J[2] - droop - zt
    half = math.sqrt(max(rg["wheel_r"] ** 2 - hz ** 2, 0))
    yk = J[1] - hz * kd[1] / kd[2]                                              # kingpin axis at z = zt
    xc = rg["wheel_centre_x"]
    rect = np.array([[xc - width / 2, J[1] - half], [xc + width / 2, J[1] - half],
                     [xc + width / 2, J[1] + half], [xc - width / 2, J[1] + half]])
    for side in (1, -1):
        for ang in np.arange(-p["tyre_check"][3], p["tyre_check"][3] + 0.1, 2.5):
            a = math.radians(ang)
            Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            q = (rect - [J[0], yk]) @ Rm.T + [J[0], yk]
            q[:, 0] *= side
            ax.add_patch(MPoly(q, closed=True, fc="#2f6db5", ec="none", alpha=0.035, zorder=2))
            if ang in (-25.0, 0.0, 25.0):
                ax.add_patch(MPoly(q, closed=True, fill=False, ec="#2f6db5", lw=0.8 if ang == 0 else 0.5,
                                   ls="-" if ang == 0 else "--", zorder=2))
    ax.text(0, 262, f"Front tyre (width {width:g}) cut at the top face of the splitter plate, droop {droop:g}:\nstraight "
            f"(solid), 25 deg (dashed), swept area up to {p['tyre_check'][3]:g} deg (blue)", ha="center", fontsize=7.5,
            color="#2f6db5")
    be = body_edge(p)
    ax.plot(be[:, 0], be[:, 1], "--", color=P.hexcolor("spring"), lw=1.1, zorder=7)
    of, os_, _ = p["offsets"]
    ax.text(0, be[:, 1].max() - 12, f"dashed: edge of the body (top view photo of the owner); the plate shows {of:g} at "
            f"the front and {os_:g} at the sides", ha="center", fontsize=8, color=P.hexcolor("spring"), zorder=7)
    ax.text(0, 334.5, "mounting plate (on top)", ha="center", fontsize=8, color="black", zorder=7)
    ax.set_xlim(-112, 112)
    ax.set_ylim(258, 418)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.25, color="#bbbbbb")
    ax.set_title("Top view (mm): chassis plate light grey, splitter plate dark grey, mounting plate blue grey; M: screws "
                 "of the chassis plate, J: joints of the 2 plates, P: body posts", fontsize=9, loc="left")
    # 3D views: assembled from above, exploded
    cut_posts = [s.intersect(cq.Solid.makeBox(240, 120, 19, cq.Vector(-120, 290, -1))) for s in post_list]
    lift = cq.Vector(0, 0, 14)
    views = [([0.64, 0.69, 0.35, 0.26], iso_basis(-60, 32), "From above (front left), body posts cut at z = 18",
              [(sp, c_sp), (mp, c_mp), (fs, c_fs)] + [(s, c_post) for s in cut_posts]),
             ([0.64, 0.42, 0.35, 0.26], iso_basis(-60, 32), "Exploded: splitter plate, mounting plate 14 higher (screws "
              "and nuts not shown)", [(sp, c_sp), (mp.translate(lift), c_mp)])]
    for rect_, basis, title, solids in views:
        ax = fig.add_axes(rect_)
        t = [tris(s) for s, _ in solids]
        col = [np.tile(c, (len(q), 1)) for q, (_, c) in zip(t, solids)]
        lo, hi = draw_mesh(ax, np.concatenate(t), basis, tri_colors=np.concatenate(col), depth_cue=0.3)
        ax.set_xlim(lo[0] - 2, hi[0] + 2)
        ax.set_ylim(lo[1] - 2, hi[1] + 2)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=9, loc="left")
    # sections through a screw of the chassis plate and through a joint of the 2 plates
    side = tuple(np.array(v) for v in ((-1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0)))
    xm, xj = holes["M1"][0], holes["J1"][0]
    for k, (x, title) in enumerate(((xm, f"Section through M1 (H34, x = {xm:.2f}): chassis plate and mounting plate"),
                                    (xj, f"Section through J1 (x = {xj:.2f}): splitter plate and mounting plate"))):
        ax = fig.add_axes([0.03 + 0.49 * k, 0.2, 0.46, 0.17])
        slab = cq.Solid.makeBox(0.3, 140, 60, cq.Vector(x - 0.15, 290, -20))
        t, col = [], []
        for s, c in [(plate, light), (sp, c_sp), (mp, c_mp), (fs, c_fs)] + [(q, c_post) for q in cut_posts]:
            cut = s.intersect(slab)
            if cut.Volume() > 1e-4:
                t.append(tris(cut, 0.02, 0.6))
                col.append(np.tile(c, (len(t[-1]), 1)))
        draw_mesh(ax, np.concatenate(t), side, tri_colors=np.concatenate(col), depth_cue=0.0)
        ax.plot([300, 412], [-10, -10], color="#4a4f57", lw=1.2)
        ax.text(301, -12.5, "ground at the ride height of 10 (setup sheet 4)", fontsize=7.5, color="#4a4f57")
        ax.set_xlim(300, 412)
        ax.set_ylim(-14, 16)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title + " (y horizontal, z vertical)", fontsize=9, loc="left")
    fig.text(0.03, 0.17, "Checks", fontsize=10, fontweight="bold", va="top")
    fig.text(0.03, 0.148, "\n".join("\n".join(textwrap.wrap(n, 205)) for n in notes), fontsize=8.5, va="top",
             linespacing=1.35)
    fig.savefig(path, dpi=100)
    plt.close(fig)


# ------------------------------------------------------------------ main
def dxf_for_order(geometry_data):
    """DXF document of a plate for the order: in its own frame, the lower left corner of the outline at (0, 0) (x
    across the car, y toward End A), with the extents in the header. In the coordinates of the car the plates lie
    314 to 408 mm from the origin; online calculators that measure from the origin read them far too large.
    Returns (document, origin of the DXF frame in chassis plate coordinates, size)."""
    from ezdxf import bbox, zoom
    from generate_dxf import build_dxf
    doc = build_dxf(geometry_data)
    msp = doc.modelspace()
    ext = bbox.extents(e for e in msp if e.dxf.layer == "OUTLINE")
    x0, y0 = ext.extmin.x, ext.extmin.y
    for e in msp:
        e.translate(-x0, -y0, 0)
    size = (ext.size.x, ext.size.y)
    # extents and limits: on the layout (ezdxf copies them to the header when saving; an extent of (0, 0, 0) counts as
    # not set there) and in the header itself
    msp.dxf.extmin, msp.dxf.extmax = (0.0, 0.0, 0.0), (size[0], size[1], 0.0)
    msp.dxf.limmin, msp.dxf.limmax = (0.0, 0.0), (size[0], size[1])
    doc.header["$EXTMIN"], doc.header["$EXTMAX"] = (0.0, 0.0, 0.0), (size[0], size[1], 0.0)
    zoom.extents(msp)                                                                # view on the part when opened
    return doc, (x0, y0), size


def write_plate(geometry_data, solid, geom_path, stem):
    """Geometry data, STEP and STL in the position in the car; DXF in the frame of the plate (dxf_for_order)."""
    doc, origin, size = dxf_for_order(geometry_data)
    data = dict(geometry_data)
    data["dxf_frame"] = {"origin_in_chassis_plate_coordinates": [round(origin[0], 4), round(origin[1], 4)],
                         "size": [round(size[0], 3), round(size[1], 3)],
                         "note": "The DXF file is in the frame of the plate: chassis plate coordinates minus this origin "
                                 "(lower left corner of the outline at 0, 0)."}
    with open(geom_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    cq.exporters.export(cq.Workplane().add(solid), stem + ".step")
    cq.exporters.export(cq.Workplane().add(solid), stem + ".stl", tolerance=0.01, angularTolerance=0.1)
    doc.saveas(stem + ".dxf")
    return origin, size


def main():
    parser = argparse.ArgumentParser(description="Generate the speedrun front splitter (2 flat plates).")
    parser.add_argument("--no-check", action="store_true", help="skip the tyre check and the assembly check")
    args = parser.parse_args()
    p = load_params(PARAMS)
    geom = plate_geometry()
    os.makedirs(OUT, exist_ok=True)
    sp, mp, fs, post_list = splitter_solid(p, geom), mount_solid(p, geom), fasteners(p, geom), posts(p)
    for name, which, solid, gp, stem in (("splitter plate", "splitter", sp, SPLITTER_GEOM, SPLITTER_STEM),
                                         ("mounting plate", "mount", mp, MOUNT_GEOM, MOUNT_STEM)):
        origin, size = write_plate(geometry(p, which, geom), solid, gp, stem)
        print(f"Wrote {stem} (.step, .stl, .dxf) and {gp}; DXF of the {name}: {size[0]:.2f} x {size[1]:.2f} mm, "
              f"lower left corner at (0, 0) = ({origin[0]:.3f}, {origin[1]:.3f}) in chassis plate coordinates")
    plate = cq.importers.importStep(PLATE_STEP).val()
    sb, mb = sp.BoundingBox(), mp.BoundingBox()
    rho = p["density"]
    front, side, lo, hi = peek_out(p, geom)
    hl = holes_of(p, geom)
    n_nut = sum(1 for k in hl if not k.startswith("P"))
    n_j = sum(1 for k in hl if k.startswith("J"))
    notes = [f"Splitter plate {sb.xlen:.1f} x {sb.ylen:.1f} x {p['plate_t']:g} mm, {sp.Volume() / 1000:.1f} cm3 (carbon "
             f"approx. {sp.Volume() / 1000 * rho:.0f} g), in the plane of the chassis plate (bottom faces flush, 10 above "
             f"the ground at the ride height of 10). Front end {sb.ymax - PLATE_END:.1f} ahead of the chassis plate "
             f"(y = {sb.ymax:.2f}). In front of the edge of the body: {front:.1f} on the centre line ({lo:.1f} to "
             f"{hi:.1f} up to {p['offsets'][2]:g} from the centre line), {side:.1f} at the rear end of the sides. Gap to "
             f"the front end of the chassis plate {p['notch'][0]:g}.",
             f"Mounting plate {mb.xlen:.1f} x {mb.ylen:.1f} x {p['mount_t']:g} mm, {mp.Volume() / 1000:.1f} cm3 (carbon "
             f"approx. {mp.Volume() / 1000 * rho:.0f} g), on the top faces of both plates (z = {PLATE_T:g} to "
             f"{PLATE_T + p['mount_t']:g}). {len(hl)} countersunk screws M3x{p['screws'][0]:g} from below and {n_nut} hex "
             f"nuts M3: M1 to M3 through the chassis plate (H34, H35, H36), J1 to J{n_j} through the splitter "
             "plate, P1 and P2 through both plates into the body posts.",
             f"Overlap: splitter plate / chassis plate {sp.intersect(plate).Volume():.3f} mm3, mounting plate / chassis "
             f"plate {mp.intersect(plate).Volume():.3f} mm3, mounting plate / splitter plate "
             f"{mp.intersect(sp).Volume():.3f} mm3, screws and nuts / plates "
             f"{max(fs.intersect(s).Volume() for s in (sp, mp, plate)):.3f} mm3, body posts / plates "
             f"{max(q.intersect(s).Volume() for q in post_list for s in (sp, mp)):.3f} mm3."]
    for n in notes:
        print("  " + n)
    if not args.no_check:
        solids = [("splitter plate", sp), ("mounting plate", mp), ("screws and nuts", fs)]
        res, tyre = tyre_clearance(p, solids)
        need, a_max = p["tyre_check"][2], p["tyre_check"][3]
        d, ang, dz = min(res.values())
        state = "ok" if d >= need else f"TOO SMALL (required {need:g})"
        line = (f"Clearance to the front tyres (steering -{a_max:g} to +{a_max:g} deg, droop 0 and "
                f"{p['tyre_check'][1]:g}): {d:.2f} at {ang:+.1f} deg, droop {dz:g}: {state}")
        print("  " + line)
        notes.append(line + ".")
        lim = droop_limit(p, sp)
        line = ("Splitter plate and front tyres over the whole steering range for more droop of the wheel (droop: "
                "distance): " + ", ".join(f"{a:g}: {b:.1f}" for a, b in lim))
        print("  " + line)
        notes.append(line + ".")
        if os.path.exists(ASSEMBLY):
            context = assembly_front_parts()
            worst = 0.0
            checked = solids + [(f"body post End A {k}", s) for k, s in zip(("right", "left"), post_list)]
            for name, s in checked:
                for on, o in context:
                    if on == "chassis_plate":
                        continue
                    v = s.intersect(o).Volume()
                    worst = max(worst, v)
                    if v > 1e-4:
                        line = f"Interference {name} / {on.replace('_', ' ')}: {v:.2f} mm3"
                        print("  " + line)
                        notes.append(line + ".")
            line = (f"Overlap of the plates, the screws and the body posts with the {len(context)} parts of the assembly "
                    f"at End A (without the chassis plate): largest {worst:.3f} mm3")
            print("  " + line)
            notes.append(line + ".")
    else:
        tyre = kingpin()
        notes.append("Tyre check and assembly check skipped (--no-check).")
    drawing(p, (sp, mp, fs, post_list), plate, notes, tyre)
    print(f"Wrote {DRAWING}")


if __name__ == "__main__":
    main()
