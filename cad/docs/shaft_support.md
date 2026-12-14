# Centre shaft support

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Purpose of the centre shaft support](#purpose-of-the-centre-shaft-support)
* [Design of the centre shaft support](#design-of-the-centre-shaft-support)
* [Purchased parts and assembly](#purchased-parts-and-assembly)
* [Installation and test in the car](#installation-and-test-in-the-car)
* [Checks of the centre shaft support](#checks-of-the-centre-shaft-support)
* [Files and open points of the centre shaft support](#files-and-open-points-of-the-centre-shaft-support)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Support of the [centre driveshaft](drive_line.md) with one ball bearing at mid-span. Bridge on the top face of the speedrun chassis plate, fixed with 2 countersunk screws M3x12 from below through H16 and H20 (owner: both holes are free). Drawing: MJF 3D print in nylon PA12; the part in the car is an FDM print in PETG (owner, 2026-12-14).
* **Status:** $\color{green}\checkmark$ Verified (owner, 2026-12-14). FDM print in PETG on the home printer of the owner, installed in the car with O-rings and shrink tube on the shaft instead of the split sleeve. Test at full throttle: the centre driveshaft does not oscillate and the vibrations are strongly reduced (see [installation and test in the car](#installation-and-test-in-the-car)). The hole positions and the shaft axis are taken from verified parts (chassis plate, lower bulkhead).

## Purpose of the centre shaft support
* The owner reports vibration and oscillation of the centre driveshaft under strong acceleration and at high speed.
* The shaft is a rod of 6.0 mm with 168.0 mm between its pins. As a solid aluminium rod on two joints, its first bending critical speed is approx. 25,300 rpm. The shaft speed at 130 km/h is approx. 26,600 rpm (`spec_driveshaft_and_joints.yaml`). The shaft therefore runs in the range of its bending resonance.
* A steel shaft of the same size does not change this: steel and aluminium have nearly the same ratio of modulus of elasticity to density.
* A bearing at mid-span shortens the free length. The critical speed then depends on the radial stiffness of the support (calculated by `generate_shaft_support.py`, beam model with a spring at the bearing and a rotating mass of 2.0 g at the bearing: sleeve, inner ring, 2 O-rings; estimate):

| Support | Critical speed | Ratio to the shaft speed at 130 km/h |
|:---|---:|---:|
| None | 25,300 rpm | 0.95 |
| 50 N/mm | 32,100 rpm | 1.21 |
| 100 N/mm | 39,500 rpm | 1.48 |
| 300 N/mm | 59,700 rpm | 2.25 |
| 1000 N/mm | 96,400 rpm | 3.63 |
| Rigid | 101,300 rpm | 3.81 |

* For comparison: the bending stiffness of the shaft itself at mid-span is approx. 44 N/mm.
* The model neglects the necks at the ball ends and the play of the shaft in the cup joints.

## Design of the centre shaft support
![Centre shaft support: support alone, support in the car between the battery and the servo mount, section across the car at the bearing](../../photos/cad_shaft_support_drawing.png)

| Item | Model | Source |
|:---|:---|:---|
| Fixing | 2 countersunk screws M3x12 from below through the countersinks of H16 (x = -4.46, y = 142.83 mm) and H20 (x = -4.50, y = 183.05 mm) into blind holes Ø2.5 x 11.0 mm (tapped M3; 10.0 mm of the screw in the hole) | Owner (holes), chassis plate |
| Bearing axis | x = 0, 19.2 mm above the bottom face of the chassis plate (axis of the centre driveshaft), at y = 162.94 mm (middle between H16 and H20, 0.47 mm from mid-span of the shaft) | Lower bulkhead, drive line |
| Bearing | 6700ZZ, 10 x 15 x 4 mm (size of the diff bearings of the car). Its bore has to pass over the fixed pin of the shaft (2.0 x 9.8 mm) | Owner (pin length, bearing size), standard |
| Bar | On the chassis plate below the shaft, x = -8.5 to 4.0 mm (12.5 mm wide), 48.2 mm long, 12.0 mm high (2.2 mm below the shaft). A trough in its top face (radius 8.0 mm around the bearing axis, 8.0 mm long on each side of the upright, 2.8 mm deep) keeps the path of the bearing into the upright free | Design; owner (the strip of the chassis plate below the shaft is free) |
| Upright | 6.0 mm long (along the shaft), 22.0 mm wide, round top (radius 11.0 mm), top 30.2 mm above the bottom face of the chassis plate (4.4 mm below the top brace, 1.0 mm beside the battery). Wall of the ring: 3.4 mm outside the bore, 2.65 mm outside the groove. Its foot stands on the chassis plate | Design; owner (check of the wall) |
| Bearing seat | Bore Ø15.2 mm (0.1 mm radial clearance to the bearing) with a groove Ø16.7 x 1.4 mm for the O-ring 15 x 1 mm, chamfers 0.5 mm at both ends | Design |
| Relief at H20 | The ear of the battery tray at the front strap reaches to x = -6.5 mm (4.0 mm high). The bar is cut back to x = -6.2 mm over a height of 4.3 mm. Over this height the hole of H20 is a slot Ø3.4 mm, open toward the relief. The thread M3 starts above the relief, in the full cross-section of the bar (wall of 2.75 mm): 5.7 mm of thread for the screw. No thin wall between the thread and the relief | Battery tray; owner (the wall of 0.45 mm of the first version was too thin) |
| Split sleeve | 10 x 6 x 12 mm in 2 halves (cut of 0.4 mm), between the shaft and the bore of the bearing. Seat of the bearing 4.3 mm long in the middle, a groove Ø8 x 1.7 mm for an O-ring 7 x 1.5 mm on each side of it. MJF 3D print in nylon PA12 | Design |
| Edges | Chamfer 0.3 mm on each sharp outer edge, as the other printed parts. The bottom face, the bearing seat, the trough and the holes stay as modelled | Design |
| Mass | 7.8 g (7.77 cm³, PA12 1.01 g/cm³) | Model |

* **Bearing in an O-ring:** the O-ring centres the bearing, damps and compensates the tolerance of the print. The bore limits the radial movement of the bearing to 0.1 mm. The bearing can slide along the shaft axis in the O-ring, so the axial play of the shaft (1.78 mm in the model) is kept.
* **Sleeve with 2 O-rings:** the O-rings in the grooves hold the two halves on the shaft. Their outer diameter on the sleeve (approx. 11 mm) is larger than the bore of the bearing, so the bearing stays on its seat.
* **Height error:** the ball ends of the shaft have a radial clearance in the cup joints (0.665 mm in the model). A height error of the support of a few tenths of a millimetre does not bend the shaft.
* **Strength:** the forces at the bearing are small (estimate: 20 to 50 N). At 50 N the stress in the ring of the upright is below 3 MPa; the tensile strength of HP PA12 is approx. 48 MPa. A side load of 50 N toward the battery tips the part over the left edge of the bar and loads each screw with approx. 110 N; 5.7 mm of thread M3 in PA12 carry approx. 600 N (estimate with a shear strength of 25 MPa).
* **Stiffness (hand calculation and curved beam model, modulus of elasticity 1700 MPa, not measured):** ring of the upright: approx. 1100 N/mm for a side load and approx. 1500 N/mm for a vertical load (with a wall of 2.4 mm: approx. 400 and 700 N/mm). Bar: a side load toward the battery is carried by the torsion of the bar between the 2 screws, approx. 600 N/mm (bar 12.5 x 12.0 mm; with a bar of 7.5 x 9.5 mm: approx. 170 N/mm); toward the servo more than 1000 N/mm. O-ring seat: approx. 100 to 150 N/mm until the bearing touches the bore after 0.1 mm. In series for small movements: approx. 85 N/mm, a critical speed of approx. 1.4 times the shaft speed at 130 km/h; with the bearing in contact with the bore approx. 390 N/mm and 2.4 times. In the car the O-rings on the shaft (instead of the split sleeve) add a further elastic layer in series: the stiffness is lower than calculated here (not calculated).
* **Temperature:** the heat deflection temperature of HP PA12 is approx. 95 °C at 1.82 MPa and approx. 175 °C at 0.45 MPa (data sheet of the manufacturer). The stiffness of PA12 decreases with temperature. PETG (part in the car): glass transition temperature approx. 80 °C (typical value, not from the data sheet of the filament used). Heat sources near the support: the friction of the bearing and the motor. The motor is not modelled; its distance to the support (approx. 10 mm to the bar) is not checked.
* **Manufacturing:** MJF 3D print, bottom face down. [Technical drawing](../speedrun_parts/shaft_support/readme.md). The part in the car is an FDM print in PETG (owner, 2026-12-14). The values of strength, stiffness and temperature above are for PA12.

## Purchased parts and assembly
| Part | Quantity | Note |
|:---|---:|:---|
| Ball bearing 6700ZZ (also sold as 6700-2Z, 61700-2Z or by its size 10 x 15 x 4 mm), metal shields on both sides | 1 | Installed in the car (owner, 2026-12-14). Size of the diff bearings of the car. Limiting speed: see the open points |
| O-ring 15 x 1 mm (NBR 70) | 1 | In the groove of the upright |
| O-ring 7 x 1.5 mm (NBR 70) | 2 | In the grooves of the sleeve |
| Split sleeve, print of `shaft_support_sleeve_half` | 2 halves | Ordered with the support as MJF 3D print in nylon PA12 (owner, 2026-12-06). Not used in the car: O-rings with shrink tube instead (owner, 2026-12-14) |
| Countersunk screw M3x12 | 2 | From below through H16 and H20 |

* The pins of the shaft are fixed and 9.8 mm long (owner). The bearing is pushed over a pin. The gap to the shaft (6.0 mm, 2.0 mm per side) is filled by the split sleeve.
* Filler between the shaft and the bearing in the car: O-rings fixed with shrink tube instead of the split sleeve (owner, 2026-12-14; see [installation and test in the car](#installation-and-test-in-the-car)). The design rated O-rings as the only filler as not suitable (a second elastic layer in series with the O-ring of the upright); the test at full throttle shows no oscillation of the shaft with this filler.
* Not suitable as a filler between the shaft and the bearing (assessment of the design, not tested): heat-shrink tubing alone (2.0 mm per side require several layers, the roundness is not controlled) and adhesive tapes (wound tape has a step at its start and its end and is therefore eccentric; foam and fabric tapes are soft and their adhesive creeps when warm).
* Order of the assembly with the split sleeve (design; in the car steps 3 and 4 are replaced by the O-rings with shrink tube):
  1. Tap the 2 blind holes M3 to a depth of 10 mm. Put the O-ring 15 x 1 into the groove of the upright and push the bearing into the O-ring along the bore axis (through the trough of the bar).
  2. Take the shaft out of the car. Push the support with the bearing over one end of the shaft to mid-span. Push one O-ring 7 x 1.5 over each end of the shaft (stretched over the pin).
  3. Lay the 2 halves of the sleeve on the shaft beside the bearing and push them into the bearing until the bearing sits on the seat between the grooves.
  4. Roll one O-ring into each groove of the sleeve.
  5. Install the shaft and fix the support with the 2 screws from below. Do not overtighten the screws (thread in PA12). Check the screws after the first runs.

## Installation and test in the car
![Centre shaft support (white, PETG) with the ball bearing at mid-span of the centre driveshaft, between the battery tray and the speed controller](../../photos/rc_car_speedrun_centre_shaft_support.jpg)

* **Print:** FDM print in PETG on the home printer of the owner (instead of the MJF print in nylon PA12 of the drawing). The print settings are not documented.
* **Filler between the shaft and the bearing:** O-rings on the shaft, fixed with shrink tube (owner), instead of the split sleeve. The O-rings fill the gap of 2.0 mm per side between the shaft (6.0 mm) and the bore of the bearing (10.0 mm). They are elastic and absorb residual vibrations of the shaft.
* **Bearing:** ball bearing 6700ZZ (10 x 15 x 4 mm) in the upright. The support with the bearing is installed on the shaft with its fixed pins.
* **Test (owner, 2026-12-14):** full throttle. The centre driveshaft does not oscillate any more and the vibrations are strongly reduced.
* **CAD model:** the model, the drawing and the assembly still show the design with the split sleeve and the material nylon PA12 (MJF). The O-rings and the shrink tube on the shaft are not modelled.

## Checks of the centre shaft support
Results of `generate_shaft_support.py`:

| Check | Result |
|:---|:---|
| Solid | 1 valid solid, 19 edges with chamfer 0.3 mm; 4 sharp edges shorter than 0.6 mm remain |
| Path of the bearing along the bore axis, 7.5 mm on both sides of the upright (radius 7.7 mm) | Free |
| Ring of the upright | Wall of 3.40 mm outside the bore (limit of the check: 3.0 mm), 2.65 mm outside the groove |
| Blind holes | At H16 and H20 of the chassis plate, 1.0 mm of material above them. Thread M3 used by the screw: 10.0 mm at H16, 5.7 mm at H20 (limit of the check: 4.5 mm), each with a wall of at least 1.0 mm around it |
| Bearing axis to the axis of the centre driveshaft (assembly) | 0.00 mm across and in height |
| Bearing over the fixed pin | Pin with sharp ends: 10.002 mm over the corners, does not pass the bore of 10.0 mm. Pin with ends chamfered by 0.1 mm (estimate): 9.964 mm, passes with 0.036 mm |
| Overlap of the support, the bearing and the sleeve with the other 196 parts of the assembly | None |
| Distance to the centre driveshaft | 2.20 mm |
| Distance to the battery tray | 0.30 mm (ear at H20; limit of the check: 0.25 mm) |
| Distance to the straps and to the battery | 2.00 mm and 1.00 mm |
| Distance to the top brace | 4.40 mm |
| Distance to the servo mount (fixed post, top plate) and to the servo | 1.52 mm, 4.71 mm and 10.40 mm |

* Not in the assembly: the motor, the speed controller, the receiver and the wires. Their clearance to the support is not checked.

## Files and open points of the centre shaft support
All files are stored in the directory `/speedrun_parts/shaft_support` and are generated with `generate_shaft_support.py` from `shaft_support_parameters.json` (see [scripts](scripts.md)).

| File | Content |
|:---|:---|
| `shaft_support_speedrun.step`, `.stl` | Support in the coordinates of the chassis plate (position in the car) |
| `shaft_support_sleeve_half.step`, `.stl` | One half of the split sleeve 10 x 6 x 12 mm with its 2 grooves (axis along y through the origin) |
| `shaft_support_parameters.json` | All dimensions, each with its source and a note |
| `shaft_support_speedrun_technical_drawing.pdf` and the PNG files | Technical drawing (A3, 3 sheets) |

Open points:
* Sizes of the O-rings and of the shrink tube on the shaft (car): not documented.
* Limiting speed of the bearing: the listed values of the size 6700 differ between suppliers and versions (15,000 to 17,000 rpm for shielded bearings, 42,000 rpm for an open bearing). The shaft speed at 130 km/h is 26,600 rpm. The bearing is therefore run with light oil instead of grease (wash out the grease, 1 to 2 drops of bearing oil, repeat regularly). The load on the bearing is small. Not tested: check the temperature of the bearing after the first runs.
* Length of the fixed pins: 9.8 mm (owner). The cup joints of the model have an outer diameter of 9.7 mm, so the pin ends reach 0.05 mm beyond them in the model.
* Shaft: the specification names a solid or a hollow rod, depending on the batch. The critical speeds are calculated for a solid rod. A hollow rod has a higher critical speed without support. The mass shows it: a solid aluminium rod of this size has approx. 13 g.
* Diameter of the shaft: 6.0 mm (owner). The fit of the sleeve between the shaft and the bearing depends on the tolerances of the print.
* O-ring seat: the squeeze of the O-ring 15 x 1 mm is 0.15 mm, which is less than the tolerance of the print. Check after the print that the O-ring holds the bearing without play; if not, the diameter of the groove is adjusted.
* Stiffness of the support with the O-ring seat: hand calculation, not measured.
* The assembly (`speedrun_chassis_T410R.step`) contains the support, the bearing and the sleeve. The 3 O-rings and the 2 screws are not modelled.
* Verified in the car with an FDM print in PETG and O-rings with shrink tube on the shaft (owner, 2026-12-14). The MJF print in nylon PA12 and the split sleeve are not tested in the car.
