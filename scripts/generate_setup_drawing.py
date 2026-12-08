#!/usr/bin/env python3
"""Generate a technical drawing of the latest setup sheet as an SVG file.

The drawing shows the speedrun chassis of this project with the values of the
latest setup sheet in `setup_sheets/`. It contains a side view, a plan view, a
front and a rear view, the parameter list, a revision table and a title block.

The views of the chassis are projected from the CAD model of the speedrun
chassis (hidden line removal) by `scripts/cad/generate_setup_views.py` and read
from `cad/assembly/speedrun_chassis_T410R_setup_views.json`, so this script
needs only PyYAML. The chassis is placed at the ride heights of the setup sheet.
The wheels (toe, camber, tire widths), the caster axis, the spur gear and the
pinion are drawn from the setup sheet, the tire diameter from the tire spec.

The GitHub workflow `build_setup_drawing.yml` runs this script whenever a setup
sheet changes and commits the result to `photos/latest_setup_drawing.svg` (light
theme, readme) and `docs/latest_setup_drawing.svg` (dark theme, dashboard).

Usage:
    python scripts/generate_setup_drawing.py [--output PATH] [--theme light|dark]
"""

import argparse
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
SETUP_DIR = ROOT_DIR / "setup_sheets"
VIEWS_FILE = ROOT_DIR / "cad" / "assembly" / "speedrun_chassis_T410R_setup_views.json"
TIRE_SPEC = ROOT_DIR / "specs" / "mechanics" / "wheels" / "spec_tires.yaml"
DEFAULT_OUTPUT = ROOT_DIR / "photos" / "latest_setup_drawing.svg"
SHEET_PATTERN = re.compile(r"^(\d+)_setup_sheet\.ya?ml$")

# Scale 1:2 at 96 dpi: 1 mm on the car equals 0.5 mm on the sheet.
S = 96 / 25.4 / 2

SHEET_WIDTH = 1440
MARGIN = 30

PAPER = "#fbfbf8"
INK = "#1f2933"
INK_SOFT = "#52606d"
INK_FAINT = "#9aa5b1"
ACCENT = "#c2410c"
PART = "#eef1f4"
TIRE = "#cfd5dc"
FONT = "Arial, Helvetica, 'Liberation Sans', sans-serif"

# The dark theme matches the setup dashboard. It replaces each color of the
# light theme one to one in the finished drawing.
DARK_THEME = {
    PAPER: "#000000",
    INK: "#e6e6e6",
    INK_SOFT: "#aaaaaa",
    INK_FAINT: "#5c5c5c",
    ACCENT: "#ff8c42",
    PART: "#161616",
    TIRE: "#2e2e2e",
}

# Gears of the setup sheet: 48 dp, the motor axis lies at the center distance
# of the spur gear and the pinion beside the axis of the spur gear.
GEAR_PITCH_DP = 48
# Ground beside the wheels in the front and rear view, mm
GROUND_MARGIN = 8.0

# Keys whose value null means that the part is not installed.
COMPONENT_KEYS = {"droop_screws", "sway_bars", "servo_saver"}

