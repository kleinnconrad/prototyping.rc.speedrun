# Assembly of the speedrun chassis

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Assembly pictures](#assembly-pictures)
* [Assembly file](#assembly-file)

The speedrun chassis combines the parts that are designed in this project for speeds over 130 km/h; the assembly completes them with the further own parts (drive line, wishbones, running gear). The parts share their interfaces: the bulkheads are mounted on the hole patterns of the chassis plate, the top brace on the contact faces of both upper bulkheads, the shock towers on the shock tower walls of the upper bulkheads (front tower at End A, rear tower at End B), the front splitter on the holes H34 to H36 at the front end of the chassis plate (End A).

## Assembly pictures
![Speedrun chassis: complete build with the drive line, the wishbones and the running gear](../../photos/cad_speedrun_chassis_assembly.png)

The pictures are rendered (Cycles) by the script `render_speedrun_assembly.py` (see [scripts](scripts.md)). They replace the former assembly picture drawn with matplotlib (owner, 2026-12-05). They are illustrations, not a source of data:
* The battery and the straps are not shown (owner, 2026-11-23: only the battery tray is part of the chassis), and the output shaft of the servo is drawn 7 mm lower than in the model (owner: in reality nearer the bottom of the servo). The assembly STEP file contains the battery and the straps for the checks and the servo with the caliper value S3 (15 mm above the chassis plate).
* The 4 wheels (tyres 64 x 26 mm, rims, wheel nuts) are simple bodies for the picture only. They are not part of the assembly STEP file, the checks and the masses.
* The car stands on its tyres with the axle heights of the model.
* The chassis plate is drawn in aluminium, the top brace, the shock towers and the 2 plates of the front splitter in carbon. The top plate of the servo mount is drawn in carbon as well (owner, 2026-12-05).
* The bulkheads, the wishbones, the C-hubs, the knuckles, the hub carriers, the steering parts (with the steering bridge; owner, 2026-12-05), the posts of the servo mount, the pivot blocks and the motor mount are drawn in aluminium. This is the look of the picture only; the materials of the parts are listed in the [parts lists](parts.md) (the bulkheads of the car are MJF prints from nylon PA12).

Further views of the same parts (the view without the wheels: [`photos/cad_speedrun_chassis_assembly_no_tyres.png`](../../photos/cad_speedrun_chassis_assembly_no_tyres.png)):
* Side view (parallel projection): End B on the left, End A on the right.

![Speedrun chassis: side view of the assembly](../../photos/cad_speedrun_chassis_assembly_side.png)

* Top view (parallel projection): End A at the top, End B (motor mount, spur gear) at the bottom.

<img src="../../photos/cad_speedrun_chassis_assembly_top.png" alt="Speedrun chassis: top view of the assembly" width="50%">

* End A (front) from the outer end: shock tower, C-hubs with knuckles, dampers, sway bar. The wheels, the front splitter and the body posts are not shown.

![Speedrun chassis: End A from the outer end](../../photos/cad_speedrun_chassis_assembly_end_a.png)

* End B (rear) from the outer end: shock tower, hub carriers, dampers, sway bar. The wheels are not shown.

![Speedrun chassis: End B from the outer end](../../photos/cad_speedrun_chassis_assembly_end_b.png)

* Drive line at End B from the middle of the car: spur gear, motor mount with cap, cup joint. The wheels, the top brace and the shock towers are not shown.

![Speedrun chassis: drive line at End B](../../photos/cad_speedrun_chassis_assembly_drive_line.png)

## Assembly file
* `assembly/speedrun_chassis_T410R.step`: assembly of the 12 parts of the speedrun chassis (with the 2 plates of the front splitter, the battery tray and the centre shaft support), the battery with its 2 straps (for the checks; not in the assembly picture, owner: only the battery tray is part of the chassis) and 185 further parts (the ball bearing and the split sleeve of the centre shaft support, the screws with the nuts of the front splitter, pivot blocks, wishbones with hinge pins, camber links, centre driveshaft with cup joints, front and rear drive line with pinions, bearings and retaining pins, spur gear, motor mount with cap, the differential with its inner parts and the spool, 4 diff outdrives, and the running gear: C-hubs, knuckles with guide sleeves, kingpin washers and kingpin screws, hub carriers, axles, hex hubs, CVD drive shafts, steering, servo with the floating servo mount, dampers, sway bars with drop links; the 2 front body posts) in the coordinate system of the chassis plate (STEP AP214, one solid per part; the 3 shims behind each side gear are one solid).
* The further own parts are not in the mass total (see [further own parts](parts.md#further-own-parts)).
* The interference check of all pairs of the 199 parts gives 0 mm³, except:
  * 0.34 mm³ between the lower bulkhead at End B and the long pivot block (0.82 mm³ before the edge chamfer of the block) (see [pivot blocks](pivot_blocks.md));
  * 5.19 mm³ between the lower bulkhead at End A and each front wishbone: the tube on the inner hinge pin reaches into the side face (5.06 mm³ with the front hinge pins tilted by 5 degrees, 4.47 mm³ before they were tilted, see [wishbones](wishbones.md));
  * 0.79 mm³ between each front wishbone and the inner front pivot block, 0.0004 mm³ with the caster block: with the hinge pins tilted by 6 degrees, the edges of the end faces of the tube on the inner hinge pin reach the faces of the pivot blocks (gap 0.14 mm, the edges move by 0.38 mm; with 5 degrees 0.46 mm³ and 0.001 mm³; as on the original car with caster shims).
* The assembly file is generated with the script `generate_speedrun_assembly.py` and the assembly picture with the script `render_speedrun_assembly.py` (see [scripts](scripts.md)) from the files of the parts.
* Assembly drawing `assembly/speedrun_chassis_T410R_technical_drawing.pdf` (one sheet A3, 1:2, first angle projection, shown in [`assembly/readme.md`](../assembly/readme.md)): side view, top view and view from End A, projected from the assembly file with the parts of the assembly picture (without the battery and the velcro straps, servo output shaft, horn and servo link 7 mm lower, `picture_parts` of `generate_speedrun_assembly.py`), with the main dimensions read from the model: overall length 421.1 mm (overhang 122.8 mm front, 40.8 mm rear; 421.4 mm and 123.0 mm before the new outer form of the front splitter, 2026-12-04; 419.4 mm and 38.8 mm before the sway bar tabs were moved), overall width 203.5 mm (front splitter plate), width of the chassis plate 200.0 mm, height 61.6 mm (rear shock tower), wheelbase 257.5 mm, track 177.7 mm front and 173.7 mm rear, axle heights 23.9 mm front and 19.7 mm rear, ride height 8.1 mm front and 12.3 mm rear (tyres Ø64 mm as phantom lines, not modelled; with 5 + 5 degrees caster: wheelbase 257.6 mm, front 23.6 mm and 8.4 mm; before the changes of 2026-12-01: wheelbase 257.5 mm, front 22.0 mm and 10.0 mm, rear 21.7 mm and 10.3 mm), front splitter plate 203.5 mm wide, front kingpin axes 131.3 mm apart, caster 10.0 degrees, rear toe-in 2.3 degrees on each side. Generated with the script `generate_assembly_drawing.py` after the assembly.
* The assembly pictures (overall view, side view, top view and 3 close-ups) are described in [assembly pictures](#assembly-pictures).
