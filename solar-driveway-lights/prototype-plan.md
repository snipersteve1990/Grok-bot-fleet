# Solar colour-changing driveway light: prototype plan

Metric units. Prices are left out of this public version.
Updated for motion/gate-triggered lighting, a 32700 cell, and Zigbee as the primary radio.
`[E]` marks my estimates, not verified figures.

---

## 0. TL;DR

- **One self-contained post:** 12 V-class **5 W** solar panel -> **CN3722-type MPPT charger set for 1S LiFePO4 with an NTC** -> one **32700 6 Ah LiFePO4** cell (kept for multi-day backup in bad weather) -> low-Iq 3.3 V buck-boost for the ESP -> gated 5 V boost for **3x WS2812B/SK6812 pixels** -> **ESP32-C6, always-on Zigbee router**.
- **Lights do not run all night.** Home Assistant turns the post group on after dark when a camera sees a person or vehicle, or when the gate opens, and turns them off after **4 minutes** with no new trigger (`mode: restart`).
- **Do NOT use the CN3791 module** (the usual "solar Li-ion" board). It is fixed at 4.2 V (would overcharge LiFePO4) and has no temperature input. Details in section 1.
- **Power:** about **2.0 Wh/day** `[E]` for an always-on Zigbee router plus a few minutes of LEDs. The 32700 (19.2 Wh, 15.4 Wh usable) gives about **8 days** of autonomy (about 5 days if the radio draws at the high end of the range).
- **Panel:** a **5 W 12 V-class** panel is now enough. 10 W is only worth it on shaded posts.
- **Comms pick:** **Zigbee router mesh on ESP32-C6**, joined to **Zigbee2MQTT or ZHA**, as a standard colour light so a Zigbee group can switch all 32 posts together. ESPHome's built-in Zigbee component can be a router and can expose sensors/switches, but **it still cannot expose a colour light** (as of ESPHome 2026.10). Use the esp-zigbee SDK (or equivalent) for the production firmware. Prototype the housing and power budget on ESPHome over WiFi first. Fallback: WLED/ESPHome WiFi plus outdoor APs.
- **Spacing:** 12 m -> **16 posts a side, 32 in total**.
- **Visuals:** OpenSCAD model and renders plus a dusk concept image are in this folder (section 9).

---

## 1. Per-post architecture

| Block | Pick | Why |
|---|---|---|
| MCU | **ESP32-C6** (SuperMini or similar), always on as a **Zigbee router**. No deep sleep. | 802.15.4 radio on the chip. Routers must stay awake or the mesh develops holes. C3 is fine for a WiFi-only bench prototype. |
| LEDs | **3x WS2812B or SK6812** pixels (5050), diffused, pointing sideways/down | Individually addressable. Run at about 10-15 % brightness: about 8 mA a pixel. Idle draw is about 1 mA a pixel, so **cut their power when off**. They only run for a few minutes per trigger. SK6812 RGBW is optional (cleaner white). |
| Charger | **CN3722-based MPPT buck charger, 1S LiFePO4 (3.6 V), 10k NTC on TEMP** | Does MPPT *and* inhibits charging by temperature. |
| Battery | **LiFePO4 32700 6 Ah with a 1S LiFePO4 protection board** | The bigger cell is for a few days of poor sun, not because the nightly load is large. 26650 3 Ah is only a stand-in if a 32700 is hard to buy locally for the first prototype. |
| Panel | **12 V-class mono/poly, 5 W** (10 W only if the post is shaded) | Matches the CN3722 7.5-28 V input window (MPPT set about 8.5-27 V). With the lights no longer on all night, 5 W covers mid-winter with margin. |
| ESP rail | Low-Iq **3.3 V buck-boost** (TPS63802-type), always on | LiFePO4 is 2.9-3.4 V, so it needs buck-boost, not an LDO. |
| LED rail | Low-Iq **5 V boost**, EN pin driven by the ESP | Pixels at 0 mA when off. |
| Level shift | **74AHCT1G125** (3.3 V -> 5 V data) | WS2812 wants VIH about 0.7 x Vdd, which is about 3.5 V. |
| Low-voltage cutoff | Firmware cuts the LEDs at 3.0 V and raises an HA alert. **Do not deep-sleep the radio** — a sleeping router punches a hole in the mesh. The protection board (about 2.0-2.5 V) is the last line. | Belt and braces. |
| Dusk / on-off | **Home Assistant is the brain** (sun below horizon + camera/gate). The node's panel voltage is still worth exposing as a sensor, and as a local "don't light up in daytime" lockout if HA is unreachable. | |