# Display names and units of known setup sheet keys. Unknown keys are
# formatted from their name, see describe_key().
KEY_INFO = {
    "front_toe_deg": ("Toe front", "°"),
    "rear_toe_deg": ("Toe rear", "°"),
    "front_camber_deg": ("Camber front", "°"),
    "rear_camber_deg": ("Camber rear", "°"),
    "front_caster_deg": ("Caster front", "°"),
    "ride_height_front_mm": ("Ride height front", " mm"),
    "ride_height_rear_mm": ("Ride height rear", " mm"),
    "spring_rate_stiffness": ("Spring rate", ""),
    "shock_oil_wt": ("Shock oil", " wt"),
    "spring_preload_mm": ("Spring preload", " mm"),
    "droop_screws": ("Droop screws", ""),
    "sway_bars": ("Sway bars", ""),
    "servo_saver": ("Servo saver", ""),
    "ackermann_angle_diff": ("Ackermann", ""),
    "tire_type": ("Tire type", ""),
    "tire_hardness_shore": ("Tire hardness", " Shore"),
    "tire_width_rear_mm": ("Tire width rear", " mm"),
    "tire_width_front_mm": ("Tire width front", " mm"),
    "front_diff": ("Differential front", ""),
    "rear_diff": ("Differential rear", ""),
    "pinion_gear_t": ("Pinion", " T"),
    "spur_gear_t": ("Spur gear", " T"),
    "internal_gear_ratio": ("Internal ratio", ""),
    "final_drive_ratio": ("Final drive ratio", ""),
    "lipo_cells": ("LiPo cells", ""),
    "lipo_capacity_mah": ("LiPo capacity", " mAh"),
    "max_discharge_c": ("Max. discharge", " C"),
    "max_current_a": ("Max. current", " A"),
    "motor_type": ("Motor size", ""),
    "motor_kv": ("Motor rating", " kV"),
    "esc_a": ("ESC rating", " A"),
    "esc_punch_level": ("ESC punch level", ""),
    "bec_voltage_v": ("BEC voltage", " V"),
    "steering_torque_nm": ("Servo torque", " Nm"),
    "steering_type": ("Servo type", ""),
    "dual_rate": ("Dual rate", ""),
    "throttle_curve": ("Throttle curve", ""),
    "steering_curve": ("Steering curve", ""),
    "steering_trim_right": ("Steering trim right", ""),
    "steering_base_trim_right": ("Base trim right", ""),
    "steering_trim_left": ("Steering trim left", ""),
    "steering_base_trim_left": ("Base trim left", ""),
    "gyro_gain": ("Gyro gain", ""),
}
UNIT_SUFFIXES = (
    ("_deg", "°"), ("_mm", " mm"), ("_wt", " wt"), ("_kmh", " km/h"), ("_mah", " mAh"),
    ("_nm", " Nm"), ("_kv", " kV"), ("_shore", " Shore"), ("_pct", " %"), ("_a", " A"),
    ("_v", " V"), ("_c", " C"), ("_t", " T"),
)
ACRONYMS = {"esc": "ESC", "bec": "BEC", "lipo": "LiPo", "rpm": "rpm", "gps": "GPS"}
SECTION_TITLES = {
    "suspension_and_geometry": "Suspension and geometry",
    "drivetrain": "Drivetrain",
    "electronics_and_control": "Electronics and control",
}


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def read_yaml(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    except FileNotFoundError:
        return {}


def nested(data, *keys, default=None):
    for key in keys:
        if not isinstance(data, dict) or data.get(key) is None:
            return default
        data = data[key]
    return data


def as_number(value, default=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return float(value)


class SetupSheet:
    def __init__(self, number, path, data):
        self.number = number
        self.path = path
        self.meta = data.get("meta") or {}
        self.properties = data.get("properties") or {}

    @property
    def version(self):
        return self.meta.get("version", self.number)

    @property
    def date(self):
        return str(self.meta.get("date") or "n/a")[:10]

    def section(self, name):
        return self.properties.get(name) or {}

    def value(self, section, key):
        return self.section(section).get(key)

    def number_value(self, section, key, default=None):
        return as_number(self.value(section, key), default)


def load_setup_sheets():
    sheets = []
    for path in SETUP_DIR.iterdir():
        match = SHEET_PATTERN.match(path.name)
        if match and path.is_file():
            sheets.append(SetupSheet(int(match.group(1)), path, read_yaml(path)))
    return sorted(sheets, key=lambda sheet: sheet.number)


def load_vehicle():
    """Views and reference values of the CAD model, tire diameter from the tire spec."""
    tires = read_yaml(TIRE_SPEC)
    data = json.loads(VIEWS_FILE.read_text(encoding="utf-8"))
    return {
        "views": data["views"],
        "model": data["model"],
        "tire_diameter": as_number(nested(tires, "spec", "properties", "dimensions", "diameter_mm"), 64.0),
    }


# ---------------------------------------------------------------------------
# Formatting of setup values
# ---------------------------------------------------------------------------

def humanize(name):
    words = [ACRONYMS.get(word, word) for word in name.split("_") if word]
    text = " ".join(words)
    return text[:1].upper() + text[1:]


def describe_key(key):
    if key in KEY_INFO:
        return KEY_INFO[key]
    for suffix, unit in UNIT_SUFFIXES:
        if key.endswith(suffix) and len(key) > len(suffix):
            return humanize(key[: -len(suffix)]), unit
    return humanize(key), ""


def format_number(value):
    if isinstance(value, float):
        text = str(value)
        return text if len(text) <= 8 else f"{value:.4g}"
    return str(value)


def format_length(value):
    """Formats a dimension: 258.0 -> 258, 2.25 -> 2.25."""
    return str(int(value)) if float(value).is_integer() else format_number(value)


def format_value(key, value):
    unit = describe_key(key)[1]
    if value is None:
        return "none" if key in COMPONENT_KEYS else "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, dict):
        values = list(value.values())
        if values and all(item == values[0] for item in values):
            return f"{format_value(key, values[0])} (all)"
        corners = {"front_left": "FL", "front_right": "FR", "rear_left": "RL", "rear_right": "RR"}
        parts = [f"{corners.get(name, humanize(name))} {format_value('', item)}" for name, item in value.items()]
        return " / ".join(parts) + unit
    if isinstance(value, (int, float)):
        text = format_number(value)
        if key == "lipo_cells":
            return f"{text}S"
        if key in ("internal_gear_ratio", "final_drive_ratio"):
            return f"{text} : 1"
        if key in ("front_toe_deg", "rear_toe_deg") and value != 0:
            kind = "toe-in" if value > 0 else "toe-out"
            return f"{format_number(abs(value))}° {kind}"
        return f"{text}{unit}"
    return str(value)


def compared_keys(previous, current):
    """Yields the (section, key) pairs of both sheets, in the order of the current sheet."""
    sections = list(current.properties) + [name for name in previous.properties if name not in current.properties]
    for section in sections:
        old, new = previous.section(section), current.section(section)
        for key in list(new) + [name for name in old if name not in new]:
            yield section, key


def changed_keys(previous, current):
    """Returns the (section, key) pairs that differ from the previous sheet."""
    if previous is None:
        return set()
    changes = set()
    for section, key in compared_keys(previous, current):
        old, new = previous.section(section), current.section(section)
        if key not in old or key not in new or old[key] != new[key]:
            changes.add((section, key))
    return changes


def describe_changes(previous, current):
    if previous is None:
        return ["Initial setup sheet"]
    items = []
    for section, key in compared_keys(previous, current):
        old, new = previous.section(section), current.section(section)
        label = describe_key(key)[0]
        if key not in old:
            items.append(f"{label} {format_value(key, new[key])} (added)")
        elif key not in new:
            items.append(f"{label} removed")
        elif old[key] != new[key]:
            items.append(f"{label} {format_value(key, old[key])} → {format_value(key, new[key])}")
    return items or ["No parameter changes"]


def text_width(text, size):
    """Approximate width of a text in Arial, used for line breaks and layout."""
    width = 0.0
    for char in text:
        if char in "ijl|":
            width += 0.23
        elif char in ".,:;'!() ":
            width += 0.29
        elif char in "ftrI-/":
            width += 0.34
        elif char in "mwMW":
            width += 0.84
        elif char == "→":
            width += 1.0
        elif char.isupper():
            width += 0.68
        elif char.isdigit():
            width += 0.56
        else:
            width += 0.53
    return width * size


def wrap_items(items, max_width, size, max_lines=2, separator=" · "):
    lines, current = [], ""
    for item in items:
        candidate = item if not current else current + separator + item
        if text_width(candidate, size) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = item
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1] + " …"
    clipped = []
    for line in lines:
        while text_width(line, size) > max_width and len(line) > 4:
            line = line[:-3].rstrip() + "…"
        clipped.append(line)
    return clipped


# ---------------------------------------------------------------------------
# SVG primitives
# ---------------------------------------------------------------------------

def num(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    return "0" if text == "-0" else text


def tag(name, content=None, **attrs):
    parts = [name]
    for key, value in attrs.items():
        if value is None:
            continue
        key = "class" if key == "cls" else key.rstrip("_").replace("_", "-")
        text = num(value) if isinstance(value, (int, float)) else str(value)
        parts.append(f'{key}="{escape(text, {chr(34): "&quot;"})}"')
    if content is None:
        return "<" + " ".join(parts) + "/>"
    return "<" + " ".join(parts) + ">" + content + "</" + name + ">"


def points(pts):
    return " ".join(f"{num(x)},{num(y)}" for x, y in pts)


def add(p, q, factor=1.0):
    return (p[0] + q[0] * factor, p[1] + q[1] * factor)


def unit_vector(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy) or 1.0
    return dx / length, dy / length


class Projection:
    """Maps view coordinates in millimeters to sheet coordinates in pixels."""

    def __init__(self, origin_x, origin_y, mirror=False):
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.direction = -1.0 if mirror else 1.0

    def __call__(self, u, v):
        return (self.origin_x + self.direction * u * S, self.origin_y - v * S)

    def poly(self, pts):
        return [self(u, v) for u, v in pts]


class Sheet:
    def __init__(self):
        self.items = []

    def add(self, markup):
        self.items.append(markup)

    def line(self, p, q, cls):
        self.add(tag("line", x1=p[0], y1=p[1], x2=q[0], y2=q[1], cls=cls))

    def polyline(self, pts, cls):
        self.add(tag("polyline", points=points(pts), cls=cls))

    def polygon(self, pts, cls):
        self.add(tag("polygon", points=points(pts), cls=cls))

    def rect(self, x, y, w, h, cls=None, rx=None, fill=None):
        self.add(tag("rect", x=x, y=y, width=w, height=h, rx=rx, cls=cls, fill=fill))

    def circle(self, center, radius, cls=None, fill=None):
        self.add(tag("circle", cx=center[0], cy=center[1], r=radius, cls=cls, fill=fill))

    def path(self, d, cls):
        self.add(tag("path", d=d, cls=cls))

    def group(self, items, rotate=None, center=None):
        transform = None
        if rotate:
            transform = f"rotate({num(rotate)} {num(center[0])} {num(center[1])})"
        self.add(tag("g", "".join(items), transform=transform))

    def text(self, x, y, segments, size=13, anchor="start", fill=None, weight=None, rotate=None):
        if isinstance(segments, str):
            segments = [segments]
        content = ""
        for segment in segments:
            if isinstance(segment, str):
                content += escape(segment)
            else:
                text, style = segment
                content += tag("tspan", escape(text), **style)
        transform = f"rotate({num(rotate)} {num(x)} {num(y)})" if rotate else None
        anchor = None if anchor == "start" else anchor
        self.add(tag("text", content, x=x, y=y, font_size=size, text_anchor=anchor, fill=fill or INK,
                     font_weight=weight, transform=transform))

    def arrow(self, tip, behind, color=INK, length=9.0, half_width=2.4):
        ux, uy = unit_vector(behind, tip)
        base = (tip[0] - ux * length, tip[1] - uy * length)
        left = (base[0] - uy * half_width, base[1] + ux * half_width)
        right = (base[0] + uy * half_width, base[1] - ux * half_width)
        self.add(tag("polygon", points=points([tip, left, right]), fill=color))

    def dimension(self, a, b, offset, label, accent=False, size=13, gap=3.0):
        """Linear dimension between the points a and b (pixels).

        The dimension line runs parallel to a-b, shifted by `offset` pixels to
        the left of the direction a -> b. The text is placed above the line.
        """
        color = ACCENT if accent else INK
        ux, uy = unit_vector(a, b)
        normal = (uy, -ux)
        side = 1.0 if offset >= 0 else -1.0
        a2, b2 = add(a, normal, offset), add(b, normal, offset)
        if abs(offset) > gap:
            self.line(add(a, normal, side * gap), add(a2, normal, side * 5), "dim")
            self.line(add(b, normal, side * gap), add(b2, normal, side * 5), "dim")
        length = math.hypot(b2[0] - a2[0], b2[1] - a2[1])
        if length >= 32:
            self.line(a2, b2, "dim-accent" if accent else "dim")
            middle = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
            self.arrow(a2, middle, color)
            self.arrow(b2, middle, color)
        else:
            outer_a, outer_b = add(a2, (ux, uy), -14), add(b2, (ux, uy), 14)
            self.line(outer_a, outer_b, "dim-accent" if accent else "dim")
            self.arrow(a2, outer_a, color)
            self.arrow(b2, outer_b, color)
        angle = math.degrees(math.atan2(uy, ux))
        if angle > 90:
            angle -= 180
        elif angle <= -90:
            angle += 180
        theta = math.radians(angle)
        above = (math.sin(theta), -math.cos(theta))
        middle = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
        position = add(middle, above, 4.5)
        self.text(position[0], position[1], label, size, "middle", fill=color, rotate=angle or None)

    def arc(self, center, radius, start_deg, end_deg, cls):
        start, end = math.radians(start_deg), math.radians(end_deg)
        p1 = (center[0] + radius * math.cos(start), center[1] + radius * math.sin(start))
        p2 = (center[0] + radius * math.cos(end), center[1] + radius * math.sin(end))
        sweep = 1 if end_deg > start_deg else 0
        large = 1 if abs(end_deg - start_deg) > 180 else 0
        self.path(f"M{num(p1[0])},{num(p1[1])} A{num(radius)},{num(radius)} 0 {large} {sweep} "
                  f"{num(p2[0])},{num(p2[1])}", cls)

    def callout(self, target, elbow, lines, side=1, size=13.5, dot=True):
        """Leader from a target point to a text. `lines` holds (label, value) pairs."""
        shoulder = (elbow[0] + side * 10, elbow[1])
        self.polyline([target, elbow, shoulder], "leader")
        if dot:
            self.circle(target, 2.0, fill=INK)
        x = shoulder[0] + side * 6
        for index, (label, value) in enumerate(lines):
            segments = []
            if label:
                segments.append(label + (" " if value else ""))
            if value:
                segments.append((value, {"fill": ACCENT, "font_weight": 700}))
            self.text(x, elbow[1] + 4.7 + index * (size + 3), segments, size, "start" if side > 0 else "end")

    def revision_marker(self, center, revision, size=8.0):
        cx, cy = center
        self.polygon([(cx, cy - size), (cx - size * 0.95, cy + size * 0.65), (cx + size * 0.95, cy + size * 0.65)],
                     "revision")
        self.text(cx, cy + size * 0.5, str(revision), 9, "middle", fill=ACCENT, weight=700)

    def render(self, height):
        style = f"""
    text {{ font-family: {FONT}; }}
    .outline {{ fill: none; stroke: {INK}; stroke-width: 1.7; stroke-linejoin: round; stroke-linecap: round; }}
    .part {{ fill: {PART}; stroke: {INK}; stroke-width: 1.4; stroke-linejoin: round; }}
    .part-light {{ fill: {PAPER}; stroke: {INK}; stroke-width: 1.2; stroke-linejoin: round; }}
    .tire {{ fill: {TIRE}; stroke: {INK}; stroke-width: 1.7; stroke-linejoin: round; }}
    .thin {{ fill: none; stroke: {INK}; stroke-width: 0.9; stroke-linecap: round; }}
    .cad {{ fill: none; stroke: {INK}; stroke-width: 0.85; stroke-linejoin: round; stroke-linecap: round; }}
    .rod {{ fill: none; stroke: {INK}; stroke-width: 2.6; stroke-linecap: round; stroke-linejoin: round; }}
    .center {{ fill: none; stroke: {INK_SOFT}; stroke-width: 0.8; stroke-dasharray: 18 3 3 3; }}
    .center-accent {{ fill: none; stroke: {ACCENT}; stroke-width: 1.2; stroke-dasharray: 18 3 3 3; }}
    .hatch {{ fill: none; stroke: {INK_SOFT}; stroke-width: 0.8; }}
    .dim {{ fill: none; stroke: {INK}; stroke-width: 0.8; }}
    .dim-accent {{ fill: none; stroke: {ACCENT}; stroke-width: 0.9; }}
    .angle {{ fill: none; stroke: {ACCENT}; stroke-width: 1.1; }}
    .leader {{ fill: none; stroke: {INK}; stroke-width: 0.8; stroke-linejoin: round; }}
    .frame {{ fill: none; stroke: {INK}; stroke-width: 2.2; }}
    .grid {{ fill: none; stroke: {INK}; stroke-width: 0.8; }}
    .grid-faint {{ fill: none; stroke: {INK_FAINT}; stroke-width: 0.6; }}
    .revision {{ fill: {PAPER}; stroke: {ACCENT}; stroke-width: 1.2; stroke-linejoin: round; }}
"""
        header = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_WIDTH}" height="{num(height)}" '
            f'viewBox="0 0 {SHEET_WIDTH} {num(height)}" role="img" '
            'aria-label="Technical drawing of the latest setup of the speedrun chassis">'
        )
        return "\n".join([header, f"<style>{style}</style>", *self.items, "</svg>", ""])


