# Centre shaft support

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Purpose of the centre shaft support](#purpose-of-the-centre-shaft-support)
* [Design of the centre shaft support](#design-of-the-centre-shaft-support)
* [Purchased parts and assembly](#purchased-parts-and-assembly)
* [Checks of the centre shaft support](#checks-of-the-centre-shaft-support)
* [Files and open points of the centre shaft support](#files-and-open-points-of-the-centre-shaft-support)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Support of the [centre driveshaft](drive_line.md) with one ball bearing at mid-span. Bridge on the top face of the speedrun chassis plate, fixed with 2 countersunk screws M3x10 from below through H16 and H20 (owner: both holes are free). MJF 3D print in nylon PA12.
* **Status:** $\color{gold}\blacktriangle$ New design (2026-12-06). The hole positions and the shaft axis are taken from verified parts (chassis plate, lower bulkhead). No test print, not tested in the car.

## Purpose of the centre shaft support
* The owner reports vibration and oscillation of the centre driveshaft under strong acceleration and at high speed.
* The shaft is a rod of 6.0 mm with 168.0 mm between its pins. As a solid aluminium rod on two joints, its first bending critical speed is approx. 25,300 rpm. The shaft speed at 130 km/h is approx. 26,600 rpm (`spec_driveshaft_and_joints.yaml`). The shaft therefore runs in the range of its bending resonance.
* A steel shaft of the same size does not change this: steel and aluminium have nearly the same ratio of modulus of elasticity to density.
* A bearing at mid-span shortens the free length. The critical speed then depends on the radial stiffness of the support (calculated by `generate_shaft_support.py`, beam model with a spring at the bearing):

| Support | Critical speed | Ratio to the shaft speed at 130 km/h |
|:---|---:|---:|
| None | 25,300 rpm | 0.95 |
| 50 N/mm | 34,100 rpm | 1.28 |
| 100 N/mm | 41,900 rpm | 1.58 |
| 300 N/mm | 63,100 rpm | 2.37 |
| 1000 N/mm | 100,100 rpm | 3.76 |
| Rigid | 101,300 rpm | 3.81 |

* For comparison: the bending stiffness of the shaft itself at mid-span is approx. 44 N/mm.
* The model neglects the necks at the ball ends and the play of the shaft in the cup joints. The stiffness of the printed support and of the O-ring seat is not calculated (see [open points](#files-and-open-points-of-the-centre-shaft-support)).

## Design of the centre shaft support
![Centre shaft support: support alone, support in the car between the battery and the servo mount, section across the car at the bearing](../../photos/cad_shaft_support_drawing.png)

| Item | Model | Source |
|:---|:---|:---|
| Fixing | 2 countersunk screws M3x10 from below through the countersinks of H16 (x = -4.46, y = 142.83 mm) and H20 (x = -4.50, y = 183.05 mm) into blind holes Ø2.5 x 9.0 mm (8.0 mm of thread, tapped M3) | Owner (holes), chassis plate |
| Bearing axis | x = 0, 19.2 mm above the bottom face of the chassis plate (axis of the centre driveshaft), at y = 162.94 mm (middle between H16 and H20, 0.47 mm from mid-span of the shaft) | Lower bulkhead, drive line |
| Bar | On the chassis plate beside the shaft, x = -8.5 to -1.0 mm, 48.2 mm long, 11.0 mm high. It stays below the shaft (3.2 mm) | Design |
| Upright | 6.0 mm long (along the shaft), 18.0 mm wide, round top (radius 9.0 mm), top 28.2 mm above the bottom face of the chassis plate (6.4 mm below the top brace). Its foot stands on the chassis plate on both sides of the shaft | Design |
| Bearing seat | Bore Ø12.2 mm (0.1 mm radial clearance to the bearing) with a groove Ø14.5 x 2.0 mm for the O-ring, chamfers 0.5 mm at both ends | Design |
| Fins | 2 fins of 2.0 mm from the upright (16.5 mm above the chassis plate) to the ends of the bar, on the left of the shaft. They stiffen the bar between the screws | Design |
| Relief at H20 | The ear of the battery tray at the front strap reaches to x = -6.5 mm (4.0 mm high). The bar is cut back to x = -6.2 mm over a height of 4.3 mm. The wall beside the tap drill hole is 0.45 mm at its thinnest point over this height; above it the wall is 2.75 mm | Battery tray |
| Edges | Chamfer 0.3 mm on each sharp outer edge, as the other printed parts. The bottom face and the bearing seat stay as modelled | Design |
| Mass | 5.3 g (5.27 cm³, PA12 1.01 g/cm³) | Model |

* **Bearing in an O-ring:** the O-ring centres the bearing, damps and compensates the tolerance of the print. The bore limits the radial movement of the bearing to 0.1 mm. The bearing can slide along the shaft axis in the O-ring, so the axial play of the shaft (1.78 mm in the model) is kept.
* **Height error:** the ball ends of the shaft have a radial clearance in the cup joints (0.665 mm in the model). A height error of the support of a few tenths of a millimetre does not bend the shaft.
* **Material:** nylon PA12 (MJF) is sufficient for the load. The forces at the bearing are small (order of magnitude: the shaft stiffness of 44 N/mm times the deflection). The limit is the stiffness, not the strength; the bar, the fins and the foot of the upright are designed for it. Temperature: the heat deflection temperature of HP PA12 is approx. 95 °C at 1.82 MPa and approx. 175 °C at 0.45 MPa (data sheet of the manufacturer). Heat sources near the support: the friction of the bearing and the motor. The motor is not modelled; its distance to the support (approx. 10 mm to the bar) is not checked.
* **Manufacturing:** MJF 3D print, bottom face down. [Technical drawing](../speedrun_parts/shaft_support/readme.md).

## Purchased parts and assembly
| Part | Quantity | Note |
|:---|---:|:---|
| Ball bearing MR128ZZ (also sold as MR128-2Z), 8 x 12 x 3.5 mm, metal shields on both sides | 1 | Common size of model car bearings. Limiting speed according to the supplier (listed values: 40,000 rpm and more with grease) |
| O-ring 12 x 1.5 mm (NBR 70) | 1 | In the groove of the upright |
| Aluminium or brass round tube 8 x 1 mm (inner diameter 6 mm), 12 mm long | 1 | Cut lengthwise into 2 halves (split sleeve); alternative: print of `shaft_support_sleeve_half` (2 pieces) |
| Heat-shrink tube for a diameter of 8 mm, pieces of approx. 8 mm | 2 | Over the ends of the sleeve and the shaft |
| Countersunk screw M3x10 | 2 | From below through H16 and H20 |

* Alternative to the split sleeve: heat-shrink tubing without adhesive lining, shrunk onto the shaft at mid-span in layers until the outer diameter is 8.0 to 8.1 mm (caliper); the bearing is then pressed onto it. The tubing must pass over the pin before shrinking (supplied inner diameter of 8 mm or more). One layer adds approx. 0.4 to 0.7 mm per side, depending on the product.
* Not suitable as a filler between the shaft and the bearing: O-rings (no squeeze with a cross-section of 1.0 mm in the gap of 1.0 mm, a second elastic layer in series with the O-ring of the upright, no axial hold in the bore of 3.5 mm) and adhesive tapes (wound tape has a step at its start and its end and is therefore eccentric; foam and fabric tapes are soft and their adhesive creeps when warm).
* The pins of the shaft are fixed (owner). The bearing therefore has a bore of 8.0 mm and is pushed over a pin (2.0 x 7.6 mm: 7.86 mm over the corners). The gap to the shaft (6.0 mm) is filled by the split sleeve.
* Order of the assembly:
  1. Tap the 2 blind holes M3. Put the O-ring into the groove of the upright.
  2. Take the shaft out of the car. Push the support and the bearing over one end of the shaft.
  3. Lay the 2 halves of the sleeve on the shaft at mid-span and push the bearing onto the middle of the sleeve. Fix the bearing on the sleeve with a retaining compound if it has play.
  4. Shrink a piece of heat-shrink tube over each end of the sleeve and the shaft beside it. The tube holds the halves and keeps the bearing on the sleeve.
  5. Push the bearing into the O-ring of the upright.
  6. Install the shaft and fix the support with the 2 screws from below. Do not overtighten the screws (thread in PA12). Check the screws after the first runs.

## Checks of the centre shaft support
Results of `generate_shaft_support.py`:

| Check | Result |
|:---|:---|
| Solid | 1 valid solid, 33 edges with chamfer 0.3 mm, no sharp outer edge left |
| Blind holes | At H16 and H20 of the chassis plate, 2.0 mm of material above them |
| Bearing axis to the axis of the centre driveshaft (assembly) | 0.00 mm across and in height |
| Bearing over the fixed pin | 7.86 mm over the corners in the bore of 8.0 mm; the longest centred pin that passes straight is 7.75 mm |
| Overlap of the support, the bearing and the sleeve with the other 196 parts of the assembly | None |
| Distance to the centre driveshaft | 3.10 mm |
| Distance to the battery tray | 0.30 mm (ear at H20; limit of the check: 0.25 mm) |
| Thinnest wall beside the tap drill hole at the relief | 0.45 mm (limit of the check: 0.4 mm) |
| Distance to the straps and to the battery | 2.00 mm and 3.00 mm |
| Distance to the top brace | 6.40 mm |
| Distance to the servo mount (fixed post, top plate) and to the servo | 4.71 mm and 15.40 mm |

* Not in the assembly: the motor, the speed controller, the receiver and the wires. Their clearance to the support is not checked.

## Files and open points of the centre shaft support
All files are stored in the directory `/speedrun_parts/shaft_support` and are generated with `generate_shaft_support.py` from `shaft_support_parameters.json` (see [scripts](scripts.md)).

| File | Content |
|:---|:---|
| `shaft_support_speedrun.step`, `.stl` | Support in the coordinates of the chassis plate (position in the car) |
| `shaft_support_sleeve_half.step`, `.stl` | One half of the split sleeve 8 x 6 x 12 mm (axis along y through the origin) |
| `shaft_support_parameters.json` | All dimensions, each with its source and a note |
| `shaft_support_speedrun_technical_drawing.pdf` and the PNG files | Technical drawing (A3, 3 sheets) |

Open points:
* Length of the fixed pins: the model uses 7.6 mm (size of the retaining pin of the cup joints); it is not measured on the shaft. A pin of more than 7.75 mm does not pass the bearing straight; the bearing is then tilted over one pin end after the other.
* Shaft: the specification names a solid or a hollow rod, depending on the batch. The critical speeds are calculated for a solid rod. A hollow rod has a higher critical speed without support. The mass shows it: a solid aluminium rod of this size has approx. 13 g.
* Diameter of the shaft: 6.0 mm (owner). The fit of the sleeve between the shaft and the bearing depends on the tolerances of the tube or of the print.
* Stiffness of the support with the O-ring seat: not calculated, not measured.
* The assembly (`speedrun_chassis_T410R.step`) contains the support, the bearing and the sleeve. The O-ring, the heat-shrink tube and the 2 screws are not modelled.
* No test print, not tested in the car.
