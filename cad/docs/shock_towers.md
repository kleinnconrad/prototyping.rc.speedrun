# Speedrun shock towers

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Design and fit of the speedrun shock towers](#design-and-fit-of-the-speedrun-shock-towers)
* [Files and open points of the speedrun shock towers](#files-and-open-points-of-the-speedrun-shock-towers)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** New front and rear shock towers for the speedrun upper bulkhead. Flat carbon plates of 3 mm (as the original shock towers) on the contact face of the shock tower wall, each fixed with 4 button head screws M3x8 in the tapped holes of the wall. The dampers are mounted on the front face (outer end), the rod ends of the camber links on the back face (wall side), as on the car. The rear tower also carries the body post mounts.
* **Status:** $\color{green}\checkmark$ Verified by the owner (front and rear shock tower); carbon plates manufactured, works well in the car (owner, 2026-12-04). The damper, camber link (wheel mount) and body post positions are based on measurements of the original shock towers by the owner. After the verification, the camber link holes were moved back to the original position (the owner found them about 3 mm too far outward), and the shock tower wall of the upper bulkhead was narrowed for the rod ends (see [design of the speedrun shock towers](#design-and-fit-of-the-speedrun-shock-towers)). The space for the rod ends is an estimate from photos. Changed after the verification (owner, 2026-12-13): the relief on the back face along the bottom edge cannot be made on the carbon plate. The bottom edge is raised above the root radius of the shock tower wall, so the flat back face sits flush on the wall. The root radius on the contact face of the upper bulkhead is reduced from 2.0 mm to 1.0 mm, which gives 2.0 mm of material below the lower mounting holes. The towers have no chamfers (see [design of the speedrun shock towers](#design-and-fit-of-the-speedrun-shock-towers)).

![Speedrun front shock tower on the speedrun bulkheads](../../photos/cad_shock_tower_front_drawing.png)

![Speedrun rear shock tower on the speedrun bulkheads](../../photos/cad_shock_tower_rear_drawing.png)

## Design and fit of the speedrun shock towers
Positions in the plane of the tower: x across the car, height above the parting face of the bulkheads. The measurements of the owner refer to the edges of the holes of the original towers; the model assumes holes of 3.2 mm in the original towers (parameter `stock_hole_d`).

| Element | Front shock tower | Rear shock tower | Basis |
|:---|:---|:---|:---|
| Mounting holes T1 to T4 | x = ±9.55 mm, 22.5 mm and 28.6 mm, Ø3.2 mm | Same | Tapped holes of the upper bulkhead (U1 to U3) |
| Camber link holes C1, C2 (wheel mounts) | x = ±18.05 mm, 19.1 mm, Ø3.2 mm | Same | Original towers: 8.5 mm outward and 5 mm down from the top of the lower mounting hole (owner) |
| Damper holes D1, D2 | x = ±31.65 mm, 30.6 mm, Ø3.2 mm | x = ±36.15 mm, 30.6 mm, Ø3.2 mm | Original towers, from the outer end of the upper mounting hole to the centre of the damper hole: front 20.5 mm outward and 2 mm up, rear 25 mm outward and 2 mm up (owner) |
| Body post bores B1, B2 | – | x = ±51.65 mm, 31.2 mm, Ø5.2 mm | Original rear tower: bottom of the bore 40.5 mm outward from the outer end of the upper mounting hole (owner) |
| Body post screw bores S1, S2 | – | x = ±51.65 mm, 37.85 mm, Ø3.2 mm | Original rear tower: bottom of the bore 2.45 mm above the top of the 5.2 mm bore (owner) |
| Thickness | 3.0 mm carbon | 3.0 mm carbon | Owner. The upper bulkhead is designed for it: screws M3x8, 5 mm thread engagement |
| Outline | Straight top edge 34.1 mm high, round ends R3.5 around the damper holes, straight edges down to the camber link lobes | Straight top edge 32.1 mm high over the width of the bulkhead, corners R6, rising straight edges to round ends R4.5 around the body post bores, straight edges down to the camber link lobes; the damper holes lie in the wings | Design |
| Common outline | Round lobes R3.5 around the camber link holes beside the narrowed block, straight bottom edge 18.9 mm high, 0.1 mm above the root radius of the wall, inside corners R1 | Same | Design |
| Size, mass | 70.3 x 18.5 x 3 mm, 4.4 g (carbon), 7.7 g (7075) | 112.3 x 26.8 x 3 mm, 7.7 g (carbon), 13.5 g (7075) | |

* Edges of both towers: no chamfers on the edges and the holes (owner, 2026-12-13). All outside corners are radii.
* No relief on the back face: the back face is flat up to the bottom edge (carbon plate, 2D milling). The bottom edge lies above the root radius of the wall on the contact face (block 17.8 mm plus radius 1.0 mm = 18.8 mm), so the back face sits flush on the contact face of the wall. The radius runs tangent into the contact face, so a gap of 0.1 mm is sufficient. Before (owner, 2026-12-13: not possible on the carbon plate): bottom edge 0.2 mm above the block and a 45 degree chamfer of 2.05 mm along the bottom edge on the back face.
* Camber link holes: at the original position (x = ±18.05 mm). The rod ends sit behind the tower beside the shock tower wall of the upper bulkhead. For this, the wall and the gear block of the upper bulkhead are narrowed to 28.0 mm (x = ±14.0 mm), with side steps 15.0 mm above the parting face beside them (see [design of the upper bulkhead](bulkhead_upper.md#interfaces-and-design-of-the-upper-bulkhead)). A zone with a radius of 4.0 mm around the ball stud (rod end with clearance, estimate) is 0.05 mm clear of the side faces of the wall: 18.05 - 4.0 - 0.05 = 14.0 mm.
* The bottom edge lies 18.9 mm above the parting face, 0.1 mm above the root radius and 1.1 mm above the block in front of the wall (17.8 mm). The camber link lobes reach down to 15.6 mm beside the narrowed block, 0.6 mm above the side steps. The edge distance below the lower mounting holes T1 and T2 is 2.0 mm (before the relief was removed: 2.9 mm), around the other holes at least 1.9 mm.
* Root radius of the wall (owner, 2026-12-13): the position of the lower mounting holes is set by the tapped holes of the upper bulkhead (22.5 mm) and cannot be moved. With the root radius of 2.0 mm, the bottom edge would lie at 19.9 mm and leave 1.0 mm below the holes. The root radius on the contact face is therefore reduced to 1.0 mm; the back face of the wall has a support instead of a radius since 2026-12-20 (see [upper bulkhead](bulkhead_upper.md)).

**Fit to the upper bulkhead**

Results of the checks of `generate_shock_towers.py` (same for both towers):

| Check | Result |
|:---|:---|
| Mounting holes on the tapped holes of the upper bulkhead | Offset 0.00 mm |
| Interference with the upper and the lower bulkhead | 0 mm³ |
| Contact area on the wall | 288 mm² |
| Gap below the tower (block and root radius) | 0.11 mm |
| Zone of the rod ends behind the tower (radius 4.0 mm, 9 mm long) | Free, 0 mm³ overlap with the bulkheads |
| Edge distance of the holes | Mounting holes 2.0 mm (T1, T2), camber link holes 1.9 mm, damper holes 1.9 mm (front) and 5.3 mm (rear), body post bores 1.9 mm and 2.9 mm |
| Thin slits and walls | None |

* Both towers are part of the assembly of the speedrun chassis: the front tower at End A (assumed front), the rear tower at End B. The interference check gives 0 mm³ for both towers.

## Files and open points of the speedrun shock towers
All files are stored in the directory `/speedrun_parts/shock_tower`. They are generated with `generate_shock_towers.py` (see [scripts](scripts.md)). The file names start with `shock_tower_front` or `shock_tower_rear`.

| File | Format | Use |
|:---|:---|:---|
| `shock_tower_front_T410R_speedrun.step`, `shock_tower_rear_T410R_speedrun.step` | STEP (AP214) | Solid models (outline with the through holes, no chamfers), for CNC manufacturing. Plate coordinates: x across the car, y height above the parting face, z = 0 back face |
| `shock_tower_front_T410R_speedrun.stl`, `shock_tower_rear_T410R_speedrun.stl` | STL (binary) | Triangle meshes, also for test prints |
| `shock_tower_front_T410R_speedrun.dxf`, `shock_tower_rear_T410R_speedrun.dxf` | DXF | 2D drawings with the layers `OUTLINE` and `HOLE_THROUGH` |
| `..._1to1_A4.pdf`, `..._1to1_A4_print97.pdf` | PDF (A4) | 1:1 templates of each tower (100 % and 97 %) to compare the holes with the original towers and the bulkhead |
| `shock_tower_front_geometry.json`, `shock_tower_rear_geometry.json` | JSON | Geometry data: outline and holes (holes with another diameter than 3.2 mm carry their own diameter) |
| `shock_tower_front_parameters.json`, `shock_tower_rear_parameters.json` | JSON | All dimensions, each with its source and a note |
| `shock_tower_front_hole_table.csv`, `shock_tower_rear_hole_table.csv` | CSV | Hole tables with diameter and use |

* CNC order of the carbon plates: outline and holes from the DXF files (2D milling). No chamfers and no relief.

**Open points of the speedrun shock towers**

Both shock towers are verified by the owner. The following points are not required for manufacturing. They are relevant for later changes of the design.
* Rod ends of the camber links: size and position behind the towers are not measured (the zone with a radius of 4.0 mm is an estimate). It sets the width of the shock tower wall of the upper bulkhead (parameters `rod_end_clearance_r` of the towers and `wall_half_width` of the upper bulkhead).
* Holes of the original towers: the conversion of the measurements assumes holes of 3.2 mm.
