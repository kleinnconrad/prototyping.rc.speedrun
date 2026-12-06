"""Assembly picture of the speedrun chassis: rendered picture (Cycles) of the assembly.

The picture replaces the former assembly picture of generate_speedrun_assembly.py (owner, 2026-12-05; views drawn with
matplotlib in the colours of palette.py). The colour scheme of palette.py does not apply to it.

Style as the renders of the repository prototyping.rc.leanbuild (scripts/render.py there): carbon plates with a 2x2
twill weave under a clear coat, machined aluminium, grey ground, 3 area lights, view transform AgX.

Parts: picture_parts of generate_speedrun_assembly.py (without the battery and the straps, servo shaft lower). The 4 wheels (tyres 64 x 26, rims with the measured inner diameter 45.25, wheel nuts) are
simple bodies for the picture only; they are not part of the assembly (STEP file, checks, mass). The car stands on
its tyres (axle heights of the model).

Look of the parts (picture only; materials and masses of the parts stay as in the part lists):
* chassis plate: aluminium (6082, as manufactured)
* top brace, shock towers, splitter plate, mounting plate of the splitter: carbon
* top plate of the servo mount: carbon (owner, 2026-12-05)
* bulkheads, wishbones, C-hubs, knuckles, hub carriers, steering parts (with the steering bridge; owner,
  2026-12-05), posts of the servo mount, pivot blocks, motor mount: drawn in aluminium (as the designed parts in the
  leanbuild renders); the bulkheads of the car are MJF prints from nylon PA12

Outputs (photos/):
* cad_speedrun_chassis_assembly.png: view from the front right (End A), with the wheels
* cad_speedrun_chassis_assembly_no_tyres.png: the same view without the wheels
* cad_speedrun_chassis_assembly_side.png: side view (parallel projection, End A on the right)
* cad_speedrun_chassis_assembly_top.png: top view (parallel projection, End A at the top)
* cad_speedrun_chassis_assembly_end_a.png: close-up of End A from the outer end, without the wheels, the front
  splitter and the body posts
* cad_speedrun_chassis_assembly_end_b.png: close-up of End B from the outer end, without the wheels
* cad_speedrun_chassis_assembly_drive_line.png: close-up of the drive line at End B from the middle of the car,
  without the wheels, the top brace and the shock towers

Usage (from the root directory of the repository, after the scripts of the parts, see generate_speedrun_assembly.py):
    uv run --with bpy python scripts/cad/render_speedrun_assembly.py [--reuse] [--views car,side,...] [--size 1600x1070]
        [--samples 64]

--reuse renders from the STL files of the last run (out/render/stl, written by this version of the script) and skips
the build of the parts. Each view is
rendered in its own process (build of the parts approx. 3 min, approx. 1 min per picture on 4 CPU cores).

Requires the packages cadquery and bpy (Blender as a Python module, built for one Python version: bpy 5.3 needs
Python 3.13).
"""
import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STL_DIR = "out/render/stl"
STL_TRIANGLE = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])     # record of a binary STL file
S = 0.01                                   # scene scale: 1 mm = 0.01 Blender units (as the leanbuild renders)
TYRE = (64.0, 26.0)                        # diameter and width (wheel_r of the running gear, tyres of 26 mm)
RIM = (52.0, 45.25, 2.5)                   # barrel: outer diameter, inner diameter (owner, measured); thickness of the disc
NUT = (7.0, 3.0)                           # wheel nut M4: width across the flats, height (ends at the end of the front axle)
HUB_TO_CENTRE = 6.35                       # wheel centre plane inside the outer face of the hex hub (wheel_centre_x)

# look of a group of parts (key of the assembly): material of the render
LOOK = {"plate": "alu", "lower": "alu", "upper": "alu", "brace": "carbon", "tower_front": "carbon",
        "tower_rear": "carbon", "splitter": "carbon", "splitter_mount": "carbon", "splitter_screws": "hardware",
        "battery_tray": "cap", "shaft_support": "cap", "pivot": "alu", "shaft": "steel", "cup": "pin", "drive": "steel", "mount": "alu",
        "arm": "alu", "diff": "pa12", "rodend": "rodend", "link": "pin", "upright": "alu", "axle": "steel",
        "cvd": "steel", "steer": "alu", "damper": "shock", "spring": "spring", "servo": "motor", "swaybar": "steel",
        "bodypost": "rodend", "tyre": "tyre", "rim": "rim", "nut": "pin"}
