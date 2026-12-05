# Speedrun battery tray

Part of the [CAD documentation](../readme.md).

## Table of contents
* [Design of the speedrun battery tray](#design-of-the-speedrun-battery-tray)
* [Files and open points of the speedrun battery tray](#files-and-open-points-of-the-speedrun-battery-tray)

* **Author:** [@kleinnconrad](https://github.com/kleinnconrad)
* **Description:** Speedrun battery tray for the LiPo Absima GreenHorn V2 3S 5000 mAh 50C hardcase (`specs/electronics/battery/spec_battery.yaml`) on the left side of the car, fixed with 4 countersunk screws M3x6 from below through H11, H12, H22 and H23 of the speedrun chassis plate (owner). 2 velcro straps 20 mm (owner) hold the battery from left to right. MJF 3D print in nylon PA12 (owner).
* **Status:** $\color{green}\checkmark$ Verified by the owner (2026-11-20). The battery dimensions are taken from the manufacturer, the holes from the ordered chassis plate. Ordered as MJF 3D print in nylon PA12 (owner, 2026-11-24); manufactured, works well in the car (owner, 2026-12-04).

## Design of the speedrun battery tray
![Speedrun battery tray: tray alone, tray with the battery and the straps in the car beside the top brace and behind the steering, section across the car at a strap](../../photos/cad_battery_tray_drawing.png)

| Item | Model | Source |
|:---|:---|:---|
| Battery | 138 x 46 x 35 mm, 370 g; on the tray at x = -58.0 to -12.0 mm, y = 76.2 to 214.2 mm, z = 6.0 to 41.0 mm above the bottom face of the chassis plate | Spec (manufacturer) |
| Position across the car | The top brace (lower face 34.6 mm above the bottom face of the chassis plate) reaches to x = -7.5 mm and widens near the rear end of the battery; the battery stands beside it, 2.5 mm further out than centred on the holes: 3.1 mm clearance (straps 3.0 mm) | Check |
| Floor | 4.0 mm on the top face of the chassis plate, 153.8 x 57.0 mm (with the ears at the straps), windows for mass | Design |
| End stops and walls | End stops 8 mm high at both ends of the battery (they hold it along the car and contain the blind holes), side walls 6 mm high, interrupted at the straps; 0.5 mm clearance all around the battery. The leads at the end face of the battery stay free above the end stops | Design |
| Fixing | 4 countersunk screws M3x6 from below through the countersinks of H11, H12, H22 and H23 into blind holes Ø2.5 x 4.5 mm in the end stops (4.0 mm of thread, formed by the screws or tapped M3) | Owner |
| Straps | 2 velcro straps 20 mm, 80 mm apart (y = 105.2 and 185.2 mm): over the battery, down through a slot beside the battery on each side (24 x 4.5 mm, chamfer 0.8 mm at the top) and through a channel under the floor (24 x 2.5 mm), so each strap wraps battery and floor. Lay the straps into the channels before the tray is screwed on, or push them through | Owner (width, easy threading), design |
| Edges | Chamfer 0.3 mm on each sharp outer edge (owner, 2026-11-22: chamfers only, parameter `edge_chamfer`): 162 chamfers of 0.3 mm and 5 of 0.2 mm where the faces are too narrow; 1 edge of 0.7 mm at the rear end face, where the floor meets the end stop, stays sharp. The chamfers 0.8 mm at the tops of the strap slots stay as they are | Owner |
| Mass | 24.1 cm³, approx. 24 g in nylon PA12 | Model |

* **Checks** of `generate_battery_tray.py`: no overlap of the tray, the battery and the straps with the parts of the assembly; left steering (bellcrank with ball and screw, bridge with its sleeves, washers, screws and lock nuts, rod end of the servo link) turned over the full angle of the bellcranks (±41.2 degrees): no contact, smallest distance 2.4 mm. Distances: top brace 3.1 mm (battery), 3.0 mm (straps); servo mount top plate 16 mm and more; centre driveshaft 7.5 mm; cup joint at End B 6.0 mm; motor mount 3.7 mm; lock nut under the left bellcrank 2.8 mm.
* **Manufacturing:** MJF 3D print, bottom face down. [Technical drawing](../speedrun_parts/battery_tray/readme.md).

## Files and open points of the speedrun battery tray
All files are stored in the directory `/speedrun_parts/battery_tray` and are generated with `generate_battery_tray.py` from `battery_tray_parameters.json` (see [scripts](scripts.md)), in the coordinates of the chassis plate (position in the car).

| File | Content |
|:---|:---|
| `battery_tray_speedrun.step`, `.stl` | Battery tray in the position in the car |
| `battery_tray_parameters.json` | All dimensions, each with its source and a note |
| `battery_tray_speedrun_technical_drawing.pdf` and the PNG files | Technical drawing (A3, 2 sheets) |

Open points:
* Height of the battery: its top lies 41.0 mm above the bottom face of the chassis plate (the floor adds 4.0 mm); the clearance to the body is not checked (body not modelled).
* Dimensions of the battery: from the manufacturer; the radius of the vertical edges and the position of the leads are assumed. A caliper value of the battery confirms the pocket (138 + 1.0 by 46 + 1.0 mm).
* The battery (370 g) is not in the mass total of the speedrun parts.
