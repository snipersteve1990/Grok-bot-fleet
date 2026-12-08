#!/bin/bash
# Rollback: disables the timer and removes only the files install.sh put down.
# Reports in /var/lib/homelab-weekly are kept unless --purge-reports is given.
set -u
systemctl disable --now homelab-weekly.timer 2>/dev/null
systemctl stop homelab-weekly.service 2>/dev/null
rm -f /etc/systemd/system/homelab-weekly.service /etc/systemd/system/homelab-weekly.timer
for f in collect.py collector.local.json uninstall.sh; do rm -f "/usr/local/lib/homelab-weekly/$f"; done
rmdir /usr/local/lib/homelab-weekly 2>/dev/null
systemctl daemon-reload
[ "${1:-}" = "--purge-reports" ] && rm -rf /var/lib/homelab-weekly
echo "homelab-weekly removed (reports kept unless --purge-reports)"