# ---------------------------------------------------------------------------
# Vehicle geometry
# ---------------------------------------------------------------------------

class Car:
    """Geometry of the speedrun chassis (CAD model) combined with the setup sheet.

    Coordinates of the drawing: u is the distance behind the front axle, y the
    lateral offset (positive = right side of the car), z the height above
    ground. The CAD model uses the frame of the chassis plate: x to the right
    side, y toward the front (End A), z up from the bottom face of the plate.
    """

    def __init__(self, vehicle, setup):
        geo, drive, elec = "suspension_and_geometry", "drivetrain", "electronics_and_control"
        model = vehicle["model"]
        self.setup = setup
        self.views = vehicle["views"]
        self.model = model
        self.front_y = model["wheels"]["front"]["y"]
        self.wheelbase = round(model["wheelbase"], 1)
        self.radius = vehicle["tire_diameter"] / 2
        self.wheel_x = {"front": model["wheels"]["front"]["x"], "rear": model["wheels"]["rear"]["x"]}
        self.tire_width_front = setup.number_value(geo, "tire_width_front_mm", 30.0)
        self.tire_width_rear = setup.number_value(geo, "tire_width_rear_mm", 30.0)
        self.toe_front = setup.number_value(geo, "front_toe_deg", 0.0)
        self.toe_rear = setup.number_value(geo, "rear_toe_deg", 0.0)
        self.camber_front = setup.number_value(geo, "front_camber_deg", 0.0)
        self.camber_rear = setup.number_value(geo, "rear_camber_deg", 0.0)
        self.caster = setup.number_value(geo, "front_caster_deg", 0.0)
        self.ride_height_front = setup.number_value(geo, "ride_height_front_mm", model["ride_height"]["front"])
        self.ride_height_rear = setup.number_value(geo, "ride_height_rear_mm", self.ride_height_front)
        self.sway_bars = setup.value(geo, "sway_bars")
        self.pinion = setup.number_value(drive, "pinion_gear_t", 43.0)
        self.spur = setup.number_value(drive, "spur_gear_t", 68.0)
        self.motor_type = str(setup.value(elec, "motor_type") or "").strip()
        # Pitch diameters of the 48 dp gears; the motor axis sits at their center distance
        self.pinion_diameter = self.pinion / GEAR_PITCH_DP * 25.4
        self.spur_diameter = self.spur / GEAR_PITCH_DP * 25.4
        self.motor_axis_y = (self.spur_diameter + self.pinion_diameter) / 2
        self.gear_axis_z = model["gear"]["axis_z"]
        self.gear_u = sorted(self.u(y) for y in model["gear"]["y"])
        self.rake = math.atan2(self.ride_height_rear - self.ride_height_front, self.wheelbase)
        if model["motor"]["type"] != self.motor_type:
            print(f"Warning: the views show the motor {model['motor']['type']}, the setup sheet has "
                  f"{self.motor_type or 'none'}: run scripts/cad/generate_setup_views.py")
        side = [p for line in self.views["side"] for p in line]
        self.u_min = min(self.u(y) for y, _ in side)
        self.u_max = max(self.u(y) for y, _ in side)
        plan = [p for line in self.views["plan"] for p in line]
        self.y_max = max(abs(x) for _, x in plan)

    def u(self, y):
        """Distance behind the front axle of a point of the CAD model."""
        return self.front_y - y

    def box(self, name):
        """Bounding box of a component of the CAD model: (u0, u1), (y0, y1), (z0, z1) in the model."""
        b = self.model["boxes"][name] if name in self.model["boxes"] else self.model[name]
        return tuple(sorted((self.u(b[1]), self.u(b[4])))), (b[0], b[3]), (b[2], b[5])

    def side_point(self, y, z):
        """Point (y, z) of the CAD model in the side view: chassis at the ride heights of the setup sheet."""
        u = self.u(y)
        c, s = math.cos(self.rake), math.sin(self.rake)
        return u * c - z * s, self.ride_height_front + u * s + z * c

    def ride_height(self, axle):
        return self.ride_height_front if axle == "front" else self.ride_height_rear

    def tire_width(self, axle):
        return self.tire_width_front if axle == "front" else self.tire_width_rear

    def wheel_y(self, axle):
        return self.wheel_x[axle]

    def width(self, axle):
        """Overall width over the tires of an axle."""
        return 2 * self.wheel_x[axle] + self.tire_width(axle)

    def value(self, section, key):
        return format_value(key, self.setup.value(section, key))


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

