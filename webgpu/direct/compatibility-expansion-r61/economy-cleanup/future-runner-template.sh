#!/usr/bin/env bash
# Explicit future activation only. No retries, deployment, web or original edits.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
: "${GODOT_BIN:?provide absolute path to Godot 4.6.3}"
version="$("$GODOT_BIN" --version)"
[[ "$version" == 4.6.3.* ]] || { echo "HOLD: expected Godot 4.6.3; got $version"; exit 1; }
python3 verify_closure.py
# An attempt is never automatically repeated. Explicit new qualification/version
# must decide how to address a HOLD; logs retained unchanged here.
mkdir "$here/attempt" || { echo "HOLD: proof attempt already exists"; exit 1; }
mkdir "$here/attempt"/{cache,config,data}
export XDG_CACHE_HOME="$here/attempt/cache" XDG_CONFIG_HOME="$here/attempt/config" XDG_DATA_HOME="$here/attempt/data"
# Only isolated project import/cache. No modifications to the source authority.
if ! timeout 420s "$GODOT_BIN" --headless --path "$here/project" --editor --import >"$here/attempt/import.log" 2>&1; then
    echo "HOLD: isolated import failed"; exit 1
fi
if grep -E 'SCRIPT ERROR:|Parse Error|ERROR: Failed to load script' "$here/attempt/import.log"; then
    echo "HOLD: source/import error"; exit 1
fi
if ! timeout 480s "$GODOT_BIN" --headless --path "$here/project" --script res://proof_r61_six_native_economy.gd >"$here/attempt/runtime.log" 2>&1; then
    echo "HOLD: native proof failed"; tail -4 "$here/attempt/runtime.log"; exit 1
fi
if grep -E 'SCRIPT ERROR:|Parse Error|^ERROR:|ObjectDB instances leaked at exit' "$here/attempt/runtime.log"; then
    echo "HOLD: runtime error"; exit 1
fi
python3 - <<'PY'
from pathlib import Path
import json
lines=[x.removeprefix("R61_SIX_ECONOMY_ACTUAL ") for x in Path("attempt/runtime.log").read_text().splitlines() if x.startswith("R61_SIX_ECONOMY_ACTUAL ")]
assert len(lines)==1, "HOLD: missing/duplicate actual receipt"
receipt=json.loads(lines[0])
assert receipt["pass"] is True and receipt["gameplay_pass"] is True and receipt["hold"]=="" and all(receipt["cleanup_observed"].values()), "HOLD: native proof rejected"
assert len(receipt["opening_seats"])==6 and receipt["alternate_haul"]["old_kind"]==0 and receipt["alternate_haul"]["new_kind"]==1
assert receipt["alternate_haul"]["old_node"]!=receipt["alternate_haul"]["new_node"] and len(receipt["actual_deposits"])>=1 and receipt["age"]==2
assert receipt["housing_complete"]["actual_cap_after"]==[15,20]
Path("attempt/receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
print("Native receipt recorded. No browser, iPhone, export, or publishing claim.")
PY
