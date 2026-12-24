#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat pins.part-00 pins.part-01 pins.part-02 pins.part-03 pins.part-04 >"$tmp"
echo "bc266b556c1dc70499895644d3d362a3b1ff39d2e452e6718d0baa031908434e  $tmp" | sha256sum -c
if [[ -e pins.json ]];then cmp "$tmp" pins.json;else cp "$tmp" pins.json;fi