# single parts that differ from their group: (text in the part name, material), first match
LOOK_BY_NAME = (("servo mount top plate", "carbon"), ("bearing", "bearing"), ("screw", "hardware"),
                ("nut", "hardware"), ("spur gear", "pa12"), ("ring gear", "steel"), ("servo horn (aluminium", "alu"),
                ("ball stud", "pin"), ("hinge pin", "pin"))
WHEEL_KEYS = ("tyre", "rim", "nut")
SPLITTER_KEYS = ("splitter", "splitter_mount", "splitter_screws", "bodypost")
# views. Positions in mm relative to the middle of the car, z from the bottom face of the chassis plate (x to the
# right, y to End A). hide: keys of the parts left out; lens: focal length in mm, 0: parallel projection with the
# width "scale" of the longer side of the picture in mm; top: view from above, End A at the top of the picture
VIEWS = {
    "car": dict(out="photos/cad_speedrun_chassis_assembly.png", hide=(), cam=(375, 428, 288), target=(0, 0, 18),
                lens=50, size=(1600, 1070)),
    "carbare": dict(out="photos/cad_speedrun_chassis_assembly_no_tyres.png", hide=WHEEL_KEYS, cam=(375, 428, 288),
                    target=(0, 0, 18), lens=50, size=(1600, 1070)),
    "side": dict(out="photos/cad_speedrun_chassis_assembly_side.png", hide=(), cam=(800, 0, 26), target=(0, 0, 26),
                 lens=0, scale=470.0, size=(1600, 560)),
    "top": dict(out="photos/cad_speedrun_chassis_assembly_top.png", hide=(), cam=(0, 0, 800), target=(0, 0, 0),
                lens=0, scale=500.0, size=(1070, 1600), top=True),
    # close-ups as in the former assembly picture: both ends from the outer end, drive line at End B from the middle
    "end_a": dict(out="photos/cad_speedrun_chassis_assembly_end_a.png", hide=WHEEL_KEYS + SPLITTER_KEYS,
                  cam=(160, 328, 135), target=(15, 100, 16), lens=50, size=(1600, 1070)),
    "end_b": dict(out="photos/cad_speedrun_chassis_assembly_end_b.png", hide=WHEEL_KEYS, cam=(-160, -414, 135),
                  target=(-15, -186, 16), lens=50, size=(1600, 1070)),
    "drive_line": dict(out="photos/cad_speedrun_chassis_assembly_drive_line.png",
                       hide=WHEEL_KEYS + ("brace", "tower_front", "tower_rear"), cam=(-127, 51, 197),
                       target=(14, -150, 25), lens=50, size=(1600, 1070)),
}


# ---------------------------------------------------------------- stage 1: STL files of the parts (cadquery)
def wheels(parts):
    """Tyres, rims and wheel nuts on the 4 axles (picture only): list of (name, key, solid), and the wheel centres
    (y, z) of End A and End B. Axis of the wheel: centre of the wheel bearings; position along the axle: outer face of
    the hex hub."""
    import cadquery as cq
    out, centres = [], {}
    hubs = [(n, s) for n, _, s in parts if "hex hub" in n]
    bearings = {n.replace("wheel bearings 5x10x4", "hex hub 12"): s for n, _, s in parts if "wheel bearings" in n}
    if len(hubs) != 4 or set(bearings) != {n for n, _ in hubs}:
        raise SystemExit(f"expected 4 hex hubs with wheel bearings in the assembly, found {[n for n, _ in hubs]}")
    d, w = TYRE
    rim_od, rim_id, disc = RIM
    for k, (hub_name, s) in enumerate(hubs):
        bb, axis = s.BoundingBox(), bearings[hub_name].BoundingBox().center
        sgn = 1.0 if bb.center.x > 0 else -1.0
        face = bb.xmax if sgn > 0 else bb.xmin                               # outer face of the hex hub
        c = cq.Vector(face - sgn * (HUB_TO_CENTRE + w / 2), axis.y, axis.z)  # inner face of the tyre
        ax = cq.Vector(sgn, 0, 0)
        tyre = cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, w, c, ax)).edges().fillet(4.0).val()
        tyre = tyre.cut(cq.Solid.makeCylinder(rim_od / 2, w + 2, c - ax, ax))
        rim = cq.Solid.makeCylinder(rim_od / 2, w, c, ax).cut(cq.Solid.makeCylinder(rim_id / 2, w + 2, c - ax, ax))
        hub_face = cq.Vector(face, axis.y, axis.z)
        rim = rim.fuse(cq.Solid.makeCylinder(rim_id / 2 + 0.5, disc, hub_face, ax)
                       .cut(cq.Solid.makeCylinder(2.1, disc + 2, hub_face - ax, ax)))
        end = "End A" if "End A" in hub_name else "End B"
        centres[end] = (axis.y, axis.z)
        nut = (cq.Workplane("YZ", origin=hub_face + ax * disc).polygon(6, NUT[0] / math.cos(math.pi / 6)).circle(2.0)
               .extrude(sgn * NUT[1]).val())
        out += [(f"tyre {end} {k}", "tyre", tyre), (f"rim {end} {k}", "rim", rim), (f"wheel nut {end} {k}", "nut", nut)]
    return out, centres


