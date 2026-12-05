"""CAD profile for tkit: summaries of CAD exports instead of raw reads, a content comparison that ignores export
timestamps (so `tkit publish` rewrites only files whose geometry changed), and detection of build scripts.

Installed into a project as .claude/tkit/profiles/cad.py. Standard library only.
Plugin interface used by tkit: info(path, data), normalize(path, data), detect(root, python, source_dirs).
"""
from __future__ import annotations

import ast
import io
import math
import re
import struct
import zipfile
from pathlib import Path


# ------------------------------------------------------------------------------------------------- info
def info(path: Path, data: bytes) -> list[str] | None:
    ext = path.suffix.lower()
    handler = {".step": _step, ".stp": _step, ".stl": _stl, ".dxf": _dxf, ".3mf": _3mf, ".obj": _obj}.get(ext)
    if not handler:
        return None
    try:
        return handler(data)
    except Exception as exc:  # a summary must never crash tkit
        return [f"could not parse it: {type(exc).__name__}: {exc}"]


def _fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _extent(lo, hi, unit="") -> str:
    size = " x ".join(_fmt(h - l) for l, h in zip(lo, hi))
    return f"extent {size}{unit} (from {tuple(_fmt(x) for x in lo)} to {tuple(_fmt(x) for x in hi)})"


def _step(data: bytes) -> list[str]:
    text = data.decode("latin-1")
    schema = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", text)
    products = list(dict.fromkeys(re.findall(r"=\s*PRODUCT\s*\(\s*'([^']*)'", text)))

    def count(kw):
        return len(re.findall(rf"=\s*{kw}\s*\(", text))

    unit = " mm" if re.search(r"SI_UNIT\s*\(\s*\.MILLI\.\s*,\s*\.METRE\.", text) else \
        " in" if "'INCH'" in text.upper() else " m" if re.search(r"SI_UNIT\s*\(\s*\$\s*,\s*\.METRE\.", text) else ""
    entities = len(re.findall(r"(?m)^#\d+\s*=", text))
    out = [f"STEP {schema.group(1) if schema else '?'}: {entities} entities, "
           f"{count('MANIFOLD_SOLID_BREP') + count('BREP_WITH_VOIDS')} solids, {count('ADVANCED_FACE')} faces"]
    if products:
        out.append(f"products ({len(products)}): " + ", ".join(products[:25]) + (" ..." if len(products) > 25 else ""))
    # extent from the B-rep vertices only: placement origins and spline control points would distort it
    num = r"([-+0-9.Ee]+)"
    points = {m.group(1): (m.group(2), m.group(3), m.group(4)) for m in re.finditer(
        rf"#(\d+)\s*=\s*CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*{num}\s*,\s*{num}\s*,\s*{num}", text)}
    vids = re.findall(r"=\s*VERTEX_POINT\s*\(\s*'[^']*'\s*,\s*#(\d+)", text)
    xyz = [tuple(map(float, points[v])) for v in vids if v in points]
    if xyz:
        lo = [min(p[i] for p in xyz) for i in range(3)]
        hi = [max(p[i] for p in xyz) for i in range(3)]
        out.append(_extent(lo, hi, unit) + " (from the vertices; curved faces may reach a little beyond)")
    return out


def _tri_stats(tris) -> tuple[int, list, list, float, float]:
    n, lo, hi, vol, area = 0, [math.inf] * 3, [-math.inf] * 3, 0.0, 0.0
    for a, b, c in tris:
        n += 1
        for p in (a, b, c):
            for i in range(3):
                if p[i] < lo[i]:
                    lo[i] = p[i]
                if p[i] > hi[i]:
                    hi[i] = p[i]
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        cx, cy, cz = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
        area += 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)
    return n, lo, hi, vol, area


def _stl(data: bytes) -> list[str]:
    binary = len(data) >= 84 and 84 + 50 * struct.unpack("<I", data[80:84])[0] == len(data)
    if binary:
        count = struct.unpack("<I", data[80:84])[0]
        tris = ((t[3:6], t[6:9], t[9:12]) for t in struct.iter_unpack("<12fH", data[84:84 + 50 * count]))
    else:
        v = [tuple(map(float, m)) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)]
        tris = zip(v[0::3], v[1::3], v[2::3])
    n, lo, hi, vol, area = _tri_stats(tris)
    if not n:
        return ["STL without triangles"]
    return [f"STL {'binary' if binary else 'ascii'}: {n} triangles",
            _extent(lo, hi),
            f"volume {abs(vol) / 1000:.2f} cm3, surface {area / 100:.1f} cm2 (if the units are mm and the mesh is closed)"]


