# Wishbones

Part of the [CAD documentation](../readme.md).

* **Description:** Lower wishbones (suspension arms) of the speedrun chassis (own design, partly based on the T410R) with the inner hinge pins 3 x 42 mm. The manual (step 7 and parts list "Arms (F/R)") and the photos of the owner show two different arms: 2 front arms and 2 rear arms. There is no left or right arm (owner): each arm is used on both sides of its axle, flipped so that the shock plate on rail A faces the outer end of the car.
* **Status:** $\color{green}\checkmark$ Verified (front and rear wishbone, owner, after the change of the pin bores to Ø3.1 mm for the metal pins Ø3.0 mm; widened to Ø3.2 mm on 2026-11-20, see below); MJF prints manufactured, works well in the car (owner, 2026-12-04). Optical design of the window changed on 2026-11-20 (web with 3 lightening holes instead of the X ribs, interfaces unchanged): a test print of the new shape is open; inner hinge pins: purchased (owner, 2026-11-24), assembly only, no status. The front wishbone is 6.44 mm longer than measured (51.7 mm axis to axis): 4.44 mm for equal track front and rear with the kingpin of the C-hub 6.75 mm inside the outer hinge pin, then 2.0 mm more so that the front CVD drive shafts of the T410R fit (owner). The main dimensions are caliper measurements of the owner (measurement sheet). The positions of the shock plate and of the holes of the ball studs are estimates from the photos (see the measurement table below).

![Wishbones: plan views, views along the hinge pin and the letters of the measurements](../../photos/cad_wishbones_drawing.png)

**Design of the wishbones**

* Two inner lugs on the inner hinge pin between the pivot blocks, joined to one tube Ø7.2 mm of constant diameter over the whole length of 33.0 mm (owner, 2026-11-20; the original part has an open notch between the lugs up to the inner cross bar); a shoulder from each end of the tube to its side rail; two parallel side rails; a closed plate as high as the rails from the tube to the outer cross bar; two outer lugs at the ends of the side rails for the outer hinge pin.
* Optical design (owner, 2026-11-20, concept E of 5 concepts; the original part has X-shaped ribs in an open window): the plate from the tube to the outer cross bar is closed and as high as the rails (no step, the same look on both sides of the car: one arm per axle is mounted upside down), with lightening holes of the same size: front 3 holes Ø3.5 mm (pitch 4.75 mm, x = 12.15 to 21.65 mm), rear 4 holes Ø5.0 mm spread evenly between the tube and the outer cross bar (pitch 8.88 mm, x = 9.98 to 36.62 mm). No engraving. The lugs, bores, bosses, plates and the holes for the ball studs are unchanged; no ball stud reaches into the plate. Mass in PA12: front 6.3 g, rear 8.0 g (before 5.2 g and 5.5 g).
* Edge chamfers (owner, 2026-11-21): chamfer 0.3 x 45 degrees on each sharp outer edge of both arms, no radii in the inner corners (parameter `edge_chamfer`, script `edge_treatment.py`, see [edge treatment](running_gear.md)). The entries of the bore of the inner hinge pin are cut as countersinks of the same size (the kernel cannot chamfer them). Front arm: 95 chamfers (12 with 0.2 mm at narrow faces), no sharp edge left; rear arm: 88 chamfers (3 with 0.2 mm, 1 with 0.1 mm), 3 short edges of 0.72 mm left sharp where the droop bosses meet the rails. The interfaces (bores, lugs, plates, holes) are unchanged. Mass in PA12 with the chamfers: front 6.3 g, rear 7.9 g.
* Shape (owner, 2026-11-23, the same treatment as the C-hub and the rear hub carrier: no sharp 90 degree corners, function unchanged; parameter `blends`): blends between the end faces of the shock plate and the top and bottom faces of rail A (quarter ellipses, 2.0 mm along the arm by 1.5 mm above or below the rail; both arms, top and bottom, so both arms of an axle look the same); rear arm: radius 2.0 mm (seen from above) in the inner corners between the outer cross bar and the side rails at the opening for the hub carrier; front arm: outer corners of the thin loop beyond the outer lugs rounded R2.0 mm (seen from above). The inner corners of the front window stay as they are: the shock plate forms one corner and a hole of the sway ball stud lies 0.7 mm beside the other (a blend there left 15 edges without a chamfer). Bores, lugs, holes, droop bosses and rails are unchanged.
* Front arm: side rails 22.8 mm wide over the outer faces, open loop between the outer cross bar and the outer lugs (C-hub), a thin closed loop beyond the outer lugs.
* Rear arm: side rails 24.7 mm wide over the outer faces, 2 mm longer than the front arm, open U between the outer cross bar and the outer lugs (hub carrier).
* Above each shoulder a boss with a thread M4 for the droop screw M4 x 10 mm (one of the two is used, depending on the side of the car).
* On side rail A an octagonal plate that reaches above and below the rail, with holes M3 for the ball stud of the shock (set screw M3 x 8 mm with ball): front 3 holes (the middle hole added on 2026-11-20, owner), rear 3 holes; the damper uses the upper hole at the front and the middle hole at the rear (`damper_hole_z` of the running gear). On side rail B holes M3 for the ball stud of the sway bar drop link: front 3 holes, rear 1 hole. The holes go through, so that the ball stud can be set from the side that faces the shock tower.
* Bores of the inner lugs (inner hinge pin 3x42) and of the outer lugs (outer hinge pin 3x26): Ø3.2 mm. The metal pins are exactly Ø3.0 mm (owner); the bores are 0.2 mm wider, so the pins slide in without force and the arms turn freely (original part: outer lugs Ø4.3 mm, caliper value K). Owner (2026-11-20): with Ø3.1 mm the pins had to be pressed into an FDM print (small bores print undersize). The wishbones are made as MJF 3D prints (nylon PA12, technical drawings); if a bore is tight, it is reamed with a drill Ø3.1 to Ø3.2 mm instead of pressing the pin in.
* Between the outer lugs, the side rails end 0.3 mm before the lug of the C-hub (front) or of the hub carrier (rear), which sits on the outer hinge pin between the outer lugs (see [running gear](running_gear.md)).
* Not modelled: radii other than the blends above, draft angles, the pivot balls at the ends of the hinge pins, the ball studs and the droop screws. The outer hinge pins are part of the running gear.

