#!/bin/bash
# Stage a box-local PDF for lab printing. The box cannot reach <HOST_17>/24,
# so this script cannot talk to CUPS itself. It validates the file and prints
# the exact hop commands. An agent must still CopyFromBox the PDF to a
# connected lab hop (<HOP_PC> or <HOP_SERVER>) and SSH/scp it to <PRINT_HOST>.
set -euo pipefail

copies=1
duplex=0
pages=""
grayscale=0

usage() {
  cat <<'H'
Usage: print-to-lab.sh [options] FILE.pdf

Validates a PDF on this box and prints the transfer + lab-print commands.

  --copies N, -n N     number of copies (default 1)
  --duplex, -d         two-sided, long-edge
  --pages RANGE, -P R  page range, e.g. 1-3 or 1,3,5
  --grayscale, -g      monochrome
  -h, --help           this help

This is not a one-shot network print from the box. See README.md.
H
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -n|--copies)
      copies="${2:-}"
      [[ "$copies" =~ ^[1-9][0-9]*$ ]] || { echo "print-to-lab.sh: copies must be a positive integer" >&2; exit 2; }
      shift 2
      ;;
    -d|--duplex) duplex=1; shift ;;
    -P|--pages)
      pages="${2:-}"
      [[ -n "$pages" ]] || { echo "print-to-lab.sh: page range required" >&2; exit 2; }
      shift 2
      ;;
    -g|--grayscale|--mono) grayscale=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --) shift; break ;;
    -*) echo "print-to-lab.sh: unknown option $1" >&2; usage >&2; exit 2 ;;
    *) break ;;
  esac
done

if [[ $# -ne 1 ]]; then
  echo "print-to-lab.sh: exactly one PDF file is required" >&2
  usage >&2
  exit 2
fi

file=$(readlink -f "$1")
if [[ ! -f "$file" ]]; then
  echo "print-to-lab.sh: file not found: $1" >&2
  exit 2
fi
if ! dd if="$file" bs=5 count=1 status=none 2>/dev/null | grep -q '%PDF-'; then
  echo "print-to-lab.sh: not a PDF (missing %PDF- header): $file" >&2
  exit 2
fi

base=$(basename "$file")
lp_flags=(-n "$copies")
[[ "$duplex" -eq 1 ]] && lp_flags+=(--duplex)
[[ -n "$pages" ]] && lp_flags+=(--pages "$pages")
[[ "$grayscale" -eq 1 ]] && lp_flags+=(--grayscale)
# shell-escape flags for display
flags_disp=""
for a in "${lp_flags[@]}"; do
  flags_disp+=" $(printf '%q' "$a")"
done

cat <<H
PDF ok: $file
bytes: $(wc -c < "$file")

The box cannot reach the printer or <PRINT_HOST>. An agent must:

  1. CopyFromBox
       box_path: $file
       Prefer <HOP_PC> (<UUID>) when connected:
         computer_path: <HOP_PC_PATH>\\$base
       Always-on fallback: <HOP_SERVER> (<UUID>):
         computer_path: <HOP_SERVER_PATH>\\$base

  2. From that hop, scp to <PRINT_HOST> and print (do not use auto-print):

       <HOP_PC>:
         scp "<HOP_PC_PATH>\\$base" <PRINT_USER>@<HOST_12>:/srv/print-inbox/
         ssh <PRINT_USER> "lab-print${flags_disp} /srv/print-inbox/$(printf '%q' "$base")"

       <HOP_SERVER>:
         scp -i \$env:USERPROFILE\\.ssh\\<SSH_KEY> "<HOP_SERVER_PATH>\\$base" <PRINT_USER>@<HOST_12>:/srv/print-inbox/
         ssh -i \$env:USERPROFILE\\.ssh\\<SSH_KEY> <PRINT_USER>@<HOST_12> "lab-print${flags_disp} /srv/print-inbox/$(printf '%q' "$base")"

  3. Confirm the CUPS job completed, then delete the hop copy and optionally
     the inbox copy. Leave the original on the box alone.
H