def _dxf_pairs(data: bytes):
    lines = data.decode("latin-1").splitlines()
    for i in range(0, len(lines) - 1, 2):
        yield lines[i].strip(), lines[i + 1].strip()


DXF_UNITS = {"0": "unitless", "1": "in", "2": "ft", "4": "mm", "5": "cm", "6": "m"}


def _dxf(data: bytes) -> list[str]:
    section, expect_name, var, units = None, False, None, None
    counts: dict[str, int] = {}
    layers: set[str] = set()
    circles: dict[str, int] = {}
    lo, hi = [math.inf] * 2, [-math.inf] * 2
    ent, x, y = None, None, None

    def grow(px, py, r=0.0):
        lo[0], lo[1] = min(lo[0], px - r), min(lo[1], py - r)
        hi[0], hi[1] = max(hi[0], px + r), max(hi[1], py + r)

    for code, val in _dxf_pairs(data):
        if code == "0" and val == "SECTION":
            expect_name = True
            continue
        if expect_name and code == "2":
            section, expect_name = val, False
            continue
        if code == "0" and val == "ENDSEC":
            section = None
            continue
        if section == "HEADER":
            if code == "9":
                var = val
            elif var == "$INSUNITS" and code == "70":
                units = DXF_UNITS.get(val, val)
        elif section == "ENTITIES":
            if code == "0":
                ent = val
                counts[val] = counts.get(val, 0) + 1
            elif code == "8":
                layers.add(val)
            elif code == "10":
                x = float(val)
            elif code == "20" and x is not None:
                y = float(val)
                grow(x, y)
            elif code == "40" and ent in ("CIRCLE", "ARC") and x is not None and y is not None:
                r = float(val)
                grow(x, y, r)
                if ent == "CIRCLE":
                    d = _fmt(2 * r)
                    circles[d] = circles.get(d, 0) + 1
    out = [f"DXF: " + (", ".join(f"{n} {k}" for k, n in sorted(counts.items(), key=lambda kv: -kv[1])) or "no entities")
           + f"; layers: {', '.join(sorted(layers)) or '-'}" + (f"; units {units}" if units else "")]
    if lo[0] < math.inf:
        out.append(_extent(lo, hi))
    if circles:
        out.append("circles: " + ", ".join(f"{n} x d{d}" for d, n in sorted(circles.items(), key=lambda kv: float(kv[0]))))
    return out


