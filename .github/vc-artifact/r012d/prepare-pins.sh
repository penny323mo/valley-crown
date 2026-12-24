#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat pins.part-00 pins.part-01 pins.part-02 pins.part-03 pins.part-04 >"$tmp"
echo "fc6b5f6677461027bf66dad0853506685c94fff8ab117c73176663f5d41b4427  $tmp" | sha256sum -c
if [[ -e pins.json ]];then cmp "$tmp" pins.json;else cp "$tmp" pins.json;fi
