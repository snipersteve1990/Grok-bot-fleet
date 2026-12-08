# Robot lawn mower

Home Assistant starts a selected mowing area, pauses and resumes jobs, docks the mower, and records a confirmed finish. Automations sit on top of that: a half-hourly schedule check, a dry-ground and cutoff gate, gate transit, and opening a gate when the mower is coming home.

There are more mower automations than I have exported here (progress tracking, recharge handling, obstacle avoidance, fault alerts). This folder is a representative set of the scripts plus the scheduling, transit and return automations, taken from Home Assistant as they run.

Area, gate, zone and entity names are generic placeholders (`Area 1`..`Area 5`, `gate_1`, `gate_2`, `mower_1`). Map them to your own entities. No map cards, GPS traces or coordinates are included.

## What's in this folder

The `script-mower_*` files are the job-control scripts. The `automation-*` files are the schedule, dry-ground, gate-transit and return automations.

Tidy, testable packages for the rest of the mower logic are **code coming**.
