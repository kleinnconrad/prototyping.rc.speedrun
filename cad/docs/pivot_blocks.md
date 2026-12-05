# Pivot blocks

Part of the [CAD documentation](../readme.md).

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Pivot blocks of the speedrun chassis (own design, partly based on the T410R). The pivot blocks hold the hinge pins of the wishbones and are screwed to the chassis plate from below (countersunk screws M3).
* **Status:** $\color{green}\checkmark$ Verified with a 3D printed prototype of the owner (long and short block; bores 5.0 mm for the hinge pins, distances of the bores 44.6 and 41.4 mm confirmed). $\color{gold}\blacktriangle$ Measures qualified: caster block (owner, 2026-12-01; 6 degrees since 2026-12-02; derived from the short block, not printed yet). The dimensions are measurements of the owner, the distances of the mounting holes are taken from the hole pattern of the speedrun chassis plate, the lengths of the shoulders are estimates from photos.

![Pivot blocks: sections and top views](../../photos/cad_pivot_blocks_drawing.png)

**Dimensions of the pivot blocks**

| Dimension | Long block | Short block | Source |
|:---|:---|:---|:---|
| Quantity and position | 1: End B, outer (H01/H02) | 2: End B, inner (H07/H08), End A, inner (H26/H27); End A, outer (H32/H33): caster block (see below) | Owner, chassis plate |
| Total length | 53.4 mm | 50.2 mm | Owner (long block), derived (short block: 41.4 + 2 x 4.4) |
| Distance of the hinge pin bores | 44.6 mm | 41.4 mm | Owner, confirmed by the 3D printed prototype |
| Distance of the mounting holes | 31.82 mm | 29.12 mm | Chassis plate (short block: mean of 3 hole pairs; photo of the underside approx. 29.2 mm) |
| Width | 5.94 mm | 5.94 mm | Owner |
| Height at the lobes, at the shoulders, of the bar | 9.0 / 6.4 / 3.8 mm | Same | Owner |
| Length of the shoulders (from the end of the block) | 15.0 mm | 14.0 mm | Photo |
| Hinge pin bores | 5.0 mm, 4.7 mm deep (blind holes, wall of 1.24 mm at the bottom), open toward the bulkhead, axis 4.6 mm above the bottom face, lobes R4.4 | Same | Owner (diameter 5.0 mm after the 3D printed prototype, depth, side of the opening), derived from the measurements of the owner (axis, lobes) |
| Mounting holes | 2.5 mm (tap drill M3), through | Same | Assumption |

* The radius of the lobes follows from the long block: (53.4 - 44.6) / 2 = 4.4 mm. The axis of the bores lies at 9.0 - 4.4 = 4.6 mm above the bottom face.
* Edges (owner, 2026-11-23): chamfer 0.3 mm on each sharp outer edge, chamfers only (parameter `edge_chamfer`): per block 22 chamfers of 0.3 mm, 2 of 0.2 mm and 4 of 0.1 mm where the faces are narrow; no sharp edge left. The entries of the hinge pin bores and of the mounting holes are chamfered too.
* Not modelled: the inserts in the bores and the small tabs on top of the shoulders.

**Caster block (End A, outer)**

Owner (2026-12-02): the caster of 10 degrees comes 4 degrees from the C-hub (as the stock T410R C-hub) and 6 degrees from the front hinge pins (2026-12-01: 5 + 5 degrees). The original car gets caster from shims under the front pivot block.

