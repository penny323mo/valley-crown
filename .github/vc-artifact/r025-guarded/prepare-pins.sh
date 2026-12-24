#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat pins.part-00 pins.part-01 pins.part-02 pins.part-03 pins.part-04 pins.part-05 pins.part-06 >"$tmp"
echo "075efea98a05c8ee01e1e939b61f6c37397bcce639f225c35a50370bad3888a0  $tmp"|sha256sum -c
if [[ -e pins.json ]];then cmp "$tmp" pins.json;else cp "$tmp" pins.json;fi