def draw_cad(sheet, lines, to_sheet):
    """Visible lines of a view of the CAD model as one path. to_sheet maps a stored point to pixels."""
    commands = []
    for line in lines:
        pts = [to_sheet(a, b) for a, b in line]
        commands.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts))
    sheet.path(" ".join(commands), "cad")


def draw_ground(sheet, proj, u0, u1):
    left, right = proj(u0, 0), proj(u1, 0)
    if left[0] > right[0]:
        left, right = right, left
    sheet.line(left, right, "outline")
    x = left[0] + 4
    while x < right[0] - 2:
        sheet.line((x, left[1] + 1), (x - 6, left[1] + 7), "hatch")
        x += 9


def draw_side_view(sheet, car, origin_x, ground_y):
    proj = Projection(origin_x, ground_y)
    wb, r = car.wheelbase, car.radius
    sheet.text(MARGIN + 28, 64, "Side view (left side)", 16, weight=700)

    draw_ground(sheet, proj, car.u_min - 12, car.u_max + 12)

    # Chassis from the CAD model, at the ride heights of the setup sheet
    draw_cad(sheet, car.views["side"], lambda y, z: proj(*car.side_point(y, z)))

    # Spur gear of the setup sheet, seen on edge (the pinion is behind it)
    model_y = [car.front_y - u for u in car.gear_u]
    half = car.spur_diameter / 2
    sheet.polygon(proj.poly([car.side_point(model_y[0], car.gear_axis_z - half),
                             car.side_point(model_y[1], car.gear_axis_z - half),
                             car.side_point(model_y[1], car.gear_axis_z + half),
                             car.side_point(model_y[0], car.gear_axis_z + half)]), "part")
    sheet.line(proj(*car.side_point(car.front_y - car.gear_u[1] + 4, car.gear_axis_z)),
               proj(*car.side_point(car.front_y - car.gear_u[0] - 4, car.gear_axis_z)), "center")

    # Wheels, on the ground
    for axle_x in (0.0, wb):
        center = proj(axle_x, r)
        sheet.circle(center, r * S, "tire")
        sheet.circle(center, r * S * 0.74, "part-light")
        for index in range(6):
            angle = math.radians(index * 60 + 15)
            inner = add(center, (math.cos(angle), math.sin(angle)), r * S * 0.24)
            outer = add(center, (math.cos(angle), math.sin(angle)), r * S * 0.68)
            sheet.line(inner, outer, "thin")
        sheet.circle(center, r * S * 0.2, "part")
        sheet.line(add(center, (-1, 0), r * S + 9), add(center, (1, 0), r * S + 9), "center")
        sheet.line(add(center, (0, 1), r * S + 9), add(center, (0, -1), r * S + 9), "center")

    # Caster: steering axis through the front wheel center, top leaning rearward
    caster = math.radians(car.caster)
    center = proj(0, r)
    direction = (math.sin(caster), -math.cos(caster))
    top = add(center, direction, 62 * S)
    bottom = add(center, direction, -(r / max(math.cos(caster), 0.2)) * S)
    sheet.line(bottom, top, "center-accent")
    sheet.line(center, add(center, (0, -1), 62 * S), "center")
    if car.caster:
        sheet.arc(center, 50 * S, -90, -90 + car.caster, "angle")
    anchor = add(center, (math.sin(caster / 2), -math.cos(caster / 2)), 50 * S)
    sheet.callout(anchor, (anchor[0] - 34, anchor[1] - 22),
                  [("Caster front", car.value("suspension_and_geometry", "front_caster_deg"))], side=-1)

    # Reference arrows for the views A and B
    tire_dimension = wb + r + 14
    for start, end, letter in ((car.u_min - 36, car.u_min - 18, "A"),
                               (max(car.u_max, tire_dimension) + 32, max(car.u_max, tire_dimension) + 14, "B")):
        p, q = proj(start, 45), proj(end, 45)
        sheet.line(p, q, "rod")
        sheet.arrow(q, p, INK, 14, 5)
        sheet.text((p[0] + q[0]) / 2, p[1] - 12, letter, 17, "middle", weight=700)

    # Dimensions
    sheet.dimension(proj(0, 0), proj(wb, 0), -34, format_length(car.wheelbase), gap=10)
    sheet.dimension(proj(wb, 2 * r), proj(wb, 0), (r + 14) * S, f"Ø{format_length(2 * r)}")


