# Speedrun chassis plate (wide) with longer motor window

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Design of the speedrun chassis plate](#design-of-the-speedrun-chassis-plate)
* [Longer motor window for a 3660 motor](#longer-motor-window-for-a-3660-motor)
* [Measurement basis and test print](#measurement-basis-and-test-print)
* [Print template](#print-template)
* [Files and coordinate system of the speedrun chassis plate](#files-and-coordinate-system-of-the-speedrun-chassis-plate)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Chassis plate of the speedrun chassis: wide middle section and a motor window for a 3660 motor. The hole pattern, the countersinks, the slot and both narrow ends are taken from the chassis plate of the T410R (see [measurement basis](#measurement-basis-and-test-print)).
* **Status:** $\color{green}\checkmark$ Verified. Order: CNC part (aluminium 6082); manufactured, works well in the car (owner, 2026-12-04). Technical drawing: [`speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/readme.md`](../speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/readme.md).

![Top view of the speedrun chassis plate (wide) with the longer motor window and hole labels](../../photos/cad_chassis_speedrun_wide_motor10_preview.png)

## Design of the speedrun chassis plate
| Property | Value |
|:---|:---|
| Size (width × length × thickness) | 199.98 × 325.6 × 2.0 mm |
| Holes | 36 through holes Ø3.2 mm (H01 to H36), countersunk Ø6.2 mm × 90° on the bottom face |
| Cutouts | Motor window 23.47 × 63.27 mm (corner radius 3.0 mm), slot approx. 22.3 × 6.7 mm |
| Volume | 80.2 cm³ |
| Mass | 217 g (aluminium 6082), 128 g (carbon) |

The outline (coordinate system see [files and coordinate system](#files-and-coordinate-system-of-the-speedrun-chassis-plate)):

| Section | Position (y) | Width |
|:---|:---|:---|
| End with the 2 × 2 hole pattern (H01 to H04, End B) | 0 to 55.3 mm | 99.98 mm (main section of the T410R plate) |
| Transition, 30.3° to the cross direction | 55.3 to 85.5 mm | Increases from 100 to 200 mm |
| Wide section | 85.5 to 205.0 mm | 199.98 mm |
| Transition, 38.4° to the cross direction | 205.0 to 246.5 mm | Decreases from 200 to 100 mm |
| End with the holes H34 to H36 (End A) | 246.5 to 325.6 mm | As the T410R plate |

* The wide section is 10 mm wider than the width over the tires (190 mm, `spec_cartent410r.yaml`) and the body width (190 mm, `spec_body.yaml`). It protrudes by 5 mm per side.
* The values are taken from the STL file.

## Longer motor window for a 3660 motor
* The motor of the car (Hobbywing 3660SL G2) has a diameter of 36 mm and a length of 60 mm (`specs/electronics/brushless_combo/spec_brushless_combo.yaml`). It is 10 mm longer than a 3650 motor. The motor window is therefore 10 mm longer than the window of the T410R plate (23.47 × 53.27 mm).

| Property | Value |
|:---|:---|
| Motor window (width × length) | 23.47 × 63.27 mm |
| Position of the window (x) | 16.59 to 40.06 mm |
| Position of the window (y) | 65.63 to 128.90 mm |
| Corner radius of the window | 3.0 mm |

* The window is extended only toward the end with the holes H34 to H36 (+y). The end edge at y = 65.63 mm is at the position of the T410R plate.
* Distance between the window and the countersink of hole H16 (Ø6.2 mm, bottom face): 23.3 mm. The countersinks of the holes H07, H09, H10 and H13 are closer to the window; their distances are the same as on the T410R plate.
* The preview image above shows the end of the shorter window as a red dashed line.

## Measurement basis and test print
* **Source:** the hole pattern, the countersinks, the slot and both narrow ends were taken from photos of the chassis plate of the T410R and scaled to caliper measurements: x by 1.00522 (width of the main section 99.98 mm), y by 1.00609 (distance between the holes H11 and H23 145.82 mm).
* **Holes:** through holes Ø3.2 mm, the clearance hole for M3 screws (measured on the original part: 3.18 mm). Two marks on the surface of the original part are not holes and are not modelled.
* **Test print:** a test print of the T410R plate (two halves with dovetails, home 3D printer) fitted the car: the holes at both ends align with the mounting points. This confirms the hole positions and the overall length of 325.6 mm (a ruler reading of 324 mm was too short). The wide section is not part of this test print.
* **Thickness:** the model has 2.0 mm. The chassis plate of the car measures 2.03 mm (the value of 2.25 mm in the chassis specification was wrong and is corrected in `specs/mechanics/carten_t410r/spec_cartent410r.yaml`). For manufacturing, the thickness is given by the sheet that is used.

## Print template
The 1:1 template `chassis_plate_T410R_speedrun_wide_motor10_1to1_A4x2_print97.pdf` (two A4 pages, landscape) is used to check the hole positions against the actual part.

* **Scale:** The drawing is pre-scaled to 103.09 % (100/97) for a PDF viewer that prints at 97 %. Printed at 97 %, the drawing is 1:1. Printed at 100 % ("actual size"), it is 3.1 % too large.
* **Scale check:** Each page has a 100 mm bar in x and a 100 mm bar in y. Both bars must measure 100 mm before the template is used. After joining the pages, the distance between the centres of the holes H11 and H23 is 145.82 mm.
* **Joining:** Page 2 is laid over page 1 so that the two blue dashed lines of the 20 mm overlap zone coincide. The holes H16 to H20 are shown on both pages.
* **Orientation:** The template shows the top view (side without countersinks). The part is placed with the countersinks facing down.
* **Content:** Outline, motor window and slot (black), through holes Ø3.2 mm with centre cross (red), countersinks Ø6.2 mm on the bottom face (dashed), the narrow outline of the T410R plate (grey, dashed) and the end of the shorter window (green, dashed).
* The positions were checked on raster images with 600 dpi: all 36 holes deviate by less than 0.06 mm from the geometry data, the window ends by less than 0.05 mm.
* The template is generated with `scripts/cad/generate_print_template.py --plate motor10`. For a PDF viewer with another print scale, the option `--print-scale` generates a matching template (see [scripts](scripts.md)).

## Files and coordinate system of the speedrun chassis plate
All files are stored in the directory `/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10`. The STEP, STL and DXF files are generated from the geometry data (see [scripts](scripts.md)).

| File | Format | Use |
|:---|:---|:---|
| `chassis_plate_T410R_speedrun_wide_motor10.step` | STEP (AP214) | Solid model for CAD programs (one solid) |
| `chassis_plate_T410R_speedrun_wide_motor10.stl` | STL (binary) | Complete part as triangle mesh |
| `chassis_plate_T410R_speedrun_wide_motor10.dxf` | DXF | 2D drawing for CNC manufacturing with the layers `OUTLINE`, `CUTOUT`, `HOLE_THROUGH` and `CSK_BOTTOM_INFO` (see [DXF generation](scripts.md#dxf-generation)) |
| `chassis_plate_speedrun_wide_motor10_geometry.json` | JSON | Geometry data: outline, cutouts, holes, thickness and countersink parameters |
| `chassis_plate_T410R_speedrun_wide_motor10_1to1_A4x2_print97.pdf` | PDF (A4, 2 pages) | 1:1 template for a PDF viewer that prints at 97 % (see [print template](#print-template)) |
| `chassis_plate_T410R_speedrun_wide_motor10_technical_drawing.pdf` | PDF (A3, 2 sheets) | Technical drawing, shown with its PNG sheets in [`readme.md`](../speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/readme.md) of the directory |

* Units are millimetres. All coordinates refer to the top view.
* x = 0 is the centre line of the part.
* y = 0 is the end edge with the 2 × 2 hole pattern (holes H01 to H04, End B).
* z = 0 is the bottom face. The countersinks are located on the bottom face.
