# Parts of the speedrun chassis

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Speedrun parts](#speedrun-parts)
* [Generic parts](#generic-parts)
* [Purchased parts](#purchased-parts)
* [Further own parts](#further-own-parts)

The parts are listed in three tables: the speedrun parts, the generic parts (own design, manufactured or potentially manufactured) and the purchased parts.

## Speedrun parts
Parts designed for the speedrun chassis.

| Part | Quantity | Directory | Status | Order | Material | Mass |
|:---|---:|:---|:---|:---|:---|---:|
| [Speedrun chassis plate (wide) with longer motor window](chassis_plate.md) | 1 | `/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10` | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | CNC part (aluminium 6082) | Aluminium 6082 or carbon | 217 g (6082), 128 g (carbon) |
| [Lower bulkhead](bulkhead_lower.md) | 2 | `/speedrun_parts/bulkhead` | $\color{green}\checkmark$ Verified; MJF print fits in the test car (2026-12-01); sway bar tabs 2 mm further toward the outer end after the verification (owner, 2026-11-27); manufactured, works well in the car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | Nylon PA12 (MJF 3D print) | 2 x 12 g |
| [Upper bulkhead](bulkhead_upper.md) | 2 | `/speedrun_parts/bulkhead` | $\color{green}\checkmark$ Verified; MJF print fits in the test car (2026-12-01); manufactured, works well in the car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | Nylon PA12 (MJF 3D print) | 2 x 21 g |
| [Speedrun top brace](top_brace.md) | 1 | `/speedrun_parts/chassis/top_brace_speedrun` | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | Carbon plate (2D milling) | Carbon or 7075 | 14 g (carbon), 25 g (7075) |
| [Speedrun front shock tower](shock_towers.md) | 1 | `/speedrun_parts/shock_tower` | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | Carbon plate (2D milling) | Carbon or 7075 | 4.4 g (carbon), 7.7 g (7075) |
| [Speedrun rear shock tower](shock_towers.md) | 1 | `/speedrun_parts/shock_tower` | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | Carbon plate (2D milling) | Carbon or 7075 | 7.7 g (carbon), 13.5 g (7075) |
| [Speedrun front splitter plate](front_splitter.md) | 1 | `/speedrun_parts/front_splitter` | $\color{green}\checkmark$ Verified (owner, 2026-12-04: the hole positions are taken from the verified former design); ordered as carbon plate 2.0 mm (owner, 2026-12-04), not tested yet | Carbon plate (2D milling) | Carbon | 43 g |
| [Mounting plate of the speedrun front splitter](front_splitter.md) | 1 | `/speedrun_parts/front_splitter` | $\color{green}\checkmark$ Verified (owner, 2026-12-04: the hole positions are taken from the verified former design); ordered as carbon plate 2.0 mm (owner, 2026-12-04), not tested yet | Carbon plate (2D milling) | Carbon | 10 g |
| [Speedrun battery tray (LiPo Absima GreenHorn 3S 5000 hardcase)](battery_tray.md) | 1 | `/speedrun_parts/battery_tray` | $\color{green}\checkmark$ Verified (owner); manufactured, works well in the car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | Nylon PA12 (MJF 3D print) | 24 g |
| [Centre shaft support](shaft_support.md) with its split sleeve (2 countersunk screws M3x12 on H16 and H20; ball bearing 6700ZZ 10 x 15 x 4 in an O-ring 15 x 1 at mid-span of the centre driveshaft) | 1 | `/speedrun_parts/shaft_support` | $\color{green}\checkmark$ Verified; FDM print (PETG) of the owner with O-rings and shrink tube on the shaft instead of the split sleeve, works well in the car at full throttle (owner, 2026-12-14) | MJF 3D print (nylon PA12) | Nylon PA12 (MJF 3D print) | 7.8 g (7.77 cm³) |
| **Total** | | | | | Chassis plate 6082, bulkheads, battery tray and centre shaft support PA12, top brace, shock towers and front splitter carbon | **393 g** |

## Generic parts
Own design of the owner, partly based on the T410R; parts that are manufactured or may be manufactured (3D print, CNC). Not in the mass total.

| Part | Quantity | Directory | Status |
|:---|---:|:---|:---|
| [Pivot blocks of the wishbones](pivot_blocks.md) (long and short block) | 3 | `/generic_parts/pivot_block` | $\color{green}\checkmark$ Verified |
| [Caster pivot block](pivot_blocks.md) (End A, outer; hinge pin bores 4.12 mm higher for 6 degrees caster) | 1 | `/generic_parts/pivot_block` | $\color{gold}\blacktriangle$ Measures qualified: new (owner, 2026-12-01; 6 degrees since 2026-12-02), derived from the short block, not printed yet |
| [Centre driveshaft with fixed metal pins](drive_line.md) | 1 | `/generic_parts/driveshaft` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification |
| [Rear pinion shaft with pinion 17T, spur gear 72T, bearings and retaining pin](drive_line.md) | 1 | `/generic_parts/rear_drive` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification |
| [Front pinion shaft with pinion 17T, bearings and retaining pin](drive_line.md) | 1 | `/generic_parts/front_drive` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification |
| [Motor mount with cap](drive_line.md) | 1 | `/generic_parts/motor_mount` | $\color{green}\checkmark$ Verified (test print; technically good; cosmetic changes after the print: round upper inner corner (R9), edge chamfers 0.3 mm on the motor mount; cooling fins toward End B (owner, 2026-12-21; not test printed)) |
| [Differential (End B) with ring gear 42T, inner gears and bearings](differentials.md) | 1 | `/generic_parts/diff` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification |
| [Spool (End A) with ring gear 42T and bearings](differentials.md) | 1 | `/generic_parts/diff` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification |
| [Front wishbones](wishbones.md) | 2 | `/generic_parts/wishbone` | $\color{green}\checkmark$ Verified (edge chamfers 0.3 mm and the blends of 2026-11-23 added after the print); manufactured, works well in the car (owner, 2026-12-04) |
| [Rear wishbones](wishbones.md) | 2 | `/generic_parts/wishbone` | $\color{green}\checkmark$ Verified (edge chamfers 0.3 mm and the blends of 2026-11-23 added after the print); manufactured, works well in the car (owner, 2026-12-04) |
| [Front C-hubs with 4 degrees caster (right and left part)](running_gear.md) | 2 | `/generic_parts/front_corner` | $\color{green}\checkmark$ Verified (owner, 2026-12-02): caster 4 degrees in the C-hub as the stock T410R C-hub, the other 6 degrees from the caster pivot block. Manufactured, works well in the car (owner, 2026-12-04). History: the version with 10 degrees caster was verified (3D print of the owner, fit checked) and tested as MJF print (nylon PA12) in the test car, where the front wishbones rubbed on the rims; 2026-12-01: 5 + 5 degrees. Kingpin bores 4.9 mm with brass guide sleeves 4.8 mm and washers M3 (owner) |
| [Front steering knuckles](running_gear.md) | 2 | `/generic_parts/front_corner` | $\color{green}\checkmark$ Verified (3D print of the owner); MJF test print (nylon PA12) fits in the test car (owner, 2026-12-01), but is not stable enough: the steering arm broke off the bearing tube (owner, 2026-12-04). Changed after the test: bearing seats 10.4 mm (before 10.0 mm), bearing tube 0.5 mm shorter at the outer end. Metal print (sintering) recommended |
| [Rear hub carriers](running_gear.md) | 2 | `/generic_parts/rear_corner` | $\color{green}\checkmark$ Verified (3D print of the owner, fit checked); MJF test print (nylon PA12) in the test car; after the test bearing tube 2 mm lower and upper part 2 mm higher (owner, 2026-12-01: the rear wishbone touched the rim); the changed version is manufactured, works well in the car (owner, 2026-12-04) |
| [Axles with joint cup, hex hubs 12 mm](running_gear.md) | 4 + 4 | `/generic_parts/front_corner`, `/generic_parts/rear_corner` | $\color{red}\times$ Completely unqualified |
| [Bellcranks (symmetric, the same part on both sides)](running_gear.md) | 2 | `/generic_parts/steering` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification; technical drawing |
| [Servo mount: top plate, fixed post, floating post; position of the servo and the horn](running_gear.md) | 1 set | `/generic_parts/servo_mount` | $\color{green}\checkmark$ Verified (owner); the holes for the servo ears (positions assumed) are to be checked against the servo before printing; technical drawings |
| [Steering bridge (beam with 2 towers on brass guide sleeves and washers M3)](running_gear.md) | 1 | `/generic_parts/steering` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification; technical drawing |
| [Steering posts (height 20.3 mm, shoulder for the bellcrank bearings)](running_gear.md) | 2 | `/generic_parts/steering` | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification; technical drawing |

## Purchased parts
Parts that are purchased, not manufactured (owner, 2026-11-24). The assembly contains simplified models of them for the checks and the pictures; they have no part files and no status. Not in the mass total.

| Part | Quantity | Model generated with |
|:---|---:|:---|
| [Cup joints of the centre driveshaft](drive_line.md) | 2 | `generate_driveshaft.py` |
| [Diff outdrives](drive_line.md) | 4 | `generate_driveshaft.py` |
| [Inner hinge pins of the wishbones (3x42)](wishbones.md) | 4 | `generate_wishbones.py` |
| [Camber links: turnbuckle M3x37 with rod ends and ball studs](running_gear.md) | 4 | `generate_camber_links.py` |
| [CVD drive shafts](running_gear.md) | 4 | `generate_running_gear.py` |
| [Steering: steering links, servo link, servo horn](running_gear.md) | 1 set | `generate_running_gear.py` |
| [Sway bars with holders, ball ends and drop links](running_gear.md) | 2 | `generate_running_gear.py` |
| [Dampers (standard 1:10 on-road)](running_gear.md) | 4 | `generate_running_gear.py` |

Status: $\color{green}\checkmark$ verified (test print or on the car), $\color{gold}\blacktriangle$ measures qualified, no 3D print verification, $\color{red}\times$ completely unqualified. Purchased parts (assembly only, no part files) have no status. The parts marked red are first designs: they still need a lot of refinement (dimensions, strength, fit and function on the car) and are not ready for manufacturing.

* Test car (owner, 2026-11-24): the bulkheads, the shock towers, the C-hubs, the steering knuckles and the rear hub carriers are installed in a test car first. The chassis plate, the top brace and the front splitter go directly into the speedrun car. The C-hubs, the knuckles and the hub carriers are ordered as MJF 3D prints (nylon PA12) as test parts; their technical drawings give nylon PA12 (MJF) with the MJF process tolerance; the final material is defined after the test. The battery tray is ordered as MJF 3D print (nylon PA12). Fit of the MJF parts in the test car and the recommendation for the manufacturing (owner, 2026-12-01): see [test car and manufacturing](manufacturing.md).
* The masses are calculated from the volumes of the solid models (6082: 2.70 g/cm³, 7075: 2.81 g/cm³, carbon: 1.6 g/cm³, nylon PA12 (MJF): 1.01 g/cm³). Screws, bearings and the other parts of the car are not included.
* Further parts of the centre shaft support: the ball bearing 6700ZZ 10 x 15 x 4 (1, installed, owner 2026-12-14) and the split sleeve (print of 2 halves in PA12, ordered with the support; not used in the car, where O-rings with shrink tube fill the gap between the shaft and the bearing) are models in the assembly (no material, not in the mass total); O-ring 15 x 1 (1), O-rings 7 x 1.5 (2) and countersunk screws M3x12 (2) are not modelled. Details: [centre shaft support](shaft_support.md).
* The bulkheads are the same parts at both ends. At End A, they are rotated by 180 degrees, so that both pinions point to the middle of the car.
* The end of the top brace with the obround is at End B (motor window, spur gear). End A is assumed to be the front (see [open points of the lower bulkhead](bulkhead_lower.md#open-points-of-the-lower-bulkhead)).

## Further own parts
The drive line, the pivot blocks, the wishbones and the running gear are the owner's own design. Some of them are based on parts of the Carten T410R (for example the interfaces: bearings, gears, screws), others deviate strongly from them (for example the C-hubs and the steering knuckles). The assembly of the speedrun chassis contains them, so that the space around the speedrun parts and the function of the build can be checked. The camber links are purchased parts; the assembly contains a simplified model of them (generated with `generate_camber_links.py`, no part files). The cup joints of the centre driveshaft, the diff outdrives, the inner hinge pins of the wishbones, the CVD drive shafts, the steering links, the servo link and the servo horn, the sway bars and the dampers are purchased as well (owner, 2026-11-24): in the assembly only, no part files. Status: $\color{green}\checkmark$ verified (test print or on the car), $\color{gold}\blacktriangle$ measures qualified, no 3D print verification, $\color{red}\times$ completely unqualified. Purchased parts (assembly only, no part files) have no status.