def box_center(car, name):
    (u0, u1), (y0, y1), _ = car.box(name)
    return (u0 + u1) / 2, (y0 + y1) / 2


def draw_plan_view(sheet, car, origin_x, center_y, title_y):
    proj = Projection(origin_x, center_y)
    wb, r = car.wheelbase, car.radius
    geo, drive, elec = "suspension_and_geometry", "drivetrain", "electronics_and_control"
    sheet.text(MARGIN + 28, title_y, "Plan view (from above)", 16, weight=700)

    # Chassis from the CAD model with the simplified motor and ESC
    draw_cad(sheet, car.views["plan"], lambda y, x: proj(car.u(y), x))

    # Spur gear and pinion of the setup sheet, seen on edge
    g0, g1 = car.gear_u
    half_spur, half_pinion = car.spur_diameter / 2, car.pinion_diameter / 2
    my = car.motor_axis_y
    sheet.polygon(proj.poly([(g0, -half_spur), (g1, -half_spur), (g1, half_spur), (g0, half_spur)]), "part")
    sheet.polygon(proj.poly([(g0, my - half_pinion), (g1, my - half_pinion), (g1, my + half_pinion),
                             (g0, my + half_pinion)]), "part")

    # Wheels with toe angle, toe-in positive
    for axle, axle_x in (("front", 0.0), ("rear", wb)):
        toe = car.toe_front if axle == "front" else car.toe_rear
        tire = car.tire_width(axle)
        for side in (1, -1):
            center = proj(axle_x, side * car.wheel_y(axle))
            width, height = 2 * r * S, tire * S
            nut_y = center[1] - height / 2 - 2.5 * S if side > 0 else center[1] + height / 2
            reach = width / 2 + 10 * S
            sheet.group([
                tag("rect", x=center[0] - width / 2, y=center[1] - height / 2, width=width, height=height,
                    rx=3 * S, cls="tire"),
                tag("rect", x=center[0] - 4.5 * S, y=nut_y, width=9 * S, height=2.5 * S, cls="part"),
                tag("line", x1=center[0] - reach, y1=center[1], x2=center[0] + reach, y2=center[1],
                    cls="center-accent" if toe else "center"),
            ], -side * toe, center)

    # Center lines
    sheet.line(proj(car.u_min - 8, 0), proj(car.u_max + 8, 0), "center")
    for axle in ("front", "rear"):
        axle_x = 0.0 if axle == "front" else wb
        reach = car.wheel_y(axle) + car.tire_width(axle) / 2 + 5
        sheet.line(proj(axle_x, -reach), proj(axle_x, reach), "center")

    # Labels inside the components
    battery = proj(*box_center(car, "battery"))
    sheet.text(battery[0], battery[1] - 3, [
        "LiPo ", (f"{car.value(elec, 'lipo_cells')} {car.value(elec, 'lipo_capacity_mah')}",
                  {"fill": ACCENT, "font_weight": 700})], 13, "middle")
    sheet.text(battery[0], battery[1] + 14, [
        (f"{car.value(elec, 'max_discharge_c')}, max. {car.value(elec, 'max_current_a')}",
         {"fill": ACCENT, "font_weight": 700})], 12, "middle")
    motor = car.model["motor"]
    motor_center = proj(sum(car.u(y) for y in motor["y"]) / 2, motor["axis_x"])
    sheet.text(motor_center[0], motor_center[1] - 3, ["Motor ", (car.value(elec, "motor_type"),
                                                                 {"fill": ACCENT, "font_weight": 700})], 12,
               "middle")
    sheet.text(motor_center[0], motor_center[1] + 13, [(car.value(elec, "motor_kv"),
                                                        {"fill": ACCENT, "font_weight": 700})], 12, "middle")
    esc = car.model["esc"]
    esc_center = proj((car.u(esc[1]) + car.u(esc[4])) / 2, (esc[0] + esc[3]) / 2)
    sheet.text(esc_center[0], esc_center[1] - 3, "ESC", 12, "middle")
    sheet.text(esc_center[0], esc_center[1] + 13, [(car.value(elec, "esc_a"),
                                                    {"fill": ACCENT, "font_weight": 700})], 12, "middle")

    # Callouts above (right side of the car) and below (left side of the car)
    top = proj(0, car.y_max)[1]
    bottom = proj(0, -car.y_max)[1]
    row = 17.0
    front_wheel = proj(-r + 3, car.wheel_y("front"))
    sheet.callout(front_wheel, (front_wheel[0] - 18, top - 24),
                  [("Toe front", car.value(geo, "front_toe_deg"))], side=-1)
    (su0, su1), (sy0, sy1), _ = car.box("servo")
    servo = proj((su0 + su1) / 2, (sy0 + sy1) / 2)
    sheet.callout(servo, (servo[0] + 22, top - 24 - 2 * row),
                  [("Servo", f"{car.value(elec, 'steering_type')}, {car.value(elec, 'steering_torque_nm')}"),
                   ("Servo saver", car.value(geo, "servo_saver")),
                   ("Gyro gain", car.value(elec, "gyro_gain"))])
    pinion = proj((g0 + g1) / 2, my)
    sheet.callout(pinion, (pinion[0] - 44, top - 24 - row),
                  [("Pinion", f"{car.value(drive, 'pinion_gear_t')}, spur {car.value(drive, 'spur_gear_t')}"),
                   ("Final drive", car.value(drive, "final_drive_ratio"))])

    # The differentials are named in the front and rear view
    sway_label = car.value(geo, "sway_bars")
    (fu0, _), _, _ = car.box("sway_bar_front")
    front_bar = proj(fu0 + 2, -24)
    sheet.callout(front_bar, (front_bar[0] - 14, bottom + 24), [("Sway bar front", sway_label)], side=-1)
    rear_wheel = proj(wb + r - 3, -car.wheel_y("rear"))
    sheet.callout(rear_wheel, (rear_wheel[0] - 14, bottom + 24), [("Toe rear", car.value(geo, "rear_toe_deg"))],
                  side=-1)
    (_, ru1), _, _ = car.box("sway_bar_rear")
    rear_bar = proj(ru1 - 2, -24)
    sheet.callout(rear_bar, (rear_bar[0] - 8, bottom + 24 + row + 6), [("Sway bar rear", sway_label)], side=-1)
    return bottom + 24 + row + 6


