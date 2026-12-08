#!/bin/bash
# Installs the collector and a weekly timer. Run as root from this folder.
set -euo pipefail
D=/usr/local/lib/homelab-weekly
for f in /etc/systemd/system/homelab-weekly.service /etc/systemd/system/homelab-weekly.timer; do
  [ -e "$f" ] && { echo "EXISTS $f - abort"; exit 1; }
done
install -d -m 0700 "$D"
install -m 0700 collect.py uninstall.sh "$D/"
[ -f collector.local.json ] && install -m 0600 collector.local.json "$D/"
install -m 0644 homelab-weekly.service homelab-weekly.timer /etc/systemd/system/
python3 -m py_compile "$D/collect.py" && rm -rf "$D/__pycache__" && echo "python ok"
systemd-analyze verify /etc/systemd/system/homelab-weekly.service /etc/systemd/system/homelab-weekly.timer && echo "units ok"
systemctl daemon-reload && systemctl enable --now homelab-weekly.timer
systemctl list-timers homelab-weekly.timer --no-pager