### Why not CN3791 (important)
I checked this twice while researching:
- CN3791 is a **fixed 4.2 V Li-ion charger with no TEMP/NTC pin**. Its MPPT resistors set the panel voltage, not the battery voltage. Charging LiFePO4 on it would take the cell to 4.2 V (cell damage), and it has no cold lockout.
- The CN3722 *does* have a TEMP pin. maltepoeggel.de documents a CN3722 design for LiFePO4, with 1S 3.6 V resistor values **R6 = 48.7 kΩ, R7 = 23.7 kΩ** and an NTC window of about 0 °C to 57 °C (MF52B 3435) or about 3 °C to 52 °C (MF52B 3950). Source: https://www.maltepoeggel.de/?lang=en&site=solar-mppt-cn3722
- **Catch:** per that author, the cheap AliExpress CN3722 boards are sized for higher charge current and have a *fixed resistor instead of an NTC*. Two ways round it: **(a)** buy one and swap in the NTC and feedback resistors (needs a soldering iron and the datasheet); **(b)** get a small custom PCB made (JLCPCB-style) around the CN3722 with a 3 A coil swapped to about 1 A. For the prototype, (a) is quickest.
- The CN3722 minimum input is about 7.5 V, so a **6 V panel will not work**. Use a 12 V-class panel.