def draw_axle_view(sheet, car, axle, origin_x, ground_y, title_y):
    """Front view (axle 'front', view A) or rear view (axle 'rear', view B)."""
    front = axle == "front"
    proj = Projection(origin_x, ground_y, mirror=front)
    geo, drive = "suspension_and_geometry", "drivetrain"
    r = car.radius
    ride_height = car.ride_height(axle)
    camber = car.camber_front if front else car.camber_rear
    tire = car.tire_width(axle)
    wheel_y = car.wheel_y(axle)
    inner_face = wheel_y - tire / 2
    outer = wheel_y + tire / 2
    title = "View A (front axle)" if front else "View B (rear axle)"
    sheet.text(origin_x - (outer + GROUND_MARGIN) * S, title_y, title, 16, weight=700)

    draw_ground(sheet, proj, -outer - GROUND_MARGIN, outer + GROUND_MARGIN)

    # Chassis from the CAD model, half of the car at this axle, at the ride height of the setup sheet
    draw_cad(sheet, car.views[axle], lambda x, z: proj(x, z + ride_height))

    # Wheels with camber, negative camber leans the top of the wheel inward
    angle = math.radians(camber)
    for side in (1, -1):
        up = (side * math.sin(angle), math.cos(angle))
        center_mm = (side * wheel_y + up[0] * r, up[1] * r)
        center = proj(*center_mm)
        top_px = proj(center_mm[0] + up[0], center_mm[1] + up[1])
        rotation = math.degrees(math.atan2(top_px[0] - center[0], center[1] - top_px[1]))
        outward = 1 if proj(side, 0)[0] > proj(0, 0)[0] else -1
        width, height = tire * S, 2 * r * S
        nut_x = center[0] + width / 2 if outward > 0 else center[0] - width / 2 - 2.5 * S
        sheet.group([
            tag("rect", x=center[0] - width / 2, y=center[1] - height / 2, width=width, height=height,
                rx=3 * S, cls="tire"),
            tag("rect", x=nut_x, y=center[1] - 4.5 * S, width=2.5 * S, height=9 * S, cls="part"),
        ], rotation, center)

    # Center lines
    box = car.model["boxes"]["shock_tower_front" if front else "shock_tower_rear"]
    sheet.line(proj(0, -4), proj(0, box[5] + ride_height + 8), "center")
    sheet.line(proj(-outer - GROUND_MARGIN + 2, r), proj(outer + GROUND_MARGIN - 2, r), "center")

    # Differential above the shock tower
    diff = proj(0, car.model["wheels"][axle]["z"] + ride_height)
    label_y = proj(0, box[5] + ride_height + 6)[1]
    diff_label = car.value(drive, "front_diff" if front else "rear_diff")
    sheet.callout(diff, (diff[0] - 26, label_y), [("Diff", diff_label)], side=-1)

    # Camber on the wheel on the right of the view
    side = -1 if front else 1
    contact = (side * wheel_y, 0.0)
    up = (side * math.sin(angle), math.cos(angle))
    reach = 2 * r + 12
    top = (contact[0] + up[0] * reach, contact[1] + up[1] * reach)
    sheet.line(proj(contact[0], -4), proj(contact[0], reach), "center")
    sheet.line(proj(contact[0] - up[0] * 4, -4), proj(*top), "center-accent")
    if camber:
        tilt = math.degrees(math.atan2(proj(*top)[1] - proj(*contact)[1], proj(*top)[0] - proj(*contact)[0]))
        sheet.arc(proj(*contact), (reach - 6) * S, -90.0, tilt, "angle")
    label = proj(*top)
    sheet.callout(label, (label[0] - 12, label[1] - 16),
                  [("Camber", car.value(geo, "front_camber_deg" if front else "rear_camber_deg"))], side=-1)

    # Tire width on the wheel on the left of the view
    other = -side
    inner, outer_px = proj(other * inner_face, 2 * r), proj(other * outer, 2 * r)
    left, right = (inner, outer_px) if inner[0] < outer_px[0] else (outer_px, inner)
    sheet.dimension(left, right, 16, format_length(tire), accent=True)

    # Ride height between ground and bottom plate, left of the center line
    gap_top = proj(0, ride_height)[1]
    gap_bottom = proj(0, 0)[1]
    dim_x = origin_x - 80
    sheet.line((dim_x, gap_bottom), (dim_x, gap_top), "dim-accent")
    sheet.arrow((dim_x, gap_top), (dim_x, gap_top + 20), ACCENT, 7, 2.2)
    sheet.arrow((dim_x, gap_bottom), (dim_x, gap_bottom - 20), ACCENT, 7, 2.2)
    key = "ride_height_front_mm" if front else "ride_height_rear_mm"
    text_y = (gap_top + gap_bottom) / 2 + 4.5
    if gap_bottom - gap_top < 15:
        text_y = gap_bottom + 21
    sheet.text(dim_x + 8, text_y, ["Ride height ", (car.value(geo, key), {"fill": ACCENT, "font_weight": 700})],
               12.5)

    # Overall width over the tires
    left_outer = proj(-outer, 0)
    right_outer = proj(outer, 0)
    a, b = (left_outer, right_outer) if left_outer[0] < right_outer[0] else (right_outer, left_outer)
    sheet.dimension(a, b, -36, format_length(car.width(axle)), gap=10)
    return ground_y + 52


# ---------------------------------------------------------------------------
# Sheet elements
# ---------------------------------------------------------------------------

def draw_frame(sheet, height):
    sheet.add(tag("rect", x=0, y=0, width=SHEET_WIDTH, height=height, fill=PAPER))
    sheet.rect(10, 10, SHEET_WIDTH - 20, height - 20, "grid-faint")
    sheet.rect(MARGIN, MARGIN, SHEET_WIDTH - 2 * MARGIN, height - 2 * MARGIN, "frame")
    columns = 8
    step = (SHEET_WIDTH - 2 * MARGIN) / columns
    for index in range(columns):
        x = MARGIN + index * step
        if index:
            sheet.line((x, 10), (x, MARGIN), "grid-faint")
            sheet.line((x, height - MARGIN), (x, height - 10), "grid-faint")
        for y in (24, height - 15):
            sheet.text(x + step / 2, y, str(index + 1), 11, "middle", fill=INK_SOFT)
    rows = max(1, round((height - 2 * MARGIN) / step))
    row_step = (height - 2 * MARGIN) / rows
    for index in range(rows):
        y = MARGIN + index * row_step
        if index:
            sheet.line((10, y), (MARGIN, y), "grid-faint")
            sheet.line((SHEET_WIDTH - MARGIN, y), (SHEET_WIDTH - 10, y), "grid-faint")
        letter = chr(ord("A") + index)
        for x in (20, SHEET_WIDTH - 20):
            sheet.text(x, y + row_step / 2 + 4, letter, 11, "middle", fill=INK_SOFT)
    for x, y, dx, dy in ((SHEET_WIDTH / 2, 10, 0, 1), (SHEET_WIDTH / 2, height - 10, 0, -1),
                         (10, height / 2, 1, 0), (SHEET_WIDTH - 10, height / 2, -1, 0)):
        sheet.line((x, y), (x + dx * (MARGIN + 6), y + dy * (MARGIN + 6)), "outline")


def draw_legend(sheet, x, y, revision):
    sheet.text(x, y, "Legend", 14, weight=700)
    rows = [
        ("value", "Setup sheet value"),
        ("revision", f"Changed in rev. {revision}"),
        ("cad", "Speedrun chassis (CAD)"),
        ("part", "From the setup sheet"),
        ("center", "Center line, axis"),
        ("center-accent", "Setup sheet angle"),
    ]
    for index, (kind, text) in enumerate(rows):
        column, row = index % 2, index // 2
        cx = x + column * 190
        cy = y + 24 + row * 23
        if kind == "value":
            sheet.text(cx + 18, cy + 4.5, [("10°", {"fill": ACCENT, "font_weight": 700})], 13, "middle")
        elif kind == "revision":
            sheet.revision_marker((cx + 18, cy), revision)
        elif kind == "part":
            sheet.rect(cx + 4, cy - 6, 28, 12, "part")
        else:
            sheet.line((cx, cy), (cx + 36, cy), kind)
        sheet.text(cx + 46, cy + 4.5, text, 12.5)
    return y + 24 + 3 * 23


