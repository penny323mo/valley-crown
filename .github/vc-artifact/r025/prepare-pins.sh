#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
cat pins.part-00 pins.part-01 pins.part-02 pins.part-03 pins.part-04 pins.part-05 >"$tmp"
echo "8b611993e89060c2305fa92fc46cbf42cde32af3d484eb2dfd3118d738c806f7  $tmp" | sha256sum -c
if [[ -e pins.json ]];then cmp "$tmp" pins.json;else cp "$tmp" pins.json;fi
