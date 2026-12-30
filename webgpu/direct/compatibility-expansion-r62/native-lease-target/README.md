# R62 isolated native lease target, source-only

This is a reproducible recipe on the *actual post-export-qualified R56* native tree. The read-only audit recomputed all 1,880 visible source files and all 458 imported-file SHAs against the prior genuine receipt, and checked runtime metadata, precise model/traffic, original PCK identity and exact overlay pins. It does not claim the old R56 pack contains R61 source.

`prepare_overlay.py` reads only unless explicitly invoked with `--materialize`. The checked pre-import overlay changes exactly four file paths: existing scoped view, new R61 bridge, new headless proof, export exclusion config. No change to project main scene, native rules, previous imports, stored base, or previous PCK. Copy creates separate inodes, validates all before writing, then confirms old base closure unchanged. Future import may add .uid for the new scripts and editor caches; audit those changes explicitly rather than pretending the pre-import closure is the final export closure.

## Future separately authorized single native proof

The following is a proposed future recipe, not work executed by this lane. Do not auto-retry. Verify actual engine SHA before running. The target path must be absent. The test is headless and uses **synthetic host attestation only**, not a GPU or browser result.

```sh
set -eu
recipe=/tmp/vc-r62-prep/native-lease-target
target=/tmp/vc-r62-native-lease-target-proof
engine=/tmp/vc-r32-work/pack/godot
printf '%s  %s\n' f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 "$engine" | sha256sum -c -
python3 "$recipe/prepare_overlay.py" --materialize "$target"
mkdir "$target/data" "$target/cache" "$target/config"
XDG_DATA_HOME="$target/data" XDG_CACHE_HOME="$target/cache" XDG_CONFIG_HOME="$target/config" \
  timeout 300 "$engine" --headless --path "$target/project" --script res://proof_r62_native_lease.gd \
  > "$target/native.log" 2>&1
```

Require exit zero, no SCRIPT ERROR/ERROR lines, exactly one `R62_NATIVE_LEASE_STATE_MACHINE` JSON marker, explicit `pass:true`, and actual GPU/browser/pixels/screenshot/export/deployment booleans false. The genuine proof should observe same model/session, native ticks advancing while leased, actual viewport property true only after acknowledged synthetic activation, and false after expiry, pause and release. A pass does not authorize a Web export, actual GPU lease, visual claim or iPhone performance claim: those are distinct evidence stages.

The synthetic fixture is excluded from the future exported PCK. Never use its synthetic attestation or its native receipt as proof that an actual GPU frame completed. The real R61 browser handshake and proof must separately obtain actual renderer draw/fence and overlay evidence, and subsequently verify native fallback.