def draw_notes(sheet, x, y, width, car):
    sheet.text(x, y, "Notes", 14, weight=700)
    notes = [
        "Dimensions in mm, angles in degrees. Toe and camber are drawn per wheel.",
        "Chassis: views of the CAD model of the speedrun chassis (cad/assembly), placed at the ride heights of the "
        f"setup sheet. Wheelbase {format_length(car.wheelbase)} mm and track from the CAD model, tire diameter "
        f"{format_length(2 * car.radius)} mm from the tire spec.",
        "Motor and ESC are simplified bodies (not in the CAD model). Spur gear, pinion, wheels and angles are "
        "drawn from the setup sheet.",
        "Generated by scripts/generate_setup_drawing.py. Do not edit manually.",
    ]
    line_y = y + 22
    for note in notes:
        for line in wrap_items(note.split(" "), width, 12, max_lines=4, separator=" "):
            sheet.text(x, line_y, line, 12, fill=INK_SOFT)
            line_y += 17
        line_y += 3
    # Graphic scale bar, 100 mm at drawing scale
    bar_y = line_y + 6
    for index in range(10):
        sheet.rect(x + index * 10 * S, bar_y, 10 * S, 6, fill=INK if index % 2 == 0 else PAPER)
    sheet.rect(x, bar_y, 100 * S, 6, "grid")
    for value in (0, 50, 100):
        sheet.text(x + value * S, bar_y + 20, str(value), 11, "middle", fill=INK_SOFT)
    sheet.text(x + 100 * S + 14, bar_y + 7, "mm (scale 1:2)", 11, fill=INK_SOFT)
    return bar_y + 26


def parameter_blocks(car, previous):
    setup = car.setup
    changes = changed_keys(previous, setup)
    blocks = []
    for section, title in SECTION_TITLES.items():
        rows = []
        for key, value in setup.section(section).items():
            rows.append((describe_key(key)[0], format_value(key, value), True, (section, key) in changes))
        blocks.append((title, rows))
    for section, values in setup.properties.items():
        if section not in SECTION_TITLES and isinstance(values, dict):
            rows = [(describe_key(key)[0], format_value(key, value), True, (section, key) in changes)
                    for key, value in values.items()]
            blocks.append((humanize(section), rows))
    blocks.append(("Derived values", derived_rows(car)))
    return blocks


def derived_rows(car):
    setup = car.setup
    drive, elec = "drivetrain", "electronics_and_control"
    pinion = setup.number_value(drive, "pinion_gear_t")
    spur = setup.number_value(drive, "spur_gear_t")
    final_drive = setup.number_value(drive, "final_drive_ratio")
    kv = setup.number_value(elec, "motor_kv")
    cells = setup.number_value(elec, "lipo_cells")
    circumference = math.pi * car.radius * 2 / 1000
    rows = []
    rows.append(("Spur/pinion ratio", f"{spur / pinion:.2f} : 1" if pinion and spur else "n/a", False, False))
    front = setup.number_value("suspension_and_geometry", "ride_height_front_mm")
    rear = setup.number_value("suspension_and_geometry", "ride_height_rear_mm")
    rake = math.degrees(math.atan((rear - front) / car.wheelbase)) if front is not None and rear is not None else None
    rows.append(("Rake angle", f"{rake:.1f}°" if rake is not None else "n/a", False, False))
    rows.append((None, "= arctan((ride height rear − ride height front) / wheelbase)", False, False))
    if rake is not None:
        rows.append((None, f"= arctan(({format_length(rear)} mm − {format_length(front)} mm) / "
                           f"{format_length(car.wheelbase)} mm)", False, False))
    if final_drive:
        motor_rpm = 100000 / 60 / circumference * final_drive
        rows.append(("Motor speed at 100 km/h", f"{motor_rpm:,.0f} rpm".replace(",", " "), False, False))
    if final_drive and kv and cells:
        # Theoretical speed without load: motor kV x battery voltage, no voltage sag or drag
        for label, cell_voltage in (("No-load speed, fully charged (4.2 V/cell)", 4.2),
                                    ("No-load speed, nominal (3.7 V/cell)", 3.7)):
            speed = kv * cells * cell_voltage / final_drive * circumference * 60 / 1000
            rows.append((label, f"{speed:.1f} km/h", False, False))
    return rows


def layout_parameter_columns(blocks, columns=3):
    """Distributes the blocks over the columns, the last block is appended to the shortest column."""
    main, extra = blocks[:-1], blocks[-1:]
    layout = [[] for _ in range(columns)]
    for index, block in enumerate(main):
        layout[min(index, columns - 1) if len(main) <= columns else index % columns].append(block)
    for block in extra:
        shortest = min(range(columns), key=lambda i: sum(len(rows) + 1.6 for _, rows in layout[i]))
        layout[shortest].append(block)
    return layout


def draw_parameter_table(sheet, car, previous, top):
    blocks = parameter_blocks(car, previous)
    columns = layout_parameter_columns(blocks)
    x0, x1 = MARGIN, SHEET_WIDTH - MARGIN
    header_height, row_height, note_height, block_gap = 30, 19.5, 16.5, 26
    column_width = (x1 - x0) / len(columns)
    # Rows without label are explanations of the row above, e.g. a formula
    heights = [sum(block_gap + sum(note_height if label is None else row_height for label, *_ in rows)
                   for _, rows in column) for column in columns]
    height = header_height + max(heights) + 10
    sheet.line((x0, top), (x1, top), "grid")
    sheet.line((x0, top + height), (x1, top + height), "grid")
    sheet.line((x0, top + header_height), (x1, top + header_height), "grid")
    sheet.text(x0 + 12, top + 20, "Setup parameters", 15, weight=700)
    source = car.setup.path.relative_to(ROOT_DIR).as_posix()
    sheet.text(x1 - 12, top + 20, f"Source: {source}", 12.5, "end", fill=INK_SOFT)
    for index, column in enumerate(columns):
        cx = x0 + index * column_width
        if index:
            sheet.line((cx, top + header_height), (cx, top + height), "grid")
        y = top + header_height
        for title, rows in column:
            sheet.text(cx + 12, y + 19, title, 13.5, weight=700)
            y += block_gap
            for label, value, from_sheet, changed in rows:
                if label is None:
                    sheet.text(cx + 24, y + 12, value, 11.5, fill=INK_SOFT)
                    y += note_height
                    continue
                sheet.line((cx + 12, y), (cx + column_width - 12, y), "grid-faint")
                sheet.text(cx + 12, y + 14, label, 13, fill=INK_SOFT)
                sheet.text(cx + column_width - 34, y + 14, value, 13, "end", fill=ACCENT if from_sheet else INK,
                           weight=700 if from_sheet else None)
                if changed:
                    sheet.revision_marker((cx + column_width - 20, y + 9), car.setup.version)
                y += row_height
    return top + height


