# Home lab health

A weekly read-only collector for a home lab. Host health, disk and backup age, upgradable packages, and certificate and port probes. Findings go to an agent for the update pass.

## What's in this folder

`weekly-collector/` holds the collector, its systemd timer and service, and install scripts. All hosts, addresses and other lab details live in a local, gitignored config file that is not in this repo; `collector.local.example.json` shows the format with made-up values.

NAS redundancy and photo-library migration work is still in progress, so those pieces are **code coming** as their own packages.
