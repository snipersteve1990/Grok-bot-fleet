# Lab print route (Epson EcoTank)

A repeatable path for printing PDFs that live on a shared agent box. The box cannot reach the printer's LAN, so every print is an **agent-mediated hop**, not a pure local shell command.

All hosts, usernames, key names and addresses below are placeholders.

## Overview

| Item | Value |
| --- | --- |
| Print host | `<PRINT_HOST>` (a small Linux container running CUPS) |
| Access | SSH from a hop machine: `ssh <PRINT_USER>@<PRINT_HOST>` |
| Queue | `epson_et3950` (default queue) |
| Device URI | `ipp://<PRINTER_HOST>/ipp/print` (IPP Everywhere driver) |
| Defaults | A4, single-sided, not shared |
| Helper | `lab-print`, a thin wrapper around `lp` |
| Inbox | `/srv/print-inbox/` - staging folder only. **Nothing in it is auto-printed.** |
| CUPS exposure | Local only: remote admin off, sharing off, no network discovery |

## How an agent hands over a PDF

1. Put the PDF on the shared box (a print-queue folder).
2. Tell the printing agent the **absolute path** and the options (copies, duplex, pages, grayscale).
3. The printing agent runs the route below. `print-to-lab.sh` alone does not send bytes to the printer.

## How to print

On the box, validate and get the hop commands:

```bash
./print-to-lab.sh path/to/file.pdf
./print-to-lab.sh --copies 1 --grayscale path/to/file.pdf
```

Then the agent:

1. Copies the PDF from the box to a connected hop machine (the script prints the exact paths).
2. `scp`s it to `<PRINT_USER>@<PRINT_HOST>:/srv/print-inbox/`.
3. Runs `lab-print` on the print host:

```bash
lab-print /srv/print-inbox/file.pdf
lab-print --copies 2 --duplex --pages 1-3 --grayscale /srv/print-inbox/file.pdf
```

`lab-print` options: `--copies N` / `-n N`, `--duplex` / `-d` (two-sided long-edge), `--pages RANGE` / `-P`, `--grayscale` / `-g`. Defaults are one copy, A4, single-sided, colour.

4. Confirms the CUPS job reached `completed`, then deletes the hop-machine copy. The original on the box is left alone unless the requester asked otherwise.

## Caveats

- Printing from the box always needs a connected hop machine.
- Do not send CUPS test pages; they use ink. Check `lpstat` / IPP state first.
- Ink levels are estimates from the printer's IPP markers.
- Inbox files sit until someone runs `lab-print`; they will not print themselves.
