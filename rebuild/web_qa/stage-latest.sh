#!/usr/bin/env bash
set -euo pipefail
work="$1"; checkout="$(dirname "$2")"
into="$work/art/frontier_units"; src="$checkout/game/art/action_characters"
mkdir -p "$into/licenses"
for kit in spearman archer villager; do install -m 644 "$src/interchange/$kit.glb" "$into/$kit.glb"; done
install -m 644 "$src"/licenses/*.txt "$into/licenses/"
