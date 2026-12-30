# R74 combined product, corrected HUD reference scale

Exact R74 source 1,898 / 0f387dcb98ed3932cfd888dfac38c74d69859f32e38e712e0ed6179d6204b772, imports458 / 3f93fd7437faccd718552562e68e058e779ee66929c2ca3e01fbbb8b2f11222e. Final actual source receipt 4000540debba902cdc3607efceba12801e27c0c051ed67a081a4646316ffc9ab. Only two corrected native HUD helper/readback files changed from exact R72 held source; five HD raw textures+credits, native rules/AI/squad/title and R69 direct startup bridge unchanged. Prior R72 actual held due invalid headless CSS0.1 / logical440px control overflow; older R72 export recipe disabled. R74 check-only passed; not runtime proof.

Independent proof target:
`/workspace/scratch/539b1a9434de/vc-r74-four-native-product-proof/project`
receipt SHA 7ceebeb6bb3046df1ed487cee23b0d92f76ddedd521cd387155f307f471a0abb.
Actual native proof source requires actual HD shader and own stone material bindings, actual HUD Control rects within actual safe root/viewport, real logical reference1.0 with CSS null / unmeasured in headless, no touch reference hold, then actual R69 freeze/digest/watchdog/resume/expiry state. Headless lease attestation synthetic ONLY; no actual GPU pixels or screenshots. Fixture excluded from future pack; actual corrected candidate unchanged.

## Future actual native proof / new pack

Root owns actual headless run; this lane did not run. A failing proof prevents export. The export script directly verifies actual native.log marker + real exit0 + exact post-test proof closure and HD/HUD/freeze state before any new package is produced. It verifies all packed native HD raw texture files/credits and compiled actual R69/R74/R70/R67/R66/R61 dependencies. All old packs forbidden.

```sh
recipe=/tmp/vc-r74-prep/four-native-product-web
exportdir=/workspace/scratch/539b1a9434de/vc-r74-four-native-product-export
proofdir=/workspace/scratch/539b1a9434de/vc-r74-four-native-product-post-proof
python3 "$recipe/export_once.py" --execute "$exportdir"
exportsha=$(sha256sum "$exportdir/export-receipt.json" | cut -d' ' -f1)
python3 "$recipe/qualify_product.py" --export "$exportdir" --export-sha256 "$exportsha" --prepare-proof "$proofdir"
engine=/tmp/vc-r32-work/pack/godot
printf '%s  %s\n' f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 "$engine" | sha256sum -c -
set +e
XDG_DATA_HOME="$proofdir/data" XDG_CACHE_HOME="$proofdir/cache" XDG_CONFIG_HOME="$proofdir/config" \
 timeout 300 "$engine" --headless --path "$proofdir/project" --script res://proof_r74_native_combined.gd > "$proofdir/native.log" 2>&1
code=$?
set -e
printf '%s\n' "$code" > "$proofdir/native.exit"
python3 "$recipe/qualify_product.py" --export "$exportdir" --export-sha256 "$exportsha" --admit-proof "$proofdir"
```

The post-export native proof is a separate actual run on exact exported source/import tree plus excluded proof-only fixture. It checks packed raw HD payloads, all229 imported runtime payloads/remaps/cache, and actual native state + HD/HUD; not independent GPU/physical phone.

## Future exact private stage and one actual combined browser

```sh
proofsha=$(sha256sum "$proofdir/post-export-native-product-proof.json" | cut -d' ' -f1)
stage=/workspace/scratch/539b1a9434de/vc-r74-four-native-product-private-stage
python3 "$recipe/assemble_stage.py" --export "$exportdir" --export-sha256 "$exportsha" --proof-target "$proofdir" --proof-sha256 "$proofsha" --out "$stage"
stagesha=$(sha256sum "$stage/stage-receipt.json" | cut -d' ' -f1)
timeout 400 python3 "$recipe/smoke_r74.py" "$stage" /workspace/scratch/539b1a9434de/vc-r74-four-native-product-browser-proof --stage-sha256 "$stagesha" --chromium /tmp/chromium --preview-timeout 180
```

Stage keeps actual R69 direct wire and immutable R69 renderer source graph; new content-addressed actual pack and new actual route proof required; old R69 stage preserved unrun. Browser must observe actual measured CSS scale source actual_web_canvas_css, current canvas size agreement, actual safe/visible native HUD rectangles and ≥44 CSS touch targets. Headless logical reference cannot qualify browser measurement. Capture actual native title + native battle with current real material binding and HUD readback before optional Three. If renderer holds, retain and label actual native screenshot. Actual optional Three qualification must show real frozen unchanged watchdog heartbeat, real WebGL completion fence, exact atomic native resume, current renewed tick and trusted actual input/fallback. No fake pixels, no duplicate R69 run, no automatic retry, no deployment.
