# Speedrun top brace

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Design and fit of the speedrun top brace](#design-and-fit-of-the-speedrun-top-brace)
* [Files and open points of the speedrun top brace](#files-and-open-points-of-the-speedrun-top-brace)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Top brace for the bulkheads of this project, in the same style as the bulkheads: straight lines and radii only.
* **Status:** $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04). The holes are taken from the top brace of the T410R, whose hole positions and length (243.3 mm) are confirmed by a test print. The fit to the new bulkheads is also checked in the CAD model (see [fit to the bulkheads](#design-and-fit-of-the-speedrun-top-brace)). After the verification, the obsolete window at the end with B01 to B04 was closed. The holes, the outline and the fit to the bulkheads are not changed by this.

![Top view of the speedrun top brace](../../photos/cad_top_brace_speedrun_drawing.png)

The assembly with the chassis plate and the bulkheads is shown in the section [speedrun chassis](assembly.md).

## Design and fit of the speedrun top brace
| Feature | Speedrun top brace |
|:---|:---|
| Holes | 13 holes Ø3.2 mm (B01 to B04, B07 to B15) at the positions of the T410R top brace |
| Ends | 34.48 mm wide (same as the bulkheads, flush with their sides), flat end edges, corner radius 4 mm |
| Middle part | Solid bar 15.09 mm wide |
| Transitions | 30 degrees on both ends, fillets 3 mm |
| Cutout at the end with B01 to B04 | None |
| Cutout at the end with B07 to B15 | Obround 27.0 x 9.3 mm (area of the spur gear) |
| Edges | Edge chamfers 0.5 mm on both faces (outline and obround), chamfers 0.3 mm on the holes, as the bulkheads and the shock towers |
| Size | 34.48 x 243.3 x 2.0 mm |
| Volume | 8.78 cm³ |
| Mass | 14.0 g in carbon (1.6 g/cm³), 24.7 g in 7075 (2.81 g/cm³) |

* The ends lie on the flat contact faces of the upper bulkheads of this project. The speedrun top brace fits only these bulkheads.
* Outside the contact faces of the bulkheads, the outline lies within the outline of the T410R top brace (0 mm² outside, checked by the script).
* The solid middle part without slots is stiff. The manual (step 25) shows a part with a screw M3x6 in the middle part of the top brace. It has no mounting hole on the speedrun top brace.

**Fit to the bulkheads**

The script `generate_top_brace_speedrun.py` places the top brace on the upper bulkheads at both ends of the chassis plate (centres of H03 to H06 and H28 to H31) and checks the fit:

| Check | Result |
|:---|:---|
| Top brace screws B01, B02, B14, B15 to the tapped holes of the upper bulkheads, along the car | 0.00 mm, after the correction of the upper bulkhead (see below) |
| Top brace screws across | B01/B02: +-0.25 mm, B14/B15: +-0.03 mm (see [open points](#files-and-open-points-of-the-speedrun-top-brace)) |
| Access holes B03/B04 and B12/B13 above the screws M3x10 of the bulkheads | Offset 0.5 mm or less, the hex key reaches the screws |
| Ends of the top brace on the contact faces of the upper bulkheads | 15.2 mm (end with B01 to B04) and 15.7 mm (end with B07 to B15) over the full width, 0.5 mm clearance to the step of the gear block |
| Interference with both upper bulkheads | 0 mm³ |

* Correction of the upper bulkhead: the distance of the top brace screws B01 and B14 (236.13 mm) and the distance of the bulkhead centres on the chassis plate (265.83 mm) require the top brace screws 14.85 mm from the bulkhead centre. The upper bulkhead had 14.36 mm (estimate from photos). The upper bulkhead now has 14.85 mm. Both the top brace and the chassis plate are confirmed by their test print.
* The end with B07 to B15 (obround) is placed at End B of the chassis plate (motor window, spur gear), the end with B01 to B04 at End A.

## Files and open points of the speedrun top brace
All files are stored in the directory `/speedrun_parts/chassis/top_brace_speedrun`. They are generated with the script `generate_top_brace_speedrun.py` (see [scripts](scripts.md)).

| File | Format | Use |
|:---|:---|:---|
| `top_brace_T410R_speedrun.step` | STEP (AP214) | Solid model with the edge chamfers and the hole chamfers (one solid) |
| `top_brace_T410R_speedrun.stl` | STL (binary) | Triangle mesh of the solid model |
| `top_brace_T410R_speedrun.dxf` | DXF | 2D drawing for CNC manufacturing with the layers `OUTLINE`, `CUTOUT` and `HOLE_THROUGH` (without the chamfers; edge chamfers 0.5 mm and hole chamfers 0.3 mm on both faces are given in the order or taken from the STEP file) |
| `top_brace_T410R_speedrun_1to1_A4.pdf` | PDF (A4, 1 page) | 1:1 template, print at 100 % |
| `top_brace_T410R_speedrun_1to1_A4_print97.pdf` | PDF (A4, 1 page) | 1:1 template pre-scaled to 103.09 %, print at 97 % |
| `testprint_top_brace_speedrun_halfA.stl`, `testprint_top_brace_speedrun_halfB.stl` | STL (binary) | Test print in two halves (34.5 x 126.7 mm and 34.5 x 121.7 mm), split at y = 121.65 mm with one dovetail, 0.1 mm gap per side |
| `top_brace_speedrun_geometry.json` | JSON | Geometry data: outline, cutouts, holes, thickness |
| `top_brace_speedrun_hole_table.csv` | CSV | Hole coordinates (x, y) and diameter |

* Coordinate system: x = 0 centre line, y = 0 end edge with B01 to B04.
* The design values (bar width, corner radii, angle of the transitions, chamfers) are defined at the top of the script.

**Open points of the speedrun top brace**

* **Spacing B01 to B02:** 26.10 mm in the geometry data (taken from the T410R top brace), 25.65 mm between B14 and B15 and 25.6 mm between the top brace screws of the original upper bulkhead (U7). Both bulkheads are the same part, so both ends of the top brace should have the same spacing. With a hole of 3.2 mm, a screw M3 has approx. 0.1 mm radial clearance, so an offset of 0.25 mm per side can block the screws. The verification of the speedrun top brace shows that the screws fit. A measurement of the spacing B01 to B02 on the carbon top brace can still confirm the value of the geometry data.
* Function of the part with the screw M3x6 in the middle part of the top brace (manual step 25).
