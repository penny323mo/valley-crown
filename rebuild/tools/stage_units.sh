#!/usr/bin/env bash
set -euo pipefail
root="${1:-.}"
into="$root/rebuild/art/frontier_units"
src="$root/game/art/action_characters"
mkdir -p "$into/licenses"
for kit in spearman archer villager; do install -m 644 "$src/interchange/$kit.glb" "$into/$kit.glb"; done
install -m 644 "$src"/licenses/*.txt "$into/licenses/"
