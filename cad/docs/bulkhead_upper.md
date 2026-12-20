# Upper bulkhead (new design)

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Interfaces and design of the upper bulkhead](#interfaces-and-design-of-the-upper-bulkhead)
* [Files and measurement sheet of the upper bulkhead](#files-and-measurement-sheet-of-the-upper-bulkhead)
* [Open points of the upper bulkhead](#open-points-of-the-upper-bulkhead)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** CAD model of a new upper half of the gear box (bulkhead) of the Carten T410R for CNC manufacturing from 7075-T6. The shape is a new design. The interfaces follow the original part: the lower bulkhead, the diff and pinion bearings, the shock tower and the top brace.
* **Status:** $\color{green}\checkmark$ Verified with a test print; MJF print manufactured, works well in the car (owner, 2026-12-04). The interfaces to the lower part and the bearings are taken from the parameter file of the lower bulkhead. The shock tower hole pattern and its height, the spacing of the top brace screws and the height of the top brace face are caliper values (U1 to U4, U7, U9, U10). The position of the shock tower contact face is an estimate from photos (U5, U6), and the position of the top brace screws along y is derived from the top brace and the chassis plate (U8). The test print confirms the part (see [measurement sheet of the original upper bulkhead](#files-and-measurement-sheet-of-the-upper-bulkhead)). The root radius of the shock tower wall was added after the test print: the original shock tower plate does not fit, the [speedrun shock towers](shock_towers.md) are designed for the upper bulkhead. On the contact face of the shock tower, the root radius was reduced from 2.0 mm to 1.0 mm (owner, 2026-12-13): the carbon towers are flat plates without a relief, their bottom edge lies above the radius, and the smaller radius gives 2.0 mm of material below the lower mounting holes of the towers. The root radius of 2.0 mm on the back face was replaced by a support (owner, 2026-12-20, see the wall in the table of the design). Also after the test print, the shock tower wall was narrowed to 28.0 mm with side steps beside it (request of the owner): the camber link holes of the towers are at the original position, and the rod ends of the camber links sit beside the wall. The inside of the part is not changed; the 4 tapped holes of the shock tower run on through the support (approved by the owner, 2026-12-20).

![Views and sections of the upper bulkhead](../../photos/cad_bulkhead_upper_preview.png)

The preview shows the upper part, the assemblies at End A (front) and End B (rear) with the lower part, the [speedrun shock towers](shock_towers.md) and the end of the [speedrun top brace](top_brace.md) (dark grey), and two sections of the assembly at End A. The bearings (light grey), the gears (blue-grey) and the diff case (dark grey) are simplified bodies that show the positions only.

## Interfaces and design of the upper bulkhead
| Interface | Original parts | Model | Source |
|:---|:---|:---|:---|
| Lower bulkhead | Parting face, 4 bosses of the lower part (4.86 mm, 2.42 mm high) | Flat underside, 4 recesses 5.06 x 2.52 mm for the bosses (locating the two halves) | Lower part |
| Screws to the lower part | 2 button head screws M3x8 on the outer side, 2 button head screws M3x10 on the pinion side | Clearance holes 3.2 mm. Head seats 4.92 mm (outer side, on the flange) and 6.92 mm (pinion side, counterbore 6.5 mm) above the parting face: 5.5 mm thread engagement in the lower part | User, lower part |
| Diff bearings (10x15x4) | Clamped between the two halves | Upper half bores 15 x 4 mm, limited only by the outer lips (opening 12.28 mm, 1.89 mm thick) | Lower part |
| Pinion bearings (5x10x4) | Clamped between the two halves | Upper half bores 10 mm with the rib (0.9 mm wide, 0.3 mm high) between the bearings as the only axial stop, open toward the pinion pocket and at the housing end face | Lower part, user |
| Gears | Ring gear 42T (31.93 mm), pinion 17T (14.1 mm) | Same cavities as the lower part: diff case radius 13.5 mm, ring gear radius 16.4 mm on the ring gear side (from x = 4.5 mm to 10.4 mm, 1 mm beyond the back face of the ring gear), pinion pocket radius 8.25 mm | Lower part, photo |
| Shock tower | 3 mm carbon, 4 button head screws M3x8 (manual steps 19 and 20). Original holes 2.9 mm, through the 5.8 mm ears | Flat contact face facing the outer side at y = -5.3 mm, 4 tapped holes M3 (thread min. 6.0 mm from the contact face, through holes with the tap drill Ø2.5 mm) at x = +-9.55 mm and 22.5 / 28.6 mm above the parting face. Root radius 1.0 mm on the contact face, support on the back face. In front of the face, no material above 18.8 mm: the original plate does not fit, the [speedrun shock towers](shock_towers.md) fit. Wall 28.0 mm wide (x = +-14.0 mm) with side steps 15.0 mm above the parting face beside it: space for the rod ends of the camber links (x = +-18.05 mm, 19.1 mm) | Caliper (holes), photo (contact face), owner (camber links) |
| Top brace | 2 button head screws M3x8 per bulkhead (manual step 25) into 2 raised bosses | Flat contact face 15.4 mm above the parting face, from y = 10.5 mm to the pinion end, 2 tapped holes M3 at x = +-12.8 mm, y = 14.85 mm | Caliper (height, spacing), top brace and chassis plate (y, see [fit to the bulkheads](top_brace.md#design-and-fit-of-the-speedrun-top-brace)) |
| Sway bar holders | M3x6 from above onto the tabs of the lower part (manual step 23) | The upper part ends at y = -25.5 mm, 5.2 mm before the sway bar holes (3.2 mm before the sway bar tabs of the lower part were moved, owner, 2026-11-27) | Photo, owner |

* The pinion side screws (M3x10) sit below the top brace. The top brace has access holes above them (B03/B04 and B12/B13, spacing 19.1 mm, 6.94 mm and 6.58 mm from the top brace screws).
* The upper part is the same at the front and at the rear, like the lower part. The front and the rear shock tower use the same 4 holes.

**Design of the upper bulkhead**

The upper part is a prismatic block: the footprint of the lower part (34.48 mm wide, corner radius 6 mm) is extruded to 4 flat levels along y. The shock tower wall and the gear block are narrowed to 28.0 mm, with side steps beside them. The back face of the wall has a support with a flat inclined face. All outer faces are flat. The edges have radii and edge chamfers, the root of the shock tower wall has a radius of 1.0 mm on the contact face of the shock tower (see [edges of the outer shape](bulkhead_lower.md#design-of-the-lower-bulkhead)). The only other curved faces are the bores and the cavities, which follow the lower part.

| Section (y) | Level above the parting face | Function |
|:---|:---|:---|
| -25.5 to -17.9 mm | 4.92 mm | Flange: seat of the heads of the outer screws |
| -17.9 to -5.3 mm | 17.8 mm | Block over the diff and the ring gear (2 mm in front of the ring gear cavity), 28.0 mm wide |
| -5.3 to 0.7 mm | 31.5 mm | Shock tower wall, 28.0 mm wide (x = +-14.0 mm), 6 mm thick, flat contact face, root radius 1.0 mm on the contact face, support on the back face (see below) |
| 0.7 to 10.5 mm | 17.8 mm | Block over the diff and the ring gear, 28.0 mm wide up to 5.0 mm |
| 10.5 to 26.7 mm | 15.4 mm | Flat contact face of the top brace over the pinion, counterbores of the pinion side screws |
| 26.7 to 27.9 mm | Rectangular block, 13.2 mm wide, 6.6 mm high | Cover of the outer pinion bearing beyond the footprint (same section as the lower part) |

* Side steps: beside the wall and the gear block (|x| > 14.0 mm), from the front face of the gear block to y = 5.0 mm, the part is 15.0 mm high. This gives space for the rod ends of the camber links behind the shock towers (zone with a radius of 4.0 mm around the ball stud at x = +-18.05 mm, 19.1 mm, 9 mm long; estimate) and for the camber link lobes of the towers (lowest point 15.6 mm). The removed material is 3.05 mm away from the cavities, seats and holes; above the diff bearing seats, 7.5 mm of material remain.
* The tapped holes of the shock tower (x = +-9.55 mm) are 4.45 mm from the side faces of the narrowed wall (centre to face).
* The interference check of the assembly of the lower and the upper part gives 0 mm³.
* The ring gear cavity of the upper part ends at x = 10.4 mm (lower part: 11.35 mm). Up to 11.35 mm, the wall to the tapped hole of the top brace screw was only 0.2 mm. It is now 1.15 mm.
* Size 34.48 x 53.4 x 31.5 mm, volume 20.58 cm³, mass 20.8 g in nylon PA12 (MJF, 1.01 g/cm³), 57.8 g in 7075 (2.81 g/cm³), 25.5 g in PLA.
* Support on the back face of the wall (owner, 2026-12-20): over the width of the wall (28.0 mm), a flat inclined face runs from the back end of the gear block (y = 10.5 mm, 17.8 mm above the parting face) up to the top of the wall (31.5 mm). Length 9.8 mm, height 13.7 mm, 54.4 degrees to the gear block (35.6 degrees to the wall). It replaces the root radius of 2.0 mm on the back face and increases strength and stiffness of the wall for the CNC part (7075) and the MJF print (PA12). Linear finite element model (100 N along y on the top of the wall, parting face fixed, comparative values): stiffness 4.2 times and peak tensile stress 5.9 MPa (root radius 2.0 mm: 15.4 MPa). The largest radius that fits (9.8 mm) gives 2.0 times and 9.6 MPa, a centre rib 12 mm wide 2.6 times and 9.4 MPa.
* The support covers the exits of the 4 tapped holes. The tap drill Ø2.5 mm runs on through the support, so the holes stay through holes: 12.44 mm long at the axis (lower holes) and 8.07 mm (upper holes), longest side 13.33 mm and 8.97 mm. Thread min. 6.0 mm from the contact face.
* CNC: the support is one flat face over the wall width, open on both sides; it is milled as a contour from the side or as a 3D surface from above (3 axes), with no new inside corners. MJF: no support structures needed; the solid section at the root of the wall is 15.8 mm thick, so sink marks on the inclined face are possible (the contact face of the shock tower is on the other side).
* The top brace is 1.0 mm (End B) and 1.34 mm (End A) behind the foot of the support. The support does not overlap other parts of the assembly.
* The wall is 6 mm thick: the screws M3x8 through the 3 mm shock tower have 5 mm thread engagement. The material above the thread of the upper holes is 1.4 mm (wall top at the height of the original ears, U10).
* The block over the ring gear is 17.8 mm high. In front of the wall, the zone above 18.8 mm (block plus root radius 1.0 mm on the contact face) is kept free for the shock tower. The cover over the ring gear cavity is 2.5 mm at the contact face; behind the wall, the support lies on the block.
* The mass is higher than with shells that follow the gears. Straight pockets in the flat faces can reduce it, if required.
* Manufacturing: 3 setups on a 3-axis machine (underside with the bores and cavities, top with the levels and the vertical holes, outer side with the 4 shock tower holes). The STEP file contains no threads: the tapped holes are modelled with the tap drill diameter of 2.5 mm. Radii and edge chamfers: see [edges of the outer shape](bulkhead_lower.md#design-of-the-lower-bulkhead).

## Files and measurement sheet of the upper bulkhead
All files are stored in the directory `/speedrun_parts/bulkhead`. The files are generated from the parameter files of the upper and the lower part (see [scripts](scripts.md)).

| File | Format | Use |
|:---|:---|:---|
| `bulkhead_upper_T410R.step` | STEP (AP214) | Solid model with nominal dimensions (one solid) |
| `bulkhead_upper_T410R.stl` | STL (binary) | Triangle mesh of the solid model |
| `testprint_bulkhead_upper.stl` | STL (binary) | Test print variant: bearing seats 0.2 mm larger, tapped holes 2.7 mm for self-tapping screws. Print with the parting face on the print bed. |
| `bulkhead_assembly_T410R.step` | STEP (AP214) | Assembly of the lower and the upper part |
| `bulkhead_upper_parameters.json` | JSON | Dimensions of the upper part, each with its source and a note. The shared dimensions are read from `bulkhead_lower_parameters.json`. |
| `bulkhead_upper_measurement_sheet.pdf` | PDF (A4, 2 pages) | Measurement sheet of the original upper part (see below) |
| `bulkhead_upper_technical_drawing.pdf` | PDF (A3, 2 sheets), PNG per sheet | Technical drawing for the CNC order: views, sections, hole table, notes (see [`speedrun_parts/bulkhead/readme.md`](../speedrun_parts/bulkhead/readme.md)) |

**Measurement sheet of the original upper bulkhead**

The measurement sheet `bulkhead_upper_measurement_sheet.pdf` shows the interfaces of the original upper part on 3 photos (end view, side view, top view) with the numbers U1 to U14. Page 2 lists the values of the model and the caliper values (U1 to U4, U7, U9, U10 measured):
* **U1 to U6, U11, U13:** shock tower: hole pattern, height of the holes, position of the contact face, lowest edge of the shock tower plates.
* **U7 to U9:** top brace: hole spacing, position along y, height of the contact face.
* **U10, U12:** height of the ears, outer end of the original part.
* **U14:** use of the 2 screws M3x18 with the block at the rear end of the top brace (manual step 25).
* A scan of both shock towers on the flatbed scanner (U13) is the most accurate source for the hole pattern.
* The photos are stored as `photos/bulkhead_upper_stock_end_view.jpg`, `photos/bulkhead_upper_stock_side_view.jpg` and `photos/bulkhead_upper_stock_top_view.jpg`.

## Open points of the upper bulkhead
* Caliper values of the original upper part that are not measured: U5, U6 (position of the shock tower contact face), U8 (position of the top brace screws along y), U11 (lowest edge of the shock towers), U12 to U14. The test print confirms the part, so these values are not required for manufacturing.
* Shock tower: the original shock tower plate does not fit. The [speedrun shock towers](shock_towers.md) (front and rear) are designed for the upper bulkhead.
* Mass: 21 g in nylon PA12, 58 g in 7075 (ordered MJF part without the support of the wall: 19 g). Straight pockets in the flat faces can reduce the mass.
