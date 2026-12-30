# ACTUAL R72 HOLD — do not export this exact source

Actual headless native run returned exit 1 only for HUD geometry. Ground 2K and six own structural stone material slots bound exactly; R69 native freeze/watchdog/restore passed. Headless CSS scale 0.1 produced logical 440px buttons and actual geometry HOLD. Reduced receipt: actual-held-native-proof.json. The export recipe now rejects execution for this exact held source. The procedure below is historical template only; use a separately qualified new successor source.

# R72 combined native HD + HUD + R69 transition, source recipe

R70 final combined native source is independently pinned and audited (1,898 source files / 6814ab6...; 458 imports unchanged). HUD agent confirmed final source immutable. R72 independent copy changes only one native view file to report already existing actual material binding receipt and actual named HUD Control rects/visibility/safe-area/command identity through current native Web readback. It does not invent or set geometry, change rendering, commands, title callback, native rules/AI/squad, freeze/digest or lease. New exact source 1,898 / 27cd2acfff2351da443198182cc9c133215dffd43f7f921c7b86a69517617172, actual target receipt 2a6f041c4ec93d55bc5de6188aab62e509229e4b2afed36d39086790ae968a76. Five raw real HD textures + credits exact source files, not AI upscales. R69 earlier stage is preserved unrun baseline; do not validate older stage instead of latest combined candidate.

Native source: /workspace/scratch/539b1a9434de/vc-r72-four-native-product-source/project
Independent proof-only target: /workspace/scratch/539b1a9434de/vc-r72-four-native-product-proof/project
Proof target receipt eb3d16f305f3a1063976f339f7321b042ac3d9a1cca837253dce120a7114e9a3, actual fixture excluded from export. Root owns actual native run; this lane did not run Godot.

## Future exact new one-shot export and after-export native admission

The export recipe requires new compiled native HD/HUD + R67/R66/R69/R61 scripts; verifies every actual raw HD asset PCK entry and credits SHA; unchanged imports and source except new script UIDs; rejects older R69/R65/R56 pack bytes. Export by itself does **not** qualify actual binding/runtime or GPU.

```sh
recipe=/tmp/vc-r72-prep/four-native-product-web
exportdir=/workspace/scratch/539b1a9434de/vc-r72-four-native-product-export
proofdir=/workspace/scratch/539b1a9434de/vc-r72-four-native-product-post-proof
python3 "$recipe/export_once.py" --execute "$exportdir"
exportsha=$(sha256sum "$exportdir/export-receipt.json" | cut -d' ' -f1)
python3 "$recipe/qualify_product.py" --export "$exportdir" --export-sha256 "$exportsha" --prepare-proof "$proofdir"
engine=/tmp/vc-r32-work/pack/godot
printf '%s  %s\n' f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 "$engine" | sha256sum -c -
set +e
XDG_DATA_HOME="$proofdir/data" XDG_CACHE_HOME="$proofdir/cache" XDG_CONFIG_HOME="$proofdir/config" \
 timeout 300 "$engine" --headless --path "$proofdir/project" --script res://proof_r72_native_combined.gd > "$proofdir/native.log" 2>&1
code=$?
set -e
printf '%s\n' "$code" > "$proofdir/native.exit"
python3 "$recipe/qualify_product.py" --export "$exportdir" --export-sha256 "$exportsha" --admit-proof "$proofdir"
```

Post-export proof uses independent source copy and proof-only fixture; its actual material+HUD receipts validate exact native 2K ground maps, exact own central structural stone diffuse2K/normal1K/ARM1K bindings, actual mounted native HUD safe layout and retained command controls, and R69 actual native freeze/heartbeat/state-machine restoration. Synthetic host attestation ONLY for native lease state machine; no headless pixels/GPU/screenshots. If material or HUD check fails, HOLD; don't claim 2K from packed bytes alone. No automatic rerun.

## Exact new private stage and browser

```sh
proofsha=$(sha256sum "$proofdir/post-export-native-product-proof.json" | cut -d' ' -f1)
stage=/workspace/scratch/539b1a9434de/vc-r72-four-native-product-private-stage
python3 "$recipe/assemble_stage.py" --export "$exportdir" --export-sha256 "$exportsha" --proof-target "$proofdir" --proof-sha256 "$proofsha" --out "$stage"
stagesha=$(sha256sum "$stage/stage-receipt.json" | cut -d' ' -f1)
timeout 400 python3 "$recipe/smoke_r72.py" "$stage" /workspace/scratch/539b1a9434de/vc-r72-four-native-product-browser-proof --stage-sha256 "$stagesha" --chromium /tmp/chromium --preview-timeout 180
```

Stage reuses exact R69 direct protocol/renderer template graph. Only actual new R72/PCK/route/source pins filled, not previous pack. Browser source uses trusted native title Start (same NewSpacingFour and actual new title artwork) plus explicit preview, verifies actual native runtime HD binding/HUD safe-area evidence through Web readback, and **captures actual native title and native battle screenshot before optional Three**, with per-screenshot HD/HUD qualification flags. If native HD/HUD hold, native screenshot retained as diagnostic; if Three startup holds, genuine native screenshot still retained. Actual R69 frozen scene digest/tick/watchdog/fresh heartbeat, real WebGL fence, same-model atomic resume/current renewal, actual trusted native current input/pause/restore required for renderer pass. One real browser journey, no synthetic GPU or fake screenshot, no old R69 stage rerun. Software Chromium is not iPhone performance proof.
