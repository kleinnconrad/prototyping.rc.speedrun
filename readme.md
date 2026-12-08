# 1:10 onroad RC car for speeds over 130 km/h

This hobby project covers the system architecture and configuration of a 1:10 scale on-road touring car with the design goal of a consistently repeatable top speed of over 130 km/h without risking the car to be damaged or destroyed. The focus is on maximizing drive power while ensuring reliability and cost efficiency.

The technical challenge primarily results from the chosen scale and the limited tire diameter of 64 millimeters. While vehicles from 1:8+ scale have strong physical advantages due to higher mass inertia, larger rolling circumferences, and a longer wheelbase, the 1:10 scale requires significantly higher rotor speeds. This leads to high mechanical stresses in the drivetrain. The low vehicle weight also requires precise aerodynamic and suspension tuning to ensure driving stability at high speeds.

The repository also contains a CAD model of the complete 1:10 on-road car: speedrun-specific parts (chassis plate, bulkheads, top brace, shock towers, front splitter) and further parts of the owner's own design (drive line, wishbones, running gear). Some parts are based on the Carten T410R, others deviate from it (for example the C-hubs and the steering knuckles). The status of each CAD component (verified, measures qualified or completely unqualified; purchased parts without status) is listed in the status tables in the section [speedrun chassis design](#speedrun-chassis-design) and in the [CAD readme](cad/docs/parts.md).

**Warning:** Always make a test print yourself and check it on your car (fit, tolerances, clearance to the wheels and rims) before you order an expensive manufacturing such as CNC milling. Details: [test car and manufacturing](cad/docs/manufacturing.md).

The artefacts of this repository are:
* CAD model of the 1:10 speedrun car in the `/cad` directory: STEP, STL and DXF files, parameter files and drawings, described in the [CAD readme](cad/readme.md)
* Vehicle setup configurations in the `/setup_sheets` directory
* Architecture decision records (ADRs) in the `/architecture` directory
* System specification in the `specs/full_spec.yaml` file

<p>
<img src="photos/rc_car_speedrun_with_body_oblique_view.jpg" alt="Car with the body, seen obliquely from the front" width="49%">
<img src="photos/rc_car_speedrun_without_body_oblique_view.jpg" alt="Car without the body, seen obliquely from the front, with the custom chassis plate, the custom top brace, the custom front splitter and the custom battery tray" width="49%">
</p>