def draw_revision_table(sheet, sheets, x0, top, x1):
    columns = [("Rev.", 46), ("Date", 96), ("Changes from the previous revision", None), ("Top speed", 92)]
    fixed = sum(width for _, width in columns if width)
    widths = [width or (x1 - x0 - fixed) for _, width in columns]
    header_height, line_height = 26, 16
    recent = list(reversed(sheets))[:6]
    rows = []
    for sheet_data in recent:
        index = sheets.index(sheet_data)
        previous = sheets[index - 1] if index > 0 else None
        lines = wrap_items(describe_changes(previous, sheet_data), widths[2] - 20, 12)
        speed = as_number(sheet_data.meta.get("top_speed_kmh"))
        rows.append((sheet_data, lines, f"{format_length(speed)} km/h" if speed else "n/a"))
    sheet.text(x0, top + 14, "Revisions", 14, weight=700)
    table_top = top + 24
    height = header_height + sum(10 + len(lines) * line_height for _, lines, _ in rows)
    sheet.rect(x0, table_top, x1 - x0, height, "grid")
    sheet.line((x0, table_top + header_height), (x1, table_top + header_height), "grid")
    x = x0
    for (title, _), width in zip(columns, widths):
        sheet.text(x + 10, table_top + 17.5, title, 12.5, weight=700)
        if x > x0:
            sheet.line((x, table_top), (x, table_top + height), "grid")
        x += width
    y = table_top + header_height
    latest = sheets[-1]
    for sheet_data, lines, speed in rows:
        row_height = 10 + len(lines) * line_height
        if y > table_top + header_height:
            sheet.line((x0, y), (x1, y), "grid-faint")
        is_latest = sheet_data is latest
        weight = 700 if is_latest else None
        color = ACCENT if is_latest else INK
        sheet.text(x0 + 10, y + 17, str(sheet_data.version), 12.5, fill=color, weight=weight)
        sheet.text(x0 + widths[0] + 10, y + 17, sheet_data.date, 12.5, fill=color, weight=weight)
        for index, line in enumerate(lines):
            sheet.text(x0 + widths[0] + widths[1] + 10, y + 17 + index * line_height, line, 12, fill=color)
        sheet.text(x0 + sum(widths[:3]) + 10, y + 17, speed, 12.5, fill=color, weight=weight)
        y += row_height
    return table_top + height


def draw_title_block(sheet, setup, x0, bottom, x1):
    """Title block in the lower right corner, its right and bottom edges are the frame."""
    height = 176
    top = bottom - height
    sheet.line((x0, top), (x1, top), "frame")
    sheet.line((x0, top), (x0, bottom), "frame")
    title_height = 62
    sheet.line((x0, top + title_height), (x1, top + title_height), "grid")
    description = setup.meta.get("description") or "Carten T410R speedrun setup"
    sheet.text(x0 + 14, top + 31, str(description), 24, weight=700)
    sheet.text(x0 + 14, top + 52, f"Setup drawing, generated from setup sheet version {setup.version}", 13,
               fill=INK_SOFT)
    speed = as_number(setup.meta.get("top_speed_kmh"))
    source = setup.path.relative_to(ROOT_DIR).as_posix()
    rows = [
        [("Date", setup.date), ("Version", str(setup.version)),
         ("Top speed", f"{format_length(speed)} km/h" if speed else "n/a"), ("Sheet", "1 of 1")],
        [("Scale", "1:2"), ("Units", "mm, °"), ("Projection", "first angle"), ("Copyright", "All rights reserved")],
        [("Source", source), ("Repository", "prototyping.rc.speedrun")],
    ]
    row_height = (height - title_height) / len(rows)
    for row_index, cells in enumerate(rows):
        y = top + title_height + row_index * row_height
        if row_index:
            sheet.line((x0, y), (x1, y), "grid")
        width = (x1 - x0) / len(cells)
        for cell_index, (caption, value) in enumerate(cells):
            x = x0 + cell_index * width
            if cell_index:
                sheet.line((x, y), (x, y + row_height), "grid")
            sheet.text(x + 10, y + 14, caption, 10.5, fill=INK_SOFT)
            sheet.text(x + 10, y + 31, value, 13.5, weight=700 if caption in ("Version", "Date") else None)
    # First angle projection symbol in the projection cell
    width = (x1 - x0) / 4
    cx, cy = x0 + 3 * width - 34, top + title_height + row_height * 1.5 + 3
    sheet.polygon([(cx - 22, cy - 5), (cx - 4, cy - 10), (cx - 4, cy + 10), (cx - 22, cy + 5)], "outline")
    sheet.circle((cx + 14, cy), 10, "outline")
    sheet.circle((cx + 14, cy), 5, "outline")
    return top


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def build_drawing(sheets, vehicle):
    setup = sheets[-1]
    previous = sheets[-2] if len(sheets) > 1 else None
    car = Car(vehicle, setup)
    sheet = Sheet()

    # The side view and the plan view share the horizontal position; the view
    # arrow A sits 36 mm in front of the chassis, 24 px inside the frame.
    side_origin_x, side_ground_y = MARGIN + 24 + (36 - car.u_min) * S, 330.0
    draw_side_view(sheet, car, side_origin_x, side_ground_y)
    axle_view_x = 1205.0
    half_width = max(car.width(axle) for axle in ("front", "rear")) / 2
    right_column_x = axle_view_x - half_width * S
    draw_legend(sheet, right_column_x, 64, setup.version)
    draw_axle_view(sheet, car, "front", axle_view_x, side_ground_y, 168)

    plan_title_y = 425.0
    plan_center_y = plan_title_y + 92 + car.y_max * S
    plan_bottom = draw_plan_view(sheet, car, side_origin_x, plan_center_y, plan_title_y)
    rear_ground_y = plan_title_y + 200
    rear_bottom = draw_axle_view(sheet, car, "rear", axle_view_x, rear_ground_y, plan_title_y)
    notes_bottom = draw_notes(sheet, right_column_x, rear_bottom + 36, SHEET_WIDTH - MARGIN - 14 - right_column_x,
                              car)

    table_top = max(plan_bottom + 30, notes_bottom + 24)
    table_bottom = draw_parameter_table(sheet, car, previous, table_top)

    band_top = table_bottom + 22
    title_x0 = SHEET_WIDTH - MARGIN - 520
    revisions_bottom = draw_revision_table(sheet, sheets, MARGIN + 14, band_top, title_x0 - 26)
    bottom = max(revisions_bottom + 18, band_top + 186)
    draw_title_block(sheet, setup, title_x0, bottom, SHEET_WIDTH - MARGIN)
    height = bottom + MARGIN

    frame = Sheet()
    draw_frame(frame, height)
    sheet.items = frame.items + sheet.items
    return sheet.render(height)


def apply_theme(svg, theme):
    """Replaces the colors of the light theme in a finished drawing."""
    if theme == "light":
        return svg
    return re.sub(r"#[0-9a-f]{6}", lambda match: DARK_THEME.get(match.group(0), match.group(0)), svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="path of the SVG file to write")
    parser.add_argument("--theme", choices=("light", "dark"), default="light",
                        help="light for the readme, dark for the setup dashboard")
    args = parser.parse_args()

    sheets = load_setup_sheets()
    if not sheets:
        print("No setup sheets found.")
        raise SystemExit(1)
    svg = apply_theme(build_drawing(sheets, load_vehicle()), args.theme)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")
    print(f"Wrote {args.output} from {sheets[-1].path.name}")


if __name__ == "__main__":
    main()
