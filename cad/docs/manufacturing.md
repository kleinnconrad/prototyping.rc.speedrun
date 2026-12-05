# Test car and manufacturing

Part of the [CAD documentation](../readme.md).

The MJF prints (nylon PA12) of the test parts are installed in the test car (owner, 2026-12-01).

<table><tr>
<td colspan="2"><img src="../../photos/test_car_side_view.jpg" alt="Test car without wheels: side view with the MJF printed parts" width="728"></td>
</tr><tr>
<td><img src="../../photos/test_car_rear_end_top_view.jpg" alt="Test car without wheels: rear end from above with the MJF printed bulkheads, rear wishbones and rear hub carriers" width="360"></td>
<td><img src="../../photos/test_car_front_end_top_view.jpg" alt="Test car without wheels: front end from above with the MJF printed bulkheads, front wishbones, C-hubs and steering knuckles" width="360"></td>
</tr></table>

The photos show the test car without the wheels. Grey parts: MJF prints.
* Top: side view, rear end (End B) on the left, front end (End A) on the right.
* Bottom left: rear end (End B) from above with the bulkheads, the rear wishbones and the rear hub carriers (printed before the change).
* Bottom right: front end (End A) from above with the bulkheads, the front wishbones and the C-hubs with the steering knuckles (C-hubs printed before the caster change), the steering and the front bumper.

**Fit in the test car**
* The MJF parts fit in the test car: lower and upper bulkheads, C-hubs, steering knuckles and wishbones (owner).
* Steering knuckle (owner, 2026-12-04): the MJF print in nylon PA12 is not stable enough. In the test car the steering arm broke off the bearing tube. Changed after the test: bearing seats 10.4 mm (before 10.0 mm), bearing tube 0.5 mm shorter at the outer end, where the outer bearing sits (see [running gear](running_gear.md)).
* Exception: the rear hub carrier. With the wheel mounted, the rear wishbone touched the rim. The hub carrier is changed (bearing tube 2 mm lower, upper part 2 mm higher, see [running gear](running_gear.md)); the changed part is manufactured, works well in the car (owner, 2026-12-04).
* Front corner (owner, 2026-12-01): the front of the front wishbones rubbed on the rims, also straight ahead (the original part with the same rims does not). Cause: the caster of 10 degrees built into the C-hub; the axle had to lie 2.0 mm behind the middle of the wishbone, so the lower front edge of the front outer lug was 23.7 mm from the axle. Changed: 5 + 5 degrees (2026-12-01: 22.8 mm), then 4 degrees in the C-hub as the stock T410R C-hub and 6 degrees from the front hinge pins (owner, 2026-12-02; caster pivot block, see [pivot blocks](pivot_blocks.md)): 22.7 mm (1.0 mm more room than with 10 degrees; the 3 mm asked for are not reached, see [running gear](running_gear.md)). The C-hubs with 4 degrees are verified (owner, 2026-12-02); the caster block is not printed yet.

**Tolerances: be careful**
* Several interfaces are based on caliper values and photos of the original parts (positions from photos: accuracy approx. ±0.5 mm). The MJF process tolerance is approx. ±0.3 mm (technical drawings).
* Bores for pins and sleeves can be undersized after the print: ream them to size instead of pressing parts in (C-hub Ø3.0 mm, rear hub carrier Ø3.1 mm, wishbones Ø3.2 mm, kingpin bores of the C-hub and bores of the steering bridge Ø4.9 mm). Check the bearing seats (press fits) and the threads before the assembly.
* Check each part on the car before use. The rear hub carrier was verified with a 3D print of the owner and still needed a change after the test in the car.

**Manufacturing: MJF print recommended**
* Recommendation (owner, 2026-12-01): make the three-dimensional parts only as MJF 3D prints in nylon PA12 (bulkheads, C-hubs, hub carriers, wishbones, pivot blocks, steering parts, servo mount, motor mount, battery tray). A part that does not fit can be corrected and printed again.
* Exception: the steering knuckle (owner, 2026-12-04). In nylon PA12 it is not stable enough; a metal print (sintering) is recommended. If CNC milling is chosen (expensive), check the fit of the bearing seats before ordering (tolerances of the seats): aluminium does not give if the bearing seats are not exact.
* CNC milling is not recommended for these parts: it is expensive, and with these designs (dimensions from measurements of the original parts, tight fits, tolerances verified only with prints) the risk is high that an expensive part does not fit. This also applies to the bulkheads, whose model, edge treatment and technical drawings are prepared for CNC milling from 7075-T6.
* The flat plates are made from their DXF files as before: the speedrun chassis plate as CNC part (aluminium 6082), the top brace and the shock towers as 2D milled carbon plates.
