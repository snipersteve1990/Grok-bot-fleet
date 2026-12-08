# Modular DWC cos lettuce pods: print and build guide

A 1.2 x 1.2 m tent. Printer: Bambu Lab P2S (256 x 256 x 256 mm). Filament: black PETG, epoxy-lined inside.

> **Status: designed and checked in CAD, not yet test-printed.** Print the two `port_test_coupon` parts, then one pod, before committing about 12 kg of filament.

## What's in the zip

| Path | What it is |
|---|---|
| `scad/hydro_pods.scad` | Single parametric OpenSCAD source with every part. Change the numbers at the top. |
| `stl/*.stl` | Ready-to-slice parts, already in print orientation. All are watertight and fit the 256 mm build volume (see `logs/fit_check.txt`). |
| `png/*.png` | Previews: each main part, a return-pod cutaway, the small parts, and the 2 x 4 grid with and without lids. |
| `parts-list.md` (built by `make_parts.py`) | Parts by build stage (quantities and notes only; retailers and prices left out). |

To re-export after changing a parameter:

```
openscad -D 'part="pod_straight"' -o pod_straight.stl scad/hydro_pods.scad
```

The `part` names are the STL file names, plus `assembly`, `assembly_open`, `return_cutaway` and `small_parts` (previews only).

## Parts and how many to print

| STL | Qty | What it does | Approx. g each |
|---|---:|---|---:|
| `pod_straight` | 6 | 200 x 200 x 210 mm pod with 25 mm ports on opposite walls (W/E). 5 go in the line; 1 becomes the standalone nursery pod with both ports capped. | 961 |
| `pod_corner` | 2 | Ports on adjacent walls (W/S), for the turn from row 1 to row 2. The second one is rotated 90 degrees. | 961 |
| `pod_return` | 1 | Last pod: one port, plus a floor socket for the standpipe (from above) and the drain elbow (screws in from below). | 975 |
| `lid` | 7 | Lid with a 76 mm hole for a 75 mm net pot. The flange sits on the rim; the 8 mm skirt is the light trap and locks the keys. | 150 |
| `lid_inlet` | 1 | Same as `lid`, plus a 16 mm hole for the pump inlet tube (13 mm). Goes on pod 1. | 149 |
| `nursery_lid` | 1 | Three 51 mm holes for 50 mm wick/net cups (55 mm lip). `nursery_lid_inlet` is the same with an inlet hole. | 144 |
| `lid_wickpot70`, `lid_inlet_wickpot70` | (opt) | 72 mm hole, for the Growshop 70 mm wick pots (75 mm lip) instead of standard 75 mm net pots. | 152 |
| `connector` | 8 | 25 mm OD x 29.4 mm double-O-ring union that joins two pods flush. The 16 mm bore carries the flow. | 9 |
| `blank_cap` | 4 | Plug with one O-ring for an unused port: pod 1 west, both ports of the nursery pod, and a spare. | 15 |
| `standpipe` | 1 | Overflow at 180 mm above the pod base. Push-fits with an O-ring into the return pod's floor socket and has a notched crown. Pull it out to drain the pod. | 56 |
| `drain_elbow` | 1 | Screws into the return pod floor from underneath (coarse printed thread, plus an O-ring on the spigot). The 90 degree elbow ends in a barb for 19 mm ID hose. | 57 |
| `foot` | 36 | Screw-in levelling foot: 4 per pod in threaded corner sockets. Gives 43-58 mm under the pod, which leaves room for the elbow and hose. | ~24 at 25% infill |
| `key` | 16 | Dovetail bow-tie key. Slides down into the matching half-slots on neighbouring pods (2 per joint). The lid flange stops it lifting out. | 6 |
| `port_test_coupon` | 2 | Wall section with one port. Print first to check the O-ring fit. | 29 |

**Filament for the full build: about 11.3 kg** of solid volume, so buy about 12 kg. That's a correction to my earlier 4-5 kg guess: 3 mm solid walls on a 200 x 210 mm box are heavy. The volume is listed per part in `logs/fit_check.txt`. If you want to save weight, set `wall = 2.4` in the SCAD, which saves roughly 15-20%.

## Layout (2 x 4, water snakes 1 -> 8)

```
 row 1:  [1 inlet]--[2]--[3]--[4 corner]
                                   |
 row 2:  [8 return]--[7]--[6]--[5 corner, rotated -90]
          standpipe -> elbow -> 19 mm hose -> tank (below)
 nursery: separate pod_straight, both ports capped, air stone, nursery_lid
```

- Pump (in the tank) -> 13 mm tube -> tee. One leg goes through the inlet hole in pod 1's lid. The other leg goes through the 13 mm bypass valve straight back to the tank, so you can throttle the flow.
- Pod 1's west port takes a blank cap. Pod 8's standpipe sets the water level in every pod (about 180 mm, a 22-24 mm air gap under the lid).
- If the pump stops, every pod keeps its water at standpipe height.
- **The tank must sit lower than the pods.** Put the pods on a bench about 50 cm high and keep the return hose falling all the way, with no loops or sags. **Never put a valve on the return.**
- Stacking later: a second bench tier of the same grid, with its own standpipe draining to the same tank.

## Print settings (P2S, PETG)