**Alternative if the CN3722 hack is annoying:** use a plain Li-ion/CN3791 charger with an **18650 Li-ion** cell. It is cheap and works, but you lose cold lockout (you'd have to add an ESP-controlled P-FET in the panel line) and it's less happy in the heat inside a sealed box. I'd still pick LiFePO4 + CN3722.

---

## 2. Power budget (maths) — triggered lighting, always-on Zigbee

The lights are off unless HA fires a trigger, so the **radio is now the daily load**, not the LEDs.

**Assumptions** (all measurable on the bench, so confirm them with a USB power meter before scaling):
- ESP32-C6 as a Zigbee router, awake 24/7, no deep sleep: **about 20 mA at 3.3 V** average `[E]`. Real figures commonly sit in a **15-30 mA** band depending on firmware and how busy the mesh is. This is the number to measure first.
- LEDs: 3 pixels, mixed colour at about 13 % of full white (60 mA/pixel) -> about 8 mA/pixel -> **25 mA total at 5 V**, only while a trigger is active.
- Trigger length: **4 minutes**, restarted if a new person/vehicle/gate event arrives. Worked examples: a quiet night (2 events), a typical night (8 events / 32 min), a busy night (20 events / 80 min).
- Converter efficiency: buck-boost 90 %, boost 85 %.
- Quiescent (dividers, level shifter, converter Iq): about 0.15 Wh/day.

**Daily load (typical night, 8 events):**
- ESP radio: 20 mA × 3.3 V = 0.066 W × 24 h = 1.58 Wh. Divide by 0.90 -> **1.76 Wh** from the battery.
- LEDs: 25 mA × 5 V = 0.125 W × (32/60) h = 0.067 Wh. Divide by 0.85 -> **0.08 Wh**.
- Quiescent: **0.15 Wh**.
- **Total ≈ 2.0 Wh/day** (about 0.62 Ah/day at 3.2 V).

| Night | LED on-time | LED energy (from battery) | Total |
|---|---|---|---|
| Quiet (2 × 4 min) | 8 min | 0.02 Wh | **1.93 Wh/day** |
| Typical (8 × 4 min) | 32 min | 0.08 Wh | **1.99 Wh/day** |
| Busy (20 × 4 min) | 80 min | 0.20 Wh | **2.11 Wh/day** |

LED energy is almost a rounding error next to the always-on radio. A 30 mA radio would lift the total to about **2.9 Wh/day**; a 15 mA radio would drop it to about **1.55 Wh/day**. For comparison, the old all-night glow was about 3.3 Wh/day.

**Battery (32700 6 Ah, kept for bad weather):**
- 6 Ah × 3.2 V = 19.2 Wh. At 80 % usable: **15.4 Wh**.
- At 2.0 Wh/day: **7.7 days** of autonomy (call it **about 8 days**).
- Pessimistic 30 mA radio: **about 5.4 days**. Optimistic 15 mA: **about 10 days**.
- That is exactly what the bigger cell is for: several days of southerlies, frost lockout and dirt, not a long nightly light. A 26650 3 Ah cell (7.7 Wh usable) would still do about 3.8 days at 2.0 Wh/day, but the 32700 is the one to build around.

**Panel:**
- Winter worst case: assume **1.0 peak-sun-hour/day** effective on a tilted, mostly clear panel `[E]`. Mid-winter global horizontal is roughly 1.2-1.5 kWh/m²/day, discounted for shading, frost and dirt. Check against NIWA or PVGIS for the region.
- System efficiency (MPPT + battery + wiring + dirt): 0.8.
- Break-even panel: 2.0 Wh / (0.8 × 1.0) = **2.5 Wp**.
- A **5 W panel** gives 4.0 Wh/day in the deep of winter, a **+2.0 Wh surplus**. That will cover the daily load and slowly repay a few dark days. **This is the recommended size now.**
- A **10 W panel** (8.0 Wh/day, +6.0 Wh surplus) is only worth it on posts that will sit in winter shade, or if the measured radio current lands at the high end. Not needed on a clear north-facing post.
- On a murky day (say 0.4 sun-hours), a 5 W panel still delivers about 1.6 Wh, almost breaking even, and the 32700 covers the gap.
- Tilt about **55°** facing **true north** (Southern Hemisphere), adjustable. Don't place posts under the poplars/gorse. Panel shading is still the real killer, even with a smaller daily load.

---

## 3. Comms over a long drive — Zigbee is the primary path

WiFi from the house won't reach. A PCB antenna at about 0.5-1 m above ground inside a plastic box is realistically **about 40-70 m** line of sight on an open drive `[E]`. Test it. Posts at 12 m spacing are well inside a Zigbee hop.

| Option | HA integration | For | Against | Verdict |
|---|---|---|---|---|
| **A. WiFi + 2-3 outdoor APs along the drive** | ESPHome native API, or WLED | Simplest firmware. Full YAML, trivial OTA, easy colour effects. | You need power and Ethernet/PoE to the APs, which means a trench or aerial cable. On rock, that's painful and costly. | **Fallback** if Zigbee colour firmware becomes a time sink. Fine for the first housing/power prototype (house AP or a temporary hotspot). |
| **B. ESP-NOW chain, one gateway** | Gateway node is ESPHome (API/MQTT); relay logic is yours | No infrastructure. | You own the protocol. Receivers stay awake anyway. | Not worth it now that Zigbee is the plan. |
| **C. Zigbee router mesh (ESP32-C6, or H2 if C6 proves flaky)** | **ZHA or Zigbee2MQTT**. Each post is a colour light in a Zigbee group. | Posts at 12 m give a robust mesh. No trenching. Group commands change all 32 lights together. | Routers must stay awake (see the power budget). Production colour-light firmware is not stock ESPHome (see below). Some C6 boards are reported to join reliably only when close to the coordinator; pair on the bench, then move. ESP32-H2 is reported to be more reliable. | **Primary pick.** |
| **D. Thread (ESP32-C6/H2)** | ESPHome OpenThread (verify current status) + an HA border router | ESPHome YAML on a mesh, IP-addressable. | Still more experimental than Zigbee for a colour-light group of 32. Needs a Thread border router. | Worth a 2-node test later, not the first build. |
| **E. LoRa (regional ISM band)** | MQTT/ESPHome via a gateway | Kilometres of range. | Slow and duty-limited: no smooth colour, custom protocol. Overkill for a drive. | No. |

### ESPHome Zigbee on the C6 — the honest bit

ESPHome has a native [`zigbee`](https://esphome.io/components/zigbee/) component (ESP32-C6/H2/C5 since 2026.5, with switch/number and standard sensor clusters added in 2026.10). It can set `router: true`, and it talks to Zigbee2MQTT (2.8.0+) or ZHA. That part is real.

**What it cannot do yet (as of the 2026.10 docs):** expose a **light**. Supported entities are binary sensors, sensors, switches and numbers. Lights and covers are out. The older external component (`luar123/zigbee_esphome`) can define a `DIMMABLE_LIGHT` endpoint, but that is monochromatic, not RGB. Do not plan the driveway around ESPHome YAML suddenly growing a colour-light cluster.

Also: **WiFi station + Zigbee router on the same C6 is unstable**. Use WiFi only for a short OTA window, or don't use it at all on the production firmware. Changing the Zigbee config usually means removing and re-pairing the node.

### Recommendation

1. **Prototype the box and the power budget on ESPHome over WiFi** (C6 or even a C3). Fast iteration, sensors, a brightness cap, and a 5 V boost enable. Prove mid-winter current draw before you order 32 of anything.
2. **Production firmware: ESP32-C6 (or H2) running the Espressif esp-zigbee SDK** (or Arduino-ESP32 Zigbee), presenting a standard **Colour Dimmable Light** (OnOff + Level + Color Control) plus a Power Configuration / analogue battery-voltage cluster and, if you like, cell temperature. It joins **Zigbee2MQTT or ZHA** as a normal RGB bulb. A Zigbee group becomes `light.path_posts` in HA. This is more C than YAML, but HA then treats the posts like any other bulb and the mesh is stock Zigbee.
3. **Then build two posts, 60-100 m apart**, and confirm they route through each other back to the coordinator (place the coordinator at the house end of the drive; System Admin looks after HA on Proxmox).
4. **Fallback:** WLED or ESPHome over WiFi plus 2-3 outdoor APs, if step 2 eats more time than it's worth.

I'd pick Zigbee2MQTT if you think you may need a custom converter; ZHA is fine if the firmware sticks to standard clusters. Either way, HA only has to see a light group — the automation in section 7c does not care which.

---

## 4. Spacing and post count (long drive, both sides)

| Spacing | Posts/side | Total |
|---|---|---|
| 10 m | 18 | 36 |
| **12 m (recommended)** | **16** | **32** |
| 15 m | 12 | 24 |

12 m is a good balance: enough to read the drive's edge when a trigger fires, and a Zigbee hop is easy. 15 m is okay if budget bites. Stagger left/right if you want a zig-zag rhythm, or put them opposite to read as gateposts. Add 2 extra at the entrance and any bend.

---

## 5. Housing (3D printed, ASA)

Dimensions below match the OpenSCAD concept in section 9.

- **Filament: ASA** (UV and heat stable). PETG yellows and creeps in sun. The P2S prints ASA fine in its enclosure (dry it first).
- **Form:** an **80 mm OD × 203 mm** vertical bollard cap on a driven star picket:
  - **Battery cup (85 mm):** 32700 cell (32 × 70 mm) in a foam-lined well (about 5 mm closed-cell foam as thermal insulation, which helps keep it above 0 °C on frosty mornings).
  - **Electronics (55 mm):** ESP, charger, converters on a small perfboard or PCB, conformal-coated. PG7 gland and M12 breather in this band.
  - **Diffuser (45 mm, OD 86 mm):** a 1-1.5 mm natural/white ASA single-wall ring, or an opal polycarbonate/acrylic tube, around the 3 pixels.
  - **Cap (18 mm)** with a drip overhang, and the panel hinged on the south edge.
- **Panel:** 250 × 200 × 8 mm (typical 5-6 W 12 V class), **55° from horizontal, facing true north**, on a short standoff so it clears the cap. Cable through a **PG7 gland**.
- **Heights:** 1.5 m star picket, **500 mm in the ground**, **1 000 mm above ground** to the picket top. Housing bottom at **975 mm AGL** (25 mm of picket socketed in the base). Diffuser centre about **1 140 mm AGL**. Panel tip about **1 390 mm AGL**.
- **IP approach (aim IP65, target IP66):** 4+ perimeter walls, 100 % infill on the sealing faces, 0.16-0.2 mm layers, ironing on the mating face. A **2 mm EPDM cord or TPU gasket** in a groove, **stainless M3/M4 screws into heat-set inserts**, **PG7/PG9 glands** with drip loops, and a **membrane vent plug (e.g. M12 IP67 breather)** to stop condensation pumping. Add a silica gel sachet and dab silicone on any print-through. Print the lid with the seal groove on the dry side so water can't pool.
- **Mounting on rocky ground:** use a **driven galvanised steel star picket (waratah/Y-post)**, 1.5 m, and drive it 500 mm with a post driver. Break stubborn spots with a bar or rotary-hammer **pilot hole**. The housing is socketed onto the picket tip and a printed **saddle clamps with two M6 bolts** through the pre-punched holes. No concrete, no augering. Alternative: a bolt-down ground-spike with a 50 mm SHS sleeve.
- Print mass about 100-130 g `[E]`.

---

## 6. Parts list: ONE prototype

| # | Part | Qty |
|---|---|---|
| 1 | ESP32-C6 SuperMini (or C3 for a WiFi-only first board) | 1 |
| 2 | WS2812B 5050 RGB module (single) | 3 |
| 3 | LiFePO4 **32700 6 Ah 3.2 V** (design cell). Temporary bench cell: 26650 3000 mAh | 1 |
| 4 | 12 V 5 W solar panel with clips | 1 |
| 5 | CN3722 MPPT charger board (modify to 3.6 V + NTC) | 1 |
| 6 | 3.3 V low-Iq buck-boost (TPS63802-type) | 1 |
| 7 | 5 V low-Iq boost with EN pin | 1 |
| 8 | 74AHCT1G125 level shifter | 1 |
| 9 | Logic P-FET or load switch, 10k NTC (MF52B 3950, 2x), protection PCB for 1S LFP | 1 set |
| 10 | Resistors, caps, JST, perfboard, wire | - |
| 11 | PG7 gland, M12 vent plug, EPDM cord, M3 inserts and screws | - |
| 12 | ASA filament, about 120 g | - |
| 13 | Steel star picket 1.5 m | 1 |
| 14 | M6 bolts / clamp saddle | - |

Costs are deliberately not published here. Rough per-post cost at scale is the sum of the above with the cell, panel and charger board being the three big lines.

Other notes: CN3791 modules are not suitable for LiFePO4. 6 V panels don't suit the CN3722; use a 12 V-class panel.

Alternative worth knowing: a **24 V DC trunk cable** down the drive with one big panel/battery at the house could be cheaper per light. It needs trenching, which makes it unattractive. Not priced.

---

## 7. Build steps

1. Bench-build on a breadboard: ESP32-C6 (or C3) + 3 pixels + level shifter + 5 V boost, flash the ESPHome WiFi YAML in 7b. Confirm HA sees the light.
2. Measure real draws with a USB power meter: ESP idle as a **Zigbee router** (this is the budget-critical number), and LEDs at 10/25/100 %. **Update section 2 with your real numbers** before you commit to a panel size.
3. Prepare the CN3722 board: set R6/R7 for 3.6 V (48.7 kΩ/23.7 kΩ, 1 %), fit an external NTC (MF52B 3950) taped to the cell, set the MPPT voltage with a bench supply (about 15-16 V for a typical 12 V panel; check the panel label). Verify charge cuts off at 3.6 V and **inhibits when the NTC is in the freezer**.
4. Wire the battery through the protection board, then the charger, then the converters (see section 7a). Fit a 1-2 A fuse or PTC in the battery lead.
5. Print the housing in ASA. Test-fit, add the gasket, pressure-test with the lid on (submerge in a bucket for 10 min with a tissue inside).
6. Bolt the housing to the star picket, fix the panel facing true north at 55°, and run it for 2 weeks on the real drive. Log battery voltage in HA. Leave the lights under HA's 4-minute automation, not on all night.
7. Flash two C6 boards with the Zigbee colour-light router firmware, pair them next to the coordinator, then walk them down the drive and confirm they route. Record LQI/RSSI.
8. Only then order for the full run.

### 7a. Wiring outline

```
 Solar panel 12V-class
   (+)---[F]-----> CN3722 PV_IN (+)        MPPT set ~15-16V
   (-)-----------> CN3722 GND
 CN3722 BAT(+) --> [1S LFP protection PCB] --> LiFePO4 32700 (+)   (cell - / BAT-  = common GND)
 NTC 10k (B3950) taped to cell --> CN3722 TEMP   (charge lockout < ~3C / > ~52C)

 BAT+ (via PTC/fuse) --+--> TPS63802 buck-boost 3.3V ----> ESP32-C6 3V3 pin (always on)
                       |
                       +--> 5V boost (EN <- ESP GPIO) --> pixels +5V
                       |
                       +--> divider 1M/1M --100nF--> ADC                           battery V
 Panel (+) --> divider 330k/47k --100nF--> ADC                                     panel V
 2nd NTC 10k + 10k pull-up --> ADC                                                 cell temp telemetry
 ESP GPIO --> 74AHCT1G125 (Vcc=5V) --> 330R --> Pixel DIN                         data
 Pixel: +5V / GND, 100uF + 100nF at the first pixel
 GND common everywhere.
```
On the C6, leave the strap pins alone (commonly GPIO8, GPIO9, GPIO12, GPIO13, GPIO15 — check your board). Avoid ADC pins that fight the radio. Confirm the pinout against the exact SuperMini you buy.

### 7b. ESPHome skeleton (WiFi bench prototype only)

This is for proving the housing, the boost enable and the current draw. **It is not the production firmware.** Production is a Zigbee colour-light router (section 3). There is **no deep sleep** and **no all-night dusk schedule** — HA owns on/off.

```yaml
esphome:
  name: drive-light-proto
  friendly_name: Drive Light Prototype

esp32:
  board: esp32-c6-devkitc-1   # use the board that matches your module
  framework:
    type: esp-idf

logger:
  level: INFO

api:
  encryption:
    key: !secret api_key
  reboot_timeout: 0s

ota:
  - platform: esphome
    password: !secret ota_pw

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_pass
  power_save_mode: light
  fast_connect: true
  reboot_timeout: 0s

# 5 V boost for the pixels is switched by the ESP
output:
  - platform: gpio
    pin: GPIO4          # PLACEHOLDER: pick a safe C6 GPIO
    id: led_boost_en

power_supply:
  - id: led_boost
    enable_pin: GPIO4
    enable_time: 50ms
    keep_on_time: 1s

light:
  - platform: esp32_rmt_led_strip
    id: drive_led
    name: "Light"
    pin: GPIO6          # PLACEHOLDER: pick a safe C6 GPIO
    num_leds: 3
    chipset: WS2812
    rgb_order: GRB
    power_supply: led_boost
    default_transition_length: 1s
    restore_mode: ALWAYS_OFF
    effects:
      - pulse:
          name: Slow pulse
          transition_length: 2s
          update_interval: 2s

sensor:
  - platform: adc
    id: batt_v
    name: "Battery voltage"
    pin: GPIO0          # PLACEHOLDER
    attenuation: 12db
    update_interval: 60s
    filters:
      - multiply: 2.0        # 1M/1M divider
      - sliding_window_moving_average:
          window_size: 5
          send_every: 5
  - platform: adc
    id: panel_v
    name: "Panel voltage"
    pin: GPIO1          # PLACEHOLDER
    attenuation: 12db
    update_interval: 60s
    filters:
      - multiply: 8.02       # 330k/47k divider
  - platform: wifi_signal
    name: "WiFi signal"
    update_interval: 120s

interval:
  - interval: 60s
    then:
      - lambda: |-
          float v = id(batt_v).state;
          if (isnan(v)) return;
          // LFP voltage is a poor SoC gauge: use only as protection.
          if (v < 3.0 && id(drive_led).current_values.is_on()) {
            auto call = id(drive_led).turn_off();
            call.perform();
          }
```

Notes:
- Treat this as a **skeleton, not tested YAML**. Check option names against the ESPHome version you run, and the GPIO map against your board.
- Add an HA alert on `Battery voltage < 3.1 V` for more than 1 day.
- **Do not add `deep_sleep`.** A sleeping node cannot route Zigbee (and even on the WiFi prototype it just goes missing).

### 7c. Home Assistant automation (production)

Entity ids below are **placeholders**. Replace them with your real camera, gate and light-group entities before use. `mode: restart` means every new detection or gate event restarts the 4-minute off timer, so a second car arriving at minute 3 keeps the lights on.

```yaml
# PLACEHOLDER entity ids — replace with your real ones before use.
automation:
  - id: path_lights_motion_or_gate
    alias: Driveway lights — on after dark, off after 4 minutes
    mode: restart
    triggers:
      - trigger: state
        entity_id:
          - binary_sensor.camera_1_person    # PLACEHOLDER: camera / Frigate person
          - binary_sensor.camera_1_vehicle   # PLACEHOLDER: camera / Frigate vehicle
        to: "on"
      - trigger: state
        entity_id: binary_sensor.gate_1         # PLACEHOLDER: gate contact / opening
        to: "on"
      - trigger: state
        entity_id: cover.gate_1                 # PLACEHOLDER: if the gate is a cover entity
        to:
          - opening
          - open
    conditions:
      - condition: state
        entity_id: sun.sun
        state: below_horizon
    actions:
      - action: light.turn_on
        target:
          entity_id: light.path_posts           # PLACEHOLDER: Zigbee group of all posts
        data:
          rgb_color: [20, 180, 180]                 # soft teal; change to taste
          brightness_pct: 15
      - delay:
          minutes: 4
      - action: light.turn_off
        target:
          entity_id: light.path_posts
```

Optional extras (not required for the first version): a condition that skips the on-action if a representative post's battery is under 3.1 V; a separate alert automation on that battery sensor; a 3 or 5 minute delay if 4 minutes feels wrong once you're living with it.

---

## 8. Gotchas

1. **Cold charging (LiFePO4 and Li-ion).** Never charge below 0 °C. Frosts down to about -5 °C and lower are normal, so an NTC-inhibited charger is non-negotiable (CN3722 TEMP pin, set to about 3 °C cutoff with the B3950 NTC). Insulate the battery compartment, and note that the *discharge* side is fine to about -20 °C. Heating is out of budget, so just let it skip a frosty morning (the panel then charges once the cell has warmed in the afternoon sun). The 32700 is there so a missed morning and a couple of murky days don't go dark. Test the lockout in a freezer.
2. **Shading and panel soiling.** Mid-winter you get about 1 sun-hour at best. A single shadow from a tree, a fence or the neighbouring post can zero a post. Orient north, tilt about 55°, keep it clear of grass, and plan an annual wipe. 5 W is enough in the open; use 10 W only where shade is unavoidable.
3. **Waterproofing and condensation.** ASA prints are porous along layers: use many walls, a gasket, glands with drip loops, and a **breather vent** and desiccant so the box doesn't suck in moist air during night cooling. Conformal-coat the boards.
4. **The Zigbee radio is now the hidden cost, not the LEDs.** The budget lives or dies on the router's average current. Measure it on the real firmware. Do not deep-sleep a router — a sleeping post splits the mesh. A dead post in the middle of the drive is the same problem, so plan a couple of spares and an HA alert on battery voltage and on "entity unavailable".
5. **ESPHome cannot yet be the colour-light firmware.** See section 3. Don't design the rollout around a YAML light cluster appearing in time.
6. **CN3722 boards from AliExpress** often come with a fixed resistor where the NTC goes, and the wrong charge voltage divider for LiFePO4. Check both before connecting a cell.
7. **LiFePO4 state of charge from voltage is unreliable** (flat 3.2-3.3 V curve). Use cutoffs for protection, not a battery %.
8. **Radio range at post height** is shorter than the datasheet suggests. Posts are about 1 m high, in an ASA box, among rocks and obstacles. Range-test two nodes before committing to 32.
9. **Lithium cell import/shipping.** Buy from local stock where possible.
10. **Compliance (once):** all of this is extra-low-voltage DC, so no electrical certification applies to the posts. (Mains-powered APs or PoE injectors, if you fall back to option A, are normal mains work and would be yours to do as a qualified person.)

---

## 9. Visual mockups

Concept CAD of the post-top housing, and a photoreal dusk view of the drive. These are design mockups, not print-ready manufacturing drawings (add screw bosses, a gasket groove and drain details before you slice a keeper).

| File | What it is |
|---|---|
| `housing.scad` (this folder) | OpenSCAD model, millimetres. `VIEW="beauty"` or `VIEW="full"`. Colour works in `--preview` only. |
| housing-render (not in this public snapshot) | 3/4 CAD render of the lantern: ASA body, teal diffuser, 5-6 W panel at 55° north, saddle clamp on a star picket. |
| housing-dimensions (not in this public snapshot) | Side elevation with the key dimensions. |
| housing-full (not in this public snapshot) | Full 1.5 m post, 500 mm in the ground, about 1 390 mm to the panel tip. |
| dusk concept (not in this public snapshot) | Photoreal concept of the bollards at dusk. |

**Key dimensions (mm):**

| Item | Size |
|---|---|
| Star picket (waratah / Y-post) | 1 500 long, 500 in ground, 1 000 above ground |
| Housing body | Ø 80 × 203 tall (battery 85 + electronics 55 + diffuser 45 + cap 18) |
| Diffuser ring | 45 tall, Ø 86 |
| 32700 cell | Ø 32 × 70, in the foam-lined 85 mm cup |
| Panel | 250 × 200 × 8, 55° from horizontal, facing true north |
| Housing bottom / diffuser centre / panel tip | 975 / ~1 140 / ~1 390 AGL |
| Saddle | 36 tall, two M6 bolts, 70 mm below the housing |

---

## Sources
- CN3722 LiFePO4 MPPT design with NTC: https://www.maltepoeggel.de/?lang=en&site=solar-mppt-cn3722
