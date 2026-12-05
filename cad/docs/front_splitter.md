# Speedrun front splitter

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Design of the speedrun front splitter](#design-of-the-speedrun-front-splitter)
* [Files and open points of the speedrun front splitter](#files-and-open-points-of-the-speedrun-front-splitter)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Speedrun front splitter at End A. The car runs without the front foam bumper: the splitter takes its place and the body sits above it. Owner (2026-12-04): a closed plate under the whole front of the body, made from carbon plates, so the part consists of 2 flat plates: the splitter plate in the plane of the chassis plate and a mounting plate that joins it to the chassis plate on the holes H34, H35 and H36. It replaces the former one-part splitter (3D print: the body post mount of the T410R enlarged to the splitter).
* **Status:** $\color{green}\checkmark$ Verified (owner, 2026-12-04): everything critical is taken exactly from the former design, which was verified with a 3D print of the owner: the hole positions on the chassis plate (H34, H35, H36) and of the body posts. The outer form follows the edge of the body from a photo of the owner. Both plates are ordered as carbon plates 2.0 mm thick (2D milling, owner, 2026-12-04); not tested yet.

## Design of the speedrun front splitter
![Speedrun front splitter: top view of the splitter plate and the mounting plate with the front tyres up to full steering lock and the edge of the body, 3D views assembled and exploded, sections through a screw of the chassis plate and through a joint of the 2 plates](../../photos/cad_front_splitter_drawing.png)

| Item | Model | Source |
|:---|:---|:---|
| Splitter plate | Flat plate 203.5 x 93.7 mm, 2.0 mm thick as the chassis plate, 26.6 cm³, approx. 43 g in carbon. It lies in the plane of the chassis plate (z = 0 to 2.0 mm, bottom faces flush; 10 mm above the ground at the ride height of 10 mm) | Owner (2D part, thickness) |
| Outer form | The edge of the body offset outward: 10 mm at the front (up to 70 mm from the centre line), blending to 4 mm at the rear end of the sides, around the corners of the body. The plate is closed under the body: no gap shows between the body and the plate. Front end 89.7 mm ahead of the axis through H34/H35 (82.0 mm ahead of the chassis plate). Overall width 203.5 mm: approx. 4 mm outside the tyres of 30 mm on each side. The outline consists of lines and arcs and lies within 0.2 mm of the exact offset | Owner (form, 10 mm), design (4 mm at the sides: variant B of the sketch) |
| Rear edge | Straight at y = 330 mm in front of the front tyres, from the sides to the neck beside the front end of the chassis plate; behind it 2 legs beside the chassis plate reach back to y = 314 mm | Design |
| Notch | The rear edge has a notch in the form of the front end of the chassis plate with a gap of 0.3 mm all around (corner radius 1.0 mm at the rear edge) | Design |
| Mounting plate | Flat plate 94 x 34 mm, 2.0 mm thick, 5.9 cm³, approx. 10 g in carbon, on the top faces of the chassis plate and of the splitter plate (z = 2.0 to 4.0 mm): rear edge at y = 314 mm (4.0 mm behind H34/H35, as the former mount), front edge at y = 348 mm | Design |
| Screws of the chassis plate | M1 to M3: countersunk screws M3x8 from below through the countersinks of H34, H35 and H36 of the chassis plate and through the mounting plate, hex nuts M3 on the mounting plate | Owner (holes of the former design, M3 screws and hex nuts) |
| Joints of the 2 plates | J1 to J5: countersunk screws M3x8 from below through the splitter plate (countersinks 6.2 mm x 90 degrees on the bottom face, as the chassis plate) and the mounting plate, hex nuts M3 on the mounting plate: 2 beside the front end of the chassis plate (x = ±31 mm, y = 320 mm) and 3 in front of it (x = 0 and ±38 mm, y = 341 mm) | Owner (M3 screws and hex nuts), design (positions) |
| Body posts | P1 and P2: holes 65.6 mm apart and 12.0 mm ahead of H34/H35, as in the former design, through both plates. The posts (stock parts, hexagon section 7.06 mm) stand on the mounting plate, each held by a countersunk screw M3x8 from below; their base is at z = 4.0 mm (former part: 2.31 mm), round post 30 mm long above the hexagon section (assumed) | Owner (positions, posts), assumption (length) |
| Edge of the body | From a top view photo of the owner with the body on the car (2026-12-04): the printed former splitter in the photo gives the scale (its front edge matched the model outline within 0.3 mm), mean of both halves. Front point on the centre line 79.7 mm ahead of the axis through H34/H35; the edge recedes by 6.8 mm at 40 mm, 16.2 mm at 60 mm and 29.5 mm at 80 mm from the centre line; half width approx. 98 mm at the rear edge of the plate. Accuracy approx. ±1 mm at the front and ±2 mm at the corners (parallax; the last 10 mm along the sides are extended from the photo) | Photo of the owner |

* **Checks** of `generate_front_splitter.py`: no overlap of the plates with each other, with the chassis plate, with the screws and nuts and with the body posts. Clearance to the front tyres (cylinder 64 x 30 mm on the wheel centre plane, turned about the kingpin axis from -45 to +45 degrees, at the ride height and with 4 mm droop): 3.95 mm at 45 degrees with 4 mm droop (required 3 mm; 5.9 mm at the ride height). With more droop of the wheel the distance decreases: 3.1 mm at 6 mm, 2.4 mm at 8 mm, 1.2 mm at 12 mm; the plate stays clear of the tyres over the whole steering range. No overlap of the plates, the screws and the body posts with the 30 parts of the assembly at End A (bulkheads, pivot block, wishbones, dampers, sway bar and its holders). The assembly contains both plates, the screws with the nuts and the body posts.
* **Manufacturing:** carbon plates, 2D milling from the DXF files (outline and holes); both plates are 2.0 mm thick and can be cut from one plate. Second machining step: countersinks on the bottom face of the splitter plate (7 holes). Without the countersinks, screws with a raised head stand approx. 1.7 mm below the splitter plate.
* **Parameters:** `splitter_outline` (vertices and fillet radii of the splitter plate), `body_edge` and `offsets` (edge of the body and the distances of the outline from it), `notch`, `mount_outline`, `joint_holes`, `body_post_holes`, `mount_holes`, `plate_t` and `mount_t`.

## Files and open points of the speedrun front splitter
All files are stored in the directory `/speedrun_parts/front_splitter` and are generated with `generate_front_splitter.py` from `front_splitter_parameters.json` (see [scripts](scripts.md)), in the coordinates of the chassis plate.

| File | Content |
|:---|:---|
| `front_splitter_plate_end_a.step`, `.stl`, `.dxf` | Splitter plate: STEP and STL in the position in the car. DXF for the 2D milling (layers: outline, holes, countersinks as information) in the frame of the plate: lower left corner of the outline at (0, 0), 203.5 x 93.7 mm, extents in the header (in the coordinates of the car the plate lies 314 to 408 mm from the origin, and online calculators of the workshops read it as more than 400 mm long) |
| `front_splitter_mounting_plate_end_a.step`, `.stl`, `.dxf` | Mounting plate: STEP and STL in the position in the car (z = 2.0 to 4.0 mm). DXF for the 2D milling in the frame of the plate: lower left corner at (0, 0), 94 x 34 mm, extents in the header |
| `front_splitter_plate_geometry.json`, `front_splitter_mounting_plate_geometry.json` | Geometry data of the plates (outline of lines and arcs, holes with their names, thickness), in the format of the chassis plates, in chassis plate coordinates; `dxf_frame` gives the origin of the DXF frame in these coordinates |
| `front_splitter_parameters.json` | All dimensions, each with its source and a note |
| `front_splitter_plate_end_a_technical_drawing.pdf`, `front_splitter_mounting_plate_end_a_technical_drawing.pdf` | Technical drawings FS-P and FS-M (shown in the [readme of the directory](../speedrun_parts/front_splitter/readme.md)) |

Parts to buy: 10 countersunk screws M3x8 (ISO 10642) and 8 hex nuts M3 (ISO 4032; self-locking nuts ISO 10511 are 4.0 mm high and need M3x10).

Open points:
* After delivery: check the fit on the chassis plate (notch, holes) and with the body on the car: the plate shows 10 mm at the front and 4 mm at the sides, no gap at the corners. Countersinks on the bottom face of the splitter plate (7 holes): part of the order or to be made afterwards with a 90 degree countersink. The corners of the body are taken from the photo with approx. ±2 mm.
* Thickness of the mounting plate (2.0 mm chosen) and number of joints (5 and the 2 screws of the body posts).
* Height of the body on the posts: the posts stand 1.7 mm higher than in the former part.
* Droop of the front wheels (assumed 4 mm) and the needed length of the body posts.
