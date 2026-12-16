# Scripts

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Regenerating the files](#regenerating-the-files)
* [DXF generation](#dxf-generation)

The directory `scripts/cad` contains the Python scripts that generate the CAD files. The scripts are run from the root directory of the repository. Without arguments, the scripts of the chassis plate read and write the files of the speedrun chassis plate, and the scripts of the bulkhead read and write the files of the lower bulkhead and the upper bulkhead. The option `--help` lists the arguments of each script. The required packages are defined in `pyproject.toml` in the root directory and locked in `uv.lock`: `uv sync` installs them (Python 3.12 or 3.13), `uv run python scripts/cad/<script>.py` runs a script in this environment.

| Script | Input | Output | Package |
|:---|:---|:---|:---|
| `geometry_from_step.py` | Source data: STEP file of the first wide plate without the longer window (`/speedrun_parts/chassis/chassis_plate_speedrun_wide`), geometry data of the T410R plate (`/speedrun_parts/chassis/chassis_plate`) | Geometry data of the first wide plate: its outline with the holes, cutouts and countersinks of the T410R plate. The option `--check` compares the rebuilt solid with the STEP file. | cadquery |
| `lengthen_motor_window.py` | Geometry data of the first wide plate | Geometry data of the speedrun chassis plate: motor window 10 mm longer toward End A (option `--length`) | None |
| `generate_solid.py` | Geometry data | STEP and STL file. Helper module: plates with edge chamfers and hole chamfers (speedrun top brace); outline wires (speedrun shock towers) | cadquery |
| `generate_dxf.py` | Geometry data | DXF file (see [DXF generation](#dxf-generation)) | ezdxf |
| `check_motor_window.py` | STEP files and geometry data of the speedrun chassis plate and of the first wide plate | Check results: solid, volume, section through the window, holes, distances to the countersinks | cadquery |
| `generate_window_preview.py` | Geometry data of the speedrun chassis plate and of the first wide plate | Preview image `photos/cad_chassis_speedrun_wide_motor10_preview.png` | matplotlib |
| `generate_print_template.py` | Geometry data of the speedrun chassis plate, of the first wide plate and of the T410R plate | Print template of the speedrun chassis plate (option `--plate motor10`). The option `--print-scale` sets the scale of the PDF viewer. | reportlab |
| `generate_top_brace_speedrun.py` | Geometry data of the T410R top brace (holes), parameter files of the bulkheads | All files of the speedrun top brace, drawing `photos/cad_top_brace_speedrun_drawing.png`, checks of the outline and of the fit to the bulkheads | cadquery, ezdxf, matplotlib, reportlab |
| `generate_shock_towers.py` | Parameter files of the bulkheads and of the shock towers (option `--tower front`, `rear` or `all`) | All files of the speedrun front and rear shock tower, drawings `photos/cad_shock_tower_front_drawing.png` and `photos/cad_shock_tower_rear_drawing.png`, checks of the fit to the bulkheads | cadquery, ezdxf, matplotlib, reportlab |
| `generate_pivot_blocks.py` | Parameter file of the pivot blocks, geometry data of the speedrun chassis plate, parameter files of the bulkheads | STEP and STL files of the pivot blocks, drawing `photos/cad_pivot_blocks_drawing.png`, checks of the mounting holes and of the clearance to the bulkheads | cadquery, matplotlib |
| `generate_driveshaft.py` | Parameter file of the driveshaft, parameter files of the bulkheads, STEP file of the speedrun chassis plate | STEP and STL files of the centre driveshaft, cup joint, rear pinion shaft, spur gear, bearing, motor mount with cap and diff outdrive, drawings `photos/cad_driveshaft_drawing.png`, `photos/cad_differential_drawing.png` and the assembly pictures of the rear and the front drive `photos/cad_drive_line_assembly.png`, checks of the play and of the fit | cadquery, matplotlib |
| `generate_wishbones.py` | Parameter file of the wishbones, parameter files of the pivot blocks and the bulkheads, geometry data and STEP file of the speedrun chassis plate | STEP and STL files of the front and rear wishbones and of the inner hinge pin, drawing `photos/cad_wishbones_drawing.png` with the letters of the measurements, checks of the clearance to the pivot blocks, the bulkheads and the chassis plate and of the play of the hinge pins | cadquery, matplotlib |
| `generate_measurement_sheets.py` | Parameter files of the wishbones and of the driveshaft | Measurement sheet `parts/parts_measurement_sheet.pdf` of the further own parts that are not measured yet (wishbones, bearing seat of the motor mount) | cadquery, matplotlib |
| `generate_camber_links.py` | Parameter file of the camber links (`generic_parts/camber_link_parameters.json`), parameter files of the shock towers and the bulkheads, wishbones | Model of the camber links in memory for the assembly (purchased parts, no part files), drawing `photos/cad_camber_links_drawing.png`, checks of the clearance to the shock towers, the bulkheads and the wishbones | cadquery, matplotlib |
| `generate_running_gear.py` | Parameter file of the running gear, parameter files of the driveshaft, the bulkheads, the shock towers and the camber links, wishbones | STEP and STL files of the own parts of the running gear (C-hubs and rear hub carriers with the edge treatment of `edge_treatment.py`), drawing `photos/cad_running_gear_drawing.png`, free steering angle, Ackermann, overlap check of all parts against each other and against the assembly (option `--no-check`) | cadquery, matplotlib |
| `edge_treatment.py` | Solid of a part, sizes, zones kept sharp | Chamfers on the sharp outer edges and radii in the sharp inner corners (several variants, the best one is kept; each kernel operation in a child process with a time limit; results cached in the temporary directory), report of the edges | cadquery |
| `generate_knuckle_measurement_sheet.py` | Parameter file of the running gear (knuckle of the front corner) | Measurement sheet `running_gear/front_corner/steering_knuckle_measurement_sheet.pdf` of the original steering knuckle (views of the model with the letters K1 to K21, table with the model values and the measured values) | cadquery, matplotlib |
| `generate_front_splitter.py` | Parameter file of the front splitter, geometry data and STEP file of the speedrun chassis plate, parameter file of the running gear (kingpin, wheels), assembly STEP file (check) | Geometry data, STEP, STL and DXF files of the splitter plate and the mounting plate, drawing `photos/cad_front_splitter_drawing.png`, checks of the overlap of the plates, the chassis plate, the screws and the body posts, of the clearance to the front tyres over the steering angle and the droop and of the overlap with the parts of the assembly at End A (option `--no-check`) | cadquery, ezdxf, matplotlib |
| `generate_battery_tray.py` | Parameter file of the battery tray, geometry data of the speedrun chassis plate, parameter file of the running gear (steering), assembly STEP file (check, picture) | STEP and STL files of the battery tray, drawing `photos/cad_battery_tray_drawing.png`, checks of the overlap with the parts of the assembly and of the left steering over the full angle of the bellcranks, distances to the top brace, the servo mount, the steering and the drive line (option `--no-check`) | cadquery, matplotlib |
| `generate_shaft_support.py` | Parameter file of the shaft support (`/speedrun_parts/shaft_support`), parameter files of the battery tray, the driveshaft and the lower bulkhead, hole pattern of the speedrun chassis plate, assembly STEP file (checks) | STEP and STL files of the shaft support and of the sleeve half, drawing `photos/cad_shaft_support_drawing.png`, checks of one valid solid, blind holes at H16 and H20, bearing axis on the shaft axis, bearing over the fixed pin, overlap with the assembly, distances and critical speed of the shaft (option `--no-check`) | cadquery, numpy, matplotlib |
| `generate_speedrun_assembly.py` | STEP file of the speedrun chassis plate with the longer motor window, parameter files of the bulkheads, of the shock towers, of the pivot blocks, of the driveshaft, of the wishbones, of the camber links, of the running gear, of the front splitter and of the shaft support (`car_parts_in_plate()` of `generate_shaft_support.py`), geometry data of the speedrun top brace | Assembly `assembly/speedrun_chassis_T410R.step`, volumes and masses, interference check of all parts | cadquery |
| `generate_assembly_drawing.py` | Assembly STEP file, parameter file of the running gear (wheel radius), parts of the assembly picture (`picture_parts` of `generate_speedrun_assembly.py`) | Assembly drawing `assembly/speedrun_chassis_T410R_technical_drawing.pdf` (one sheet A3, views and main dimensions read from the model), PNG of the sheet and `assembly/readme.md` (option `--date`) | cadquery, matplotlib |
| `generate_setup_views.py` | Assembly STEP file, parts of the assembly picture and the battery, model values of `generate_assembly_drawing.py` (wheels, axles), latest setup sheet (motor size, gears, read with `scripts/generate_setup_drawing.py`) | Views of the speedrun chassis for the setup drawing (`scripts/generate_setup_drawing.py`): side view, plan view, view from End A and from End B (hidden line removal, without the velcro straps, the spur gear and the wheels; motor and ESC as simplified bodies) and the reference values of the model, `assembly/speedrun_chassis_T410R_setup_views.json` | cadquery, numpy, pyyaml |
| `render_speedrun_assembly.py` | Parts of the assembly picture (`picture_parts` of `generate_speedrun_assembly.py`, with the centre shaft support), wheel bearings and hex hubs of the running gear (position of the wheels) | Rendered pictures `photos/cad_speedrun_chassis_assembly.png` (assembly picture, with the wheels), `photos/cad_speedrun_chassis_assembly_no_tyres.png` and the further views `photos/cad_speedrun_chassis_assembly_side.png`, `..._top.png`, `..._end_a.png`, `..._end_b.png` and `..._drive_line.png` (Cycles renders with materials and light, wheels as simple bodies for the picture only; options `--reuse`, `--views`, `--size`, `--samples`; run with `uv run --with bpy`, Python 3.13) | cadquery, bpy |
| `generate_kingpin_stack_drawing.py` | Assembly STEP file, parameter file of the running gear (knuckle, sleeves, washers) | Explanation picture `generic_parts/front_corner/kingpin_sleeves_and_washers.png`: section through the kingpin axis of the front right corner with the brass spacer sleeves and the washers M3 to buy (shown in the readme of `generic_parts/front_corner`) | cadquery, matplotlib |
| `generate_bridge_joint_drawing.py` | Assembly STEP file, parameter file of the running gear (bellcrank, bridge, sleeves, washers) | Explanation picture `generic_parts/steering/bridge_joint_sleeves_and_washers.png`: section through the 3 holes of the right bellcrank with the joint of the bridge (brass spacer sleeve and washers M3 to buy; shown in the readme of `generic_parts/steering`) | cadquery, matplotlib |
| `generate_bulkhead_lower.py` | Parameter file of the lower bulkhead | STEP and STL file, test print STL file, geometry checks | cadquery |
| `generate_bulkhead_drawings.py` | STEP, STL and parameter file of the lower bulkhead | Preview image `photos/cad_bulkhead_lower_preview.png` and measurement sheet (PDF) | cadquery, matplotlib |
| `generate_bulkhead_upper.py` | Parameter files of the upper and the lower bulkhead | STEP and STL file of the upper part, test print STL file, assembly STEP file, interference check, geometry checks | cadquery |
| `generate_bulkhead_upper_drawings.py` | Parameter files, photos of the original upper part | Preview image `photos/cad_bulkhead_upper_preview.png` and measurement sheet of the original upper part (PDF) | cadquery, matplotlib |
| `generate_bulkhead_technical_drawings.py` | STEP, STL and parameter files of the lower and the upper bulkhead | Technical drawings of both parts (PDF, A3, 2 sheets each, and one PNG per sheet) in `/speedrun_parts/bulkhead` | cadquery, matplotlib |
| `generate_technical_drawings.py` | STEP files of the speedrun chassis plate, top brace, shock towers, pivot blocks, motor mount and cap, C-hubs (right and left), steering knuckle, rear hub carrier, the 2 plates of the front splitter, wishbones and the centre shaft support; hole tables of the plates; parameter file of the running gear (frames of the C-hub, the knuckle and the rear hub carrier) | Technical drawings (PDF, A3, 2 or 3 sheets, one PNG per sheet) and a readme with the sheets in the directory of each part. Scale and layout follow from the size of the part; the holes are read from the STEP files | cadquery, matplotlib |
| `technical_drawing.py` | – (module) | Helpers of the technical drawings: projection with hidden line removal, sections, dimensions, hole finder (cylinders and countersinks along any axis), hole table, title block | cadquery, matplotlib |
| `mesh_views.py` | None | Helper module: shaded views of STL files and assemblies, used by the drawing scripts of the bulkheads | matplotlib |
| `palette.py` | None | Helper module: colour scheme of the CAD pictures (blue and grey shades, one colour per group of parts), used by the picture scripts | – |
| `step_assembly.py` | Assembly STEP file | Helper module: parts of an assembly STEP file with name, shape and colour, used by the checks and pictures of the centre shaft support and the battery tray | cadquery, OCP |

## Regenerating the files
The following commands regenerate the files of the speedrun chassis plate in this order:

```bash
python scripts/cad/geometry_from_step.py --check
python scripts/cad/lengthen_motor_window.py
python scripts/cad/generate_solid.py cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_T410R_speedrun_wide_motor10
python scripts/cad/generate_dxf.py cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_T410R_speedrun_wide_motor10.dxf
python scripts/cad/check_motor_window.py
python scripts/cad/generate_window_preview.py
python scripts/cad/generate_print_template.py --plate motor10
```

* The regenerated geometry data, STL files and images are identical to the files in the repository. The STEP, DXF and PDF files differ only in header data such as the creation date and internal IDs.
* The STEP and STL files of the first wide plate (`/speedrun_parts/chassis/chassis_plate_speedrun_wide`) are source data and are not regenerated.

Both generators of the bulkheads check the solid after each run:
* **Enclosure check:** the intended openings (parting face, lip openings, end of the pinion seat, floor opening below the ring gear) are closed with plugs. The gear cavity must then be a closed void. If it is not, the part has an unwanted opening to the outside.
* **Thin slits and walls:** faces without a common edge that are closer than 0.25 mm (exact distance between the faces). Each pair is reported as a slit (void between the faces), a wall (material between the faces) or a narrow face (the faces are separated by other faces, not by a gap, for example the flat of 0.2 mm between a radius and the end of a block). In a slit or a wall, the point between the two faces is about half the distance away from the surface. Current result: lower part 14 narrow faces (6 at the inside radii, 8 at the ends of stopped edge chamfers), upper part 20 narrow faces (16 at the ends of stopped edge chamfers, 4 at the ends of the root radius beside the narrowed wall); no slits and no walls.
* **Inside corners:** number of vertical inside corners without a radius that are longer than 1 mm (shorter ones occur at the ends of stopped edge chamfers). Current result: 0 in both parts.
* **Edge chamfers:** number and length of the edges with edge chamfers, with stopped edge chamfers and of the edges left as they are, with a list of the edges left as they are.
* **Functional check:** comparison with the model without edge treatment, which has the verified inside of the part (see [edges of the outer shape](bulkhead_lower.md#design-of-the-lower-bulkhead)). No added or removed material may touch the cavities, bearing seats, holes or recesses, no material may be added in the keep-out zones, and no radius may reach lower or higher than the material beside it.
* **Interference** of the lower and the upper part (upper generator).

The following commands regenerate the files of the bulkheads from the parameter files (lower part first) and the files of the speedrun top brace and the assembly of the speedrun chassis:

```bash
python scripts/cad/generate_bulkhead_lower.py
python scripts/cad/generate_bulkhead_drawings.py
python scripts/cad/generate_bulkhead_upper.py
python scripts/cad/generate_bulkhead_upper_drawings.py
python scripts/cad/generate_bulkhead_technical_drawings.py
python scripts/cad/generate_top_brace_speedrun.py
python scripts/cad/generate_shock_towers.py
python scripts/cad/generate_pivot_blocks.py
python scripts/cad/generate_driveshaft.py
python scripts/cad/generate_wishbones.py
python scripts/cad/generate_camber_links.py
python scripts/cad/generate_measurement_sheets.py
python scripts/cad/generate_running_gear.py
python scripts/cad/generate_front_splitter.py
python scripts/cad/generate_shaft_support.py
python scripts/cad/generate_speedrun_assembly.py
python scripts/cad/generate_assembly_drawing.py
python scripts/cad/generate_setup_views.py
python scripts/cad/generate_technical_drawings.py
```

## DXF generation
The script `scripts/cad/generate_dxf.py` generates the DXF file of the speedrun chassis plate for CNC manufacturing from its geometry data (`*_geometry.json`, same directory):

```bash
python scripts/cad/generate_dxf.py cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_speedrun_wide_motor10_geometry.json cad/speedrun_parts/chassis/chassis_plate_speedrun_wide_motor10/chassis_plate_T410R_speedrun_wide_motor10.dxf
```

* The DXF file contains the layers `OUTLINE` (outer contour), `CUTOUT` (motor window and slot), `HOLE_THROUGH` (through holes Ø3.2 mm), `CSK_BOTTOM_INFO` (countersink diameter Ø6.2 mm on the bottom face, for information only) and `NOTES` (empty).
* The generated geometry is identical to the existing DXF file. Only the creation date and internal IDs of the file differ.
* The DXF files of the speedrun top brace and the speedrun shock towers are written by their own generators.
