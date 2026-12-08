# Protege GX

Home Assistant talks to a Protege GX access and alarm system: lock or unlock doors, arm or disarm areas, get a push notification when an area goes into alarm, and drive a related light.

These are the Home Assistant scripts and automations, exported and then genericised: every entity ID is a placeholder (`lock.door_1`, `alarm_control_panel.zone_a`, `light.area_1`, `notify.mobile_app_<PHONE>`). Map them to your own entities. The panel connection and credentials are not part of this repo.

## What's in this folder

Lock / unlock scripts for two doors, arm / disarm scripts for two zones (the arm scripts use Home Assistant's "arm away" action), an area-alarm push notification, and a light automation that follows a door sensor.

A cleaner integration and dashboard is on the roadmap. Extra UI work is **code coming**.
