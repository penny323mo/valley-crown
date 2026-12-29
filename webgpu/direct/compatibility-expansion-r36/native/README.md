# R36 private native six-player food-access session and entry

R36 advances R35's separately qualified six-seat native layout toward playable mode integration without altering the current product. The narrow caller-only factory provides exact preset `crossroads_timber_food_access_6p_private_v1`, count 6, human seat 0 with five real native AI controllers. It refuses historical presets, two- and four-player counts, and mismatched restore identities. The native model is the exact R35 map (not a new unqualified map).

The R36 controller inherits the existing V19 normal strategy and changes only its exact model/identity gate. A separate strict model codec derives from the existing V17 Timber codec, with new six-player-only model/map/footprint identity, including R35 source hashes. A separate session codec derives from the V19 guarded codec and retains its model and AI validation, exact typed routes, same-source reconstruction and canonical envelope checks, using new model/controller identities and canonical session build. Existing model/session codecs and old save slots are deliberately untouched. This is an in-memory private entry API and source qualification, not an exposed UI button, persistent product save slot, exported pack, or Web release.

## Reproduce in a disposable native R35 source project

First install the R35 map sources as documented in R35/maps. Then run:

```sh
python install_native_session.py /path/to/disposable/r35-project
XDG_DATA_HOME=/tmp/vc-r36-proof-data /path/to/godot-4.6.3 --headless --path /path/to/disposable/r35-project --script res://r36_native_food_access_session_proof.gd
```

Installer verifies 245 inherited/referenced scripts and all five new source files against exact SHA-256 pins, refusing any conflicting overwrite. The proof checks actual source-mode start, native controller decisions and ordinary economy, strict save/reconstruct, rejection of historical codec envelopes and tampering, separately allocated restore, and actual deterministic tick continuation. Output is the original JSON result line, not an inferred claim.

The product title, native PCK, browser bridge, save menu/slot/transport, 2P/4P and historical 6P routes remain unchanged. No deployment, local Codex usage, CI, or hosted device test.

## Actual result

Godot 4.6.3 stable, exit 0: **27/27 checks passed.** Actual native six-player game advanced to tick 90, with all six seats depositing food and five AI seats collectively issuing 28 recorded orders and establishing five sites. The exact canonical 324,124-byte session checkpoint was created and reconstructed in a distinct model/controller, with equal game and AI SHA-256 before/after. After advancing both continuous and restored sessions another 80 ticks, their game and AI canonical hashes, all six banks/deposits, sites and order counts still match exactly at tick 170 (34 orders). Historical V17/V19 codec envelopes, wrong modes/counts and hash tampering were rejected. This proves early-game native continuity, not an entire match, full competitive balance, phone/Web rendering, long-run save robustness or persistent product slots.