- **Dry the filament first** (65 °C for 6-8 h). Wet PETG gives porous walls and leaky pods.
- Plate: textured PEI. Use glue stick on smooth PEI, because PETG can tear it.
- Nozzle 0.4 mm. Layer 0.2 mm (0.24 is fine for pods). Nozzle 240-255 °C, bed 70-80 °C, part fan 30-50%.
- **Pods and lids: make everything solid.** 8 wall loops, sparse infill 100% (or top/bottom shells high enough that the 4 mm floor is solid), outer wall at 100 mm/s or less for good layer bonding, seam aligned to a rear corner.
- **No supports on pods.** The 25 mm port bores bridge fine and the port bosses have 45 degree gussets. Use a 3-5 mm brim if corners lift.
- Lids print plate-side down (the STLs are already flipped). No supports.
- `connector`: upright, 100% infill. `blank_cap`: flange down. `standpipe`: upright with a 5 mm brim (it's 151 mm tall). `key`: standing upright, 100%.
- `drain_elbow`: print as oriented, with tree supports from the build plate only, just under the side barb. 100% infill.
- `foot`: pad down, 4 walls, 25% infill.
- Rough time: about 12-18 h per pod on a 0.4 mm nozzle at these settings (slice to confirm). A 0.6 mm nozzle with 5 walls cuts that a lot.

## O-rings

- **20 mm ID x 3 mm cross-section, nitrile (NBR70)**. EPDM also works. All 24 are the same size.
- Gland: the bore is 25.4 mm, the spigot 25.0 mm, and the groove root 20.6 mm x 4.0 mm wide. That gives about 20% squeeze, 3% stretch and 74% groove fill.
- Count: 8 connectors x 2, 4 caps, 1 standpipe, 1 elbow, 2 for testing = 24.
- Lightly grease every O-ring with food-grade silicone grease.
- If the fit is too tight or too loose on the test coupon, change `bore_d` (±0.1-0.2 mm) and re-export. Printed holes usually come out slightly small.

## Post-processing and epoxy lining

1. Clean up strings. Lightly sand the inside of each port bore with 400-grit around a dowel, just until a greased connector pushes in firmly by hand.
2. Scuff the inside with 180-240 grit and wipe it with isopropyl alcohol.
3. Work somewhere at 20 °C or warmer. Cold nights make a shed cure unreliable, so do it inside. Mix the epoxy exactly as the label says (Boyle and Alumilite are both 1:1 by volume) and stir slowly for 3 minutes.
4. Brush or foam-brush a **thin** coat over every inside surface: walls, floor, port bosses and the floor socket. Tip the pod so resin doesn't pool in the corners. Keep resin thin inside the bores; the O-rings seal on the bore itself.
5. Put on a second thin coat within the recoat window on the label.
6. **Let it fully cure (allow 7 days)** before any nutrient goes in. The food-contact claims only apply once the epoxy is fully cured. About 80-100 ml does one pod with two coats.
7. Re-test-fit the connectors and sand any bore the epoxy made tight.

## Leak testing

1. **Single pod:** cap both ports, fill with plain tap water to the brim line (180 mm) and stand it on dry paper towel for 24 h. Mark any wet spots, dry them, recoat and retest.
2. **Joints:** join two pods with a connector and keys. Fill both and run it for 24 h. Check underneath each joint with a tissue.
3. **Full line:** level the grid (spirit level across the rims, adjusting the feet so all rims are within about 1 mm). Fill with water only and run the pump 24-48 h with the bypass part-open. Check every joint, the elbow and the hose run.
4. **Overflow test:** with the pump running, pinch the return hose for a few seconds and watch how fast the pods rise. That tells you how much margin you have if the drain blocks. Later, a drip tray with the leak sensor under the grid covers this case.

## Assembly order

1. Screw 4 feet into each pod (finger-tight, all the same height to start).
2. On the bench, place pods 1-4 in row 1 and 5-8 in row 2 (see the layout above).
3. For each joint: grease the connector's O-rings, push the connector halfway into one pod's port, slide the next pod onto it until the faces meet, then drop 2 keys into the dovetail slots from the top.
4. Return pod: grease and fit the standpipe from above. Grease the elbow's O-ring and screw it in from below, hand-tight, with the barb pointing out toward the free edge. Push on the 19 mm hose and clamp it.
5. Fit the blank cap in pod 1's west port. Fit the lids (`lid_inlet` on pod 1). Route the 13 mm inlet tube through the inlet hole and seal any gap with foam or a grommet so light can't get in.
6. Fill the pods with solution by hand (about 6.5 L each, so about 52 L for 8) plus the tank, then start the pump and set the bypass.
7. Nursery pod: separate `pod_straight` with 2 blank caps, an air stone from the twin air pump, and `nursery_lid`.

## Parameters you're likely to change (top of the SCAD)

`water_level` (180), `netpot_hole` (76), `nursery_hole` (51), `bore_d` (25.4), `inlet_hole` (16), `wall` (3), `foot_col_h` (35), `thread_clear` (0.3; raise it if the threads bind).

## Caveats

- Not yet printed. The coarse printed threads (feet and drain elbow) and the O-ring fit need a real test print first.
- Each full pod weighs about 7.5 kg, so the whole grid is about 65 kg. The bench must be solid and level.
- PETG and these filaments aren't certified food-safe, which is why the inside is epoxy-lined.
- Summer: keep the solution at 18-22 °C. Insulate the tank and the return hose, and sow Freckles (slow-bolting) from December to March.
