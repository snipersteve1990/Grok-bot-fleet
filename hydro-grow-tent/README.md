# Hydroponics grow tent

The tent runs on Home Assistant plus an ESP32-C3 with an SHT4x sensor. Lights come on at 6am and off at 22:00. An extract-fan automation chases humidity, and a safety automation shuts the heater off if the climate sensor drops out.

I also log pH and EC for the tanks (including a Kratky tomato in a 25 L bucket). That logging is still a bot workflow rather than a packaged app, so extra logging code is **code coming**.

The lettuce pods are a modular DWC design I print in PETG. CAD and a parts list are under `pods/`.

## What's in this folder

| Path | What it is |
| --- | --- |
| `ha/automation-grow_lights_*.yaml` | Live 6am on / 22:00 off automations |
| `ha/automation-grow_tent_extract_fan_humidity_controller.yaml` | Live humidity extract-fan controller |
| `ha/automation-grow_tent_heater_sensor_loss_shutoff.yaml` | Live heater safety shutoff |
| `esphome/grow-tent-sensor.yaml` | ESPHome sensor config (Wi-Fi and keys are `!secret` placeholders) |
| `esphome/secrets.example.yaml` | Example secrets file — do not commit a filled copy |
| `tools/` | Helpers used to design and test the extract-fan controller |
| `pods/` | Printable DWC pod CAD, parts list and build notes |

Copy `esphome/secrets.example.yaml` to `secrets.yaml` and fill in your own Wi-Fi and keys. The published YAML does not include my SSIDs or passwords.
