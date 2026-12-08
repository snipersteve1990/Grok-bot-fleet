# Grok-bot-fleet

A fleet of about 15 Grok Bots that run my smart home, home lab and everyday admin. A front-door assistant, Jarvis, routes jobs to specialists, and they work together through Home Assistant, a Proxmox home lab and a NAS on a rural property.

This repository is a scrubbed snapshot of the automations, scripts and tools behind that setup. Hosts, addresses, device names, entity IDs, credentials and serials are replaced with placeholders. Live secrets stay in a private `secrets.yaml` or `.env`; see [secrets.example](secrets.example).

I want to turn this from bots-on-chat into real code: a home lab dashboard, proper camera, access-control, mower and Home Assistant automations, and print workflows, built with Grok Build and kept here on GitHub.

I'd also use Grok Bot's phone calling as soon as it reaches my country, for example to answer and screen calls while I'm busy.

## What's running now

### Security

IP camera integrations in Home Assistant, a PTZ camera that tracks vehicles, camera health and certificate checks, and a Protege GX access control integration (doors, areas, arm/disarm and alarm push).

### Home and garden

Robot lawn mower automations (schedules, dry-ground checks, gate transit, pause/fault alerts), a garden irrigation pump schedule, an ESP-based hydroponics grow tent with humidity-controlled extract fan and timed lights plus pH/EC logging, and a solar driveway lighting build.

### Lab

Weekly Proxmox and Home Assistant health checks and update passes, NAS redundancy work, and a Google Photos to self-hosted Immich migration.

### Making

3D printing on a Bambu P2S, with a preview before every print.

### Everyday

Inbox triage, grocery price comparison feeding Home Assistant shopping lists, meal plans with printed recipe cards, bills, and breach monitoring.

## Project folders

| Folder | What's in it |
| --- | --- |
| [cameras-ptz](cameras-ptz/) | PTZ car tracker (Python + systemd + MQTT), ANPR hand-off and MQTT-bridge automations, thermal camera wipe script |
| [protege-gx](protege-gx/) | Home Assistant scripts and automations for locks, area arm/disarm, alarm push and a door-linked light (generic entity names) |
| [mower](mower/) | Start/resume/pause/dock scripts and a representative set of scheduling, gate-transit and return automations |
| [hydro-grow-tent](hydro-grow-tent/) | Grow-tent light, extract-fan and heater-safety automations, ESPHome sensor YAML, pod CAD |
| [irrigation](irrigation/) | Garden pump morning run automation |
| [solar-driveway-lights](solar-driveway-lights/) | Housing CAD and the prototype plan for solar colour-changing driveway lights |
| [home-lab-health](home-lab-health/) | A read-only weekly lab health collector driven by a local, gitignored config |
| [3d-printing](3d-printing/) | Print-hop script and notes (hosts and addresses are placeholders) |
| [grocery-pipeline](grocery-pipeline/) | Price-comparison scripts that feed Home Assistant shopping lists |

Where a project is still chat-and-notes rather than shareable code, the folder README marks it **code coming**.

## The fleet

| Bot | Job |
| --- | --- |
| Jarvis | Front door, email, meals, and routing work to the others |
| Penny | Grocery price comparison |
| System Admin | Home Assistant, lab, NAS and printers |
| Paperboy | Briefings and inbox watch |
| Gardener | Hydroponics and garden |
| Bramble | Outdoor project helper |
| Chippy | DIY builds |
| Shopfront | Listing drafts |
| Ledger | Bills |
| Deadbolt | Breach monitoring |
| Volt | Wiring and security-system advice |
| Coach Kai | Food log |
| Fred | Calendar and inbox helper |
| Goblin | Weekly rabbit hole |
| dr eggbot | Builds new bots |

## Roadmap

What I want to build and keep in this repo:

1. A home lab dashboard that shows node health, backups, certificate expiry and printer state in one place.
2. Cleaner camera and PTZ workflows: tracking, camera health and certificate checks as proper code rather than one-off scripts.
3. A tidier Protege GX integration and UI in Home Assistant.
4. Mower automations that are easier to test and change (area jobs, gate transit, weather gates).
5. Grow-tent and irrigation as versioned ESPHome + Home Assistant packages, including pH/EC logging.
6. Print workflows: preview, approval, then send to the P2S or the document printer, with nothing printing until I've said so.
7. The grocery pipeline finishing in Home Assistant shopping lists.

None of this is a live dump of my network. If you reuse anything, point it at your own hosts and put real credentials only in a private secrets file.