The photos show the car seen obliquely from the front, left with the body and right without the body. The car has the custom chassis plate, the custom top brace, the custom front splitter (2 flat carbon plates) and the custom battery tray (speedrun chassis plate, speedrun top brace, speedrun front splitter and speedrun battery tray, see [speedrun chassis design](#speedrun-chassis-design)). Apart from these four parts, the car has the parts of the manufacturers (Carten T410R kit, body and purchased components).

## Table of contents
* [Speedrun chassis design](#speedrun-chassis-design)
* [Latest setup drawing](#latest-setup-drawing)
* [Artefacts (ADR, specs, setup sheets)](#artefacts-adr-specs-setup-sheets)
* [Learnings & modifications](#learnings--modifications)
* [Calculation models for drivetrain design](#calculation-models-for-drivetrain-design)
* [Repository structure](#repository-structure)
* [Repository automation](#repository-automation)
* [Follow-up project: Telemetry system](#follow-up-project-telemetry-system)
* [Copyright](#copyright)

## Speedrun chassis design
The speedrun chassis is designed in this project for speeds over 130 km/h. It consists of a wide aluminium chassis plate that matches the body, new bulkheads (gear boxes), designed for CNC manufacturing from 7075 and made as MJF 3D prints from nylon PA12, a new top brace, new front and rear shock towers, a front splitter (2 flat carbon plates: a splitter plate under the whole front of the body and a mounting plate) in place of the front foam bumper and a battery tray for the 3S hardcase LiPo. The drive line, the wishbones with the pivot blocks, the camber links and the running gear are the owner's own design. Some of them are based on parts of the Carten T410R, others deviate from them.

**Motivation for the speedrun parts:**
* Aluminium: the parts are designed so that they can be made from aluminium. The aluminium parts increase the stability of the car.
* CNC machining: the chassis plate (6082) is CNC machined because of the precision required for its countersunk holes (6.2 mm, on the underside). The bulkheads are three-dimensional parts with bearing seats, gear cavities, tapped holes and several levels. They cannot be laser cut. In 7075 they are CNC milled (3 setups on a 3-axis machine). The ordered bulkheads are MJF 3D prints from nylon PA12.
* Laser cutting: the top brace (2 mm) and the shock towers (3 mm) are flat plates with plain holes, so that they can be laser cut from aluminium or another material of choice (for example carbon). The outline and the holes are taken from the DXF files. The edge and hole chamfers and the relief on the back face of the shock towers (clearance to the root radius of the wall of the upper bulkhead) are a second machining step.
* Simple design: a further goal is a simplified design of the bulkheads, the shock towers and the top brace with flat faces, straight edges and radii.
* Chassis plate: apart from the material, the speedrun chassis plate is designed to match the ZooRacing Hellcat body (190 mm). It also gives more space for further developments: a battery with 4S or 6S instead of 3S, a dual motor setup and the custom [telemetry system](#follow-up-project-telemetry-system).
* Further own parts (generic parts): the drive line (centre driveshaft, pinion shafts, differential, spool, motor mount), the pivot blocks, the wishbones and the running gear (C-hubs with 4 degrees caster, steering knuckles, rear hub carriers, axles, hex hubs, steering posts, bellcranks, steering bridge, servo mount) complete the build; their files are in `cad/generic_parts`, the files of the speedrun parts in `cad/speedrun_parts`. They are the owner's own design; some are based on parts of the T410R, others deviate from them. Purchased parts (cup joints, diff outdrives, inner hinge pins, camber links, CVD drive shafts, steering links, servo link, servo horn, sway bars, dampers) are simplified models in the assembly only. Standard parts (bearings, screws, pins, rod ends, ball studs, servo) are purchased as well.

![Speedrun chassis: complete build with the drive line, the wishbones and the running gear](photos/cad_speedrun_chassis_assembly.png)

[![Speedrun chassis: assembly drawing with the views and the main dimensions](cad/assembly/speedrun_chassis_T410R_technical_drawing_sheet_1.png)](cad/assembly/speedrun_chassis_T410R_technical_drawing.pdf)

**Speedrun parts** (designed for the speedrun chassis):

| Part | Quantity | Status | Order | Mass |
|:---|---:|:---|:---|---:|
| Speedrun chassis plate (wide) with longer motor window | 1 | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | CNC part (aluminium 6082) | 217 g (aluminium 6082) |
| Lower bulkhead | 2 | $\color{green}\checkmark$ Verified; manufactured, works well in the test car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | 2 x 12 g (PA12) |
| Upper bulkhead | 2 | $\color{green}\checkmark$ Verified; manufactured, works well in the test car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | 2 x 19 g (PA12) |
| Speedrun top brace | 1 | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | Carbon plate (2D milling) | 14 g (carbon) |
| Speedrun front shock tower | 1 | $\color{green}\checkmark$ Verified; manufactured, works well in the test car (owner, 2026-12-04) | Carbon plate (2D milling) | 4.4 g (carbon) |
| Speedrun rear shock tower | 1 | $\color{green}\checkmark$ Verified; manufactured, works well in the test car (owner, 2026-12-04) | Carbon plate (2D milling) | 7.6 g (carbon) |
| Speedrun front splitter plate (closed plate under the front of the body) | 1 | $\color{green}\checkmark$ Verified; manufactured; works well in the car | Carbon plate (2D milling) | 43 g (carbon) |
| Mounting plate of the speedrun front splitter | 1 | $\color{green}\checkmark$ Verified; manufactured; works well in the car | Carbon plate (2D milling) | 10 g (carbon) |
| Speedrun battery tray (LiPo Absima GreenHorn 3S 5000 hardcase) | 1 | $\color{green}\checkmark$ Verified; manufactured, works well in the car (owner, 2026-12-04) | MJF 3D print (nylon PA12) | 24 g (PA12) |
| Centre shaft support with its split sleeve (ball bearing 6700ZZ at mid-span of the centre driveshaft) | 1 | $\color{gold}\blacktriangle$ New design (2026-12-06); hole positions and shaft axis from verified parts; ordered as MJF 3D print in nylon PA12 (owner, 2026-12-06), not tested yet | MJF 3D print (nylon PA12) | 7.8 g (PA12) |
| **Total** | | | | **390 g** |

**Generic parts** (own design, partly based on the T410R; manufactured or potentially manufactured; not in the mass total):

| Part | Quantity | Status | Directory |
|:---|---:|:---|:---|
| Pivot blocks of the wishbones (long and short block) | 3 | $\color{green}\checkmark$ Verified | `cad/generic_parts/pivot_block` |
| Caster pivot block (End A, outer; hinge pin bores 4.12 mm higher for 6 degrees caster) | 1 | $\color{gold}\blacktriangle$ Measures qualified: new (2026-12-01; 6 degrees since 2026-12-02), derived from the short block, not printed yet | `cad/generic_parts/pivot_block` |
| Centre driveshaft with fixed metal pins | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/driveshaft` |
| Rear pinion shaft with pinion 17T, spur gear 72T, bearings and retaining pin | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/rear_drive` |
| Front pinion shaft with pinion 17T, bearings and retaining pin | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/front_drive` |
| Motor mount with cap | 1 | $\color{green}\checkmark$ Verified (test print; technically good; cosmetic changes after the print: smooth faces, round upper inner corner (R9), edge chamfers 0.3 mm on the motor mount) | `cad/generic_parts/motor_mount` |
| Differential (End B) with ring gear 42T, inner gears and bearings | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/diff` |
| Spool (End A) with ring gear 42T and bearings | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/diff` |
| Front wishbones | 2 | $\color{green}\checkmark$ Verified (edge chamfers 0.3 mm added after the print); manufactured, works well in the test car (owner, 2026-12-04) | `cad/generic_parts/wishbone` |
| Rear wishbones | 2 | $\color{green}\checkmark$ Verified (edge chamfers 0.3 mm added after the print); manufactured, works well in the test car (owner, 2026-12-04) | `cad/generic_parts/wishbone` |
| Front C-hubs with 4 degrees caster (right and left part) | 2 | $\color{green}\checkmark$ Verified (owner, 2026-12-02): 4 degrees caster in the C-hub as the stock T410R C-hub, 6 degrees from the caster pivot block. Manufactured, works well in the car (owner, 2026-12-04). History: the version with 10 degrees caster was verified (3D print of the owner, fit checked) and tested as MJF print in the test car, where the front wishbones rubbed on the rims; 2026-12-01: 5 + 5 degrees. Kingpin bores 4.9 mm with brass guide sleeves 4.8 mm and washers M3 (owner) | `cad/generic_parts/front_corner` |
| Front steering knuckles | 2 | $\color{green}\checkmark$ Verified (3D print of the owner); MJF test print (nylon PA12) fits in the test car (owner, 2026-12-01), but is not stable enough: the steering arm broke off the bearing tube (owner, 2026-12-04). Changed after the test: bearing seats 10.4 mm (before 10.0 mm), bearing tube 0.5 mm shorter at the outer end. Metal print (sintering) recommended | `cad/generic_parts/front_corner` |
| Rear hub carriers | 2 | $\color{green}\checkmark$ Verified (3D print of the owner, fit checked); MJF test print (nylon PA12) in the test car; after the test bearing tube 2 mm lower and upper part 2 mm higher (the rear wishbone touched the rim); the changed version is manufactured, works well in the test car (owner, 2026-12-04) | `cad/generic_parts/rear_corner` |
| Axles with joint cup, hex hubs 12 mm | 4 + 4 | $\color{red}\times$ Completely unqualified | `cad/generic_parts/front_corner`, `cad/generic_parts/rear_corner` |
| Bellcranks (symmetric, the same part on both sides) | 2 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/steering` |
| Servo mount: top plate, fixed post, floating post; position of the servo and the horn | 1 set | $\color{green}\checkmark$ Verified (owner); the holes for the servo ears (positions assumed) are to be checked against the servo before printing | `cad/generic_parts/servo_mount` |
| Steering bridge (beam with 2 towers on brass guide sleeves and washers M3) | 1 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/steering` |
| Steering posts (height 20.3 mm, shoulder for the bellcrank bearings) | 2 | $\color{gold}\blacktriangle$ Measures qualified, no 3D print verification | `cad/generic_parts/steering` |

**Purchased parts** (not manufactured; simplified models in the assembly only, no part files, no status; not in the mass total):

| Part | Quantity | CAD model |
|:---|---:|:---|
| Cup joints of the centre driveshaft | 2 | Assembly only (simplified) |
| Diff outdrives | 4 | Assembly only (simplified) |
| Inner hinge pins of the wishbones (3x42) | 4 | Assembly only (simplified) |
| Camber links: turnbuckle M3x37 with rod ends and ball studs | 4 | Assembly only (simplified) |
| CVD drive shafts | 4 | Assembly only (simplified) |
| Steering: steering links, servo link, servo horn | 1 set | Assembly only (simplified) |
| Sway bars with holders, ball ends and drop links | 2 | Assembly only (simplified) |
| Dampers (standard 1:10 on-road) | 4 | Assembly only (simplified) |

* Test car (owner, 2026-11-24): the bulkheads, the shock towers, the C-hubs, the steering knuckles and the rear hub carriers are installed in a test car first. The chassis plate, the top brace and the front splitter go directly into the speedrun car. The C-hubs, the knuckles and the hub carriers are ordered as MJF 3D prints (nylon PA12) as test parts; their final material is defined after the test. The battery tray is ordered as MJF 3D print (nylon PA12).
* The assembly is available as a STEP file (`cad/assembly/speedrun_chassis_T410R.step`).

## Latest setup drawing
The drawing is generated by `scripts/generate_setup_drawing.py` and is updated automatically when a new setup sheet is pushed to the main branch. The setup dashboard on GitHub Pages shows the same drawing in a dark variant.

![Technical drawing of the latest Carten T410R setup](photos/latest_setup_drawing.svg)

## Artefacts (ADR, specs, setup sheets)
The documentation of architecture decisions (ADRs), the specifications of all mechanical and electronic components, and the vehicle setup configurations are consistently maintained as structured YAML files (`.yml` or `.yaml`). The formal hierarchical structure of these artefacts is standardized as follows:

```mermaid
classDiagram
    class adr {
        +id: String
        +title: String
        +status: String
        +date: Date
        +context: Text
        +decision: String
        +rationale: Text
        +consequences: List
    }
    class adr_alternative {
        +option_id: Integer
        +name: String
        +type: String
        +evaluation: Text
    }
    adr *-- adr_alternative : considered_alternatives
    
    class spec {
        +properties: Object
        +integration_notes: Object
    }
    class spec_meta {
        +brand: String
        +model: String
        +type: String
    }
    spec *-- spec_meta : meta

    class setup {
    }
    class setup_meta {
        +date: Date
        +description: String
        +version: String
        +top_speed_kmh: Float
    }
    class setup_properties {
        +suspension_and_geometry: Object
        +drivetrain: Object
        +electronics_and_control: Object
    }
    setup *-- setup_meta : meta
    setup *-- setup_properties : properties
```

## Learnings & modifications
This section documents the findings from previous tests & speedruns in 1:10 scale as well as the resulting modifications to the vehicle. Each area can be expanded.

| Area | Learnings | Modifications |
|:---|---:|---:|
| Driving operation & environment | 4 | 0 |
| Suspension & geometry | 2 | 5 |
| Drivetrain | 3 | 4 |
| Electronics & control | 5 | 0 |
| Chassis & assembly | 5 | 2 |
| **Total** | **19** | **11** |

<details>
<summary><b>Driving operation & environment</b></summary>

| Type | Topic | Finding |
|:---|:---|:---|
| ![learning][badge-learning] | Track selection | A suitable track is crucial for success. Clean asphalt is absolutely necessary. The track should preferably not be bordered by walls or curbs. A minimum width of 8 meters is required. |
| ![learning][badge-learning] | Weather | The weather is also important. Ensure there is no wind and conditions are dry. |
| ![learning][badge-learning] | Safety | If the conditions are not right and you don't have a good feeling, no speedrun should be undertaken. |
| ![learning][badge-learning] | Driving practice | You must learn to drive. It is necessary to familiarize yourself with the vehicle and the acceleration curve. It is important to steer the vehicle smoothly when it is far away. |

</details>

<details>
<summary><b>Suspension & geometry</b></summary>

| Type | Topic | Finding |
|:---|:---|:---|
| ![modification][badge-modification] | Dampers & springs | Very viscous shock oil was used and spring preload maximized. Stiff suspension is absolutely necessary to prevent loss of control due to diving. |
| ![modification][badge-modification] | Suspension geometry | Rear toe-in of 2.5 degrees and 0 degrees camber. Front 0 degrees toe-in and 0 degrees camber. No experiments should be made here. |
| ![modification][badge-modification] | Sway bars | The sway bars were removed. They are unnecessary for speedruns and pose a potential source of error. |
| ![modification][badge-modification] | Droop screws | The droop screws were removed. Since the track is not manually cleaned, further lowering is not constructive. The screws are unnecessary for the regular 1:10 speedrun. |
| ![learning][badge-learning] | Weight distribution | Care must be taken to ensure an even left/right weight distribution. Furthermore, the front must not be too light. |
| ![learning][badge-learning] | Caster (front) | The caster on the front axle must be set correctly. Caster is important for stability when driving in a straight line. |
| ![modification][badge-modification] | Caster (front) | The front caster was increased from the original setting to approximately 10 degrees by shimming the front pivot block accordingly. |

</details>

<details>
<summary><b>Drivetrain</b></summary>

| Type | Topic | Finding |
|:---|:---|:---|
| ![learning][badge-learning] | Motorization | Sufficient motorization is less of a problem than often assumed. You shouldn't invest too much here. |
| ![modification][badge-modification] | Motor & gearing | Use of a 3660 motor with a tall gear ratio instead of the usual 3650 motor. The motorization must be adapted to the available track. |
| ![modification][badge-modification] | Differential (front) | A front spool was installed. During straight-line running at maximum speed, diff-out must be absolutely avoided; speed compensation is not desired. |
| ![learning][badge-learning] | Differential (rear) | Making the rear differential stiffer is not necessary. The front spool is sufficient. |
| ![learning][badge-learning] | Thermal management | Problems with ESC and motor temperature have not occurred yet. The problem is apparently overrated. |
| ![modification][badge-modification] | Motor cooling | The motor cooling was removed. The motor does not heat up significantly during speedruns and drives the final drive ratio of 3.91 without problems. A fan is mounted for visual reasons only and is not required for cooling. |
| ![modification][badge-modification] | Centre driveshaft | An O-ring was inserted into the front cup joint of the centre driveshaft. It shortens and dampens the longitudinal play of the shaft. This is intended to mitigate the oscillation (whipping) of the centre driveshaft at high rpm (see [error log](testing/error_list/error_log.md), no. 10). |

</details>

<details>
<summary><b>Electronics & control</b></summary>

| Type | Topic | Finding |
|:---|:---|:---|
| ![learning][badge-learning] | Control components | **Do not skimp on the remote control and servo**. Lack of precision makes steering corrections a game of chance. You must invest in a remote control with hall sensors and a decent digital servo. |
| ![learning][badge-learning] | Assistance systems | **Using a gyro really makes a difference** and is highly recommended. |
| ![learning][badge-learning] | Steering mechanics | The steering mechanism must move without resistance when disconnected from the servo. Mechanical resistance prevents the servo from returning precisely to the neutral position during slow steering inputs. In this state, the servo stops visibly but continues to draw current, indicated by audible noise, as it attempts to reach the neutral position. |
| ![learning][badge-learning] | `Steering Exponential Curve` (cubic polynomial) | The steering exponential curve requires precise configuration. A setting of approximately -30 is recommended. |
| ![learning][badge-learning] | `Throttle Exponential Curve` (cubic polynomial) | The throttle exponential curve requires precise configuration. A setting of approximately -40 is recommended. |

</details>

<details>
<summary><b>Chassis & assembly</b></summary>

| Type | Topic | Finding |
|:---|:---|:---|
| ![learning][badge-learning] | Material selection | Not all plastic parts should be replaced with aluminum. You must consider which parts are allowed to be destroyed in a crash. If easily replaceable plastic parts are replaced with aluminum, the impact energy finds more unfavorable paths. |
| ![learning][badge-learning] | Threadlocker | Loctite on metal connections is absolutely mandatory. |
| ![learning][badge-learning] | Body | The body should not be painted. A clear body allows a necessary view of the technology at all times. |
| ![learning][badge-learning] | Aerodynamics | A wedge shape of the vehicle is necessary for efficient aerodynamics. To achieve this, the front body posts must be shortened as much as possible. |
| ![modification][badge-modification] | C-hub assembly | The mounting screws of the C-hubs were loosened to eliminate mechanical resistance. Excessive tightening prevents the steering from moving freely, resulting in the previously described issue of an inaccurate servo neutral return. |
| ![modification][badge-modification] | Servo saver | The servo saver was removed and an aluminum servo horn was mounted directly. This increases the risk of damage to the servo in the event of a crash. The servo saver was identified as a source of failure (steering oscillation) during speedruns. |
| ![learning][badge-learning] | Tires | Belted tires avoid ballooning but do not provide sufficient stability and grip for speedruns. The use of foam rubber tires increases stability and grip. |

</details>

[badge-learning]: https://img.shields.io/badge/learning-0e8a16?style=flat-square
[badge-modification]: https://img.shields.io/badge/modification-b60205?style=flat-square

## Calculation models for drivetrain design
To avoid thermal or mechanical overload of the electronic components, custom-developed calculation models are used:
* **Gearing calculator (`scripts/calc/gearing_calc.py`)**: Simulates the mechanical wheel load for the motor based on tire diameter and target speed, depending on available motor pinions. Setups are categorized into load zones for the defined drive system.
* **Limit calculator (`scripts/calc/max_speed.py`)**: Calculates the achievable top speed considering specific motor data, battery voltage, and defined thermal tolerance limits based on physical hardware specifications.

## Repository structure
* **`/architecture`**: Architecture decision records (ADRs) of the basic system designs (YAML) and their readme
* **`/cad`**: CAD model of the car and 3D print files, described in the [CAD readme](cad/readme.md)
  * **`/speedrun_parts`**: Parts designed for the speedrun chassis
    * **`/chassis`**: Speedrun chassis plate (wide, with the longer motor window) and speedrun top brace with one subdirectory per part, the T410R chassis plate and top brace as source data, test print files (STEP, STL, DXF, OpenSCAD, PDF templates, geometry data, hole tables, technical drawings)
    * **`/bulkhead`**: Lower and upper bulkhead (STEP, STL, test print files, parameter files, measurement sheets, technical drawings)
    * **`/shock_tower`**: Front and rear shock tower for the speedrun upper bulkhead (STEP, STL, DXF, PDF templates, geometry data, parameter file, technical drawings)
    * **`/front_splitter`**: Front splitter at End A, 2 flat carbon plates: splitter plate and mounting plate (STEP, STL, DXF, geometry data, parameter file, technical drawings)
    * **`/battery_tray`**: Battery tray for the 3S hardcase LiPo (STEP, STL, parameter file, technical drawing)
    * **`/shaft_support`**: Centre shaft support (STEP and STL of the support and of the sleeve half, parameter file, technical drawing and readme)
  * **`/generic_parts`**: Own parts for manufacturing (own design, partly based on the T410R); parameter files of the running gear and of the camber links, measurement sheet of the wishbones and the motor mount
    * **`/pivot_block`**: Pivot blocks of the wishbones (STEP, STL, parameter file, technical drawings)
    * **`/driveshaft`**: Centre driveshaft with the fixed metal pins (STEP, STL, parameter file of the drive line)
    * **`/rear_drive`**: Rear pinion shaft, pinion 17T, spur gear 72T, bearing and retaining pin (STEP, STL)
    * **`/front_drive`**: Front pinion shaft (STEP, STL)
    * **`/motor_mount`**: Motor mount for 540 motors and its cap (STEP, STL, technical drawings)
    * **`/diff`**: Differential (case, ring gear 42T, inner gears, shims, bearing) and spool (STEP, STL)
    * **`/wishbone`**: Front and rear wishbones (STEP, STL, parameter file, technical drawings)
    * **`/front_corner`**: C-hubs, steering knuckles, axles and hex hubs at End A (STEP, STL, technical drawings, measurement sheet of the steering knuckle)
    * **`/rear_corner`**: Rear hub carriers, axles and hex hubs at End B (STEP, STL, technical drawing of the hub carrier)
    * **`/steering`**: Steering posts, bellcranks and steering bridge (STEP, STL, technical drawings)
    * **`/servo_mount`**: Floating servo mount: top plate, fixed post, floating post (STEP, STL, technical drawings)
  * **`/assembly`**: Assembly of the speedrun chassis (STEP) and the assembly drawing (PDF, PNG)
  * **`/studies`**: Design studies that are not part of the build, one subdirectory per study: dual motor, rear fork carrier, closed chassis plate
  * **`/3d_print_fdm`**: STL files of FDM printed parts for the car and a maintenance stand
  * Purchased parts (cup joints, diff outdrives, inner hinge pins, camber links, CVD drive shafts, steering links, servo link, servo horn, sway bars, dampers) are simplified models in the assembly only and have no part files.
* **`/docs`**: Static web dashboard for visualizing the latest setup configuration (GitHub Pages)
* **`/photos`**: Central directory for all image files
* **`/project`**: General project information, speedrun cookbook and session summary
  * **`/costs`**: Cost tracking
  * **`/follow_up_projects`**: Documentation of related follow-up projects
* **`/scripts`**: Automation scripts (ADR readme, setup drawing, dashboard data, merged specification)
  * **`/cad`**: CAD scripts (parts, assembly, checks, technical drawings, measurement sheets, print templates, DXF generation)
  * **`/calc`**: Calculation scripts
  * **`/plots`**: Plot scripts
* **`/setup_sheets`**: Vehicle setup configurations
* **`/specs`**: Specifications of the vehicle components and the merged specification `full_spec.yaml`
  * **`/electronics`**: Selection and specification of electronic components such as motors, electronic speed controllers, and batteries
  * **`/mechanics`**: Chassis design and specification of physical components
* **`/testing`**: Test results and performance measurement data
  * **`/error_list`**: Error logs and their resolutions
  * **`/tests`**: Logs and data of the test drives, speedrun sessions, RPM test and smoke test
* **`pyproject.toml`, `uv.lock`**: Python dependencies of the scripts, locked with [uv](https://docs.astral.sh/uv/): `uv sync` installs them (Python 3.12 or 3.13), `uv run python <script>` runs a script in this environment

## Repository automation
Maintaining the specifications, architecture decisions and setup sheets formatted as YAML files triggers automated processes:
* **Aggregation of specifications**: Individual hardware specifications are merged into the central specification file `specs/full_spec.yaml`.
* **Decision log**: Architecture decisions are automatically compiled into an overview sorted by ID (`architecture/README.md`).
* **Setup dashboard**: The setup dashboard on GitHub Pages shows the dark variant of the setup drawing. The latest setup sheet is also published there as data file (`docs/latest_setup.json`).
* **Setup drawing**: The latest setup sheet is converted to the technical drawing `photos/latest_setup_drawing.svg`, which is shown in this readme, and to a dark variant `docs/latest_setup_drawing.svg` for the setup dashboard.

Dependabot (`.github/dependabot.yml`) checks once a week the versions of the GitHub Actions used by these workflows and of the Python packages in `uv.lock`, and opens one pull request per group with all available updates (commit prefix `chore(deps)`, no release).

The bill of materials (`project/costs`) is maintained manually.

## Follow-up project: Telemetry system
This project is followed by an independent project concerned with the development of a telemetry data system based on an ESP32 microcontroller. The goal is the sensory recording and transmission of driving dynamics parameters of the RC vehicle.

[![GitHub repo](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/kleinnconrad/embedded.rc.telemetry)

## Copyright
* Copyright (c) 2026 Conrad Kleinn. All rights reserved.
* The designs, CAD files, source code, documentation, specifications and test results in this repository are not licensed for use by others. Using, copying, modifying or distributing them requires the written permission of the author.
* Third-party files in the `cad` directory are subject to the licenses of their authors (see the readme in that directory).
