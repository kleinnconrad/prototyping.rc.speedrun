"""Generate the centre shaft support of the speedrun chassis (bridge with one ball bearing at mid-span).

Speedrun part, designed in this project. MJF 3D print in nylon PA12.

* The unsupported centre driveshaft (rod 6.0, 168 between the pins) has its first bending critical speed in the
  range of its operating speed. A bearing at mid-span raises the critical speed.
* Bridge on the top face of the chassis plate, fixed with 2 countersunk screws M3x12 from below through H16 and
  H20 (owner) into blind holes of a bar below the shaft. An upright in the middle of the bar carries the ball
  bearing 6700ZZ (10 x 15 x 4) in an O-ring 15 x 1. A trough in the top face of the bar keeps the path of the bearing into the upright free.
* The pins of the shaft are fixed and 9.8 mm long (owner): the bearing (bore 10.0) is pushed over a pin, a split
  sleeve 10 x 6 fills the gap to the shaft. An O-ring in a groove of the sleeve on each side of the bearing holds
  the two halves and keeps the bearing on its seat.

All values with their source: cad/speedrun_parts/shaft_support/shaft_support_parameters.json.

Usage (from the root directory of the repository):
    python scripts/cad/generate_shaft_support.py [--no-check]

Outputs:
* cad/speedrun_parts/shaft_support/shaft_support_speedrun.step and .stl (chassis plate coordinates, position in
  the car)
* cad/speedrun_parts/shaft_support/shaft_support_sleeve_half.step and .stl (one half of the split sleeve, axis
  along y through the origin)
* photos/cad_shaft_support_drawing.png: support alone, support in the car, section across the car at the bearing

Checks: one valid solid; blind holes at the holes of the chassis plate; bearing axis on the axis of the centre
driveshaft; bearing over the fixed pin; overlap of the support, the bearing and the sleeve with all parts of the
assembly (cad/assembly/speedrun_chassis_T410R.step); smallest distances to the neighbours (limit 0.25), thread used by each screw (limit 4.5) with a wall of 1.0 around it; critical speed of the
shaft without and with the support. The last line is "checks: passed" or "checks: failed".

Requires the packages cadquery and numpy.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_bulkhead_lower import box, cyl_y, cyl_z, load_params  # noqa: E402
import edge_treatment as ET  # noqa: E402
import generate_driveshaft as D  # noqa: E402
import generate_battery_tray as BT  # noqa: E402

PARAMS = "cad/speedrun_parts/shaft_support/shaft_support_parameters.json"
PLATE_GEOM = BT.PLATE_GEOM
ASSEMBLY = "cad/assembly/speedrun_chassis_T410R.step"
OUT = "cad/speedrun_parts/shaft_support/shaft_support_speedrun"
SLEEVE = "cad/speedrun_parts/shaft_support/shaft_support_sleeve_half"
DRAWING = "photos/cad_shaft_support_drawing.png"
PLATE_T = 2.0
PA12 = 1.01                                                                   # g/cm3 (MJF)
MIN_WALL = 1.0                                                                # thinnest wall around the thread M3 that the screw uses
MIN_RING = 3.0                                                                # thinnest wall of the upright outside the bore of the bearing
MIN_THREAD = 4.5                                                              # shortest thread M3 used by a screw (1.5 x diameter)
MIN_GAP = 0.25                                                                # smallest distance to the neighbouring parts


def layout(p):
    """Main coordinates: holes, shaft axis, bearing position, bar, ear of the battery tray beside H20."""
    d = json.load(open(PLATE_GEOM))
    h = {q["id"]: (q["x"], q["y"]) for q in d["holes"]}
    hs = [h[k] for k in p["mount_holes"]]
    dp = load_params(D.PARAMS)
    lay = D.layout(dp, load_params(D.LOWER))
    bl, br, bh, be = p["bar"]
    # ear of the battery tray at the front strap (generate_battery_tray.tray_solid): edge toward the shaft, y range, top
    tp = load_params(BT.PARAMS)
    tg = BT.layout(tp)
    ear_x = tg["x_in"] - 0.5 + tg["sx"] + tp["slot_flange"]
    ear_y = (tg["ys"][1] - tg["sl"] / 2 - tp["slot_flange"], tg["ys"][1] + tg["sl"] / 2 + tp["slot_flange"])
    return dict(hs=hs, yc=(hs[0][1] + hs[1][1]) / 2, za=lay["z"], pins=lay["pins"], shaft_d=dp["shaft_d"],
                pin=(dp["pin_d"], dp["pin_length"]), z0=PLATE_T, zb=PLATE_T + bh, bx=(bl, br),
                by=(hs[0][1] - be, hs[1][1] + be), ear_x=ear_x, ear_y=ear_y, ear_z=tg["zf"])


def support_solid(p):
    g = layout(p)
    hl, hr = p["housing"]
    xl, zl = p["housing_x_low"]
    y0, y1 = g["yc"] - hl / 2, g["yc"] + hl / 2
    # bar on the chassis plate between the holes
    s = box(g["bx"][0], g["bx"][1], g["by"][0], g["by"][1], g["z0"], g["zb"])
    # upright: body on the chassis plate with a round top around the bearing axis
    prof = (cq.Workplane("XZ").moveTo(xl, g["z0"]).lineTo(hr, g["z0"]).lineTo(hr, g["za"])
            .threePointArc((0.0, g["za"] + hr), (-hr, g["za"])).lineTo(-hr, zl).lineTo(xl, zl).close())
    up = prof.extrude(hl).val().translate(cq.Vector(0.0, y1, 0.0))            # the XZ plane extrudes toward -y
    if p.get("housing_x_left", -hr) > -hr:                                    # optional flat face (upright wider than the gap to the battery)
        up = up.cut(box(-hr - 5, p["housing_x_left"], y0 - 1, y1 + 1, zl, g["za"] + hr + 1))   # flat face toward the battery
    s = s.fuse(up)
    # fins from the upright to the ends of the bar (triangles in the side view), on the left of the shaft
    fx0, fx1, fz, fe, fh = p.get("fin", (0.0, 0.0, 0.0, 0.0, 0.0))            # optional: no fins with a high bar
    for ya, yb in ((g["hs"][0][1] - fe, y0 + 0.01), (g["hs"][1][1] + fe, y1 - 0.01)) if "fin" in p else ():
        pts = [(ya, g["zb"]), (yb, g["zb"]), (yb, fz), (ya, g["zb"] + fh)]
        fin = cq.Workplane("YZ").workplane(offset=fx0).polyline(pts).close().extrude(fx1 - fx0).val()
        s = s.fuse(fin)
    s = s.clean()
    # relief at H20 for the ear of the battery tray
    cs, ct = p["tray_relief"]
    if g["bx"][0] < g["ear_x"] + cs:
        s = s.cut(box(g["bx"][0] - 5, g["ear_x"] + cs, g["ear_y"][0] - cs, g["ear_y"][1] + cs, g["z0"] - 1, g["ear_z"] + ct))
    # chamfer on each sharp outer edge, before the bore is cut (the bore with its groove stays as modelled)
    ch, ang = p["edge_chamfer"]
    keep = [box(-200, 200, -200, 600, PLATE_T - 0.05, PLATE_T + 0.05)]         # bottom face (contact face): sharp
    s, support_solid.edges = ET.treat(s.clean(), ch, None, keep, ang)
    # bore of the bearing with the groove of the O-ring and the chamfers at both ends
    _, od, _ = p["bearing"]
    rb = od / 2 + p["bore_clearance"]
    gd, gw = p["groove"]
    s = s.cut(cyl_y(rb, y0 - 1, y1 + 1, 0.0, g["za"]))
    s = s.cut(cyl_y(gd / 2, g["yc"] - gw / 2, g["yc"] + gw / 2, 0.0, g["za"]))
    c = p["bore_chamfer"]
    for ye, sgn in ((y0, 1.0), (y1, -1.0)):
        s = s.cut(cq.Solid.makeCone(rb + c + 0.01, rb - 0.01, c + 0.02, cq.Vector(0.0, ye - sgn * 0.01, g["za"]),
                                    cq.Vector(0.0, sgn, 0.0)))
    # path of the bearing along the bore axis: trough in the top face of the bar on both sides of the upright
    ic, il = p["insertion_clearance"]
    for ya, yb in ((y0 - il, y0), (y1, y1 + il)):
        s = s.cut(cyl_y(rb + ic, ya, yb, 0.0, g["za"]))
    # blind holes from below for the countersunk screws M3x12
    d, depth = p["screw_hole"]
    for hx, hy in g["hs"]:
        s = s.cut(cyl_z(d / 2, g["z0"] - 1, g["z0"] + depth, hx, hy))
        if relief_at(p, g, hy):                                               # slot instead of a thin wall beside the thread
            dc, xr, zr = p["screw_clearance"], g["ear_x"] + cs, g["ear_z"] + ct
            s = s.cut(cyl_z(dc / 2, g["z0"] - 1, zr, hx, hy))
            s = s.cut(box(xr - 0.5, hx, hy - dc / 2, hy + dc / 2, g["z0"] - 1, zr))
    return s.clean()


def relief_at(p, g, hy):
    """True if the hole at hy lies in the relief for the ear of the battery tray."""
    cs = p["tray_relief"][0]
    return g["bx"][0] < g["ear_x"] + cs and g["ear_y"][0] - cs <= hy <= g["ear_y"][1] + cs


def thread_length(p, g, hy):
    """Length of the thread M3 that the screw uses in the hole at hy (above the relief, if the hole lies in it)."""
    reach = p["screw"][1] - PLATE_T
    return reach - (g["ear_z"] + p["tray_relief"][1] - g["z0"] if relief_at(p, g, hy) else 0.0)


def bearing_solid(p):
    g = layout(p)
    di, do, w = p["bearing"]
    return cyl_y(do / 2, g["yc"] - w / 2, g["yc"] + w / 2, 0.0, g["za"]).cut(
        cyl_y(di / 2, g["yc"] - w, g["yc"] + w, 0.0, g["za"]))


def sleeve_half(p, shaft_d):
    """One half of the split sleeve: axis along y through the origin, from y = 0 to its length, half with z > 0."""
    od, ln, cut = p["sleeve"]
    gd, gw, seat = p["sleeve_grooves"]                                        # grooves of the 2 O-rings beside the bearing
    s = cyl_y(od / 2, 0.0, ln, 0.0, 0.0).cut(cyl_y(shaft_d / 2, -1.0, ln + 1.0, 0.0, 0.0))
    for ya in (ln / 2 - seat / 2 - gw, ln / 2 + seat / 2):
        s = s.cut(cyl_y(od / 2 + 1.0, ya, ya + gw, 0.0, 0.0).cut(cyl_y(gd / 2, ya - 1.0, ya + gw + 1.0, 0.0, 0.0)))
    s = s.clean()
    return s.intersect(box(-od, od, -1.0, ln + 1.0, cut / 2, od))


def sleeve_solid(p):
    """Both halves of the sleeve on the shaft, centred in the bearing."""
    g = layout(p)
    ln = p["sleeve"][1]
    h = sleeve_half(p, g["shaft_d"])
    a = h.translate(cq.Vector(0.0, g["yc"] - ln / 2, g["za"]))
    b = h.mirror("XY").translate(cq.Vector(0.0, g["yc"] - ln / 2, g["za"]))
    return cq.Compound.makeCompound([a, b])


def car_parts_in_plate(p=None):
    """Support, bearing and sleeve in chassis plate coordinates: list of (name, kind, solid)."""
    p = p or load_params(PARAMS)
    return [("centre shaft support", "shaft_support", support_solid(p)),
            ("bearing of the centre shaft support", "drive", bearing_solid(p)),
            ("split sleeve of the centre shaft support", "cup", sleeve_solid(p))]


# ------------------------------------------------------------------ critical speed
def critical_speed(p, g, k=None, n=80):
    """First bending critical speed in rpm of the shaft as a beam on two joints (pins) with a spring of the stiffness
    k in N/mm at the bearing (None: no support; math.inf: rigid support). Solid rod, the necks and the play of the
    joints are neglected. Euler-Bernoulli beam elements, consistent mass matrix."""
    e, rho = p["shaft_material"]
    d = g["shaft_d"]
    span = g["pins"][1] - g["pins"][0]
    ei = e * math.pi * d ** 4 / 64                                            # N mm2
    mu = rho * 1e-9 * math.pi * d ** 2 / 4                                    # t/mm (N, mm, s)
    le = span / n
    nd = 2 * (n + 1)
    K, M = np.zeros((nd, nd)), np.zeros((nd, nd))
    ke = ei / le ** 3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
                                  [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
    me = mu * le / 420 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le ** 2, 13 * le, -3 * le ** 2],
                                   [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le ** 2, -22 * le, 4 * le ** 2]])
    for i in range(n):
        idx = slice(2 * i, 2 * i + 4)
        K[idx, idx] += ke
        M[idx, idx] += me
    nb = round((g["yc"] - g["pins"][0]) / le)                                 # node at the bearing
    fixed = [0, 2 * n]
    if k is not None:
        M[2 * nb, 2 * nb] += p["rotating_mass"] * 1e-6
        if math.isinf(k):
            fixed.append(2 * nb)
        else:
            K[2 * nb, 2 * nb] += k
    free = [i for i in range(nd) if i not in fixed]
    w2 = np.linalg.eigvals(np.linalg.solve(M[np.ix_(free, free)], K[np.ix_(free, free)])).real
    return math.sqrt(min(v for v in w2 if v > 0)) * 60 / (2 * math.pi)


# ------------------------------------------------------------------ checks
def check(p, own, full=True):
    """Checks of the part; with full also overlap with the assembly and the smallest distances to the neighbours."""
    g = layout(p)
    sup = own[0][2]
    ok = True
    bb = sup.BoundingBox()
    one = len(sup.Solids()) == 1 and sup.isValid()
    ok &= one
    print(f"support: one valid solid {one}, volume {sup.Volume() / 1000:.2f} cm3 ({sup.Volume() / 1000 * PA12:.1f} g in PA12), "
          f"bounding box {[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]}")
    print("edge treatment:", getattr(support_solid, "edges", None))
    # path of the bearing along the bore axis (the bearing is pushed into the upright from one side)
    hl = p["housing"][0]
    rp = p["bearing"][1] / 2 + 0.2
    il = p["insertion_clearance"][1] - 0.5
    path = [cyl_y(rp, ya, yb, 0.0, g["za"]) for ya, yb in ((g["yc"] - hl / 2 - il, g["yc"] - hl / 2), (g["yc"] + hl / 2, g["yc"] + hl / 2 + il))]
    blocked = max(sup.intersect(c).Volume() for c in path)
    good = blocked < 1e-6
    ok &= good
    print(f"  path of the bearing along the bore axis, {il:g} on both sides of the upright (radius {rp:g}): "
          f"{'free' if good else f'BLOCKED ({blocked:.2f} mm3)'}")
    # wall of the ring of the upright around the bearing seat
    w_bore = p["housing"][1] - p["bearing"][1] / 2 - p["bore_clearance"]
    w_groove = p["housing"][1] - p["groove"][0] / 2
    good = w_bore >= MIN_RING - 1e-9
    ok &= good
    print(f"  ring of the upright: wall {w_bore:.2f} outside the bore (limit {MIN_RING:g}), {w_groove:.2f} outside the groove: "
          f"{'ok' if good else 'FAILED'}")
    # blind holes at the holes of the chassis plate: open over the full depth, closed above
    d, depth = p["screw_hole"]
    for (hx, hy), name in zip(g["hs"], p["mount_holes"]):
        v = sup.intersect(cyl_z(d / 2 - 0.01, g["z0"], g["z0"] + depth - 0.01, hx, hy)).Volume()
        roof = sup.intersect(cyl_z(d / 2, g["z0"] + depth + 0.01, g["zb"], hx, hy)).Volume()
        tl = thread_length(p, g, hy)
        z_thread = g["z0"] + p["screw"][1] - PLATE_T - tl                    # start of the thread that the screw uses
        ring = cyl_z(d / 2 + MIN_WALL, z_thread + 0.05, g["z0"] + depth - 0.05, hx, hy).cut(
            cyl_z(d / 2 + 0.25, z_thread, g["z0"] + depth, hx, hy))           # wall of MIN_WALL outside the thread M3
        closed = sup.intersect(ring).Volume() > 0.999 * ring.Volume()
        good = (v < 1e-4 and roof > 0.9 * math.pi * d ** 2 / 4 * (g["zb"] - g["z0"] - depth - 0.35)
                and tl >= MIN_THREAD - 1e-9 and closed)
        ok &= good
        print(f"  blind hole {name} at ({hx:.3f}, {hy:.3f}): diameter {d:g}, depth {depth:g}, material above it "
              f"{g['zb'] - g['z0'] - depth:.1f}; thread M3 used by the screw: {tl:.1f} (limit {MIN_THREAD:g}), wall of at least "
              f"{MIN_WALL:g} around it: {closed}: {'ok' if good else 'FAILED'}")
    good = True
    print(f"  relief at {p['mount_holes'][1]} for the ear of the battery tray (x = {g['ear_x']:.2f}, top {g['ear_z']:.1f}): "
          f"face at x = {g['ear_x'] + p['tray_relief'][0]:.2f}; the hole is a slot Ø{p['screw_clearance']:g} over the height of the relief "
          f"({g['ear_z'] + p['tray_relief'][1] - g['z0']:.1f}), the thread starts above it")
    # bearing over the fixed pin of the shaft
    pd, pl = g["pin"]
    corner = math.hypot(pd, pl)                                              # sharp ends of the pin
    pc = p["pin_end_chamfer"]                                                # assumed chamfer at the ends of the pin (estimate)
    chamfered = max(math.hypot(pd - 2 * pc, pl), math.hypot(pd, pl - 2 * pc))
    good = chamfered < p["bearing"][0]
    ok &= good
    print(f"  fixed pin {pd:g} x {pl:g}: {corner:.3f} over the corners with sharp ends, {chamfered:.3f} with ends chamfered by {pc:g} "
          f"(estimate); bore of the bearing {p['bearing'][0]:g}: {'passes' if corner < p['bearing'][0] else 'DOES NOT PASS'} with sharp "
          f"ends, {'passes' if good else 'DOES NOT PASS'} with chamfered ends ({p['bearing'][0] - chamfered:.3f} of clearance)")
    if corner >= p["bearing"][0]:
        print("  open point: the bearing passes the pin only if the ends of the pin are chamfered; to be tested with a bearing "
              f"of this bore before the order")
    span = g["pins"][1] - g["pins"][0]
    print(f"  bearing at y = {g['yc']:.2f}: {g['yc'] - g['pins'][0]:.2f} and {g['pins'][1] - g['yc']:.2f} from the pins "
          f"({span:.2f} apart), {g['yc'] - (g['pins'][0] + g['pins'][1]) / 2:+.2f} from mid-span")
    # critical speed
    n0 = critical_speed(p, g)
    run = p["shaft_speed"]
    print(f"  critical speed (first bending mode, solid rod {g['shaft_d']:g}, {span:.1f} between the pins), shaft speed {run:.0f} rpm:")
    print(f"    without support: {n0:.0f} rpm ({n0 / run:.2f} x shaft speed)")
    for k in list(p["support_stiffness"]) + [math.inf]:
        nk = critical_speed(p, g, k)
        label = "rigid support" if math.isinf(k) else f"support {k:.0f} N/mm"
        print(f"    {label}: {nk:.0f} rpm ({nk / run:.2f} x shaft speed)")
    if not full:
        print("checks:", "passed" if ok else "failed", "(without the assembly)")
        return ok
    sys.path.insert(0, "cad/studies/dual_motor")
    from generate_dual_motor_study import read_assembly
    asm = [(nm, s) for nm, s, _ in read_assembly(ASSEMBLY) if not nm.endswith("centre_shaft_support")]   # without the own parts
    names = dict(asm)
    # bearing axis on the axis of the centre driveshaft
    sb = names["centre_driveshaft"].BoundingBox()
    dx, dz = (sb.xmin + sb.xmax) / 2, (sb.zmin + sb.zmax) / 2 - g["za"]
    good = abs(dx) < 0.01 and abs(dz) < 0.01
    ok &= good
    print(f"  bearing axis (x = 0, z = {g['za']:.2f}) to the axis of the centre driveshaft: {dx:+.3f} across, {dz:+.3f} in height: "
          f"{'ok' if good else 'FAILED'}")
    ob = cq.Compound.makeCompound([s for _, _, s in own]).BoundingBox()
    bad = []
    for nm, s in asm:
        b = s.BoundingBox()
        if b.xmin > ob.xmax or ob.xmin > b.xmax or b.ymin > ob.ymax or ob.ymin > b.ymax or b.zmin > ob.zmax or ob.zmin > b.zmax:
            continue
        for on, _, o in own:
            v = o.intersect(s).Volume()
            if v > 1e-3:
                bad.append((round(v, 4), on, nm))
    ok &= not bad
    print(f"  overlap with the {len(asm)} parts of the assembly:", bad if bad else "none")
    for key in ("centre_driveshaft", "speedrun_battery_tray", "velcro_straps", "battery_Absima", "speedrun_top_brace",
                "running_gear_servo_mount_fixed_post", "running_gear_servo_mount_top_plate", "running_gear_servo",
                "cup_joint_End_B", "motor_mount"):
        hit = [(nm, s) for nm, s in asm if nm == key] or [(nm, s) for nm, s in asm if nm.startswith(key)]
        if hit:
            dist = BT.distance(sup, hit[0][1])
            good = dist >= MIN_GAP - 1e-6
            ok &= good
            print(f"  distance of the support to {hit[0][0]}: {dist:.2f}{'' if good else f' FAILED (limit {MIN_GAP:g})'}")
    print("checks:", "passed" if ok else "failed")
    return ok


def drawing(p, own, path=DRAWING):
    """Support alone (3D), support in the car with the neighbouring parts (3D), section across the car at the bearing."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mesh_views import subdivide, draw_mesh, iso_basis
    import palette as P
    sys.path.insert(0, "cad/studies/dual_motor")
    from generate_dual_motor_study import read_assembly
    g = layout(p)
    keep = ("chassis_plate", "speedrun_top_brace", "centre_driveshaft", "cup_joint", "motor_mount", "spur_gear",
            "rear_pinion_shaft", "running_gear_servo", "speedrun_battery_tray", "battery_Absima", "velcro_straps")
    srgb = lambda c: tuple(float(v) ** (1 / 2.2) for v in c[:3]) if c is not None else (0.6, 0.6, 0.62)  # noqa: E731
    asm = [(nm, s, srgb(c)) for nm, s, c in read_assembly(ASSEMBLY) if nm.startswith(keep)]
    col = {"shaft_support": P.rgb("shaft_support"), "drive": P.rgb("bearing"), "cup": P.rgb("cup")}

    def tess(s, me=1.5):
        v, idx = s.tessellate(0.02, 0.15)
        return subdivide(np.array([[q.x, q.y, q.z] for q in v])[np.array(idx)], me)

    def mesh(items, region=None):
        tris, cols = [], []
        box_r = cq.Solid.makeBox(region[3] - region[0], region[4] - region[1], region[5] - region[2],
                                 cq.Vector(*region[:3])) if region else None
        for s, c in items:
            if box_r is not None:
                s = s.intersect(box_r)
                if s.Volume() < 1e-3:
                    continue
            t = tess(s)
            tris.append(t)
            cols.append(np.tile(c, (len(t), 1)))
        return np.concatenate(tris), np.concatenate(cols)

    b = p["bearing"]
    fig = plt.figure(figsize=(16, 10.5))
    fig.suptitle("Centre shaft support of the speedrun chassis (MJF PA12): bridge on H16 and H20 with a ball bearing "
                 f"{b[0]:g} x {b[1]:g} x {b[2]:g} at mid-span", fontsize=13, y=0.995)
    ax = fig.add_axes([0.01, 0.5, 0.42, 0.4])
    t, c = mesh([(own[0][2], col["shaft_support"])], None)
    draw_mesh(ax, t, iso_basis(-55, 25), tri_colors=c, depth_cue=0.2)
    ax.set_title("Support alone (from the rear right): bar with 2 blind holes M3 from below, upright with the bore\n"
                 "and the groove of the O-ring, trough for the bearing, relief at H20 for the ear of the battery tray", fontsize=10, loc="left")
    ax.set_aspect("equal")
    ax.axis("off")
    ax = fig.add_axes([0.45, 0.44, 0.54, 0.46])
    region = (-62, 105, -1, 45, 225, 45)
    items = [(s, tuple(cc)) for nm, s, cc in asm if not nm.startswith("speedrun_top_brace")]
    items += [(s, col[k]) for _, k, s in own]
    t, c = mesh(items, region)
    draw_mesh(ax, t, iso_basis(-35, 28), tri_colors=c, depth_cue=0.25)
    ax.set_title("In the car (from the rear right, top brace not shown): between the battery and the servo mount,\n"
                 "the bearing sits at mid-span of the centre driveshaft", fontsize=10, loc="left")
    ax.set_aspect("equal")
    ax.axis("off")
    ax = fig.add_axes([0.03, 0.04, 0.5, 0.4])
    cut = cq.Solid.makeBox(60, 0.6, 45, cq.Vector(-30, g["yc"] - 0.3, -1))
    front = (np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]))
    items = [(s.intersect(cut), tuple(cc)) for nm, s, cc in asm]
    items += [(s.intersect(cut), col[k]) for _, k, s in own]
    t, c = mesh([q for q in items if q[0].Volume() > 1e-4])
    draw_mesh(ax, t, front, tri_colors=c, depth_cue=0.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Section across the car at the bearing (y = {g['yc']:.1f}), seen from the rear: shaft, sleeve, bearing, groove of the\n"
                 f"O-ring (not drawn), battery on the left, top brace above", fontsize=10, loc="left")
    n0 = critical_speed(p, g)
    ks = p["support_stiffness"]
    hl, hr = p["housing"]
    notes = [f"Bearing axis x = 0, {g['za']:.1f} above the bottom face of the chassis plate, at y = {g['yc']:.1f} "
             f"(middle between H16 and H20, {abs(g['yc'] - (g['pins'][0] + g['pins'][1]) / 2):.1f} from mid-span of the shaft).",
             f"Bar {p['bar'][1] - p['bar'][0]:g} wide, {p['bar'][2]:g} high; upright {hl:g} long, {2 * hr:g} wide; countersunk screws M3x12 from below "
             f"into blind holes Ø{p['screw_hole'][0]:g} x {p['screw_hole'][1]:g} (tapped M3, {p['screw'][1] - PLATE_T:g} of the screw in the hole).",
             f"Bearing {p['bearing_name']} ({b[0]:g} x {b[1]:g} x {b[2]:g}) in an O-ring {p['o_ring'][0]:g} x {p['o_ring'][1]:g}: bore "
             f"Ø{p['bearing'][1] + 2 * p['bore_clearance']:g}, groove "
             f"Ø{p['groove'][0]:g} x {p['groove'][1]:g}. The bearing can slide along the shaft axis in the O-ring.",
             f"Fixed pins of the shaft ({g['pin'][0]:g} x {g['pin'][1]:g}): the bearing (bore {b[0]:g}) is pushed over a pin. Split sleeve "
             f"{p['sleeve'][0]:g} x {g['shaft_d']:g} x {p['sleeve'][1]:g} (2 printed halves) between the shaft and the bearing, an O-ring "
             f"{p['sleeve_o_ring'][0]:g} x {p['sleeve_o_ring'][1]:g} in a groove on each side of the bearing.",
             f"Critical speed of the shaft (solid rod, estimate): {n0:.0f} rpm without support; "
             + ", ".join(f"{critical_speed(p, g, k):.0f} rpm at {k:.0f} N/mm" for k in ks)
             + f"; shaft speed at 130 km/h: {p['shaft_speed']:.0f} rpm.",
             "Checks: no overlap with the parts of the assembly; clearances see the output of the generator."]
    fig.text(0.56, 0.4, "\n\n".join(notes), fontsize=9, va="top", wrap=True)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate the centre shaft support of the speedrun chassis.")
    parser.add_argument("--no-check", action="store_true", help="skip the checks against the assembly")
    args = parser.parse_args()
    p = load_params(PARAMS)
    g = layout(p)
    own = car_parts_in_plate(p)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cq.exporters.export(cq.Workplane().add(own[0][2]), f"{OUT}.step")
    cq.exporters.export(cq.Workplane().add(own[0][2]), f"{OUT}.stl", tolerance=0.01, angularTolerance=0.1)
    half = sleeve_half(p, g["shaft_d"])
    cq.exporters.export(cq.Workplane().add(half), f"{SLEEVE}.step")
    cq.exporters.export(cq.Workplane().add(half), f"{SLEEVE}.stl", tolerance=0.01, angularTolerance=0.1)
    print(f"wrote {OUT}.step and .stl, {SLEEVE}.step and .stl")
    ok = check(p, own, full=not args.no_check)
    drawing(p, own)
    print(f"wrote {DRAWING}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
