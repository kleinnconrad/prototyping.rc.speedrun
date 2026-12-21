"""Generate the centre driveshaft of the speedrun chassis (own design, partly based on the T410R)
and the parts of the drive line around it.

The centre driveshaft connects the cup joints of the two pinion shafts. Each ball end carries a
metal pin (2.0x9.8), which is fixed on the shaft and runs in the slots of the cup joint, so
the shaft turns with the cup joints. In the centred position, each pin has half of the axial play
to the closed end of its slot, so the shaft can move a little back and forth.

* End A: the cup joint sits on the front pinion shaft beside the bulkhead.
* End B (motor): the rear pinion shaft runs from the pinion in the bulkhead through a
  flange with the spur gear and the bearing in the motor mount (manual steps 5, 10
  and 12). The cup joint sits on its end beyond the motor mount.

Derived from the models of this project: the pinion axis, the end faces of the pinion housings,
the motor mount (holes H09/H10 of the chassis plate) and the spur gear (slot of the chassis plate
below the pinion axis). Cup joints: measurements of the owner. The other dimensions are typical
values (cad/generic_parts/driveshaft/driveshaft_parameters.json). The shaft, the cup
joints, the drive lines, the motor mount with its cap, the differential and the spool are the owner's
own design, partly based on the T410R; the cup joints and the diff outdrives are purchased (simplified model for the
assembly).

Usage (from the root directory of the repository):
    python scripts/cad/generate_driveshaft.py

The script writes the STEP and STL files of the parts (cad/generic_parts/driveshaft, rear_drive, front_drive,
motor_mount and diff) and the drawing photos/cad_driveshaft_drawing.png, and checks the play and the fit. The cup
joints and the diff outdrives are purchased parts (owner, 2026-11-24): in the assembly only, no part files.

Requires the packages cadquery and matplotlib.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_bulkhead_lower import box, bulkhead_lower, cyl_x, cyl_y, cyl_z, load_params  # noqa: E402
import palette as P  # noqa: E402
import edge_treatment as ET  # noqa: E402
from generate_bulkhead_upper import bulkhead_upper  # noqa: E402
from generate_top_brace_speedrun import BULKHEAD_Y, GEOM as BRACE_GEOM, brace_offset, brace_solid  # noqa: E402

PARAMS = "cad/generic_parts/driveshaft/driveshaft_parameters.json"
LOWER = "cad/speedrun_parts/bulkhead/bulkhead_lower_parameters.json"
UPPER = "cad/speedrun_parts/bulkhead/bulkhead_upper_parameters.json"
PLATE_STEP = "cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_T410R_speedrun_wide_motor10.step"
PARTS = "cad/generic_parts"
DRAWING = "photos/cad_driveshaft_drawing.png"
ASSEMBLY_DRAWING = "photos/cad_drive_line_assembly.png"
PLATE_T = 2.0
INCH = 25.4
EDGE_REPORT = {}                                    # edge chamfers of the motor mount (report of edge_treatment)
# Cooling fins of the motor mount (owner, 2026-12-21: horizontal fins over the face toward End B, carved out of the
# plate, as on the dual motor mount of the repository prototyping.rc.dualmotor and the original motor mount in the
# manual of the T410R; no material is added, the face toward End B stays where it is). Rows of horizontal grooves are
# milled into the face toward End B, FIN_GROOVE deep, from the top edge down to FIN_Z_MIN; the ribs between them are
# the fins (fin_rows: the rows through the long hole of the motor shaft fill its height). A row that crosses the long
# hole of the motor shaft goes through it; a row that passes near it keeps FIN_WALL. In each row the other keep-out
# areas split the groove into segments: FIN_WALL to the U-notch of the bearing, the threads M3 (from below: H09, H10;
# cap screws from above) and the inner edge of the tall part above the low part, SCREW_CLEAR to the seats of the motor
# screw heads (SCREW_HEAD_D along the whole long hole: any motor position). A segment that reaches the outer end of the
# tall part is open there, the others have round ends; segments shorter than FIN_MIN_L in the part are left out.
FIN_T, FIN_GAP = 1.5, 2.0                           # smallest thickness of a fin, width of a groove (end mill 2.0 mm)
FIN_GROOVE = 3.0                                    # depth of the grooves from the face toward End B (3.0 mm remain)
FIN_WALL = 1.5                                      # material between a groove and a hole or a thread
FIN_Z_MIN = 5.0                                     # lowest point of a groove (chassis plate coordinates; base z = 2.0)
FIN_MIN_L = 4.0                                     # shorter grooves are left out
SCREW_HEAD_D = 5.7                                  # heads of the motor screws M3 on the face toward End B (button head)
SCREW_CLEAR = 0.5                                   # grooves to the seats of the motor screw heads
THREAD_D = 3.0                                      # outer diameter of the threads M3 in the mount


def layout(p, lp):
    """Positions on the chassis plate (y along the car, End B at y = 0): pinion axis height, end
    faces of the pinion housings, motor mount, spur gear, cup joints (back face, open end, closed end
    of the slots), metal pins and shaft ends in the centred position. Index 0: End B, 1: End A."""
    he = lp["pinion_seat_y_inner"] + lp["pinion_seat_length"]   # end face of the pinion housing
    housing = (BULKHEAD_Y["rear"] + he, BULKHEAD_Y["front"] - he)
    mount = (p["mount_y"] - p["mount_t"] / 2, p["mount_y"] + p["mount_t"] / 2)
    back = (mount[1] + p["rear_cup_gap"], housing[1] - p["cup_gap"])
    open_end = (back[0] + p["cup_length"], back[1] - p["cup_length"])
    slot_end = (open_end[0] - p["cup_slot_len"], open_end[1] + p["cup_slot_len"])
    bottom = (open_end[0] - p["cup_bore_depth"], open_end[1] + p["cup_bore_depth"])
    dp = p["pin_d"] / 2 + p["axial_play"] / 2
    pins = (slot_end[0] + dp, slot_end[1] - dp)
    r = p["ball_d"] / 2
    shaft = (pins[0] - r, pins[1] + r)
    flange = (housing[0] + p["flange_gap"], housing[0] + p["flange_gap"] + p["flange_t"])
    spur = (flange[1], flange[1] + p["spur_t"])           # spur gear on the collar, against the flange
    seat = (BULKHEAD_Y["rear"] + lp["pinion_seat_y_inner"], BULKHEAD_Y["front"] - lp["pinion_seat_y_inner"])
    return {"z": PLATE_T + lp["axis_z"], "housing": housing, "seat": seat, "mount": mount, "spur": spur, "flange": flange,
            "spur_od": (p["spur_teeth"] + 2) / p["spur_dp"] * INCH, "back": back, "open": open_end,
            "slot_end": slot_end, "bottom": bottom, "pins": pins, "shaft": shaft, "length": shaft[1] - shaft[0]}


def shaft_solid(p, length):
    """Shaft along y from 0 to length (axis x = 0, z = 0): ball ends with the fixed metal pins along x
    at their centres."""
    r, rr, neck = p["ball_d"] / 2, p["shaft_d"] / 2, 4.0
    s = cyl_y(r, r, length - r, 0, 0).fuse(cyl_y(rr, r + neck, length - r - neck, 0, 0))   # neck and rod
    for yc in (r, length - r):
        s = s.fuse(cq.Solid.makeSphere(r, cq.Vector(0, yc, 0), angleDegrees1=-90, angleDegrees2=90))
        s = s.fuse(cyl_x(p["pin_d"] / 2, -p["pin_length"] / 2, p["pin_length"] / 2, yc, 0))
    return s.clean()


def cup_solid(p):
    """Cup joint along y: back face at y = 0, open end at y = cup_length, bore for the ball end and
    two slots for the metal pin (along x, through both walls)."""
    rc, lc = p["cup_od"] / 2, p["cup_length"]
    s = cyl_y(rc, 0, lc, 0, 0)
    s = s.cut(cyl_y(p["cup_bore_d"] / 2, lc - p["cup_bore_depth"], lc + 1, 0, 0))
    s = s.cut(box(-rc - 1, rc + 1, lc - p["cup_slot_len"], lc + 1, -p["cup_slot_w"] / 2, p["cup_slot_w"] / 2))
    # back end: bore for the pinion shaft, groove for the O-ring and cross hole for the retaining pin
    bd, bdep = p["cup_back_bore"]
    g0, g1, gd = p["cup_groove"]
    f = p["press_fit_flats"] / 2                           # press fit shape of the pinion shaft: bore with two flats
    s = s.cut(cyl_y(bd / 2, -1, bdep, 0, 0).intersect(box(-bd / 2 - 1, bd / 2 + 1, -2, bdep + 1, -f, f)))
    s = s.cut(cyl_y(rc + 1, g0, g1, 0, 0).cut(cyl_y(gd / 2, g0, g1, 0, 0)))
    s = s.cut(cyl_x(p["cup_pin_d"] / 2, -rc - 1, rc + 1, (g0 + g1) / 2, 0))
    return s.clean()


def revolve_x(pts):
    """Solid of revolution about the x axis from a profile [(x, r), ...] (closed polygon, r >= 0)."""
    w = cq.Workplane("XY").polyline(pts).close()
    return w.revolve(360, (0, 0, 0), (1, 0, 0)).val()


def ring_tooth(x_tip, root, r0, r1, half_tip, half_root, ang):
    """One tooth of the ring gear (diff coordinates, diff axis along x): lofted between two profiles
    at the radii r0 and r1 (planes perpendicular to the radial direction), tip at x_tip (toward -x,
    the case side), root on the root cone x = root[0] + root[1] (r - r_od), turned by ang about x."""
    wires = []
    for r in (r0, r1):
        pitch = 2 * np.pi * r / 42.0
        xr = root[0] + root[1] * (r - root[2]) + 0.05
        pts = [(xr, r, -half_root * pitch), (x_tip, r, -half_tip * pitch), (x_tip, r, half_tip * pitch),
               (xr, r, half_root * pitch)]
        wires.append(cq.Wire.makePolygon([cq.Vector(*q) for q in pts], close=True))
    t = cq.Solid.makeLoft(wires, True)
    return t.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), ang)


def bevel_gear_z(teeth, m, delta, a_f, a_b, half, phase):
    """Straight bevel gear along +z with the apex of the pitch cone at the origin (simplified): star
    profiles in planes z = const (tips on the face cone, roots on the root cone, scaled with z, so the
    teeth converge to the apex), lofted from z = a_f (front face) to z = a_b (back face) and cut by the
    back cone (perpendicular to the pitch cone at the large end). Tooth k centred at phase + k * pitch."""
    n, dl = int(teeth), np.radians(delta)
    A = m * n / 2 / np.sin(dl)                               # cone distance
    t_tip, t_root = np.tan(dl + np.arctan(m / A)), np.tan(dl - np.arctan(1.25 * m / A))
    pitch = 2 * np.pi / n

    def profile(zz):
        pts = []
        for k in range(n):
            a0 = np.radians(phase) + k * pitch
            for r, da in ((t_root * zz, -half[1]), (t_tip * zz, -half[0]), (t_tip * zz, half[0]), (t_root * zz, half[1])):
                pts.append((r * np.cos(a0 + da * pitch), r * np.sin(a0 + da * pitch)))
        return pts
    star = (cq.Workplane("XY").workplane(offset=a_f).polyline(profile(a_f)).close()
            .workplane(offset=a_b - a_f).polyline(profile(a_b)).close().loft(ruled=True).val())
    rb = lambda zz: (A - zz * np.cos(dl)) / np.sin(dl)       # back cone: z cos + r sin <= A
    cone = cq.Workplane("XZ").polyline([(0, a_f), (rb(a_f), a_f), (rb(a_b), a_b), (0, a_b)]).close() \
        .revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return star.intersect(cone)


def diff_inner(p):
    """Inner parts of the differential in diff coordinates (centre of the spider pin at x = xc, pin
    along z): 2 side gears 14T on the hexagon press fits of the outdrives with 3 shims each, 2 spider
    gears 9T on the cross pin with 1 shim each. Returns a dict of solids."""
    xc = p["diff_center_x"]
    ns, m, af, ab = p["diff_side_gear"]
    nsp, afs, abs_ = p["diff_spider"]
    ds_ = np.degrees(np.arctan(ns / nsp))                    # pitch cone angle of the side gears (90 deg shafts)
    half = p["diff_ring_tooth_half"]
    side = bevel_gear_z(ns, m, ds_, af, ab, half, 180.0 + 180.0 / ns)
    side = side.cut(prism_hex(p["diff_press_fit_hex"], af - 1, ab + 1))
    side_case = bevel_gear_z(ns, m, ds_, af, ab, half, 0.0).cut(prism_hex(p["diff_press_fit_hex"], af - 1, ab + 1))
    spider = bevel_gear_z(nsp, m, 90.0 - ds_, afs, abs_, half, 0.0)
    pd, pl = p["diff_pin"]
    spider = spider.cut(cq.Solid.makeCylinder(pd / 2, abs_ + 2, cq.Vector(0, 0, afs - 1)))
    ry = lambda sol, ang: sol.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang)
    rx = lambda sol, ang: sol.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), ang)
    mv = lambda sol: sol.translate(cq.Vector(xc, 0, 0))
    n_sh, t_sh, id_sh, od_sh = p["diff_side_shims"]
    shims = []
    for sx in (1, -1):
        for i in range(int(n_sh)):
            x0 = ab + i * t_sh
            ring = cyl_x(od_sh / 2, x0, x0 + t_sh, 0, 0).cut(cyl_x(id_sh / 2, x0 - 1, x0 + t_sh + 1, 0, 0))
            shims.append(mv(ring if sx > 0 else ring.mirror("YZ")))
    ts, ids, ods = p["diff_spider_shim"]
    sp_shim = cq.Solid.makeCylinder(ods / 2, ts, cq.Vector(0, 0, abs_)).cut(
        cq.Solid.makeCylinder(ids / 2, ts + 2, cq.Vector(0, 0, abs_ - 1)))
    pin = cq.Solid.makeCylinder(pd / 2, pl, cq.Vector(0, 0, -pl / 2))
    return {"side gear, ring gear side": mv(ry(side, 90)), "side gear, case side": mv(ry(side_case, -90)),
            "spider gear 1": mv(spider), "spider gear 2": mv(rx(spider, 180)),
            "spider shim 1": mv(sp_shim), "spider shim 2": mv(rx(sp_shim, 180)), "cross pin": mv(pin),
            "side shims": shims, "_side_gear": side, "_spider": spider, "_spider_shim": sp_shim,
            "_side_shim": shims[0].translate(cq.Vector(-xc - ab, 0, 0))}


def prism_hex(af, z0, z1):
    """Hexagon prism along z (width across flats af) from z0 to z1."""
    return cq.Workplane("XY").workplane(offset=z0).polygon(6, af / np.cos(np.pi / 6)).extrude(z1 - z0).val()


def diff_solids(p, lp):
    """Differential in diff coordinates (x along the diff axis, x = 0 plane of the pinion axis, ring
    gear on the +x side as in the bulkhead): case, ring gear 42T with hub, 2 bearings."""
    rc, lc = p["diff_case_d"] / 2, p["diff_case_len"]
    x_tip = p["diff_ring_tip_x"]
    x_back = p["diff_ring_back_x"]
    r_od = p["diff_ring_od"] / 2
    r_in = p["diff_ring_teeth_r_in"]
    rx0, slope = p["diff_ring_root"]
    root = (rx0, slope, r_od)
    xb0, xb1 = p["diff_bearing_x"]
    rh = p["diff_hub_d"] / 2
    xt, rt = p["diff_case_taper_end"]
    x_root_in = rx0 + slope * (r_in - r_od)                 # root of the teeth at the inner radius
    rj = p["diff_journal_d"] / 2                            # journals of the hubs for the bearings
    case = revolve_x([(-xb1, 0), (-xb1, rj), (-xb0, rj), (-xb0, rh), (xt, rh), (xt, rt), (x_tip - lc, rc), (x_root_in, rc),
                      (x_root_in, 0)])
    ring = revolve_x([(x_root_in, 0), (x_root_in, r_in), (rx0, r_od), (x_back, r_od), (x_back, rh), (xb0, rh),
                      (xb0, rj), (xb1, rj), (xb1, 0)])
    n = int(p["diff_ring_teeth"])
    teeth = [ring_tooth(x_tip, root, r_in, r_od, *p["diff_ring_tooth_half"], (k + 0.5) * 360.0 / n + p["diff_ring_phase"])
             for k in range(n)]
    ring = ring.fuse(*teeth).clean()
    # inside: opening of the ring gear for the side gear, shoulder for its shims, bore for the outdrive
    xc = p["diff_center_x"]
    od_open, x_sh = p["diff_ring_opening"]
    hex_x = lambda x0, x1: prism_hex(p["diff_press_fit_hex"], x0, x1).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    ring = ring.cut(cyl_x(od_open / 2, x_root_in - 1, xc + x_sh, 0, 0)).cut(hex_x(xc + x_sh - 0.1, xb1 + 1))
    cav_r, cav_flat, x_wall = p["diff_case_cavity"]
    cavity = cyl_x(cav_r, xc + x_wall, x_root_in + 1, 0, 0).intersect(
        box(xc + x_wall - 1, x_root_in + 2, -cav_r - 1, cav_r + 1, -cav_flat, cav_flat))
    case = case.cut(cavity).cut(hex_x(-xb1 - 1, xc + x_wall + 0.1))
    pd, pl = p["diff_pin"]
    case = case.cut(cq.Solid.makeCylinder(pd / 2, pl + 0.2, cq.Vector(xc, 0, -pl / 2 - 0.1)))   # bores of the cross pin
    case = case.cut(box(xc, x_root_in + 1, -pd / 2, pd / 2, -pl / 2 - 0.1, pl / 2 + 0.1))        # slots for mounting
    nscr, rscr, d_clear, d_tap, dep = p["diff_screws"]
    for k in range(int(nscr)):
        a = np.radians(45 + k * 360 / nscr)
        yy, zz = rscr * np.cos(a), rscr * np.sin(a)
        ring = ring.cut(cyl_x(d_clear / 2, x_root_in - 1, x_back + 1, yy, zz))
        case = case.cut(cyl_x(d_tap / 2, x_root_in - dep, x_root_in + 1, yy, zz))
    d, dd, b = p["diff_bearing"]
    brg = [cyl_x(dd / 2, x0, x0 + b, 0, 0).cut(cyl_x(d / 2, x0 - 1, x0 + b + 1, 0, 0)) for x0 in (xb0, -xb1)]
    # spool (End A): solid body instead of the case and the inner gears, same ring gear, bearings and outdrives
    fl_r, fl_t, sp_r = p["spool"]
    spool = revolve_x([(-xb1, 0), (-xb1, rj), (-xb0, rj), (-xb0, rh), (xt, rh), (xt, sp_r), (x_root_in - fl_t, sp_r),
                       (x_root_in - fl_t, fl_r), (x_root_in, fl_r), (x_root_in, od_open / 2 - 0.05),
                       (xc + x_sh, od_open / 2 - 0.05), (xc + x_sh, 0)])
    he = p["diff_side_gear"][2] - 0.05                     # ends of the hexagon shafts of the outdrives (x = +-2.9)
    spool = spool.cut(hex_x(-xb1 - 1, xc - he)).cut(hex_x(xc + he, xc + x_sh + 0.1))
    for k in range(int(nscr)):
        a = np.radians(45 + k * 360 / nscr)
        spool = spool.cut(cyl_x(d_tap / 2, x_root_in - fl_t - 1, x_root_in + 0.1, rscr * np.cos(a), rscr * np.sin(a)))
    return {"case": case.clean(), "ring": ring.clean(), "bearings": brg, "inner": diff_inner(p), "spool": spool.clean()}


def outdrive_solid(p):
    """Diff outdrive along +x: back face at x = 0, open end at x = outdrive_length, bore for the end
    of the dogbone and two slots for its holding pin (along z, through both walls)."""
    lo, ro = p["outdrive_length"], p["outdrive_od"] / 2
    s = cyl_x(ro, 0, lo, 0, 0)
    sh = p["outdrive_shank"]                                # hexagon shaft: press fit of the side gear, through the hub
    hx = prism_hex(p["diff_press_fit_hex"], 0, sh + 0.01).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90)
    s = s.fuse(hx)
    s = s.cut(cyl_x(p["outdrive_bore_d"] / 2, lo - p["outdrive_bore_depth"], lo + 1, 0, 0))
    s = s.cut(box(lo - p["outdrive_slot_len"], lo + 1, -p["outdrive_slot_w"] / 2, p["outdrive_slot_w"] / 2,
                  -ro - 1, ro + 1))
    return s.clean()


def spur_gear_solid(p, lay):
    """Spur gear (chassis plate coordinates): teeth with a simplified trapezoidal profile (tip and root
    circles of the standard gear, not involute), centre bore for the pinion shaft and 4 screw holes
    for the flange of the rear pinion shaft."""
    n, m = int(p["spur_teeth"]), INCH / p["spur_dp"]
    rp = n * m / 2
    rt, rr = rp + m, rp - 1.25 * m
    tan20 = np.tan(np.radians(20.0))
    half_tip = (np.pi * m / 4 - m * tan20) / rt             # angular half widths of a tooth
    half_root = (np.pi * m / 4 + 1.25 * m * tan20) / rr
    pts = []
    for k in range(n):
        c = 2 * np.pi * k / n
        for a, r in ((c - half_root, rr), (c - half_tip, rt), (c + half_tip, rt), (c + half_root, rr)):
            pts.append((r * np.cos(a), r * np.sin(a)))
    y0, y1 = lay["spur"]
    gear = cq.Workplane("XY").polyline(pts).close().extrude(y1 - y0).val()
    gear = gear.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)   # axis along +y, from y = 0 to the thickness
    gear = gear.cut(cyl_y(p["spur_bore_d"] / 2, -1, y1 - y0 + 1, 0, 0))
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        rs = p["spur_screw_r"]
        gear = gear.cut(cyl_y(p["spur_screw_d"] / 2, -1, y1 - y0 + 1, rs * np.cos(a), rs * np.sin(a)))
    for r, dh, n, off in p["spur_holes"]:                  # lightening holes
        for k in range(int(n)):
            a = np.radians(off) + k * 2 * np.pi / n
            gear = gear.cut(cyl_y(dh / 2, -1, y1 - y0 + 1, r * np.cos(a), r * np.sin(a)))
    return gear.clean().translate(cq.Vector(0, y0, lay["z"]))


def rear_drive_line(p, lay):
    """Rear pinion shaft from the inner end of the pinion seat of the bulkhead to the cup joint, with
    the flange, the spur gear, the bearing and the motor mount with its cap (chassis plate
    coordinates): list of (name, kind, solid), with the pinion and the 2 bearings of the bulkhead.
    Not modelled: the screw of the pinion, the shims between the bearings."""
    z = lay["z"]
    rs = p["pinion_shaft_d"] / 2
    bd, bdep = p["cup_back_bore"]
    d, dd, b = p["mount_bearing"]
    m0, m1 = lay["mount"]
    yb = m1 - p["mount_lip"][0] - b                         # bearing against the lip (toward End A)
    teeth, od, root_d, plen, cone = p["pinion"]
    cs_d, cs_h = p["pinion_countersink"]
    y_pin_front = lay["seat"][0] - plen                     # pinion against the inner bearing of the bulkhead
    y0 = y_pin_front + cs_h + 0.15                          # end of the shaft below the head of the pinion screw
    y_end = lay["back"][0] + bdep - 0.5                     # end in the cup joint, 0.5 before the bottom of its bore

    def flats(y_a, y_b):
        """Press fit shape: round shaft with two flats (width across flats press_fit_flats, normals along z)."""
        f = p["press_fit_flats"] / 2
        return cyl_y(rs, y_a, y_b, 0, z).intersect(box(-rs - 1, rs + 1, y_a - 1, y_b + 1, z - f, z + f))
    shaft = flats(y0, lay["seat"][0])                                       # pinion seat
    shaft = shaft.fuse(cyl_y(rs, lay["seat"][0], lay["flange"][0], 0, z))   # 2 bearings of the bulkhead
    shaft = shaft.fuse(cyl_y(p["flange_d"] / 2, *lay["flange"], 0, z))      # flange (mounting plate of the spur gear)
    sd, sl = p["spur_spigot"]
    y_sp = lay["spur"][1] + sl
    shaft = shaft.fuse(cyl_y(sd / 2, lay["flange"][1], y_sp, 0, z))        # spigot through the spur gear
    shaft = shaft.fuse(cyl_y(p["bearing_shoulder_d"] / 2, y_sp, yb, 0, z))  # shoulder against the inner ring of the bearing
    shaft = shaft.fuse(cyl_y(rs, yb, yb + b, 0, z))                         # bearing in the motor mount
    shaft = shaft.fuse(flats(yb + b, y_end))                                # cup joint seat
    yp = lay["back"][0] + sum(p["cup_groove"][:2]) / 2                      # retaining pin in the groove
    shaft = shaft.cut(cyl_x(p["cup_pin_d"] / 2, -rs - 1, rs + 1, yp, z))       # cross hole of the retaining pin
    ret_pin = cyl_x(p["cup_pin_d"] / 2, -p["cup_pin_length"] / 2, p["cup_pin_length"] / 2, yp, z)
    shaft = shaft.cut(cyl_y(p["tap_d"] / 2, y0 - 0.1, y0 + p["pinion_thread_depth"], 0, z))  # axial thread M3
    for k in range(4):     # threads M3 of the 4 screws of the spur gear in the flange (tap drill, through)
        ang = np.pi / 4 + k * np.pi / 2
        rs = p["spur_screw_r"]
        shaft = shaft.cut(cyl_y(p["tap_d"] / 2, lay["flange"][0] - 0.1, lay["flange"][1] + 0.1, rs * np.cos(ang),
                                z + rs * np.sin(ang)))
    spur = spur_gear_solid(p, lay)
    pinion = pinion_solid(p, lay, y_pin_front, y0)
    bearing = cyl_y(dd / 2, yb, yb + b, 0, z).cut(cyl_y(d / 2, yb - 1, yb + b + 1, 0, z))
    lp = load_params(LOWER)
    ys = lay["seat"][0]                                     # 2 bearings in the pinion seat of the bulkhead
    bulk = [cyl_y(dd / 2, y, y + b, 0, z).cut(cyl_y(d / 2, y - 1, y + b + 1, 0, z))
            for y in (ys, ys + b + lp["pinion_rib_t"])]
    mount = motor_mount_solid(p, lay)
    cap = motor_mount_cap_solid(p, lay)
    return [("rear pinion shaft with flange", "drive", shaft.clean()), ("spur gear", "drive", spur.clean()),
            ("pinion", "drive", pinion),
            ("retaining pin of the cup joint End B", "drive", ret_pin),
            ("bearing in the bulkhead, inner", "drive", bulk[0].clean()),
            ("bearing in the bulkhead, outer", "drive", bulk[1].clean()),
            ("bearing in the motor mount", "drive", bearing.clean()), ("motor mount", "mount", mount.clean()),
            ("cap of the motor mount", "mount", cap)]


def flats_section(p, z, y_a, y_b):
    """Press fit shape of the pinion shafts: round 5.0 with two flats (width across the flats
    press_fit_flats, normals along z), along y from y_a to y_b."""
    rs, f = p["pinion_shaft_d"] / 2, p["press_fit_flats"] / 2
    return cyl_y(rs, y_a, y_b, 0, z).intersect(box(-rs - 1, rs + 1, y_a - 1, y_b + 1, z - f, z + f))


def front_drive_line(p, lay):
    """Front pinion shaft at End A with the pinion, the 2 bearings of the bulkhead
    and the retaining pin of the cup joint (chassis plate coordinates). Built at End B like the
    rear pinion shaft, without flange, spur gear and motor mount, and turned by 180 degrees about z
    onto End A (the front bulkhead is the same part, turned by 180 degrees)."""
    z = lay["z"]
    rs = p["pinion_shaft_d"] / 2
    bd, bdep = p["cup_back_bore"]
    d, dd, b = p["mount_bearing"]
    teeth, od, root_d, plen, cone = p["pinion"]
    cs_d, cs_h = p["pinion_countersink"]
    seat = lay["seat"][0]
    y_front = seat - plen
    y0 = y_front + cs_h + 0.15
    back = lay["housing"][0] + p["cup_gap"]                 # back face of the cup joint (End B equivalent)
    y_end = back + bdep - 0.5
    shaft = flats_section(p, z, y0, seat).fuse(cyl_y(rs, seat, back, 0, z)).fuse(flats_section(p, z, back, y_end))
    yp = back + sum(p["cup_groove"][:2]) / 2
    shaft = shaft.cut(cyl_x(p["cup_pin_d"] / 2, -rs - 1, rs + 1, yp, z))
    shaft = shaft.cut(cyl_y(p["tap_d"] / 2, y0 - 0.1, y0 + p["pinion_thread_depth"], 0, z))
    pin = cyl_x(p["cup_pin_d"] / 2, -p["cup_pin_length"] / 2, p["cup_pin_length"] / 2, yp, z)
    pinion = pinion_solid(p, lay, y_front, y0)
    lp = load_params(LOWER)
    bulk = [cyl_y(dd / 2, y, y + b, 0, z).cut(cyl_y(d / 2, y - 1, y + b + 1, 0, z))
            for y in (seat, seat + b + lp["pinion_rib_t"])]
    shift = BULKHEAD_Y["front"] + BULKHEAD_Y["rear"]

    def to_a(solid):
        return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(cq.Vector(0, shift, 0))
    return [("front pinion shaft End A", "drive", to_a(shaft.clean())), ("pinion End A", "drive", to_a(pinion)),
            ("bearing in the bulkhead End A, inner", "drive", to_a(bulk[0].clean())),
            ("bearing in the bulkhead End A, outer", "drive", to_a(bulk[1].clean())),
            ("retaining pin of the cup joint End A", "drive", to_a(pin)),
            ("front pinion shaft (End B frame)", "export", shaft.clean())]


def pinion_solid(p, lay, y_front, y_shaft):
    """Pinion (chassis plate coordinates): simplified straight bevel gear (tooth profile with
    straight flanks, scaled toward the apex of the pitch cone), back face against the inner bearing of the bulkhead,
    bore with the press fit shape of the shaft, countersink and hole for the screw M3x6 (manual step 5)."""
    z = lay["z"]
    teeth, od, root_d, plen, cone = p["pinion"]
    n = int(teeth)
    # straight bevel gear: the tooth profile shrinks toward the apex of the pitch cone (teeth converge to the apex)
    m = od / (n + 2 * np.cos(np.radians(cone)))             # module at the back end
    apex = (m * n / 2) / np.tan(np.radians(cone))           # back face to the apex of the pitch cone
    scale = (apex - plen) / apex                             # size of the front profile

    def profile(f):
        pts = []
        for k in range(n):
            a, pitch = 2 * np.pi * k / n, 2 * np.pi / n
            for r, da in ((root_d / 2, -0.30), (od / 2, -0.11), (od / 2, 0.11), (root_d / 2, 0.30)):
                pts.append((f * r * np.cos(a + da * pitch), f * r * np.sin(a + da * pitch)))
        return pts
    g = (cq.Workplane("XY").polyline(profile(1.0)).close().workplane(offset=plen).polyline(profile(scale)).close()
         .loft(ruled=True).val())
    g = g.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, y_front + plen, z))   # back face at the seat
    rs, f = p["pinion_shaft_d"] / 2, p["press_fit_flats"] / 2
    bore = cyl_y(rs, y_shaft, y_front + plen + 1, 0, z).intersect(box(-rs - 1, rs + 1, y_shaft - 1, y_front + plen + 2,
                                                                       z - f, z + f))
    cs_d, cs_h = p["pinion_countersink"]
    g = g.cut(bore).cut(cyl_y(1.6, y_front - 1, y_shaft + 0.1, 0, z))
    g = g.cut(cq.Solid.makeCone(cs_d / 2, 1.6, cs_h, cq.Vector(0, y_front - 0.001, z), cq.Vector(0, 1, 0)))
    return g.clean()


def arc3(c, r, a0, a1):
    """Arc around c with radius r from the angle a0 to a1 (degrees): (start, middle, end)."""
    pt = lambda a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
    return [pt(a0), pt((a0 + a1) / 2), pt(a1)]


def mount_outline(p, lay):
    """Outline of the motor mount in the x-z plane (photos of the owner): base, outer end with rounded corners, top of
    the tall part, upper inner corner with one radius (round shoulder, below the end of the top brace), inner edge of
    the tall part with the fillet to the top face of the low part, top face of the low part to the hook beside the
    bearing seat, underside of the hook down to the base.
    Returns the list of the outline segments as (kind, points) with kind "line", "arc" (start, middle, end) or "spline"."""
    xa, xb = p["mount_x"]
    zt, zl, xs = p["mount_top"], p["mount_low_top"], p["mount_step_x"]
    r_out, r_in, r_bot, r_fil = p["mount_corners"]
    xr, zr = p["mount_brace_relief"]
    hook = [tuple(q) for q in p["mount_hook"]]
    c45 = math.sqrt(0.5)
    assert zt - r_in + math.sqrt(r_in ** 2 - (xr - xs - r_in) ** 2) <= zr, "the upper inner corner must stay below the top brace"
    seg = [("line", [(xa, PLATE_T), (xb - r_bot, PLATE_T)]),
           ("arc", [(xb - r_bot, PLATE_T), (xb - r_bot + r_bot * c45, PLATE_T + r_bot - r_bot * c45), (xb, PLATE_T + r_bot)]),
           ("line", [(xb, PLATE_T + r_bot), (xb, zt - r_out)]),
           ("arc", [(xb, zt - r_out), (xb - r_out + r_out * c45, zt - r_out + r_out * c45), (xb - r_out, zt)]),
           ("line", [(xb - r_out, zt), (xs + r_in, zt)]),
           ("arc", arc3((xs + r_in, zt - r_in), r_in, 90.0, 180.0)),           # upper inner corner (round shoulder)
           ("line", [(xs, zt - r_in), (xs, zl + r_fil)]),
           ("arc", [(xs, zl + r_fil), (xs - r_fil + r_fil * c45, zl + r_fil - r_fil * c45), (xs - r_fil, zl)]),
           ("line", [(xs - r_fil, zl), (hook[0][0] + 0.5, zl)]),
           ("arc", [(hook[0][0] + 0.5, zl), (hook[0][0] + 0.5 - 0.5 * c45, zl - 0.5 + 0.5 * c45), (hook[0][0], zl - 0.5)]),
           ("spline", [(hook[0][0], zl - 0.5)] + hook[1:]),
           ("line", [hook[-1], (xa, PLATE_T)])]
    return seg


def motor_axis_range(p):
    """Range of the motor axis across the car: the long hole of the motor shaft and the long holes of the 2 motor
    screws (25 apart, 11.2 above and below the axis, so 5.55 before and behind it along x) must all allow it."""
    dz, up, lo = p["motor_screw_slots"]
    dx = math.sqrt((p["motor_screw_spacing"] / 2) ** 2 - dz ** 2)
    x0, x1 = p["motor_slot_x"]
    return max(x0, up[0] + dx, lo[0] - dx), min(x1, up[1] + dx, lo[1] - dx)


def mount_prism(p, lay, y1, length):
    """Outline of the motor mount (mount_outline) extruded from y = y1 toward -y by length."""
    seg = mount_outline(p, lay)
    wp = cq.Workplane("XZ").moveTo(*seg[0][1][0])
    for kind, q in seg:
        if kind == "line":
            wp = wp.lineTo(*q[1])
        elif kind == "arc":
            wp = wp.threePointArc(q[1], q[2])
        else:
            wp = wp.spline(q[1:], includeCurrent=True)
    return wp.close().extrude(length).val().translate(cq.Vector(0, y1, 0))        # XZ: extrusion toward -y


def fin_keepouts(p, lay):
    """Areas of the face toward End B (x-z plane) that the grooves of the fins keep clear of, with the clearance
    included: list of (name, kind, data). kind "stadium": (x0, x1, z, r), the centre line of a long hole or of a circle
    from x0 to x1 at the height z, widened by r; kind "below": (x0, x1, z_top), from the base up to z_top; kind "above":
    (x0, x1, z_bottom), from z_bottom up through the top; kind "hole": (x0, x1, z, r), a long hole of radius r that a
    groove crosses or keeps FIN_WALL from."""
    z = lay["z"]
    dz, up, lo = p["motor_screw_slots"]
    seat = SCREW_HEAD_D / 2 + SCREW_CLEAR
    rt = THREAD_D / 2 + FIN_WALL
    rn = p["mount_notch_d"] / 2 + FIN_WALL
    xi = p["mount_step_x"] + FIN_WALL                                   # inner edge of the tall part above the low part
    keep = [("U-notch of the bearing", "stadium", (0.0, 0.0, z, rn)),
            ("U-notch of the bearing", "above", (-rn, rn, z)),
            ("inner edge of the tall part", "above", (-xi, xi, p["mount_low_top"])),
            ("long hole of the motor shaft", "hole", (*p["motor_slot_x"], z, p["motor_shaft_slot_w"] / 2)),
            ("seat of the upper motor screw", "stadium", (*up, z + dz, seat)),
            ("seat of the lower motor screw", "stadium", (*lo, z - dz, seat))]
    for x, _ in p["mount_bottom_screws"]:                               # threads from below (H09, H10)
        keep.append(("thread M3 from below", "below", (x - rt, x + rt, PLATE_T + p["mount_tap_depth"] + FIN_WALL)))
    for x, _ in p["cap_screws"]:                                        # threads of the cap screws from above
        keep.append(("thread M3 of the cap screw", "above", (x - rt, x + rt,
                                                             p["mount_low_top"] - p["mount_tap_depth"] - FIN_WALL)))
    return keep


def keepout_span(kind, data, z0, z1):
    """Part of the x axis that a keep-out area blocks within the band z = z0 to z1: (x0, x1) or None."""
    if kind == "below":
        x0, x1, zt = data
        return (x0, x1) if z0 < zt else None
    if kind == "above":
        x0, x1, zb = data
        return (x0, x1) if z1 > zb else None
    x0, x1, zc, r = data
    d = 0.0 if z0 <= zc <= z1 else min(abs(z0 - zc), abs(z1 - zc))
    if kind == "hole":
        if d < r:
            return None                                                 # the groove crosses the hole
        r += FIN_WALL                                                   # near the hole: wall FIN_WALL
    if d >= r - 1e-9:
        return None
    h = math.sqrt(r * r - d * d)
    return x0 - h, x1 + h


def fin_rows(p, lay):
    """Rows of the grooves (z0, z1), from the top down: in the height of the long hole of the motor shaft as many
    grooves as fit with fins of at least FIN_T, the top one flush with the top of the hole and the bottom one flush with
    its bottom, the fins between them of equal thickness; above the hole grooves up to the top edge with fins of equal
    thickness (at least FIN_T, one at the top edge); below the hole grooves every FIN_GAP + FIN_T down to FIN_Z_MIN."""
    r = p["motor_shaft_slot_w"] / 2
    hb, ht = lay["z"] - r, lay["z"] + r
    n = int((ht - hb + FIN_T) // (FIN_GAP + FIN_T))
    t = (ht - hb - n * FIN_GAP) / (n - 1)
    rows = [(ht - FIN_GAP - k * (FIN_GAP + t), ht - k * (FIN_GAP + t)) for k in range(n)]
    space = p["mount_top"] - ht
    m = int((space - FIN_T) // (FIN_GAP + FIN_T))
    ta = (space - m * FIN_GAP) / (m + 1)
    rows += [(ht + ta + k * (FIN_GAP + ta), ht + ta + k * (FIN_GAP + ta) + FIN_GAP) for k in range(m)]
    z1 = hb - FIN_T
    while z1 - FIN_GAP >= FIN_Z_MIN - 1e-6:
        rows.append((z1 - FIN_GAP, z1))
        z1 -= FIN_GAP + FIN_T
    return sorted(rows, reverse=True)


def groove_solid(lay, z0, z1, x0, x1):
    """One groove from x0 to x1 (round ends) in the band z0 to z1, FIN_GROOVE deep from the face toward End B."""
    m0 = lay["mount"][0]
    return cq.Workplane("XZ").center((x0 + x1) / 2, (z0 + z1) / 2).slot2D(x1 - x0, z1 - z0) \
        .extrude(FIN_GROOVE + 1).val().translate(cq.Vector(0, m0 + FIN_GROOVE, 0))       # XZ: extrusion toward -y


def fin_grooves(p, lay):
    """Grooves of the cooling fins in the rows of fin_rows, from the top down over the whole width of the mount: list
    of (z0, z1, x0, x1, limit at x0, limit at x1, length in the part). In each row the keep-out areas split the row
    into segments; a segment that reaches the outer end is open there, the others have round ends (end mill). The rows
    in the height of the long hole of the motor shaft cross it. Segments shorter than FIN_MIN_L in the part are left
    out (on the side of the hook all of them)."""
    keep = fin_keepouts(p, lay)
    m0 = lay["mount"][0]
    xe = p["mount_x"][1] + 2.0                                          # beyond the outline: open end
    prism = mount_prism(p, lay, m0 + FIN_GROOVE, FIN_GROOVE)
    out = []
    for z0, z1 in fin_rows(p, lay):
        spans = sorted((sp, nm) for nm, k, d in keep if (sp := keepout_span(k, d, z0, z1)))
        x, lim = -xe, "outline"
        for (b0, b1), nm in spans + [((xe, xe), "outline")]:
            if b0 > x:
                g = groove_solid(lay, z0, z1, x, b0)
                length = g.intersect(prism).Volume() / (FIN_GAP * FIN_GROOVE)
                if length >= FIN_MIN_L:
                    out.append((z0, z1, x, b0, lim, nm, length))
            if b1 > x:
                x, lim = b1, nm
    return out


def motor_mount_solid(p, lay):
    """Motor mount for 540 motors as the original part (manual step 10, photos of the owner), chassis plate
    coordinates: outline with the hook beside the bearing seat (low part) and the tall part on the motor side, bearing
    seat (U-shaped notch with the lip), long hole of the motor shaft at the height of the pinion axis, 2 diagonal long
    holes of the motor screws (extended as far as the part allows), threads M3 from below (H09, H10) and from the top
    (screws of the cap), cooling fins toward End B (grooves of fin_grooves; owner, 2026-12-21)."""
    z, (m0, m1) = lay["z"], lay["mount"]
    zl = p["mount_low_top"]
    raw = mount_prism(p, lay, m1, m1 - m0)
    rb, (lw, ld) = p["mount_notch_d"] / 2, p["mount_lip"]
    dz, up, lo = p["motor_screw_slots"]
    ws, wm = p["motor_screw_slot_w"], p["motor_shaft_slot_w"]
    rt, dep = p["tap_d"] / 2, p["mount_tap_depth"]

    def long_hole(x0, x1, zc, w):
        """Long hole through the plate: centres of the end radii at x0 and x1, width w."""
        h = cq.Workplane("XZ").center((x0 + x1) / 2, zc).slot2D(x1 - x0 + w, w).extrude(p["mount_t"] / 2 + 1, both=True)
        return h.val().translate(cq.Vector(0, p["mount_y"], 0))

    grooves = [groove_solid(lay, z0, z1, x0, x1) for z0, z1, x0, x1, _, _, _ in fin_grooves(p, lay)]

    def features(s):
        """Bearing seat (U notch with the lip), long holes of the motor shaft and the motor screws, threads M3 (tap
        drill): screws from below through the chassis plate (H09, H10) and screws M3x18 of the cap; grooves of the
        cooling fins."""
        s = s.cut(cyl_y(rb, m0 - 1, m1 - lw, 0, z)).cut(box(-rb, rb, m0 - 1, m1 - lw, z, zl + 1))   # U notch, bearing
        s = s.cut(cyl_y(ld / 2, m1 - lw - 1, m1 + 1, 0, z)).cut(box(-ld / 2, ld / 2, m1 - lw - 1, m1 + 1, z, zl + 1))  # lip
        for hx0, hx1, hz, hr in [(*p["motor_slot_x"], z, wm / 2), (*up, z + dz, ws / 2), (*lo, z - dz, ws / 2)]:
            s = s.cut(long_hole(hx0, hx1, hz, 2 * hr))
        for x, y in p["mount_bottom_screws"]:
            s = s.cut(cyl_z(rt, PLATE_T - 1, PLATE_T + dep, x, y))
        for x, y in p["cap_screws"]:
            s = s.cut(cyl_z(rt, zl - dep, zl + 1, x, y))
        for g in grooves:
            s = s.cut(g)
        return s.clean()
    # edge chamfers (owner, 2026-11-24): chamfer on each sharp outer edge, no radii; the bottom face (contact face to
    # the chassis plate, with the entries of the threads from below) and its edges stay sharp. The edges of the outline
    # on both faces form one tangent chain (the kernel chamfers it as a whole): chamfered in one step before the
    # features, the edges of the notch, the lip and the holes after them (edge_treatment). The kernel carries chamfers
    # along tangent edges into the bottom face, so the strip of the unchamfered part along the bottom face (chamfer
    # height) is restored at the end
    ch, ang = p["mount_edge_chamfer"]
    s = raw.chamfer(ch, None, [e for e in raw.Edges() if min(abs(e.Center().y - m0), abs(e.Center().y - m1)) < 1e-6])
    keep = [box(-200, 200, -200, 600, PLATE_T - 0.05, PLATE_T + 0.05)]                    # bottom face: sharp
    s, EDGE_REPORT["motor mount"] = ET.treat(features(s), ch, None, keep, ang)
    s = s.fuse(features(raw).intersect(box(-200, 200, m0 - 1, m1 + 1, PLATE_T - 1, PLATE_T + ch + 0.001))).clean()
    return s


def motor_mount_cap_solid(p, lay):
    """Cap of the motor mount (second part of the motor mount set, manual step 25, photos of the owner), chassis plate
    coordinates: block between the low part of the motor mount and the top brace with a rectangular notch across its
    top face, 2 through holes for the screws M3x18 from the top brace into the motor mount and a thread M3 in the
    bottom of the notch for the set screw M3x3 on the outer ring of the bearing."""
    m0, m1 = lay["mount"]
    z0 = p["mount_low_top"]
    z1, w = z0 + p["cap_h"], p["cap_w"] / 2
    nw, nd = p["cap_notch"]
    s = box(-w, w, m0, m1, z0, z1).cut(box(-nw / 2, nw / 2, m0 - 1, m1 + 1, z1 - nd, z1 + 1))
    for x, y in p["cap_screws"]:
        s = s.cut(cyl_z(p["cap_hole_d"] / 2, z0 - 1, z1 + 1, x, y))
    s = s.cut(cyl_z(p["tap_d"] / 2, z0 - 1, z1, 0, p["mount_y"]))                       # thread M3, set screw
    return s.clean()


def parts_in_plate(p=None, lp=None):
    """Parts in the coordinates of the chassis plate: list of (name, kind, solid). kind: "shaft"
    (with the fixed metal pins); "cup" (cup
    joints and diff outdrives), "drive" (rear pinion shaft, spur gear, bearing), "mount" (motor
    mount)."""
    p = p or load_params(PARAMS)
    lp = lp or load_params(LOWER)
    lay = layout(p, lp)
    z = lay["z"]
    zrot = (cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
    cup = cup_solid(p)
    parts = [("centre driveshaft", "shaft", shaft_solid(p, lay["length"]).translate(cq.Vector(0, lay["shaft"][0], z))),
             ("cup joint End B", "cup", cup.translate(cq.Vector(0, lay["back"][0], z))),
             ("cup joint End A", "cup", cup.rotate(*zrot).translate(cq.Vector(0, lay["back"][1], z)))]
    parts += rear_drive_line(p, lay)
    parts += [q for q in front_drive_line(p, lay) if q[1] != "export"]
    od = outdrive_solid(p)
    xo = lp["body_half_width"] + p["outdrive_gap"]
    ds = diff_solids(p, lp)
    for label, yd, rot in (("End B", BULKHEAD_Y["rear"] + lp["diff_axis_y"], False),
                           ("End A", BULKHEAD_Y["front"] - lp["diff_axis_y"], True)):
        def place(solid):
            q = solid.rotate(*zrot) if rot else solid
            return q.translate(cq.Vector(0, yd, z))
        if label == "End A":                                 # front: spool instead of the differential
            parts.append(("spool End A", "diff", place(ds["spool"])))
        else:
            parts.append((f"diff case {label}", "diff", place(ds["case"])))
        parts.append((f"ring gear 42T {label}", "drive", place(ds["ring"])))
        for i, bsol in enumerate(ds["bearings"]):
            parts.append((f"diff bearing {label} {'ring gear side' if i == 0 else 'case side'}", "drive",
                          place(bsol)))
        for key, sol in ds["inner"].items():
            if key.startswith("_") or label == "End A":
                continue
            if key == "side shims":                          # 3 shims per side gear, one solid per pack in the assembly
                packs = (ds["inner"]["side shims"][:3], ds["inner"]["side shims"][3:])
                for side_name, pack in zip(("ring gear side", "case side"), packs):
                    parts.append((f"diff shims of the side gear {label} {side_name}", "drive",
                                  place(pack[0].fuse(*pack[1:]).clean())))
                continue
            parts.append((f"diff {key} {label}", "drive", place(sol)))
    for label, yd in (("End B", BULKHEAD_Y["rear"] + lp["diff_axis_y"]), ("End A", BULKHEAD_Y["front"] - lp["diff_axis_y"])):
        for sx, side in ((1, "+x"), (-1, "-x")):
            s = od if sx > 0 else od.rotate(*zrot)
            parts.append((f"diff outdrive {label} {side}", "cup", s.translate(cq.Vector(sx * xo, yd, z))))
    return parts


def section_polys(solid, normal="x", offset=0.0):
    """Polygons of the section of a solid: plane x = offset with the coordinates (y, z), or plane
    y = offset with the coordinates (x, z). List of (outer, points)."""
    from OCP.BRepTools import BRepTools_WireExplorer
    if normal == "x":
        plane = cq.Face.makePlane(800, 800, cq.Vector(offset, 150, 0), cq.Vector(1, 0, 0))
        uv = (lambda v: v.y)
    else:
        plane = cq.Face.makePlane(800, 800, cq.Vector(0, offset, 0), cq.Vector(0, 1, 0))
        uv = (lambda v: v.x)
    out = []
    for f in solid.intersect(plane).Faces():
        for outer, wire in [(True, f.outerWire())] + [(False, w) for w in f.innerWires()]:
            ex = BRepTools_WireExplorer(wire.wrapped)
            poly, count = [], 0

            def gap(a, b):
                return float(np.hypot(*(np.array(a) - np.array(b))))
            while ex.More():
                ed = cq.Edge(ex.Current())
                n = 2 if ed.geomType() == "LINE" else 40
                seg = [(uv(ed.positionAt(k / (n - 1))), ed.positionAt(k / (n - 1)).z) for k in range(n)]
                if count == 1 and min(gap(seg[0], poly[0]), gap(seg[-1], poly[0])) < \
                        min(gap(seg[0], poly[-1]), gap(seg[-1], poly[-1])):
                    poly.reverse()                          # first edge was in the opposite direction
                if poly and gap(seg[0], poly[-1]) > gap(seg[-1], poly[-1]):
                    seg = seg[::-1]
                poly += seg
                count += 1
                ex.Next()
            out.append((outer, poly))
    return out


def drawing(path, p, lay, items):
    """items: list of (solid, colour). Section x = 0: overview and both cup joints."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly

    polys = [(section_polys(s), c) for s, c in items]

    def draw(ax):
        for sec, col in polys:
            for outer, poly in sec:
                if outer:
                    ax.add_patch(MPoly(poly, closed=True, fc=col, ec="#1d2025", lw=0.5))
            for outer, poly in sec:
                if not outer:
                    ax.add_patch(MPoly(poly, closed=True, fc="white", ec="#1d2025", lw=0.5))
        ax.set_aspect("equal")
        ax.grid(True, color="#eeeeee", lw=0.5)

    def dim(ax, a, b, y, text, below=False):
        ax.annotate("", (a, y), (b, y), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text((a + b) / 2, y + (-0.4 if below else 0.3), text, ha="center", va="top" if below else "bottom",
                fontsize=7.5)

    z = lay["z"]
    fig = plt.figure(figsize=(15, 10))
    fig.suptitle("Centre driveshaft with the drive line (own design, partly based on the T410R; motor mount verified "
                 "with a test print, the other parts measures qualified)", fontsize=12, y=0.985)
    ax = fig.add_axes([0.04, 0.57, 0.92, 0.36])
    draw(ax)
    y0, y1 = lay["shaft"]
    dim(ax, y0, y1, z + 21, f"shaft {lay['length']:.2f}")
    h0, h1 = lay["housing"]
    dim(ax, h0, h1, z - 14, f"end faces of the pinion housings {h1 - h0:.2f}", below=True)
    ax.text(-4, 54, "End B (rear, motor)", fontsize=9)
    ax.text(318, 54, "End A (front)", fontsize=9, ha="right")
    ax.set_xlim(-10, 320)
    ax.set_ylim(-4, 60)
    ax.set_title("Section along the pinion axis (x = 0), height above the bottom face of the chassis plate",
                 fontsize=10, loc="left")
    pr = p["pin_d"] / 2
    for k, (end, sign) in enumerate((("End B: spur gear, motor mount and cup joint", 1),
                                     ("End A: cup joint on the front pinion shaft", -1))):
        i = 0 if sign > 0 else 1
        ax2 = fig.add_axes([0.04 + 0.64 * k, 0.075, 0.31, 0.44])
        draw(ax2)
        hy, pin, se, bk, op = lay["housing"][i], lay["pins"][i], lay["slot_end"][i], lay["back"][i], lay["open"][i]
        lo, hi = sorted((hy - sign * 8, pin + sign * 16))
        ax2.set_xlim(lo, hi)
        ax2.set_ylim(z - 21 if sign > 0 else z - 12, z + 21 if sign > 0 else z + 12)
        ax2.set_title(end, fontsize=10, loc="left")
        dim(ax2, se, pin - sign * pr, z + 6.6, f"play {abs(pin - sign * pr - se):.1f}")
        rc = p["cup_od"] / 2                                 # closed end of the slots (across the section)
        ax2.plot([se, se], [z - rc, z + 6.8], color="#1d2025", lw=0.7, ls="--")
        ax2.plot([se, op], [z + p["cup_slot_w"] / 2] * 2, color="#1d2025", lw=0.5, ls="--")
        ax2.plot([se, op], [z - p["cup_slot_w"] / 2] * 2, color="#1d2025", lw=0.5, ls="--")
        dim(ax2, bk, op, z - 6.6, f"cup joint {p['cup_length']:g}", below=True)
        dim(ax2, op, se, z - 9.6, f"slot {p['cup_slot_len']:g}", below=True)
        ax2.annotate(f"metal pin {p['pin_d']:g} x {p['pin_length']:g} (fixed)", (pin, z), (pin + sign * 9, z + 9.5),
                     fontsize=7.5, ha="center", arrowprops=dict(arrowstyle="-", lw=0.6))
        ax2.text(pin + sign * 11, z - 1.0, "shaft", ha="center", fontsize=8, color="white")
        if sign > 0:
            ax2.text(lo + 0.5, z + 19.3, "pinion housing", ha="left", fontsize=7.5)
        else:
            ax2.text(hy - sign * 4, z + 7.5, "pinion housing", ha="center", fontsize=7.5)
        if sign > 0:
            m0, m1 = lay["mount"]
            ax2.text(m1 + 0.8, 7.0, "motor\nmount", ha="left", va="center", fontsize=7.5)
            ax2.text(p["mount_y"], p["mount_low_top"] + (p["cap_h"] - p["cap_notch"][1]) / 2, "cap", ha="center",
                     va="center", fontsize=7)
            ax2.text(sum(lay["spur"]) / 2, z + lay["spur_od"] / 2 - 4, "spur\ngear", ha="center", fontsize=7.5)
            ax2.text(p["mount_y"], z - 4.2, "bearing", ha="center", va="top", fontsize=7)
            dim(ax2, m1, bk, z + 5.0, f"{p['rear_cup_gap']:g}")
        else:
            dim(ax2, hy, bk, z + 5.0, f"{p['cup_gap']:g}")
    # motor mount seen from the motor side (section y = middle of the motor mount)
    ax3 = fig.add_axes([0.37, 0.075, 0.29, 0.44])
    yv = p["mount_y"]
    for solid, col in items:
        sec = section_polys(solid, "y", yv)
        for outer, poly in sec:
            if outer:
                ax3.add_patch(MPoly(poly, closed=True, fc=col, ec="#1d2025", lw=0.5))
        for outer, poly in sec:
            if not outer:
                ax3.add_patch(MPoly(poly, closed=True, fc="white", ec="#1d2025", lw=0.5))
    from matplotlib.patches import Circle
    ax3.add_patch(Circle((0, z), lay["spur_od"] / 2, fill=False, ec="#5d636b", lw=0.7, ls="--"))
    x0, x1 = motor_axis_range(p)
    xm = (x0 + x1) / 2
    ax3.add_patch(Circle((xm, z), 18.0, fill=False, ec="#2c3e50", lw=0.7, ls=":"))
    dz = p["motor_screw_slots"][0]
    dx = math.sqrt((p["motor_screw_spacing"] / 2) ** 2 - dz ** 2)
    for xx, zz in ((xm - dx, z + dz), (xm + dx, z - dz)):                       # motor screws on the diagonal
        ax3.add_patch(Circle((xx, zz), 1.5, fill=False, ec="#2c3e50", lw=0.6, ls=":"))
    ax3.annotate("", (x0, p["mount_top"] + 2.0), (x1, p["mount_top"] + 2.0), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax3.text(xm, p["mount_top"] + 2.3, f"motor axis x = {x0:.1f} to {x1:.2f}", ha="center", va="bottom", fontsize=7.5)
    ax3.text(p["mount_x"][1] + 1.0, z + 12, "540 motor\n(dotted)", fontsize=7, ha="left")
    ax3.text(0, z + lay["spur_od"] / 2 + 0.6, f"spur gear {p['spur_teeth']:g}T (dashed)", ha="center", va="bottom",
             fontsize=7)
    ax3.text(0, 4.0, "bearing in\nthe U notch", ha="center", va="center", fontsize=7)
    ax3.annotate("cap of the motor mount (2 x M3x18 from the top brace)", (-p["cap_w"] / 2 + 1, p["mount_low_top"] + 5),
                 (-23, 48.5), fontsize=7, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.5))
    ax3.set_xlim(-24, 68)
    ax3.set_ylim(-3, 52)
    ax3.set_aspect("equal")
    ax3.grid(True, color="#eeeeee", lw=0.5)
    ax3.set_title("Motor mount from the motor side (section y = 62.48)", fontsize=10, loc="left")
    ax3.set_xlabel("x [mm] (across the car)", fontsize=8)
    fig.text(0.04, 0.006, f"Shaft {p['shaft_d']:g} mm with ball ends and fixed metal pins {p['pin_d']:g} x "
             f"{p['pin_length']:g} mm in the slots of the cup joints; total axial play {p['axial_play']:g} mm (pins to the "
             f"closed ends of the slots). Cup joints {p['cup_od']:g} / {p['cup_bore_d']:g} x {p['cup_length']:g} mm, slots "
             f"{p['cup_slot_len']:g} mm (owner).\nSpur gear {p['spur_teeth']:g}T {p['spur_dp']:g}DP ({lay['spur_od']:.1f} mm) "
             f"in the slot of the chassis plate, motor mount {p['mount_t']:g} mm (owner) for 540 motors on the holes "
             "H09/H10. Thicknesses of the spur gear and the flange, outline of the motor mount and the gaps: typical "
             "values; teeth of the spur gear simplified.\nDashed: slots of the cup joints (across the section). CAD files of the "
             "parts: cad/generic_parts (driveshaft, rear_drive, motor_mount); cup joints and diff outdrives purchased (assembly only).",
             fontsize=8, va="bottom")
    fig.savefig(path, dpi=110)
    plt.close(fig)


DIFF_DRAWING = "photos/cad_differential_drawing.png"


def diff_drawing(p, lp, path=DIFF_DRAWING):
    """Assembly pictures of the differential: complete with the pinion, section, open case,
    exploded view. Diff coordinates: x along the diff axis, pinion toward +y."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mesh_views import draw_mesh, iso_basis, subdivide
    ds = diff_solids(p, lp)
    inner = ds["inner"]
    xo = lp["body_half_width"] + p["outdrive_gap"]
    od = outdrive_solid(p)
    lay = layout(p, lp)
    yd = BULKHEAD_Y["rear"] + lp["diff_axis_y"]
    rear = {n: q for n, _, q in rear_drive_line(p, lay)}
    to_local = lambda sol: sol.translate(cq.Vector(0, -yd, -lay["z"]))
    C = {"case": P.rgb("diff"), "ring": P.rgb("gear"), "gear": (0.62, 0.63, 0.66), "bearing": P.rgb("steer"),   # palette.py
         "out": (0.3, 0.3, 0.33), "shim": P.rgb("spring"), "pin": (0.8, 0.8, 0.82), "pinion": P.rgb("gear")}
    items = [("case", ds["case"], -16, "case"), ("ring gear 42T", ds["ring"], 12, "ring"),
             ("bearing", ds["bearings"][0], 20, "bearing"), ("bearing", ds["bearings"][1], -26, "bearing"),
             ("outdrive", od.translate(cq.Vector(xo, 0, 0)), 28, "out"),
             ("outdrive", od.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(cq.Vector(-xo, 0, 0)), -34, "out"),
             ("side gear 14T", inner["side gear, ring gear side"], 5, "gear"), ("side gear 14T", inner["side gear, case side"], -6, "gear"),
             ("spider gear 9T", inner["spider gear 1"], 0, "gear"), ("spider gear 9T", inner["spider gear 2"], 0, "gear"),
             ("shim", inner["spider shim 1"], 0, "shim"), ("shim", inner["spider shim 2"], 0, "shim"),
             ("cross pin", inner["cross pin"], 0, "pin")]
    items += [("shims 3 x 0.1", sh, (7 + 0.6 * i) if i < 3 else -(8 + 0.6 * (i - 3)), "shim")
              for i, sh in enumerate(inner["side shims"])]
    pinion = ("pinion 17T", to_local(rear["pinion"]), 0, "pinion")

    def tess(sol, tol=0.02):
        v, i = sol.tessellate(tol, 0.15)
        v = np.array([[q.x, q.y, q.z] for q in v])
        return v[np.array(i)]

    def draw(ax, its, view, title, explode=0.0, clip=None):
        T, Cc = [], []
        for _, sol, ex, key in its:
            sol = sol.translate(cq.Vector(ex * explode, 0, 0)) if explode else sol
            if clip is not None:
                sol = sol.intersect(clip)
                if sol.Volume() < 1e-6:
                    continue
            t = subdivide(tess(sol), 0.7)
            T.append(t)
            Cc.append(np.tile(C[key], (len(t), 1)))
        lo, hi = draw_mesh(ax, np.concatenate(T), view, tri_colors=np.concatenate(Cc), depth_cue=0.2)
        ax.set_xlim(lo[0] - 1, hi[0] + 1)
        ax.set_ylim(lo[1] - 1, hi[1] + 1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10, loc="left")

    fig = plt.figure(figsize=(16, 19))
    fig.suptitle("Differential (End B) and spool (End A) (own design, partly based on the T410R; measures qualified, no 3D print "
                 "verification)", fontsize=12, y=0.99)
    draw(fig.add_axes([0.01, 0.66, 0.48, 0.3]), items + [pinion], iso_basis(125, 30),
         "Complete differential with bearings, outdrives and the pinion 17T (brown)")
    keep = box(-40, 40, -40, 0.0, -40, 40)
    draw(fig.add_axes([0.51, 0.66, 0.48, 0.3]), items, iso_basis(75, 20),
         "Section: case, ring gear, side gears 14T with 3 shims each,\nspider gears 9T with 1 shim each on the cross pin", clip=keep)
    open_items = [q for q in items if q[3] != "ring" and not (q[2] > 0 and q[3] in ("gear", "shim", "bearing", "out"))]
    draw(fig.add_axes([0.01, 0.34, 0.4, 0.29]), open_items, iso_basis(15, 35),
         "Open case (ring gear with its side gear removed), view from the ring gear side")
    draw(fig.add_axes([0.42, 0.34, 0.57, 0.29]), items, iso_basis(60, 22),
         "Exploded view along the diff axis (the case side gear and its shims lie in the case)", explode=1.0)
    spool_items = [q for q in items if q[3] in ("ring", "bearing", "out")] + [("spool", ds["spool"], -14, "case")]
    draw(fig.add_axes([0.01, 0.03, 0.48, 0.28]), spool_items, iso_basis(125, 30),
         "Spool at End A (front): ring gear 42T on the spool body, bearings and outdrives as on the differential")
    draw(fig.add_axes([0.51, 0.03, 0.48, 0.28]), spool_items, iso_basis(75, 20), "Spool: section", clip=keep)
    fig.text(0.01, 0.005, "Gear teeth simplified (straight flanks, tooth profile scaled toward the apex of the pitch cone). "
             "Not modelled: ribs of the case, the 4 screws M2 of the ring gear, the O-rings and the oil.", fontsize=8.5)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def drive_assembly_drawing(p, lp, path=ASSEMBLY_DRAWING):
    """Assembly pictures of the rear drive (End B) and the front drive (End A): the assembled parts in the lower
    bulkhead (upper bulkhead not shown) with the differential or the spool, and an exploded view along the pinion
    axis with the names of the parts."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import to_rgb
    from mesh_views import subdivide, draw_mesh, iso_basis
    parts = {n: s for n, _, s in parts_in_plate(p, lp)}
    lower = bulkhead_lower(lp).val()
    low_b = lower.translate(cq.Vector(0, BULKHEAD_Y["rear"], PLATE_T))
    low_a = lower.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(cq.Vector(0, BULKHEAD_Y["front"], PLATE_T))
    shaft = parts["centre driveshaft"]
    seg = lambda y0, y1: shaft.intersect(cq.Solid.makeBox(20, y1 - y0, 20, cq.Vector(-10, y0, 10)))
    C = {"pinion": P.hexcolor("gear"), "bearing": "#a0a6ad", "shaft": "#6b7078", "spur": "#7d8590", "mount": "#c9ccd1",
         "cap": "#b3b8bf", "pin": "#2e6da4", "cup": "#b8bcc2", "drive": P.hexcolor("shaft"), "bulkhead": P.hexcolor("lower"),
         "ring": "#9a9da3", "diff": "#3f4349"}                                               # colour scheme (palette.py)
    rear = [("pinion", "pinion 17T", "pinion", (0, -24, 0), "u"),
            ("bearing in the bulkhead, inner", "bearing 5x10x4, inner", "bearing", (0, -16, 0), "d"),
            ("bearing in the bulkhead, outer", "bearing 5x10x4, outer", "bearing", (0, -8, 0), "u"),
            ("rear pinion shaft with flange", "rear pinion shaft with flange", "shaft", (0, 0, 0), "d"),
            ("spur gear", "spur gear 72T 48DP", "spur", (0, 8, 0), "u"),
            ("bearing in the motor mount", "bearing 5x10x4 (motor mount)", "bearing", (0, 18, 0), "d"),
            ("motor mount", "motor mount", "mount", (0, 28, 0), "d"),
            ("cap of the motor mount", "cap of the motor mount", "cap", (0, 28, 16), "u"),
            ("retaining pin of the cup joint End B", "retaining pin 2x7.6", "pin", (0, 40, 14), "u"),
            ("cup joint End B", "cup joint", "cup", (0, 40, 0), "d"),
            (seg(75.0, 96.0), "centre driveshaft", "drive", (0, 48, 0), "u")]
    front = [("pinion End A", "pinion 17T", "pinion", (0, 22, 0), "u"),
             ("bearing in the bulkhead End A, inner", "bearing 5x10x4, inner", "bearing", (0, 15, 0), "d"),
             ("bearing in the bulkhead End A, outer", "bearing 5x10x4, outer", "bearing", (0, 8, 0), "u"),
             ("front pinion shaft End A", "front pinion shaft", "shaft", (0, 0, 0), "d"),
             ("retaining pin of the cup joint End A", "retaining pin 2x7.6", "pin", (0, -14, 14), "u"),
             ("cup joint End A", "cup joint", "cup", (0, -14, 0), "d"),
             (seg(228.0, 249.0), "centre driveshaft", "drive", (0, -24, 0), "u")]
    ctx_b = [(low_b, "bulkhead"), (parts["diff case End B"], "diff"), (parts["ring gear 42T End B"], "ring"),
             (parts["diff bearing End B ring gear side"], "bearing"), (parts["diff bearing End B case side"], "bearing")]
    ctx_a = [(low_a, "bulkhead"), (parts["spool End A"], "diff"), (parts["ring gear 42T End A"], "ring"),
             (parts["diff bearing End A ring gear side"], "bearing"), (parts["diff bearing End A case side"], "bearing")]

    def solid(key):
        return parts[key] if isinstance(key, str) else key

    def tris_of(s, colour, tol=0.03):
        v, idx = s.tessellate(tol, 0.2)
        t = subdivide(np.array([[q.x, q.y, q.z] for q in v])[np.array(idx)], 1.0)
        return t, np.tile(to_rgb(C[colour]), (len(t), 1))

    def render(ax, items, view, labels=()):
        tt, cc = zip(*[tris_of(s, colour) for s, colour in items])
        lo, hi = draw_mesh(ax, np.concatenate(tt), view, tri_colors=np.concatenate(cc), depth_cue=0.2)
        _, r, u = view
        top, bottom = hi[1] + 3, lo[1] - 3
        count = {"u": 0, "d": 0}
        for s, text, pos in labels:                             # labels above (u) and below (d), 2 levels each
            bb = s.BoundingBox()
            above, level = pos == "u", count[pos] % 2
            count[pos] += 1
            a = np.array([(bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, bb.zmax if above else bb.zmin])
            x2, y2 = a @ r, a @ u
            yt = hi[1] + 4 + 7 * level if above else lo[1] - 4 - 7 * level
            ax.plot([x2, x2], [y2, yt - 1 if above else yt + 1], color="#555", lw=0.6)
            ax.text(x2, yt, text, fontsize=8, ha="center", va="bottom" if above else "top")
            top, bottom = max(top, yt + 6), min(bottom, yt - 6)
        ax.set_xlim(lo[0] - 4, hi[0] + 4)
        ax.set_ylim(bottom, top)
        ax.set_aspect("equal")
        ax.axis("off")

    fig = plt.figure(figsize=(16, 12.5))
    fig.suptitle("Rear drive and front drive (own design, partly based on the T410R): assembled and exploded views",
                 fontsize=13, y=0.99)
    for row, (name, lst, ctx, az) in enumerate((("Rear drive (End B)", rear, ctx_b, -35), ("Front drive (End A)", front, ctx_a, 35))):
        y0 = 0.52 - row * 0.48
        ax = fig.add_axes([0.01, y0, 0.44, 0.39])
        render(ax, ctx + [(solid(k), c) for k, _, c, _, _ in lst], iso_basis(az, 32))
        ax.set_title(f"{name}, assembled: pinion 17T in the lower bulkhead (upper bulkhead not shown), meshing\nwith the "
                     f"ring gear 42T of the {'differential' if row == 0 else 'spool'}; "
                     + ("bearings, flange with the spur gear, motor mount, cup joint" if row == 0 else "bearings, cup joint")
                     + " on the shaft", fontsize=9.5, loc="left")
        ax = fig.add_axes([0.47, y0, 0.52, 0.39])
        moved = [(solid(k).translate(cq.Vector(*off)), lab, c, pos) for k, lab, c, off, pos in lst]
        render(ax, [(s, c) for s, _, c, _ in moved], iso_basis(-12 if row == 0 else 12, 22),
               [(s, lab, pos) for s, lab, _, pos in moved])
        ax.set_title(f"{name}, exploded along the pinion axis: parts in the order on the shaft, from the pinion in the "
                     "bulkhead\nto the centre driveshaft", fontsize=9.5, loc="left")
    fig.text(0.01, 0.008, "Status: motor mount with cap: verified (test print, cosmetic changes after the print); pinion shafts, "
             "pinions, spur gear, bearings and retaining pins: measures qualified, no 3D print verification;\ncup joints: "
             "completely unqualified. CAD files: cad/generic_parts (rear_drive, "
             "front_drive, motor_mount, driveshaft).", fontsize=8.5)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate the centre driveshaft and the drive line of the speedrun "
                                                 "chassis.")
    parser.parse_args()
    p, lp, up = load_params(PARAMS), load_params(LOWER), load_params(UPPER)
    lay = layout(p, lp)
    parts = {name: solid for name, _, solid in parts_in_plate(p, lp)}
    z, yb = lay["z"], lay["mount"][1] - p["mount_lip"][0] - p["mount_bearing"][2]
    exports = [   # (directory, file name, solid in part coordinates)
        ("driveshaft", "driveshaft_T410R", shaft_solid(p, lay["length"])),
        ("rear_drive", "rear_pinion_shaft_T410R",
         parts["rear pinion shaft with flange"].translate(cq.Vector(0, -lay["housing"][0], -z))),
        ("rear_drive", "retaining_pin_2x7.6",
         parts["retaining pin of the cup joint End B"].translate(cq.Vector(0, -lay["housing"][0], -z))),
        ("front_drive", "front_pinion_shaft_T410R",
         [q for q in front_drive_line(p, lay) if q[1] == "export"][0][2].translate(cq.Vector(0, -lay["housing"][0], -z))),
        ("rear_drive", f"pinion_{p['pinion'][0]:g}T", parts["pinion"].translate(cq.Vector(0, -lay["housing"][0], -z))),
        ("rear_drive", f"spur_gear_{p['spur_teeth']:g}T_T410R", parts["spur gear"].translate(cq.Vector(0, -lay["spur"][0], -z))),
        ("rear_drive", "bearing_5x10x4", parts["bearing in the motor mount"].translate(cq.Vector(0, -yb, -z))),
        ("motor_mount", "motor_mount_T410R", parts["motor mount"].translate(cq.Vector(0, -p["mount_y"], -PLATE_T))),
        ("motor_mount", "motor_mount_cap_T410R",
         parts["cap of the motor mount"].translate(cq.Vector(0, -p["mount_y"], -PLATE_T))),
        ("diff", "diff_case_T410R", diff_solids(p, lp)["case"]),
        ("diff", "ring_gear_42T_T410R", diff_solids(p, lp)["ring"]),
        ("diff", "side_gear_14T_T410R", diff_solids(p, lp)["inner"]["_side_gear"]),
        ("diff", "spider_gear_9T_T410R", diff_solids(p, lp)["inner"]["_spider"]),
        ("diff", "cross_pin_T410R", diff_solids(p, lp)["inner"]["cross pin"].translate(cq.Vector(-p["diff_center_x"], 0, 0))),
        ("diff", "shim_side_gear", diff_solids(p, lp)["inner"]["_side_shim"]),
        ("diff", "shim_spider_gear", diff_solids(p, lp)["inner"]["_spider_shim"]),
        ("diff", "spool_T410R", diff_solids(p, lp)["spool"]),
        ("diff", "bearing_10x15x4", diff_solids(p, lp)["bearings"][0].translate(cq.Vector(-p["diff_bearing_x"][0], 0, 0)))]
    for folder, name, s in exports:
        os.makedirs(f"{PARTS}/{folder}", exist_ok=True)
        stem = f"{PARTS}/{folder}/{name}"
        valid, bb, vol = s.isValid(), s.BoundingBox(), s.Volume()
        cq.exporters.export(cq.Workplane().add(s), stem + ".step")
        cq.exporters.export(cq.Workplane().add(s), stem + ".stl", tolerance=0.01, angularTolerance=0.1)
        print(f"{name}: wrote {stem}.step/.stl, solid valid: {valid}, size {bb.xlen:.2f} x {bb.ylen:.2f} x "
              f"{bb.zlen:.2f} mm, volume {vol / 1000:.2f} cm3")
    bulkheads = []
    for end in ("rear", "front"):
        for solid in (bulkhead_lower(lp).val(), bulkhead_upper(lp, up).val()):
            b = solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180) if end == "front" else solid
            bulkheads.append(b.translate(cq.Vector(0, BULKHEAD_Y[end], PLATE_T)))
    plate = cq.importers.importStep(PLATE_STEP).val()
    with open(BRACE_GEOM, encoding="utf-8") as f:
        brace_g = json.load(f)
    c = sum(brace_offset(brace_g, up["deck_screw_y"])) / 2
    brace = brace_solid(brace_g).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).translate(
        cq.Vector(0, c, PLATE_T + lp["axis_z"] + up["deck_h"]))
    items = [(plate, P.hexcolor("plate")), (brace, P.hexcolor("brace"))]                    # colour scheme (palette.py)
    items += [(b, P.hexcolor("lower") if k % 2 == 0 else P.hexcolor("upper")) for k, b in enumerate(bulkheads)]
    items += [(parts["motor mount"], "#c9ccd1"), (parts["cap of the motor mount"], "#b3b8bf"),
              (parts["rear pinion shaft with flange"], "#6b7078"),
              (parts["spur gear"], "#7d8590"), (parts["bearing in the motor mount"], "#a0a6ad"),
              (parts["cup joint End B"], "#b8bcc2"), (parts["cup joint End A"], "#b8bcc2"),
              (parts["centre driveshaft"], P.hexcolor("shaft"))]
    drawing(DRAWING, p, lay, items)
    diff_drawing(p, lp)
    print(f"Wrote {DIFF_DRAWING}")
    drive_assembly_drawing(p, lp)
    print(f"Wrote {ASSEMBLY_DRAWING}")
    print(f"Wrote {DRAWING}")

    print("layout on the chassis plate (y along the car, End B at y = 0)")
    print(f"  pinion axis: x = 0, z = {lay['z']:.2f}")
    print(f"  end faces of the pinion housings: y = {lay['housing'][0]:.2f} (End B), {lay['housing'][1]:.2f} (End A)")
    print(f"  End B: flange {lay['flange'][0]:.2f} to {lay['flange'][1]:.2f}, spur gear {lay['spur'][0]:.2f} to "
          f"{lay['spur'][1]:.2f} (outer diameter {lay['spur_od']:.2f}), motor mount {lay['mount'][0]:.2f} to "
          f"{lay['mount'][1]:.2f}")
    for i, end in enumerate(("End B", "End A")):
        print(f"  {end}: cup joint from {lay['back'][i]:.2f} to {lay['open'][i]:.2f}, closed end of the slots "
              f"{lay['slot_end'][i]:.2f}, pin {lay['pins'][i]:.2f}, end of the shaft {lay['shaft'][i]:.2f}, "
              f"space to the bottom of the bore {abs(lay['shaft'][i] - lay['bottom'][i]):.2f}")
    print(f"  centre driveshaft: length {lay['length']:.2f} (pins {abs(lay['pins'][1] - lay['pins'][0]):.2f} apart), "
          f"axial play {p['axial_play']:g} ({p['axial_play'] / 2:g} at each pin to the closed end of its slot)")
    print("checks")
    shaft_p = parts["centre driveshaft"]
    for name in ("cup joint End B", "cup joint End A"):
        print(f"  shaft / {name}: overlap {shaft_p.intersect(parts[name]).Volume():.4f} mm3")
    others = bulkheads + [plate, brace]
    for name, solid in parts.items():
        worst = max(solid.intersect(o).Volume() for o in others)
        print(f"  {name} / bulkheads, chassis plate and top brace: largest overlap {worst:.4f} mm3")
    print(f"  radial clearance of the ball ends in the cup joints: {(p['cup_bore_d'] - p['ball_d']) / 2:.3f}, pins in "
          f"the slots: {(p['cup_slot_w'] - p['pin_d']) / 2:.2f} per side, pin ends inside the cup joints: "
          f"{(p['cup_od'] - p['pin_length']) / 2:.2f}")


if __name__ == "__main__":
    main()