| Feature | Model | Note |
|:---|:---|:---|
| Block | Short block with the bores of the hinge pins 4.12 mm higher: axis 8.72 mm above the bottom face (short block: 4.6 mm), lobes up to 13.12 mm; base, bar and shoulders as the short block | 4.12 mm = distance of the 2 front blocks (39.22 mm) x tan(6 degrees); parameter `caster_block` (with 5 degrees: 3.43 mm) |
| Effect | The front hinge pins rise toward End A by 6.0 degrees; the front corner (wishbones, C-hubs, knuckles, wheels) turns with them about the axis through the bores of the inner front block | The top of the kingpin tilts toward the middle of the car: caster 4 + 6 = 10 degrees |
| Why not shims | A shim under the short block (3.43 mm for 5 degrees) runs into the outer chamfer of the lower bulkhead (14.8 mm³; contact from approx. 2.0 mm) | The caster block keeps the bulkheads unchanged |
| Trim | The lobes are cut where they would touch the lower bulkhead at End A (clearance 0.6 mm, lower bulkhead shifted in 14 directions; with 0.5 mm the trim left 6 edges of 1 to 2 mm too narrow for a chamfer); remaining clearance 0.42 mm | Wall around the bores at least 0.5 mm on the side of the bulkhead (with 5 degrees approx. 0.75 mm; short block: 1.8 mm) |
| Edges | Chamfer 0.3 mm: 30 chamfers, one of 0.2 mm and 5 of 0.1 mm; no sharp edge left, 7 short edges below 0.6 mm at the trim | As the other blocks |
| Volume, material | 1.89 cm³; MJF 3D print in nylon PA12 recommended (drawing PB-C) | Not printed yet |

**Position and fit on the speedrun chassis**

Results of the checks of `generate_pivot_blocks.py`:

| Position | Block | Holes of the chassis plate | Offset of the mounting holes | Lower bulkhead | Upper bulkhead |
|:---|:---|:---|:---|:---|:---|
| End B, outer | Long | H01/H02 | 0.00 mm | Overlap 0.34 mm³ (before the edge chamfer of the block 0.82 mm³, 0.38 mm deep) | 9.18 mm clearance |
| End B, inner | Short | H07/H08 | 0.03 mm | 2.37 mm clearance | 8.67 mm clearance |
| End A, inner | Short | H26/H27 | 0.01 mm | 1.27 mm clearance | 8.67 mm clearance |
| End A, outer | Caster | H32/H33 | 0.02 mm | 0.42 mm clearance (5 degrees: 0.36 mm; short block before 2026-12-01: 0.95 mm) | 4.76 mm clearance |

* Orientation: the blind bores open toward the bulkhead. The blocks at End B, inner and End A, outer are turned by 180 degrees compared with the other two.
* The long block at End B lies closer to the bulkhead (16.5 mm from the centre of the bulkhead) than the short block at End A, outer (19.1 mm). Its shoulders (6.4 mm) reach into the outer chamfer of the lower bulkhead, which starts at 6.0 mm above the chassis plate at the side of the block that faces the bulkhead (|x| from 11.7 to 17.0 mm): 0.34 mm³ with the edge chamfer 0.3 mm of the block (before 0.82 mm³, 0.38 mm deep).
* The test prints of the lower bulkhead were made with the previous shape. The outer chamfers came with the new shape after the second test print, so this point is not checked on the car.

**Files of the pivot blocks**

All files are stored in the directory `/generic_parts/pivot_block`. They are generated with `generate_pivot_blocks.py` (see [scripts](scripts.md)).

| File | Format | Use |
|:---|:---|:---|
| `pivot_block_long_T410R.step`, `pivot_block_short_T410R.step`, `pivot_block_caster_T410R.step` | STEP (AP214) | Solid models in block coordinates: x along the block, y along the hinge pins, z = 0 bottom face |
| `pivot_block_long_T410R.stl`, `pivot_block_short_T410R.stl`, `pivot_block_caster_T410R.stl` | STL (binary) | Triangle meshes |
| `pivot_block_parameters.json` | JSON | All dimensions, each with its source and a note |

**Open points of the pivot blocks**

* Overlap at End B, outer: check on the car whether the long pivot block touches the outer chamfer of the lower bulkhead, or measure the height of the shoulders at the side of the block that faces the bulkhead. If they touch, the outer chamfer of the lower bulkhead can be raised at this place (outer shape; the inside of the bulkhead is not changed).
* Mounting holes: depth (through or blind) not measured.
* Caster block: test print; check the wall around the bores on the side of the bulkhead (0.5 to 0.75 mm over a small zone) with the inserts, and the clearance to the lower bulkhead (0.42 mm).
* Front wishbones on the tilted hinge pins: the edges of the end faces of the tube on the inner hinge pin touch the faces of the front pivot blocks (0.46 mm³ at the inner block). If they bind on the car, the tube can be shortened by approx. 0.4 mm (front wishbone, owner decision).
