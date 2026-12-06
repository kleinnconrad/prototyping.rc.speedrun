# Centre shaft support

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Purpose of the centre shaft support](#purpose-of-the-centre-shaft-support)
* [Design of the centre shaft support](#design-of-the-centre-shaft-support)
* [Purchased parts and assembly](#purchased-parts-and-assembly)
* [Checks of the centre shaft support](#checks-of-the-centre-shaft-support)
* [Files and open points of the centre shaft support](#files-and-open-points-of-the-centre-shaft-support)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Support of the [centre driveshaft](drive_line.md) with one ball bearing at mid-span. Bridge on the top face of the speedrun chassis plate, fixed with 2 countersunk screws M3x8 from below through H16 and H20 (owner: both holes are free). MJF 3D print in nylon PA12.
* **Status:** $\color{gold}\blacktriangle$ New design (2026-12-06), reworked on the same day for the pin length of 10 mm (owner). The hole positions and the shaft axis are taken from verified parts (chassis plate, lower bulkhead). No test print, not tested in the car.

## Purpose of the centre shaft support
* The owner reports vibration and oscillation of the centre driveshaft under strong acceleration and at high speed.
* The shaft is a rod of 6.0 mm with 168.0 mm between its pins. As a solid aluminium rod on two joints, its first bending critical speed is approx. 25,300 rpm. The shaft speed at 130 km/h is approx. 26,600 rpm (`spec_driveshaft_and_joints.yaml`). The shaft therefore runs in the range of its bending resonance.
* A steel shaft of the same size does not change this: steel and aluminium have nearly the same ratio of modulus of elasticity to density.
* A bearing at mid-span shortens the free length. The critical speed then depends on the radial stiffness of the support (calculated by `generate_shaft_support.py`, beam model with a spring at the bearing and a rotating mass of 2.5 g at the bearing: sleeve, inner ring, heat-shrink tube; estimate):

| Support | Critical speed | Ratio to the shaft speed at 130 km/h |
|:---|---:|---:|
| None | 25,300 rpm | 0.95 |
| 50 N/mm | 31,200 rpm | 1.17 |
| 100 N/mm | 38,400 rpm | 1.44 |
| 300 N/mm | 58,200 rpm | 2.19 |
| 1000 N/mm | 94,700 rpm | 3.56 |
| Rigid | 101,300 rpm | 3.81 |

* For comparison: the bending stiffness of the shaft itself at mid-span is approx. 44 N/mm.
* The model neglects the necks at the ball ends and the play of the shaft in the cup joints. The stiffness of the printed support and of the O-ring seat is not calculated (see [open points](#files-and-open-points-of-the-centre-shaft-support)).

## Design of the centre shaft support
![Centre shaft support: support alone, support in the car between the battery and the servo mount, section across the car at the bearing](../../photos/cad_shaft_support_drawing.png)

| Item | Model | Source |
|:---|:---|:---|
| Fixing | 2 countersunk screws M3x8 from below through the countersinks of H16 (x = -4.46, y = 142.83 mm) and H20 (x = -4.50, y = 183.05 mm) into blind holes Ø2.5 x 8.5 mm (tapped M3; 6.0 mm of the screw in the hole) | Owner (holes), chassis plate |
| Bearing axis | x = 0, 19.2 mm above the bottom face of the chassis plate (axis of the centre driveshaft), at y = 162.94 mm (middle between H16 and H20, 0.47 mm from mid-span of the shaft) | Lower bulkhead, drive line |
| Bearing | 6701ZZ, 12 x 18 x 4 mm. The bore of 12.0 mm passes over the fixed pin of the shaft (2.0 x 10 mm: 10.20 mm over the corners). A bore of 8 or 10 mm does not | Owner (pin length), standard |
| Bar | On the chassis plate beside the shaft, x = -8.5 to -1.0 mm, 48.2 mm long, 9.5 mm high. Its top is 1.7 mm below the seat of the sleeve, which turns with the shaft | Design |
| Upright | 6.0 mm long (along the shaft), 22.5 mm wide: round top (radius 11.5 mm) and a flat face at x = -11.0 mm toward the battery (1.0 mm clearance). Top 30.7 mm above the bottom face of the chassis plate (3.9 mm below the top brace). Its foot stands on the chassis plate on both sides of the shaft | Design |
| Bearing seat | Bore Ø18.2 mm (0.1 mm radial clearance to the bearing) with a groove Ø19.7 x 1.4 mm for the O-ring 18 x 1 mm, chamfers 0.5 mm at both ends | Design |
| Fins | 2 fins of 2.0 mm from the upright (16.0 mm above the bottom face of the chassis plate) to the ends of the bar, on the left of the shaft. They stiffen the bar between the screws | Design |
| Relief at H20 | The ear of the battery tray at the front strap reaches to x = -6.5 mm (4.0 mm high). The bar is cut back to x = -6.2 mm over a height of 4.3 mm. The wall beside the tap drill hole is 0.45 mm at its thinnest point over this height; above it the wall is 2.75 mm | Battery tray |
| Split sleeve | 12 x 6 x 12 mm in 2 halves (cut of 0.4 mm), between the shaft and the bore of the bearing. Seat of the bearing Ø12 x 5.0 mm in the middle, both ends reduced to Ø9 x 3.5 mm for the heat-shrink tube. MJF 3D print in nylon PA12 | Design |
| Edges | Chamfer 0.3 mm on each sharp outer edge, as the other printed parts. The bottom face and the bearing seat stay as modelled | Design |
| Mass | 4.8 g (4.73 cm³, PA12 1.01 g/cm³) | Model |

* **Bearing in an O-ring:** the O-ring centres the bearing, damps and compensates the tolerance of the print. The bore limits the radial movement of the bearing to 0.1 mm. The bearing can slide along the shaft axis in the O-ring, so the axial play of the shaft (1.78 mm in the model) is kept.
* **Height error:** the ball ends of the shaft have a radial clearance in the cup joints (0.665 mm in the model). A height error of the support of a few tenths of a millimetre does not bend the shaft.
* **Material:** nylon PA12 (MJF) is sufficient for the load. The forces at the bearing are small (order of magnitude: the shaft stiffness of 44 N/mm times the deflection). The limit is the stiffness, not the strength; the bar, the fins and the foot of the upright are designed for it. Temperature: the heat deflection temperature of HP PA12 is approx. 95 °C at 1.82 MPa and approx. 175 °C at 0.45 MPa (data sheet of the manufacturer). Heat sources near the support: the friction of the bearing and the motor. The motor is not modelled; its distance to the support (approx. 10 mm to the bar) is not checked.
* **Manufacturing:** MJF 3D print, bottom face down. [Technical drawing](../speedrun_parts/shaft_support/readme.md).

## Purchased parts and assembly
| Part | Quantity | Note |
|:---|---:|:---|
| Ball bearing 6701ZZ (also sold as 6701-2Z or 61701-2Z), 12 x 18 x 4 mm, metal shields on both sides | 1 | Limiting speed: see the open points |
| O-ring 18 x 1 mm (NBR 70) | 1 | In the groove of the upright |
| Split sleeve, print of `shaft_support_sleeve_half` | 2 halves | Ordered with the support |
| Heat-shrink tube with a shrink ratio of 3:1, 12 mm supplied and 4 mm shrunk, pieces of approx. 8 mm | 2 | Over the reduced ends of the sleeve (Ø9 mm) and the shaft beside them. The supplied diameter of 12 mm passes over the pin; a tube with a ratio of 2:1 and this diameter does not shrink to the shaft of 6 mm |
| Countersunk screw M3x8 | 2 | From below through H16 and H20 |

* The pins of the shaft are fixed and 10 mm long (owner). The bearing therefore has a bore of 12.0 mm and is pushed over a pin. The gap to the shaft (6.0 mm, 3.0 mm per side) is filled by the split sleeve.
* Not suitable as a filler between the shaft and the bearing: heat-shrink tubing alone (3.0 mm per side require several layers, the roundness is not controlled), O-rings (a second elastic layer in series with the O-ring of the upright, no axial hold in the bore of 4 mm) and adhesive tapes (wound tape has a step at its start and its end and is therefore eccentric; foam and fabric tapes are soft and their adhesive creeps when warm).
* Order of the assembly:
  1. Tap the 2 blind holes M3. Put the O-ring into the groove of the upright and push the bearing into the O-ring.
  2. Take the shaft out of the car. Push the support with the bearing over one end of the shaft to mid-span.
  3. Lay the 2 halves of the sleeve on the shaft beside the bearing and push them into the bearing until the bearing sits on the middle of the sleeve. Fix the bearing on the sleeve with a retaining compound if it has play.
  4. Push a piece of heat-shrink tube over each end of the shaft to the sleeve and shrink it over the reduced end of the sleeve and the shaft beside it. The tube holds the halves; its edge lies against the inner ring and keeps the bearing on its seat. Keep the hot air away from the upright and the O-ring.
  5. Install the shaft and fix the support with the 2 screws from below. Do not overtighten the screws (thread in PA12). Check the screws after the first runs.

## Checks of the centre shaft support
Results of `generate_shaft_support.py`:

| Check | Result |
|:---|:---|
| Solid | 1 valid solid, 33 edges with chamfer 0.3 mm, no sharp outer edge left |
| Blind holes | At H16 and H20 of the chassis plate, 1.0 mm of material above them |
| Bearing axis to the axis of the centre driveshaft (assembly) | 0.00 mm across and in height |
| Bearing over the fixed pin | 10.20 mm over the corners in the bore of 12.0 mm; the longest centred pin that passes straight is 11.83 mm |
| Overlap of the support, the bearing and the sleeve with the other 196 parts of the assembly | None |
| Distance to the centre driveshaft | 4.46 mm |
| Distance to the battery tray | 0.30 mm (ear at H20; limit of the check: 0.25 mm) |
| Thinnest wall beside the tap drill hole at the relief | 0.45 mm (limit of the check: 0.4 mm) |
| Distance to the straps and to the battery | 2.00 mm and 1.00 mm |
| Distance to the top brace | 3.90 mm |
| Distance to the servo mount (fixed post, top plate) and to the servo | 4.71 mm and 15.40 mm |

* Not in the assembly: the motor, the speed controller, the receiver and the wires. Their clearance to the support is not checked.

## Files and open points of the centre shaft support
All files are stored in the directory `/speedrun_parts/shaft_support` and are generated with `generate_shaft_support.py` from `shaft_support_parameters.json` (see [scripts](scripts.md)).

| File | Content |
|:---|:---|
| `shaft_support_speedrun.step`, `.stl` | Support in the coordinates of the chassis plate (position in the car) |
| `shaft_support_sleeve_half.step`, `.stl` | One half of the split sleeve 12 x 6 x 12 mm with reduced ends (axis along y through the origin) |
| `shaft_support_parameters.json` | All dimensions, each with its source and a note |
| `shaft_support_speedrun_technical_drawing.pdf` and the PNG files | Technical drawing (A3, 2 sheets) |

Open points:
* Limiting speed of the bearing: the listed values of the size 6701 differ between suppliers and versions (12,350 to 13,000 rpm for shielded bearings with grease, 38,000 rpm for an open bearing with light oil). The shaft speed at 130 km/h is 26,600 rpm. The bearing is therefore run with light oil instead of grease (wash out the grease, 1 to 2 drops of bearing oil, repeat regularly). The load on the bearing is small. Not tested: check the temperature of the bearing after the first runs.
* Length of the fixed pins: 10 mm (owner, 2026-12-06). The cup joints of the model have an outer diameter of 9.7 mm, so the pin ends reach 0.15 mm beyond them in the model. One of the two values is to be checked with a caliper.
* Shaft: the specification names a solid or a hollow rod, depending on the batch. The critical speeds are calculated for a solid rod. A hollow rod has a higher critical speed without support. The mass shows it: a solid aluminium rod of this size has approx. 13 g.
* Diameter of the shaft: 6.0 mm (owner). The fit of the sleeve between the shaft and the bearing depends on the tolerances of the print.
* O-ring seat: the squeeze of the O-ring 18 x 1 mm is 0.15 mm, which is less than the tolerance of the print. Check after the print that the O-ring holds the bearing without play; if not, the diameter of the groove is adjusted.
* Stiffness of the support with the O-ring seat: not calculated, not measured.
* The assembly (`speedrun_chassis_T410R.step`) contains the support, the bearing and the sleeve. The O-ring, the heat-shrink tube and the 2 screws are not modelled.
* No test print, not tested in the car.
