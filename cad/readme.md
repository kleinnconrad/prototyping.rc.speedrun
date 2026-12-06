# CAD and 3D print files

## Table of contents
* [Overview](#overview)
* [Directories](#directories)
* [Documentation](#documentation)
* [Regenerating the files](#regenerating-the-files)
* [3D printed parts](#3d-printed-parts)
* [Sources](#sources)

## Overview
This directory contains the CAD model of the 1:10 RC car Carten T410R with the speedrun chassis of this project.

![Speedrun chassis: complete build with the drive line, the wishbones and the running gear](../photos/cad_speedrun_chassis_assembly_no_tyres.png)

* **Speedrun parts:** chassis plate, top brace, bulkheads, shock towers, front splitter, battery tray and centre shaft support, designed in this project for speeds over 130 km/h.
* **Further own parts:** drive line, pivot blocks, wishbones and running gear, the owner's own design, partly based on the T410R.
* **Purchased parts:** contained in the assembly as simplified models only, without part files.
* **CAD tool:** [CadQuery](https://github.com/CadQuery/cadquery). The scripts in `scripts/cad` generate all own parts from parameter files and geometry data.
* **Ends of the car:** End A is the front (steering, front splitter), End B the rear (motor mount, spur gear).
* **Picture:** the picture is rendered, without the wheels, and is an illustration, not a source of data. The picture with the wheels and further views: [assembly](docs/assembly.md).
* **License:** own files are not licensed for use by others, all rights are reserved (see the root readme). Third-party files are subject to the licenses of their authors (see [sources](#sources)).

## Directories

| Directory | Content |
|:---|:---|
| `speedrun_parts` | Speedrun chassis plate, speedrun top brace, bulkheads, shock towers, front splitter, battery tray, centre shaft support |
| `generic_parts` | Further own parts: drive line, pivot blocks, wishbones, running gear |
| `assembly` | Assembly of the speedrun chassis (STEP) and assembly drawing |
| `studies` | Design studies that are not part of the build, one subdirectory with a readme per study |
| `3d_print_fdm` | STL files of FDM printed parts for the car and a maintenance stand |
| `docs` | Documentation of the parts, the assembly and the scripts |

The directory of each part contains its STEP, STL and DXF files, its parameter file and its technical drawings. The full list: [directory structure and conventions](docs/directories.md).

## Documentation

| Topic | Document |
|:---|:---|
| Parts lists with quantity, status, material and mass | [Parts of the speedrun chassis](docs/parts.md) |
| Assembly pictures, assembly file, interference check | [Assembly of the speedrun chassis](docs/assembly.md) |
| Test car, test prints, manufacturing | [Test car and manufacturing](docs/manufacturing.md) |
| Speedrun chassis plate | [Speedrun chassis plate (wide) with longer motor window](docs/chassis_plate.md) |
| Speedrun top brace | [Speedrun top brace](docs/top_brace.md) |
| Bulkheads | [Lower bulkhead](docs/bulkhead_lower.md), [upper bulkhead](docs/bulkhead_upper.md) |
| Speedrun shock towers | [Speedrun shock towers](docs/shock_towers.md) |
| Speedrun front splitter | [Speedrun front splitter](docs/front_splitter.md) |
| Speedrun battery tray | [Speedrun battery tray](docs/battery_tray.md) |
| Centre shaft support | [Centre shaft support](docs/shaft_support.md) |
| Pivot blocks | [Pivot blocks](docs/pivot_blocks.md) |
| Drive line | [Centre driveshaft and drive line](docs/drive_line.md), [differentials](docs/differentials.md) |
| Wishbones | [Wishbones](docs/wishbones.md) |
| Running gear (C-hubs, knuckles, hub carriers, steering, servo mount, dampers) | [Running gear](docs/running_gear.md) |
| Scripts and their inputs and outputs | [Scripts](docs/scripts.md) |
| Design studies | [Dual motor](studies/dual_motor/readme.md), [rear fork carrier](studies/rear_fork_carrier/readme.md), [closed chassis plate](studies/chassis_plate_closed/readme.md) |

The technical drawings of a part are shown in the readme of its directory.

## Regenerating the files
The scripts run from the root directory of the repository:

```bash
uv sync
uv run python scripts/cad/<script>.py
```

The scripts, their order and their outputs are listed in [scripts](docs/scripts.md).

## 3D printed parts
All files are stored in the directory `/3d_print_fdm`.

| File | Part | Author | Status |
|:---|:---|:---|:---|
| `fan_mount.stl` | Mount for the 40 mm motor fan from Hobbywing (60 x 50 x 18 mm, 40 mm air opening) | [@kleinnconrad](https://github.com/kleinnconrad) (own design) | Not in use: the motor cooling was removed, since the motor does not heat up significantly during speedruns (ADR-007) |
| `fan_mount_30mm.stl` | Mount for a 30 mm motor fan (15 x 30 x 18.6 mm, approx. 2.6 g in PETG). The base is taped to the middle bar of the speedrun top brace, with the front flush with the edge of the bar on the motor side. A side face of the fan is taped to the front at 90 degrees, so the fan lies flat over the motor and blows down onto it. The fan (10 mm thick) can sit 3 to 8 mm above the motor; with the top faces flush the gap is 8 mm. Print with the front on the bed, no supports | [@kleinnconrad](https://github.com/kleinnconrad) (own design) | New, not printed yet |
| `lipo_mock.stl` | Placeholder in the size of a 3S hardcase LiPo battery, for planning installations, electronics and cable management | [@kleinnconrad](https://github.com/kleinnconrad) (own design) | Planning aid |
| `stojan_3dprint_25.stl` | Maintenance stand for RC cars (scale 1:10) for repairs and setup work | [@Upgrade25](https://www.printables.com/@Upgrade25) | In use |
| `T410R_DIFFUSOR_V2_2.stl` | Rear diffuser for the Carten T410R (120 x 70 x 18 mm) | [3DMaxi](https://cults3d.com/en/users/3DMaxi/3d-models) | Printed and mounted on the car; private use only (see [sources](#sources)) |

---

## Sources

The instruction manual of the Carten T410R is not stored in this repository (copyright of the manufacturer). It is available from the manufacturer and from distributors:

* **Manufacturer:** [Carten](https://www.carten-rc.com)
* **Download page of a distributor:** [Blaze-RC downloads](http://blazerc.com/download) ("CARTEN T410 Instruction Manual-FINAL", also covers the T410R)

The RC maintenance stand (`stojan_3dprint_25.stl`) is not mine. The original files and all credits go to the original designer on printables:

* **Original model:** [RC car maintenance stand 1:10 on printables](https://www.printables.com/model/1200600-rc-car-maintenance-stand-110/files)
* **Designer profile:** [Upgrade25](https://www.printables.com/@Upgrade25)

The rear diffuser (`T410R_DIFFUSOR_V2_2.stl`) is not mine. The original file and all credits go to the original designer on Cults3D:

* **Designer profile:** [3DMaxi on Cults3D](https://cults3d.com/en/users/3DMaxi/3d-models)
* **License:** The license of the author covers private use only. The copyright notice of this repository does not apply to this file.
