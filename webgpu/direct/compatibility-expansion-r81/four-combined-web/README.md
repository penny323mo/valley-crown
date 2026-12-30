# Exact R81 combined 4P candidate, source and future test/export recipe
Canonical actual source (no proof fixtures) /workspace/scratch/539b1a9434de/vc-r81-four-combined-product-source/project.
Source 1949/54082f667331ae4b2c260f42b855953c6e8abf164e056abc0bcc856bbbc77d38, imports 494/d24dbf253eb7cd03b30e20b7c7116d425acf8fda3cf25370cd4c900b06f27505, full 2517/c30aa1b1ef2c1d78ed6cecc6782a18cd509b8daee34a1d7785629fb823d6014a. Root source receipt1623d131bf6c07938a5afebfcfbacc9bd32c462e7f361796f932411061d32700. Exact combined candidate pin74b053ef39be4a0023aa36d7d75e1fe3747dc50fc0e3936579941bcef9368c4b. Independent proof copy already materialized with fixture3ec707cbefbeeefa99832bcb99785a547e67442fc983999426c16aeceeb8b471, not export candidate. Distinct R81 actual source correction; old R79 parser/R80 runtime-held receipts preserved separately. All current native R77 wire/actual frozen intent/HD/HUD/keep proof requirements preserved. No production claims; tech separately qualified by root. Latest source includes R76 title authentic converted CC0 keep model, original textures (64-512 except genuine structural stone 2K/1K), R81 detailed keep correct native current scope and query. Actual native test has synthetic host attestation only, no actual GPU or image.
 
One future actual combined native run only after root's independent R81 keep qualification, with distinct proof copy:
```sh
D=/workspace/scratch/539b1a9434de/vc-r81-four-combined-proof
XDG_DATA_HOME="$D/data" XDG_CACHE_HOME="$D/cache" XDG_CONFIG_HOME="$D/config" timeout 80 /tmp/vc-r32-work/pack/godot --headless --path "$D/project" --script res://proof_r79_native_combined.gd > "$D/native.log" 2>&1
printf '%s\n' "$?" > "$D/native.exit"
```
Real query 23 surfaces 8570 triangles, new visible author model 15600 detail triangles, material role stone_l1 actual original 2K/1K, hidden old six slots excluded, native ground 2K, native HUD actual logical reference (not CSS), R77 old offer expiry/current native snapshot/gates and watchdog restoration required.

Once combined actual PASS and root other gates pass, root executes one exact new export:
```sh
P=/tmp/vc-r81-prep/four-combined-web
C=74b053ef39be4a0023aa36d7d75e1fe3747dc50fc0e3936579941bcef9368c4b
E=/workspace/scratch/539b1a9434de/vc-r81-four-combined-export
python3 "$P/export_once.py" --candidate-sha "$C" --execute "$E"
```
Never claim new PCK before export. Verify actual export log/source/import closure; independent fresh postexport native proof copy:
```sh
X=$(sha256sum "$E/export-receipt.json"|cut -d' ' -f1)
N=/workspace/scratch/539b1a9434de/vc-r81-four-combined-post-proof
python3 "$P/qualify_product.py" --candidate-sha "$C" --export "$E" --export-sha256 "$X" --prepare-proof "$N"
XDG_DATA_HOME="$N/data" XDG_CACHE_HOME="$N/cache" XDG_CONFIG_HOME="$N/config" timeout 80 /tmp/vc-r32-work/pack/godot --headless --path "$N/project" --script res://proof_r79_native_combined.gd > "$N/native.log" 2>&1
printf '%s\n' "$?" > "$N/native.exit"
python3 "$P/qualify_product.py" --candidate-sha "$C" --export "$E" --export-sha256 "$X" --admit-proof "$N"
```
Private stage assembly only after actual postexport proof:
```sh
Q=$(sha256sum "$N/post-export-native-product-proof.json"|cut -d' ' -f1)
T=/workspace/scratch/539b1a9434de/vc-r81-four-combined-private-stage
python3 "$P/assemble_stage.py" --candidate-sha "$C" --export "$E" --export-sha256 "$X" --proof-target "$N" --proof-sha256 "$Q" --out "$T"
```
One root-owned actual browser journey:
```sh
S=$(sha256sum "$T/stage-receipt.json"|cut -d' ' -f1)
timeout 400 python3 "$P/smoke_r79.py" "$T" /workspace/scratch/539b1a9434de/vc-r81-four-combined-browser-proof --stage-sha256 "$S" --chromium /tmp/chromium --preview-timeout 180
```
R79 recipe name/stem retained as first combined unexported target; actual R81 source receipt pin in every new pack/stage. Actual browser requires measured CSS, real native title + battle screenshot, actual native R81 detail/ground binding, trusted opt-in, fresh native snapshot, accepted real native gate map, real exact WebGL2 GPU fence/heartbeat/native ACK and real current input/restore. If Three HOLD, real native screenshot remains separately qualified; no phone/production claim, no synthetic screenshot or retry. No external deployment, CI, Vercel or push in recipe.