def material(name, key):
    if key in WHEEL_KEYS:
        return LOOK[key]
    for text, mat_name in LOOK_BY_NAME:
        if text in name:
            return mat_name
    return LOOK[key]


def export(folder):
    """One STL file per part (material__number_name.stl) and scene.json: rake of the car on its tyres, ground, key
    of the part of each file."""
    import generate_speedrun_assembly as A
    parts = A.picture_parts(A.build())
    extra, centres = wheels(parts)
    os.makedirs(folder, exist_ok=True)
    for f in glob.glob(os.path.join(folder, "*.stl")):
        os.remove(f)
    lo, hi, keys = [1e9] * 3, [-1e9] * 3, {}
    for k, (name, key, s) in enumerate(parts + extra):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        file = f"{material(name, key)}__{k:03d}_{slug}.stl"
        keys[file] = key
        s.exportStl(os.path.join(folder, file), tolerance=0.02, angularTolerance=0.1)
        if key not in WHEEL_KEYS:                      # extent of the mesh (the bounding box of the solid can be larger)
            v = np.fromfile(os.path.join(folder, file), dtype=STL_TRIANGLE, offset=84)["v"].reshape(-1, 3)
            lo = [min(a, float(b)) for a, b in zip(lo, v.min(axis=0))]
            hi = [max(a, float(b)) for a, b in zip(hi, v.max(axis=0))]
    (ya, za), (yb, zb) = centres["End A"], centres["End B"]
    rake = math.atan2(zb - za, ya - yb)                # rotation about x that puts both axles at the same height
    y_mid = (lo[1] + hi[1]) / 2
    scene = {"rake_deg": math.degrees(rake), "y_mid": y_mid, "wheel_centres": centres, "extent": [lo, hi],
             "parts": len(parts), "keys": keys, "ground_z": (ya - y_mid) * math.sin(rake) + za * math.cos(rake) - TYRE[0] / 2}
    with open(os.path.join(folder, "scene.json"), "w", encoding="utf-8") as f:
        json.dump(scene, f, indent=1)
    print(f"Wrote {len(parts)} parts and {len(extra)} bodies of the wheels to {folder}: rake {scene['rake_deg']:.2f} deg, "
          f"ground {scene['ground_z']:.1f} mm, extent {[round(v, 1) for v in lo]} to {[round(v, 1) for v in hi]}")


