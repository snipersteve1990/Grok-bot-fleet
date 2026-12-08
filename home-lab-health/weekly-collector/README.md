# weekly-collector

A small, read-only weekly health collector for a home lab. It runs from a
systemd timer, writes `report.json` and a short `summary.txt`, and never fixes,
restarts or uploads anything.

| File | What it does |
| --- | --- |
| `collect.py` | The collector (Python standard library only) |
| `collector.local.example.json` | Example config with made-up placeholder hosts |
| `homelab-weekly.service` / `.timer` | systemd units (Saturday morning, server local time) |
| `install.sh` / `uninstall.sh` | Install and roll back |

## Configuration stays local

`collect.py` reads an **optional** config file, `collector.local.json` next to
the script (or the path in `HOMELAB_WEEKLY_CONFIG`). That file is gitignored and
never committed. It lists your own ping targets, TCP ports, TLS endpoints,
backup folders and extra machines to check over SSH. Copy
`collector.local.example.json` and edit it. With no config file only the local
checks run.

## Try it

```bash
HOMELAB_WEEKLY_OUT=/tmp/homelab-weekly python3 collect.py --mode test
cat /tmp/homelab-weekly/latest/summary.txt
```
