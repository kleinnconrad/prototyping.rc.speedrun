# Front corner: technical drawings of the C-hubs and the steering knuckle

## Table of contents
* [Caster of the front corner: split between C-hub and caster block](#caster-of-the-front-corner-split-between-c-hub-and-caster-block)
* [Kingpin of the C-hub: sleeves and washers to buy](#kingpin-of-the-c-hub-sleeves-and-washers-to-buy)
* [Overview](#overview)
* [Front C-hub, right](#front-c-hub-right)
* [Front C-hub, left](#front-c-hub-left)
* [Front steering knuckle (same part on both sides)](#front-steering-knuckle-same-part-on-both-sides)
* [Files](#files)
* [Generating the drawings](#generating-the-drawings)

## Caster of the front corner: split between C-hub and caster block
The front corner has 10 degrees of caster (setup sheet 4). The caster comes from 2 parts:

| Part | Caster | Folder |
|:---|:---|:---|
| C-hub (right and left, this folder) | 4 degrees, built in between the bore of the outer hinge pin and the kingpin bores, as the stock T410R C-hub | `front_corner` |
| Caster pivot block (End A, outer) | 6 degrees: the bores of the front hinge pins lie 4.12 mm higher than on the short block, so the front hinge pins rise toward End A and the whole front corner (wishbones, C-hubs, knuckles, wheels) turns with them | [`pivot_block`](../pivot_block/readme.md#caster-block) |
| Total in the car | 10 degrees (top of the kingpin toward the middle of the car) | |

**Issue with 10 degrees in the C-hub** (first version, MJF test print in the test car, owner 2026-12-01):
* The first C-hub had the full 10 degrees built in, the front hinge pins were horizontal.
* The lower kingpin bore has to stay inside the lower arm of the C-hub, which sits between the rails of the wishbone. With 10 degrees the kingpin axis runs far toward the front at the height of the lower arm, so the axle had to lie 2.0 mm behind the middle of the wishbone: the wheel moved backward, the wishbone stayed where it was.
* Result: the lower front edge of the front outer lug of the wishbone was 23.7 mm from the axle and rubbed on the inside of the rim, also straight ahead. The original car with the stock C-hub and the same rims does not rub.

**Fix** (owner, 2026-12-01 and 2026-12-02):
* Less caster in the C-hub moves the axle forward over the wishbone. With 4 degrees the lower kingpin bore lies at the same place in the lower arm as with 5 degrees (walls 1.74 mm front, 3.06 mm rear).
* The rest of the caster comes from the front hinge pins, tilted by the caster pivot block. The original car gets this tilt from shims under the front pivot block; here a shim under the short block would run into the lower bulkhead, so the block itself has the higher bores.
* Distance of the lug corner from the axle, straight ahead (model):

| Caster in the C-hub | Axle behind the middle of the wishbone | Lug corner to the axle |
|:---|:---|:---|
| 10 degrees, pins horizontal (printed, rubbed) | 2.0 mm | 23.69 mm |
| 5 degrees + 5 degrees from the caster block (2026-12-01) | 0.5 mm | 22.83 mm |
| 4 degrees + 6 degrees from the caster block (2026-12-02, current) | 0.27 mm | 22.70 mm |

* Status: the C-hubs with 4 degrees are verified (owner, 2026-12-02); the caster block is not printed yet. Check the clearance between the wishbone and the rim on the car (inner diameter of the rim of the owner: 45.25 mm). The model does not contain the wheels; the open points are listed in the [CAD readme](../../readme.md#running-gear).
* Side effect of the tilt: the edges of the end faces of the tube on the inner hinge pin touch the faces of the inner front pivot block (0.79 mm³ in the model), as on the original car with shims.

## Kingpin of the C-hub: sleeves and washers to buy
Owner (2026-11-22): the knuckle mounts to the C-hub with standard parts instead of the Carten flanged sleeves. Per kingpin a plain brass spacer sleeve and a washer M3 take the place of the flanged sleeve.

**Parts to buy for the kingpins (per car: 2 C-hubs, 2 knuckles):**

| Quantity per car | Part | Size | Note |
|:---|:---|:---|:---|
| **4** | **Brass spacer sleeve without thread** (German: Distanzhülse or Distanzrolle, Messing, for M3) | **Ø4.8 mm outside, Ø3.2 mm inside, 4.0 mm long** | 2 per C-hub (2 more of the same sleeve for the joints of the steering bridge, see the [steering readme](../steering/readme.md#bridge-joint-sleeves-and-washers-to-buy)). Length 4.0 to 4.1 mm: the sleeve stands 0.1 mm proud of the C-hub; at 3.9 mm or less the screw head or the ball stud presses on the C-hub. A length of 4.0 mm was not found as a stock part in a web search (2026-11-22): RS PRO sells Ø4.8 x Ø3.2 mm in the lengths 6, 10, 20 and 25 mm (6 mm: RS 606-759); no listing was found for Conrad, Bauhaus or Hornbach (to be checked in the store). Shorten a 6 mm sleeve to 4.0 mm (see below). |
| **4** | **Washer M3 DIN 125-A (ISO 7089)** | **Ø3.2 mm inside, Ø7 mm outside, 0.5 mm thick** | 2 per C-hub. Steel or stainless steel; no plastic washers (other thickness). Standard part at DIY stores and Conrad. |
| 2 | Socket head screw M3x8 DIN 912 (ISO 4762) | M3 x 8 mm | Bottom kingpin, 1 per C-hub. Not M3x10: it reaches into the entry bore of the knuckle. |
| 2 | Ball stud 4.8x9 of the camber link | Ball Ø4.8 mm, thread M3 | Top kingpin, 1 per C-hub (as the original part). |

Shortening a 6 mm sleeve to 4.0 mm: file or grind one end face flat and square to the axis, deburr the bore and the outer edge, check the length with a caliper (4.0 to 4.1 mm).

![Kingpin of the front C-hub: section through the kingpin axis with the brass spacer sleeves and the washers](kingpin_sleeves_and_washers.png)

How it works:
* The Carten sleeve has a shank and a flange in one piece: the shank turns in the bore of the C-hub, the flange runs on the arm of the C-hub.
* Here the washer takes the place of the flange: the washer lies on the boss of the knuckle, the sleeve lies on the washer and passes through the bore of the C-hub.
* The screw M3x8 (bottom) and the ball stud (top) are screwed into the bores 2.7 mm of the knuckle bosses (thread formed by the screw) and clamp sleeve and washer to the boss. Knuckle, washer, sleeve and screw turn together as one unit.
* Radial bearing: the sleeve Ø4.8 mm turns in the bore Ø4.9 mm of the C-hub. Axial bearing: the washer slides on the face of the C-hub arm toward the boss.
* Gap between the boss and the C-hub: 0.55 mm = washer 0.5 mm + play 0.05 mm. The C-hub has no counterbores.
* The sleeves stand 0.1 mm proud of the top face and of the bottom face of the C-hub: the screw head and the ball stud bear only on the sleeve, the knuckle moves freely.

Assembly:
1. Put a washer on each boss of the knuckle (a little grease holds it).
2. Slide the knuckle with the washers into the C-hub from the wheel side.
3. Insert the sleeves into the bores of the C-hub from above and from below, onto the washers.
4. Screw in the ball stud (top) and the screw M3x8 (bottom). The knuckle must turn freely; if it does not, check the length of the sleeves and ream the bore Ø4.9 mm.
5. Press in the bearings and insert the axle.

## Overview
* Technical drawings for manufacturing. The views and sections are projected from the STEP files (hidden line removal); the hole table is read from the STEP files.
* The STEP file is the master geometry. Dimensions that are not shown on the drawing are taken from the model.
* Format: A3 landscape, first angle projection, scale per part (title block). The PDF files are for printing and for the order, the PNG files show the sheets on this page.
* Description, sources and status of the parts: [CAD readme](../../readme.md#running-gear).
* Values marked as proposal on the drawings (fits, materials to be defined) are confirmed before the order.
* This page is generated by `scripts/cad/generate_technical_drawings.py`.

## Front C-hub, right
Material: Nylon PA12 (MJF 3D print, test part). Quantity: 1. Status: verified (owner, 2026-12-02); caster 4 deg. Scale of the views: 2:1. 4 holes in the hole table.

**Sheet 1:** views, main dimensions, labels of the holes

![Front C-hub, right, technical drawing, sheet 1](c_hub_end_a_right_technical_drawing_sheet_1.png)

**Sheet 2:** sections

![Front C-hub, right, technical drawing, sheet 2](c_hub_end_a_right_technical_drawing_sheet_2.png)

**Sheet 3:** hole table and notes

![Front C-hub, right, technical drawing, sheet 3](c_hub_end_a_right_technical_drawing_sheet_3.png)

## Front C-hub, left
Material: Nylon PA12 (MJF 3D print, test part). Quantity: 1. Status: verified (owner, 2026-12-02); caster 4 deg. Scale of the views: 2:1. 4 holes in the hole table.

**Sheet 1:** views, main dimensions, labels of the holes

![Front C-hub, left, technical drawing, sheet 1](c_hub_end_a_left_technical_drawing_sheet_1.png)

**Sheet 2:** sections

![Front C-hub, left, technical drawing, sheet 2](c_hub_end_a_left_technical_drawing_sheet_2.png)

**Sheet 3:** hole table and notes

![Front C-hub, left, technical drawing, sheet 3](c_hub_end_a_left_technical_drawing_sheet_3.png)

## Front steering knuckle (same part on both sides)
Material: Metal print (sintering) recommended; MJF PA12 not stable enough. Quantity: 2 (the left one turned upside down). Status: verified; changed after the MJF test (2026-12-04). Scale of the views: 2:1. 4 holes in the hole table.

**Sheet 1:** views, main dimensions, labels of the holes

![Front steering knuckle (same part on both sides), technical drawing, sheet 1](steering_knuckle_end_a_technical_drawing_sheet_1.png)

**Sheet 2:** sections

![Front steering knuckle (same part on both sides), technical drawing, sheet 2](steering_knuckle_end_a_technical_drawing_sheet_2.png)

**Sheet 3:** hole table and notes

![Front steering knuckle (same part on both sides), technical drawing, sheet 3](steering_knuckle_end_a_technical_drawing_sheet_3.png)

## Files
| File | Content |
|:---|:---|
| `c_hub_end_a_right_technical_drawing.pdf` | Front C-hub, right: technical drawing, 3 sheets A3 |
| `c_hub_end_a_right_technical_drawing_sheet_1.png`, `c_hub_end_a_right_technical_drawing_sheet_2.png`, `c_hub_end_a_right_technical_drawing_sheet_3.png` | The sheets as images (150 dpi) |
| `c_hub_end_a_right.step` | Master geometry of the part |
| `c_hub_end_a_left_technical_drawing.pdf` | Front C-hub, left: technical drawing, 3 sheets A3 |
| `c_hub_end_a_left_technical_drawing_sheet_1.png`, `c_hub_end_a_left_technical_drawing_sheet_2.png`, `c_hub_end_a_left_technical_drawing_sheet_3.png` | The sheets as images (150 dpi) |
| `c_hub_end_a_left.step` | Master geometry of the part |
| `steering_knuckle_end_a_technical_drawing.pdf` | Front steering knuckle (same part on both sides): technical drawing, 3 sheets A3 |
| `steering_knuckle_end_a_technical_drawing_sheet_1.png`, `steering_knuckle_end_a_technical_drawing_sheet_2.png`, `steering_knuckle_end_a_technical_drawing_sheet_3.png` | The sheets as images (150 dpi) |
| `steering_knuckle_end_a.step` | Master geometry of the part |
| `kingpin_sleeves_and_washers.png` | Explanation picture of the kingpin: section through the kingpin axis with the sleeves and the washers to buy |

## Generating the drawings
The drawings are generated from the STEP files (from the root directory of the repository; packages cadquery and matplotlib). After a change of a part, its generator runs first, then:

```bash
python scripts/cad/generate_technical_drawings.py
```

The option `--part` generates the drawings of the given parts (keys separated by commas: `c_hub`, `c_hub_left`, `steering_knuckle`), the option `--date` sets the date in the title block.

The explanation picture of the kingpin is generated from the assembly STEP file (after `scripts/cad/generate_speedrun_assembly.py`):

```bash
python scripts/cad/generate_kingpin_stack_drawing.py
```