# ---------------------------------------------------------------- stage 2: Cycles render (bpy)
def render(folder, out, view, size, samples):
    import bpy
    from mathutils import Vector

    with open(os.path.join(folder, "scene.json"), encoding="utf-8") as f:
        scene = json.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene

    def mat(name, base, rough=0.5, metal=0.0, coat=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*base, 1)
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        if coat:
            p.inputs["Coat Weight"].default_value = coat
            p.inputs["Coat Roughness"].default_value = 0.1
        return m

    def _math(nt):
        """op(operation, a, b): a math node; a and b are sockets or numbers."""
        def op(o, a, b=None):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = o
            for k, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[k].default_value = v
                else:
                    nt.links.new(v, n.inputs[k])
            return n.outputs[0]
        return op

    def carbon(tow=2.0):
        """Carbon plate: 2x2 twill of 3K tows (tow width in mm) under a glossy clear coat. The weave lies in the plane
        of each face (object coordinates in mm); warp and weft differ in colour, roughness and the direction of the
        anisotropic highlight."""
        m = mat("carbon", (0.02, 0.02, 0.022), rough=0.35, coat=1.0)
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        p.inputs["Coat Roughness"].default_value = 0.05
        op = _math(nt)
        lerp = lambda f, a, b: op("ADD", a, op("MULTIPLY", f, op("SUBTRACT", b, a)))   # noqa: E731  f = 0: a, 1: b
        tc = nt.nodes.new("ShaderNodeTexCoord")
        pos, nrm = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], pos.inputs[0])
        nt.links.new(tc.outputs["Normal"], nrm.inputs[0])
        x, y, z = pos.outputs
        flat = op("GREATER_THAN", op("ABSOLUTE", nrm.outputs[2]), 0.5)      # face of a flat plate: weave in x-y
        side_x = op("GREATER_THAN", op("ABSOLUTE", nrm.outputs[0]), 0.5)    # face square to x: weave in y-z
        # else (face square to y, for example the faces of the shock towers): weave in x-z
        u = lerp(flat, lerp(side_x, x, y), x)
        v = lerp(flat, z, y)
        iu, iv = op("FLOOR", op("DIVIDE", u, tow)), op("FLOOR", op("DIVIDE", v, tow))
        fu, fv = op("FRACT", op("DIVIDE", u, tow)), op("FRACT", op("DIVIDE", v, tow))
        k = op("FLOORED_MODULO", op("SUBTRACT", iv, iu), 4.0)           # 2x2 twill: warp on top in 2 of 4 cells
        warp = op("LESS_THAN", k, 1.5)                                  # warp runs along v, weft along u
        across = lerp(warp, fv, fu)                                     # position across the tow on top
        along = lerp(warp, op("MULTIPLY", op("ADD", op("SUBTRACT", 3.0, k), fu), 0.5),
                     op("MULTIPLY", op("ADD", k, fv), 0.5))
        bulge = op("MULTIPLY", op("POWER", op("SINE", op("MULTIPLY", across, math.pi)), 0.5),
                   op("POWER", op("SINE", op("MULTIPLY", along, math.pi)), 0.3))
        shade = op("MULTIPLY", bulge, lerp(warp, 0.55, 1.0))
        nt.links.new(op("ADD", 0.005, op("MULTIPLY", shade, 0.038)), p.inputs["Base Color"])
        nt.links.new(op("SUBTRACT", 0.5, op("MULTIPLY", shade, 0.25)), p.inputs["Roughness"])
        tan = nt.nodes.new("ShaderNodeCombineXYZ")                      # fibre direction (on the faces)
        nt.links.new(op("SUBTRACT", 1.0, warp), tan.inputs[0])
        nt.links.new(warp, tan.inputs[1])
        nt.links.new(tan.outputs[0], p.inputs["Tangent"])
        nt.links.new(op("MULTIPLY", flat, 0.8), p.inputs["Anisotropic"])
        return m

    def aluminium():
        """Machined aluminium: bright metal, the roughness varies over the part."""
        m = mat("alu", (0.91, 0.92, 0.925), rough=0.3, metal=1.0)
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        op = _math(nt)
        tc, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.06
        nz.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(op("ADD", 0.2, op("MULTIPLY", nz.outputs["Fac"], 0.16)), p.inputs["Roughness"])
        return m

    mats = {"carbon": carbon(),
            "pa12": mat("pa12", (0.33, 0.34, 0.36), rough=0.7),
            "cap": mat("pa12cap", (0.50, 0.51, 0.53), rough=0.7),
            "steel": mat("steel", (0.55, 0.56, 0.58), rough=0.3, metal=1.0),
            "bearing": mat("bearing", (0.75, 0.76, 0.78), rough=0.2, metal=1.0),
            "pin": mat("pin", (0.80, 0.80, 0.82), rough=0.2, metal=1.0),
            "hardware": mat("hardware", (0.10, 0.10, 0.11), rough=0.35, metal=1.0),
            "rodend": mat("rodend", (0.012, 0.012, 0.013), rough=0.45),
            "alu": aluminium(),
            "shock": mat("shock", (0.10, 0.10, 0.11), rough=0.3, metal=1.0),
            "spring": mat("spring", (0.9, 0.28, 0.04), rough=0.4, metal=0.6),
            "motor": mat("motor", (0.15, 0.16, 0.18), rough=0.35, metal=1.0),
            "tyre": mat("tyre", (0.015, 0.015, 0.016), rough=0.85),
            "rim": mat("rim", (0.08, 0.08, 0.09), rough=0.4, metal=0.8)}

    v = VIEWS[view]
    if "keys" not in scene:
        raise SystemExit(f"{folder} was written by an older version of this script: run without --reuse")
    cam_pos, target, lens = v["cam"], v["target"], v["lens"]
    rake = math.radians(scene["rake_deg"])
    for path in sorted(glob.glob(os.path.join(folder, "*.stl"))):
        group, name = os.path.basename(path)[:-4].split("__")
        if scene["keys"][os.path.basename(path)] in v["hide"]:
            continue
        bpy.ops.wm.stl_import(filepath=path)
        ob = bpy.context.selected_objects[0]
        ob.name = name
        # the car on its tyres: rotation about the x axis through the middle of the car, y = 0 there
        ob.scale = (S, S, S)
        ob.rotation_euler = (rake, 0, 0)
        ob.location = (0, -scene["y_mid"] * math.cos(rake) * S, -scene["y_mid"] * math.sin(rake) * S)
        ob.data.materials.append(mats[group])
        bpy.context.view_layer.objects.active = ob
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
        except Exception:
            bpy.ops.object.shade_flat()

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, scene["ground_z"] * S - 0.0005))
    bpy.context.object.data.materials.append(mat("ground", (0.80, 0.81, 0.82), rough=0.9))

    w = bpy.data.worlds.new("w")
    scn.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.9, 0.91, 0.93, 1)
    bg.inputs["Strength"].default_value = 0.45

    tgt = bpy.data.objects.new("tgt", None)
    tgt.location = Vector(target) * S
    scn.collection.objects.link(tgt)

    def light(name, loc, power, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = power, size, color
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc) * S
        scn.collection.objects.link(lo)
        c = lo.constraints.new("TRACK_TO")
        c.target = tgt
        c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"

    sgn = 1 if cam_pos[0] >= 0 else -1
    ysgn = 1 if cam_pos[1] >= 0 else -1
    light("key", (sgn * 250, ysgn * 200, 450), 260, 3.0, (1.0, 0.97, 0.93))
    light("fill", (-sgn * 380, 120, 200), 90, 4.0, (0.92, 0.95, 1.0))
    light("rim", (-sgn * 60, -420, 280), 170, 3.0)

    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    scn.collection.objects.link(cam)
    cam.location = Vector(cam_pos) * S
    cd.clip_start, cd.clip_end = 0.01, 200
    if lens:
        cd.lens = lens
    else:
        cd.type = "ORTHO"
        cd.ortho_scale = v["scale"] * S
    if v.get("top"):
        cam.rotation_euler = (0, 0, 0)                 # End A at the top of the picture
    else:
        c = cam.constraints.new("TRACK_TO")
        c.target = tgt
        c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    scn.camera = cam

    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = samples
    scn.cycles.use_adaptive_sampling = True
    scn.cycles.adaptive_threshold = 0.03
    try:
        scn.cycles.use_denoising = True
        scn.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        scn.cycles.use_denoising = False
    scn.cycles.max_bounces = 5
    scn.render.threads_mode = "AUTO"
    scn.render.resolution_x, scn.render.resolution_y = size
    scn.view_settings.view_transform = "AgX"
    try:
        scn.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scn.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    print("Wrote", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reuse", action="store_true", help="render from the STL files of the last run")
    ap.add_argument("--views", default=",".join(VIEWS), help="views, separated by commas (default: all): %(default)s")
    ap.add_argument("--size", help="size of the picture in pixels, width x height (default: size of the view)")
    ap.add_argument("--samples", type=int, default=64, help="Cycles samples per pixel")
    ap.add_argument("--stl", default=STL_DIR, help="folder of the STL files")
    ap.add_argument("--out", help="file of the picture (one view only; default: photos/)")
    ap.add_argument("--render-only", action="store_true", help=argparse.SUPPRESS)   # one view in this process
    a = ap.parse_args()
    views = a.views.split(",")
    if a.render_only:
        size = tuple(int(v) for v in a.size.split("x")) if a.size else VIEWS[views[0]]["size"]
        render(a.stl, a.out or VIEWS[views[0]]["out"], views[0], size, a.samples)
        return
    if not a.reuse:
        export(a.stl)
    for v in views:                        # bpy in its own process: one scene per process, apart from cadquery
        cmd = [sys.executable, os.path.abspath(__file__), "--render-only", "--views", v,
               "--samples", str(a.samples), "--stl", a.stl]
        if a.size:
            cmd += ["--size", a.size]
        if a.out:
            cmd += ["--out", a.out]
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
