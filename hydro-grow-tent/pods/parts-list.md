# Parts list: modular DWC cos lettuce pods

Quantities and notes only; retailers and prices are left out on purpose.
Rows marked **ALT** are alternatives with qty 0 and are not part of the build.

## Stage 1: pods, plumbing, growing consumables

| Item | Qty | Notes |
|---|---:|---|
| Creality CR-PETG filament, black, 1 kg, 1.75 mm | 12 | Full build ~11.3 kg + waste. Gloss black, not matte. |
| ALT: Bambu Lab PETG HF black (matte), 1 kg | 0 | Matte black option with RFID profile for the P2S. Alternative, not counted. |
| Boyle Crafty Resin 1 L epoxy kit (food safe once fully cured) | 1 | About 80-100 ml per pod for 2 thin coats, so 1 L covers about 9 pods. Tight; buy a 250 ml top-up if needed. |
| ALT: Alumilite FDA epoxy 1:1, 472 ml (FDA 21 CFR 175.300) | 0 | Better-documented food-contact claim; you'd need 2 kits. Alternative, not counted. |
| O-ring 20 mm ID x 3 mm CS, nitrile N70 | 24 | 16 connectors + 4 caps + standpipe + elbow + 2 test. |
| ALT: Metric nitrile O-ring assortment, 225 pc (has 10 of 20x3) | 0 | Only 10 of the right size, so it doesn't replace the line above. Not counted. |
| CRC Food Grade Silicone Grease 75 ml (O-ring lube) | 1 |  |
| Net pot 75 mm | 12 | 8 in use + spares. Check the rim sits on the 76 mm lid hole. |
| ALT: Wick pot 70 mm black, pack of 25 | 0 | 75 mm lip would fall through a 76 mm hole, so print lid_wickpot70.stl (72 mm hole) if you use these. Not counted. |
| Wick net pot 50 mm black, pack of 40 (nursery) | 1 | 55 mm lip suits the 51 mm nursery-lid holes. |
| Cultilene rockwool 25 mm cubes, tray of 50 | 1 | About a year of weekly sowings with spares. Soak at pH 5.5-6. |
| Kings Seeds Lettuce Cos (Paris White), 750 seeds | 1 | Spring/autumn cos. |
| Lettuce Freckles (slow-bolting heat-tolerant romaine), ~100 seeds | 1 | Bolt-resistant cos for Dec-Mar sowings. |
| Clear non-toxic PVC hose 19 mm (3/4") ID, per metre (return line) | 3 | Drain elbow to tank. Wrap or sleeve it black against algae. |
| Potami flexible tubing 13 mm x 10 m (pump to pod 1 and bypass) | 1 | Skip if the tower pump's existing tube reaches. Check the pump outlet size first. |
| Neta barb tee 13 mm | 1 | Bypass split at the pump outlet. |
| Barb in-line valve 13 mm (bypass throttle) | 1 | Goes on the bypass leg only. Never fit a valve on the return line. |
| Aqua One Precision 7500 twin-outlet air pump | 1 | One outlet to the tank, one to the standalone nursery pod. |
| Aqua One air stone ball 50 mm | 2 |  |

## Stage 2: external tank and safety

| Item | Qty | Notes |
|---|---:|---|
| All Set 50 L black storage container with locking lid | 1 | Shine a torch through it to check it's opaque. Drill the lid for hoses. |
| ALT: IP Plastics storage bin 50 L black | 0 | Not counted. |
| Top-mounting float switch (level detector) | 1 | Low-level alarm or top-up trigger, wired to the ESP32. |
| Aqara Water Leak Sensor T1 (Zigbee) | 1 | Goes in the drip tray under the pods. Needs a Zigbee coordinator in Home Assistant; otherwise wire a probe to the ESP32 instead. |

## Stage 3: monitoring (DFRobot value option)

| Item | Qty | Notes |
|---|---:|---|
| DFRobot Gravity 7/24 Industrial Analog pH Meter Kit V2 (SEN0169-V2) | 1 | Industrial probe rated for continuous immersion; recalibrate monthly. |
| DFRobot Gravity Industrial Analog EC Sensor Kit K=1, IP68 (SEN0451) | 1 |  |
| DFRobot Gravity Analog Signal Isolator (DFR0504) | 2 | One each for pH and EC; without them the two probes interfere in the same water. |
| DS18B20 stainless waterproof temperature probe, 1 m | 1 | Water temperature; also feeds EC temperature compensation. |
| ESP32-WROOM-32 dev board, 30-pin USB-C | 1 | Runs ESPHome and reports to Home Assistant. |
| ESP32-CAM OV2640 with programming board | 1 | Canopy snapshots. Needs a 5 V USB supply. |
| ALT (pro): Atlas Scientific Wi-Fi Hydroponics Kit (pH, EC, temp) | 0 | Replaces the three DFRobot lines, the DS18B20 and the ESP32. Lab-grade, and EZO circuits are supported in ESPHome. Not counted. |

## Stage 4: dosing

| Item | Qty | Notes |
|---|---:|---|
| DFRobot Gravity 12V Peristaltic Pump V2 | 3 | One each for A, B and diluted pH Down. |
| MOSFET switch driver module LR7843 (opto-isolated, 3.3 V logic) | 3 | One per pump. Better than relays for 12 V DC motors. Add a flyback diode across each pump. |
| 12 V 2 A SAA-approved plug-pack, 5.5x2.1 mm | 1 | Pumps draw about 0.3 A each. |
| Step-down buck converter (12 V to 5 V for the ESP32) | 1 | Set the output to 5.0 V before connecting it. |

## Notes

- The filament figure assumes a full build: 9 pods (8 grow + 1 standalone nursery), 9 lids, 36 feet, connectors, caps, keys, standpipe and elbow. That is about 11.3 kg solid, and about 12 kg with purge and a failed print. Start with 1 kg for the test coupons and the first pod.
- **Never put a valve on the return line.** If the return is shut or kinks, the pump overfills the pods. The only valve is on the bypass.
- The 50 L tote sits **below** the pods, so the return drains by gravity. The pods need to stand on a bench about 50 cm high, with the tank underneath or beside it.
- Solution volume: the pods hold about 6.5 L each (about 52 L for 8) plus whatever is in the tank, so budget nutrients for about 70-100 L per full change.