**Position and checks of the wishbones**

* The inner hinge pins run through the axes of the bores of the pivot blocks, 4.6 mm above the top face of the chassis plate (6.6 mm above its bottom face). Each arm is centred between the faces of its two pivot blocks.
* End A (front arms): both pivot blocks are short blocks; the hinge pins are parallel to the axis of the car at x = ±20.7 mm.
* End B (rear arms): the outer pivot block is the long block (bores at x = ±22.3 mm), the inner block is a short block (±20.7 mm). The hinge pins are turned by 2.33 degrees to the axis of the car; the outer ends of the arms point toward the middle of the car (toe-in of the rear wheels, `spec_cartent410r.yaml`: 2.5 degrees with the rear toe blocks).
* The model is horizontal: inner and outer hinge pin at the same height. The ride height and the travel of the suspension are not modelled.

Results of `generate_wishbones.py`:

| Check | Result |
|:---|:---|
| Solids | Front arm 60.0 x 33.0 x 13.2 mm, rear arm 57.9 x 33.0 x 13.2 mm: one valid solid each |
| Arms and lower bulkhead | End A: 5.19 mm³ overlap per arm with the front hinge pins tilted by 6 degrees (2026-12-02; 5.06 mm³ with 5 degrees, 4.47 mm³ with horizontal pins, and 2.16 mm³ before the notch between the inner lugs was closed): the tube on the inner hinge pin (7.2 mm) reaches 0.14 mm into the side face of the lower bulkhead (x = 17.24 mm, hinge pin at x = 20.7 mm); see open point below. End B: 0 mm³, 0.30 mm clearance |
| Inner lugs and pivot blocks | End A: the front hinge pins are tilted by 6 degrees (caster block): the edges of the end faces of the tube touch the faces of the blocks, 0.79 mm³ at the inner block and 0.0004 mm³ at the caster block (gap 0.14 mm on each side, the edges move by 0.38 mm; with 5 degrees 0.46 mm³ and 0.001 mm³, with horizontal pins 0 mm³). End B: 0 mm³, 0.10 mm on each side (the arm is turned by 2.33 degrees to the faces of the blocks) |
| Arms and chassis plate | 0 mm³ overlap; the octagonal plates reach below the top face of the chassis plate, but lie beside its outline |
| Hinge pins in the bores of the pivot blocks | Play of the ends to the bottoms of the bores: 0.34 mm at End A, 0.45 mm at End B (pin 42 mm) |
| Assembly | See [assembly file](assembly.md#assembly-file) |

**Measurements for the wishbones**

The letters are shown in the drawing and in the measurement sheet `parts/parts_measurement_sheet.pdf` (A4, 4 pages: drawings of both arms with dimension lines, a table with empty fields for the measured values, and the bearing seat of the motor mount). x: distance from the axis of the inner hinge pin toward the wheel; y: distance from the middle of the arm; z: height above the axis of the inner hinge pin. Current values in the model:

| Letter | Measurement | Front arm | Rear arm | Source |
|:---|:---|---:|---:|:---|
| A | Length along the inner hinge pin over the outer faces of the inner lugs | 33.0 | 33.0 | Caliper |
| B | Length of one inner lug along the hinge pin | 10.3 | 10.3 | Caliper |
| C | Outer diameter of the inner lugs | 7.2 | 7.2 | Caliper |
| D | Height of the side rails and of the cross bars | 6.0 | 6.0 | Caliper |
| E | Width over the outer faces of the side rails | 22.8 | 24.7 | Caliper |
| F | Width of one side rail | 5.2 | 5.0 | Caliper |
| G | Inner hinge pin to the inner cross bar at the end of the notch (start) | 5.6 | 14.0 | Caliper |
| H | Droop screw bosses: distance of the axis from the axis of the inner hinge pin | 7.3 | 7.0 | Caliper |
| I | Droop screw bosses: distance of the axis from the middle of the arm | 9.8 | 10.0 | Caliper |
| J | Inner hinge pin to outer hinge pin, axis to axis: end to end over the lugs (second measurement of the owner: front 52.46 mm without the loop, rear 61.5 mm) minus 2 x 3.6 mm = 45.26 and 54.3 mm. The front arm is prolonged by 4.44 mm (owner: equal track with the kingpin 6.75 mm inside the outer hinge pin) and by 2.0 mm more (owner: front CVD drive shafts of the T410R). First measurement (outer edges of the bores minus 4.3 mm: 48.7 and 50.7 mm) was wrong | 51.7 | 54.3 | Caliper, owner |
| K | Bore of the outer lugs of the original part (the model: Ø3.2 for the pins Ø3.0, owner) | 4.3 | 4.3 | Caliper |
| L | Outer diameter of the outer lugs | 7.2 | 7.2 | Caliper |
| M | Length of one outer lug along the outer hinge pin | 5.8 | 5.5 | Caliper |
| N | Height of the outer hinge pin above the inner hinge pin | 0 | 0 | Assumption |
| O | Gap between the outer lugs | 13.3 | 15.6 | Caliper |
| P | Inner hinge pin to the outer cross bar (start) | 24.2 | 43.0 | Caliper |
| Q | Octagonal plate of the shock ball stud: height, width (position from the photos) | 13.2, 7.3 | 13.2, 7.3 | Caliper, photo |
| R | Holes of the shock ball stud (x, z) | (30.85, 3.3), (30.85, -3.3) | (40.85, 3.3), (40.85, 0), (40.85, -3.3) | Photo |
| S | Holes of the sway bar ball stud (x, z) | (20.0, 0), (24.2, 0), (28.4, 0) | (24.9, 0) | Photo |
| T | Outer pin axis to the outer edge of the loop beyond the outer lugs | 7.7 | - | Caliper |

* J: the caliper value over the outer edges of the two bores minus 4.3 mm (both bores taken as 4.3 mm). If the bore of the inner lugs is 3.0 mm (hinge pin 3 x 42 mm), J is 0.65 mm longer.
* Open point: with the measured inner lugs (7.2 mm), the front arms reach 0.14 mm into the side faces of the lower bulkhead at End A; since the notch between the lugs is closed (tube of constant diameter, owner), over the whole length of the tube. To be checked on the car. If they touch, the side faces of the lower bulkhead can be narrowed at the inner lugs (outer shape; the inside of the bulkhead is not changed).
* The shock plate is assumed symmetric to the axis of the inner hinge pin (13.2 mm high).

**Files of the wishbones**

All files are stored in the directory `/generic_parts/wishbone`. They are generated with `generate_wishbones.py` from `wishbone_parameters.json` (see [scripts](scripts.md)). Part coordinates: x from the axis of the inner hinge pin toward the wheel, y along the hinge pin (y = 0 middle of the arm), z = 0 axis of the inner hinge pin.

| File | Format | Content |
|:---|:---|:---|
| `wishbone_front_T410R.step`, `wishbone_rear_T410R.step` | STEP (AP214) | Solid models of the front arm and the rear arm |
| `wishbone_front_T410R.stl`, `wishbone_rear_T410R.stl` | STL (binary) | Triangle meshes |
| `wishbone_parameters.json` | JSON | All dimensions, each with its source, the letter of the measurement and a note |
