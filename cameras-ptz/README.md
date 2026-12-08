# Cameras and pole PTZ

A pole-mounted PTZ camera covers a vehicle approach. When ANPR sees a vehicle and the gate is open, Home Assistant can hand the camera to a small tracker service. That service steers the PTZ over ONVIF, following a car box from Frigate, then sends the camera home when the target is lost.

The tracker speaks MQTT to Home Assistant. A kill switch and a "mower owns the camera" flag stop it fighting the mower-watch automations.

Camera health and TLS/certificate probes live with the weekly lab collector in [home-lab-health](../home-lab-health/), not as a separate Home Assistant package yet.

## What's in this folder

| Path | What it is |
| --- | --- |
| `tracker/tracker.py` | Live pole PTZ car tracker |
| `tracker/ptzcam.py` | ONVIF RelativeMove helper |
| `tracker/pole-ptz-tracker.json` | Tunables (deadband, settle, presets) |
| `tracker/pole-ptz-tracker.service` | systemd unit |
| `tracker/dryrun_test.py`, `tracker/nudge_test.py` | Offline / nudge tests |
| `ha/automation-ptz_anpr_detection_with_auto_return.yaml` | Live ANPR hand-off and auto-return automation |
| `ha/automation-pole_ptz_tracker_mqtt_bridge.yaml` | Live MQTT bridge for the tracker helpers |
| `ha/script-thermal_camera_wipe.yaml` | Live thermal camera wipe script |

Credentials for the camera and MQTT go in `tracker/.env.example` (copy to `.env` and keep it private). Hostnames in the automation descriptions have been replaced with placeholders.

I still want a proper package for camera health, certificate checks and the rest of the camera grid. That's **code coming**.