def _3mf(data: bytes) -> list[str]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        models = [n for n in z.namelist() if n.lower().endswith(".model")]
        text = b"".join(z.read(n) for n in models)
    unit = re.search(rb'unit="(\w+)"', text)
    pts = [tuple(map(float, m)) for m in re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', text)]
    out = [f"3MF: {len(re.findall(rb'<object ', text))} objects, {len(pts)} vertices, "
           f"{len(re.findall(rb'<triangle ', text))} triangles, unit {unit.group(1).decode() if unit else 'mm'}"]
    if pts:
        out.append(_extent([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]))
    return out


def _obj(data: bytes) -> list[str]:
    v = [tuple(map(float, m)) for m in re.findall(rb"(?m)^v\s+(\S+)\s+(\S+)\s+(\S+)", data)]
    faces = len(re.findall(rb"(?m)^f\s", data))
    out = [f"OBJ: {len(v)} vertices, {faces} faces, {len(re.findall(rb'(?m)^[og] ', data))} objects/groups"]
    if v:
        out.append(_extent([min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]))
    return out


# ------------------------------------------------------------------------------------------------- normalize
DXF_VOLATILE = {"$TDCREATE", "$TDUCREATE", "$TDUPDATE", "$TDUUPDATE", "$TDINDWG", "$TDUSRTIMER",
                "$FINGERPRINTGUID", "$VERSIONGUID"}
ISO_TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?([+-]\d\d:\d\d|Z)?")
# Presentation entities: exporters (OCC assemblies) write them in a varying order. They are compared as a set
# of colours; everything else (the geometry) must match exactly.
STEP_STYLE = {"STYLED_ITEM", "OVER_RIDING_STYLED_ITEM", "PRESENTATION_STYLE_ASSIGNMENT", "SURFACE_STYLE_USAGE",
              "SURFACE_SIDE_STYLE", "SURFACE_STYLE_FILL_AREA", "FILL_AREA_STYLE", "FILL_AREA_STYLE_COLOUR",
              "COLOUR_RGB", "DRAUGHTING_PRE_DEFINED_COLOUR", "CURVE_STYLE", "DRAUGHTING_PRE_DEFINED_CURVE_FONT",
              "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION", "PRESENTATION_LAYER_ASSIGNMENT",
              "INVISIBILITY", "SURFACE_STYLE_RENDERING", "SURFACE_STYLE_TRANSPARENT",
              "SURFACE_STYLE_RENDERING_WITH_PROPERTIES"}


def normalize(path: Path, data: bytes) -> bytes | None:
    """Content without export timestamps, random ids and style order, or None for formats this profile doesn't know."""
    ext = path.suffix.lower()
    if ext in (".step", ".stp"):
        head, sep, rest = data.partition(b"DATA;")
        head = re.sub(rb"FILE_NAME\s*\(.*?\)\s*;", b"FILE_NAME();", head, flags=re.S)
        keep, colours = [], []
        for stmt in re.split(rb";\s*\r?\n", rest):
            m = re.match(rb"\s*#\d+\s*=\s*([A-Z_0-9]+)", stmt)
            if m and m.group(1).decode() in STEP_STYLE:
                if m.group(1) == b"COLOUR_RGB":
                    colours.append(re.sub(rb"\s+", b"", stmt.split(b"=", 1)[1]))
                continue
            keep.append(stmt)
        return head + sep + b";\n".join(keep) + b"\nCOLOURS " + b"|".join(sorted(colours))
    if ext == ".dxf":
        lines = data.decode("latin-1").splitlines()
        out, skip = [], False
        for i in range(0, len(lines) - 1, 2):
            code, val = lines[i].strip(), lines[i + 1].strip()
            if code == "9":
                skip = val in DXF_VOLATILE
            elif code == "0":
                skip = False
            if not skip:
                out += [code, ISO_TIME.sub("<time>", val)]  # e.g. ezdxf's "1.4.5 @ <time>" metadata
        return "\n".join(out).encode("latin-1")
    return None


# ------------------------------------------------------------------------------------------------- detect
def _success_string(script: Path) -> str | None:
    try:
        tree = ast.parse(script.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and re.search(r"\bPASS(ED)?\b", node.value):
            return node.value.strip()
    return None


def detect(root: Path, python: str, source_dirs: list[str]) -> tuple[dict, list[str]]:
    """Targets for build/export scripts; notes for what can't be guessed."""
    targets: dict = {}
    notes: list[str] = []
    scripts: list[Path] = []
    renders: list[str] = []
    for d in source_dirs:
        base = root / d
        for pat in ("build*.py", "export*.py", "make_*.py", "generate*.py"):
            scripts += [p for p in sorted(base.glob(pat)) if p not in scripts]
        renders += [p.relative_to(root).as_posix() for p in sorted(base.glob("render*")) if p.suffix in (".py", ".sh")]
    for s in scripts:
        name = re.sub(r"^(build|export|make|generate)_?", "", s.stem) or s.stem
        t: dict = {"cmd": f"{python} {s.relative_to(root).as_posix()}", "timeout": 1800}
        ok = _success_string(s)
        if ok:
            t["success"] = re.sub(r"([.^$*+?{}\[\]\\|()])", r"\\\1", ok)  # regex-safe, readable
        targets[name] = t
    if scripts:
        notes.append("targets were guessed from the build scripts: add `metrics` (the JSON a build writes, e.g. a "
                     "part list) and `publish` mappings (outputs -> committed folders), or run /tkit-tune")
    if renders:
        notes.append(f"render scripts found ({', '.join(renders)}): add a `manual = true` target for the full set "
                     f"and a small preview target for checks (README, CAD profile)")
    return ({"targets": targets} if targets else {}), notes
