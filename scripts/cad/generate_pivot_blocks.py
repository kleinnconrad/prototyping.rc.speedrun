"""Generate the pivot blocks of the speedrun chassis (own design, partly based on the T410R).

The pivot blocks hold the hinge pins of the wishbones (suspension arms). They are the owner's own
design, partly based on the T410R, and verified with a 3D printed prototype (bores 5.0 for the
hinge pins). The assembly of the speedrun chassis contains them, so that the space below the
bulkheads can be checked.

* long block: 1 piece, at the outer end of the rear axle (End B), on the holes H01/H02
* short block: 3 pieces, inner block of the rear axle (H07/H08) and both blocks of the front
  axle (H26/H27, H32/H33)

The dimensions are measurements of the owner (cad/generic_parts/pivot_block/pivot_block_parameters.json).
The distances of the mounting holes are taken from the hole pattern of the speedrun chassis
plate. Block coordinates: x along the block (across the car), y across the block (along the
car), z = 0 bottom face.

Usage (from the root directory of the repository):
    python scripts/cad/generate_pivot_blocks.py

The script writes the STEP and STL files of both blocks and the drawing
photos/cad_pivot_blocks_drawing.png. It checks the mounting holes against the holes of the
chassis plate and the clearance of the placed blocks to the bulkheads.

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
from generate_bulkhead_lower import box, bulkhead_lower, cyl_y, cyl_z, load_params  # noqa: E402
from generate_bulkhead_upper import bulkhead_upper  # noqa: E402
from generate_top_brace_speedrun import BULKHEAD_Y  # noqa: E402
import edge_treatment as ET  # noqa: E402

PARAMS = "cad/generic_parts/pivot_block/pivot_block_parameters.json"
PLATE_GEOM = "cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json"
LOWER = "cad/speedrun_parts/bulkhead/bulkhead_lower_parameters.json"
UPPER = "cad/speedrun_parts/bulkhead/bulkhead_upper_parameters.json"
OUT = "cad/generic_parts/pivot_block"
DRAWING = "photos/cad_pivot_blocks_drawing.png"
PLATE_T = 2.0
# positions on the speedrun chassis plate: (name, kind, holes of the chassis plate, end of the car)
EDGE_REPORT = {}                                            # edge treatment of the 2 kinds of blocks
POSITIONS = [("End B, outer", "long", ("H02", "H01"), "rear"),
             ("End B, inner", "short", ("H08", "H07"), "rear"),
             ("End A, inner", "short", ("H26", "H27"), "front"),
             ("End A, outer", "caster", ("H32", "H33"), "front")]
KINDS = ("long", "short", "caster")
# caster block (owner, 2026-12-01): a short block with the bores of the hinge pins higher, so the front hinge pins
# rise toward End A by caster_block[0] degrees (caster from the hinge pins, as on the original car)


def base_kind(kind):
    """Kind whose dimensions a block uses: the caster block is a short block with higher bores."""
    return "short" if kind == "caster" else kind


def dims(p, kind):
    """(length, distance of the bores, distance of the mounting holes, length of the shoulder)."""
    k = base_kind(kind)
    return (p[f"{k}_length"], p[f"{k}_pin_spacing"], p[f"{k}_mount_spacing"], p[f"{k}_shoulder_len"])


def caster_rise(p):
    """Height by which the bores of the caster block lie higher: distance of the 2 front blocks along the car
    times tan(caster_block angle); the front hinge pins then rise toward End A by that angle."""
    holes = plate_holes()
    ys = [(holes[ha][1] + holes[hb][1]) / 2 for _, _, (ha, hb), e in POSITIONS if e == "front"]
    return abs(ys[1] - ys[0]) * math.tan(math.radians(p["caster_block"][0]))


def bore_height(p, kind):
    """Height of the axis of the bores above the bottom face of the block."""
    return p["pin_h"] + (caster_rise(p) if kind == "caster" else 0.0)


def caster_trim(p):
    """Space of the lower bulkhead at End A with the clearance caster_block[1], in the coordinates of the caster
    block (the lobes of the caster block are cut with it): the lower bulkhead shifted by the clearance in 14
    directions (axes and diagonals) and united."""
    name, kind, (ha, hb), end = next(q for q in POSITIONS if q[1] == "caster")
    holes = plate_holes()
    xm, ym = (holes[ha][0] + holes[hb][0]) / 2, (holes[ha][1] + holes[hb][1]) / 2
    lower = bulkheads_at(load_params(LOWER), load_params(UPPER), end)[0]
    cl = p["caster_block"][1]
    dirs = [np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    dirs += [np.array((a, b, c_), float) / math.sqrt(3) for a in (1, -1) for b in (1, -1) for c_ in (1, -1)]
    space = lower
    for v in dirs:
        space = space.fuse(lower.translate(cq.Vector(*(v * cl))))
    space = space.translate(cq.Vector(-xm, -ym, -PLATE_T))              # plate -> block coordinates
    if BULKHEAD_Y[end] < ym:                                             # the block is turned by 180 degrees
        space = space.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
    return space


def block_solid(p, kind):
    """Solid of a pivot block in block coordinates (cadquery Solid)."""
    length, pins, mounts, shoulder = dims(p, kind)
    c, w = pins / 2, p["width"]
    zp = bore_height(p, kind)
    xs = length / 2 - shoulder                              # step from the shoulder down to the bar
    s = box(-c, c, -w / 2, w / 2, 0, p["bar_h"])
    for sx in (-1, 1):
        xa, xb = sorted((sx * xs, sx * c))
        s = s.fuse(box(xa, xb, -w / 2, w / 2, 0, p["shoulder_h"]))
        s = s.fuse(cyl_y(p["lobe_r"], -w / 2, w / 2, sx * c, zp))
        if zp > p["pin_h"]:                                 # caster block: column below the raised lobe
            xa, xb = sorted((sx * (c - p["lobe_r"]), sx * (c + p["lobe_r"])))
            s = s.fuse(box(xa, xb, -w / 2, w / 2, 0, zp))
    for sx in (-1, 1):
        # blind bores of the hinge pin seats, open at y = +w/2
        s = s.cut(cyl_y(p["pin_bore_d"] / 2, w / 2 - p["pin_bore_depth"], w / 2 + 1, sx * c, zp))
        s = s.cut(cyl_z(p["mount_hole_d"] / 2, -1, zp + p["lobe_r"] + 1, sx * mounts / 2, 0))
    if kind == "caster":
        s = s.cut(caster_trim(p))                           # lobes clear of the lower bulkhead at End A
    # chamfer on each sharp outer edge (owner, 2026-11-23: chamfers only)
    ch, ang = p["edge_chamfer"]
    s, EDGE_REPORT[kind] = ET.treat(s.clean(), ch, None, (), ang)
    return s


def plate_holes():
    with open(PLATE_GEOM, encoding="utf-8") as f:
        return {h["id"]: (h["x"], h["y"]) for h in json.load(f)["holes"]}


def blocks_in_plate(p=None):
    """Pivot blocks placed on the speedrun chassis plate (coordinates of the chassis plate, bottom
    face on the top face of the plate): list of (name, kind, solid, largest offset of the mounting
    holes to the holes of the plate). The blind bores open toward the bulkhead: blocks on the far
    side of their bulkhead (toward -y) are turned by 180 degrees about z."""
    p = p or load_params(PARAMS)
    holes = plate_holes()
    solids = {k: block_solid(p, k) for k in KINDS}
    placed = []
    for name, kind, (ha, hb), end in POSITIONS:
        (xa, ya), (xb, yb) = holes[ha], holes[hb]
        xm, ym = (xa + xb) / 2, (ya + yb) / 2
        block = solids[kind]
        if BULKHEAD_Y[end] < ym:                            # bulkhead toward -y: bores open toward -y
            block = block.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
        m = dims(p, kind)[2] / 2
        offset = max(abs((xm - m) - min(xa, xb)), abs((xm + m) - max(xa, xb)), abs(ya - yb) / 2)
        placed.append((name, kind, block.translate(cq.Vector(xm, ym, PLATE_T)), offset))
    return placed


def bulkheads_at(lp, up, end):
    """Lower and upper bulkhead at one end, in the coordinates of the chassis plate."""
    out = []
    for solid in (bulkhead_lower(lp).val(), bulkhead_upper(lp, up).val()):
        s = solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180) if end == "front" else solid
        out.append(s.translate(cq.Vector(0, BULKHEAD_Y[end], PLATE_T)))
    return out


def drawing(path, p, solids):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MPoly, Rectangle
    from OCP.BRepTools import BRepTools_WireExplorer

    def section_polys(solid):
        """Polygons (x, z) of the section at y = 0: outer wires and inner wires."""
        plane = cq.Face.makePlane(200, 200, cq.Vector(0, 0, 0), cq.Vector(0, 1, 0))
        out = []
        for f in solid.intersect(plane).Faces():
            for outer, wire in [(True, f.outerWire())] + [(False, iw) for iw in f.innerWires()]:
                ex = BRepTools_WireExplorer(wire.wrapped)
                poly = []
                while ex.More():
                    ed = cq.Edge(ex.Current())
                    n = 2 if ed.geomType() == "LINE" else 40
                    seg = [(ed.positionAt(k / (n - 1)).x, ed.positionAt(k / (n - 1)).z) for k in range(n)]
                    if poly and np.hypot(*(np.array(seg[0]) - poly[-1])) > np.hypot(*(np.array(seg[-1]) - poly[-1])):
                        seg = seg[::-1]
                    poly += seg
                    ex.Next()
                out.append((outer, poly))
        return out

    fig = plt.figure(figsize=(15, 13.5))
    fig.suptitle("Pivot blocks (own design, partly based on the T410R; verified with a 3D printed prototype)",
                 fontsize=12, y=0.985)
    w = p["width"]
    names = {"long": "1 piece: End B, outer (H01/H02)", "short": "2 pieces: End B inner, End A inner",
             "caster": f"1 piece: End A, outer (H32/H33); bores {caster_rise(p):.2f} higher, front hinge pins "
                       f"{p['caster_block'][0]:g} deg (caster), lobes trimmed at the lower bulkhead"}
    for row, kind in enumerate(KINDS):
        length, pins, mounts, shoulder = dims(p, kind)
        n = names[kind]
        zp = bore_height(p, kind)
        hmax = zp + p["lobe_r"]
        y0 = 0.68 - 0.315 * row
        # section along the block
        ax = fig.add_axes([0.04, y0, 0.6, 0.27])
        for outer, poly in section_polys(solids[kind]):
            ax.add_patch(MPoly(poly, closed=True, fc="#3b4048" if outer else "white", ec="#1d2025", lw=0.8))
        ax.set_title(f"{kind.capitalize()} block ({n}): section y = 0", fontsize=10, loc="left")
        yd = -2.5
        for k, (xd, label) in enumerate(((length / 2, f"{length:.1f}"), (pins / 2, f"{pins:.1f} (hinge pins)"),
                                         (mounts / 2, f"{mounts:.2f} (mounting holes, chassis plate)"))):
            yy = yd - 2.6 * k
            ax.annotate("", (-xd, yy), (xd, yy), arrowprops=dict(arrowstyle="<->", lw=0.8))
            ax.text(0, yy + 0.25, label, ha="center", va="bottom", fontsize=8)
        xr = length / 2 + 2
        for zz in (hmax, p["shoulder_h"], zp, p["bar_h"]):
            ax.plot([xr - 1, xr + 1], [zz, zz], color="k", lw=0.7)
            ax.text(xr + 1.5, zz, f"{zz:.1f}", va="center", fontsize=8)
        ax.text(xr - 1, hmax + 1.2, "height above the\nbottom face", fontsize=7.5, va="bottom")
        ys = hmax + 1.0
        ax.annotate("", (length / 2 - shoulder, ys), (length / 2, ys), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax.text(length / 2 - shoulder / 2, ys + 0.25, f"shoulder {shoulder:g}", ha="center", va="bottom", fontsize=8)
        ax.text(0, p["bar_h"] + 0.4, "bar", ha="center", fontsize=8)
        ax.set_xlim(-length / 2 - 3, length / 2 + 9)
        ax.set_ylim(yd - 2.6 * 3, hmax + 4.5)
        ax.set_aspect("equal")
        ax.grid(True, color="#eeeeee", lw=0.6)
        # top view
        ax2 = fig.add_axes([0.68, y0, 0.3, 0.27])
        ax2.add_patch(Rectangle((-length / 2, -w / 2), length, w, fc="#3b4048", ec="#1d2025", lw=0.8))
        for sx in (-1, 1):
            ax2.add_patch(Circle((sx * mounts / 2, 0), p["mount_hole_d"] / 2, fc="white", ec="#1d2025", lw=0.6))
            yb = w / 2 - p["pin_bore_depth"]                     # bottom of the blind bore
            for xe in (pins / 2 - p["pin_bore_d"] / 2, pins / 2 + p["pin_bore_d"] / 2):
                ax2.plot([sx * xe] * 2, [yb, w / 2], color="#bbbbbb", lw=0.6, ls="--")
            ax2.plot([sx * (pins / 2 - p["pin_bore_d"] / 2), sx * (pins / 2 + p["pin_bore_d"] / 2)], [yb, yb],
                     color="#bbbbbb", lw=0.6, ls="--")
        ax2.annotate("", (length / 2 + 1.2, -w / 2), (length / 2 + 1.2, w / 2), arrowprops=dict(arrowstyle="<->", lw=0.8))
        ax2.text(length / 2 + 1.6, 0, f"{w:.2f}", va="center", fontsize=8)
        ax2.set_title(f"Top view (blind bores {p['pin_bore_depth']:g} deep dashed, open at the top edge,\n"
                      "the side that faces the bulkhead)", fontsize=10, loc="left")
        ax2.set_xlim(-length / 2 - 2, length / 2 + 6)
        ax2.set_ylim(-w / 2 - 6, w / 2 + 6)
        ax2.set_aspect("equal")
        ax2.axis("off")
    fig.text(0.04, 0.008, f"Bores {p['pin_bore_d']:g} x {p['pin_bore_depth']:g} deep (blind, open toward the bulkhead) for the hinge pins "
             "with inserts (inserts not modelled). Mounting holes: tap drill 2.5 for the M3 countersunk screws from below\n"
             "through the chassis plate (assumed through). Heights, lengths and bores: measurements of the owner; "
             "shoulder lengths from photos.", fontsize=8, va="bottom")
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate the pivot blocks of the speedrun chassis.")
    parser.parse_args()
    p = load_params(PARAMS)
    assert abs(p["lobe_r"] - (p["long_length"] - p["long_pin_spacing"]) / 2) < 1e-9
    assert abs(p["short_length"] - (p["short_pin_spacing"] + 2 * p["lobe_r"])) < 1e-9
    assert abs(p["pin_h"] - (p["height_max"] - p["lobe_r"])) < 1e-9
    solids = {k: block_solid(p, k) for k in KINDS}
    for kind, s in solids.items():
        stem = f"{OUT}/pivot_block_{kind}_T410R"
        valid, bb, vol = s.isValid(), s.BoundingBox(), s.Volume()
        cq.exporters.export(cq.Workplane().add(s), stem + ".step")
        cq.exporters.export(cq.Workplane().add(s), stem + ".stl", tolerance=0.01, angularTolerance=0.1)
        print(f"{kind} block: wrote {stem}.step/.stl, solid valid: {valid}, size {bb.xlen:.2f} x {bb.ylen:.2f} x "
              f"{bb.zlen:.2f} mm, volume {vol / 1000:.2f} cm3")
        print(f"  edge treatment {kind} block:", EDGE_REPORT.get(kind))
    drawing(DRAWING, p, solids)
    print(f"Wrote {DRAWING}")

    lp, up = load_params(LOWER), load_params(UPPER)
    ends = {e: bulkheads_at(lp, up, e) for e in ("rear", "front")}
    print("checks (blocks on the speedrun chassis plate)")
    for (name, kind, s, offset), (_, _, holes, end) in zip(blocks_in_plate(p), POSITIONS):
        faces = cq.Compound.makeCompound(s.Faces())
        res = []
        for label, b in zip(("lower", "upper"), ends[end]):
            inter = s.intersect(b).Volume()
            dist = faces.distance(cq.Compound.makeCompound(b.Faces()))
            res.append(f"{label} bulkhead: overlap {inter:.4f} mm3, distance {dist:.2f} mm")
        print(f"  {name} ({kind}, holes {holes[0]}/{holes[1]}): mounting holes offset {offset:.3f} mm; " + "; ".join(res))


if __name__ == "__main__":
    main()
