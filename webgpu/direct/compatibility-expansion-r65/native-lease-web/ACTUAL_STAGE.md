# Actual R65 private native lease stage

The root executed one actual independent native export and one post-export native state test. This lane performed exact byte audit and assembly, not browser or deployment.

- PCK SHA 782a915b7a6f27f255d9a88a1615441b52d1870b3b0572a004089eaf0a058250 (58,346,032 bytes).
- Actual export receipt SHA 50f7f2235aaa98770086816c9569a80bd03c93368924978e867f4f588586675b.
- Actual post-export state proof SHA 41c3c317b8335469a3d7b9064d9df7c6d4b4bb79a4aa0f78db33f23fae9cf37e; root's genuine exit 0, actual native viewport property and tick evidence, synthetic host attestation only.
- Post-export byte audit matches all 229 PCK imported payloads, exact one-to-one runtime remaps, runtime UID/class metadata, unchanged source and import closure before/after actual state run.
- Stage directory: `/workspace/scratch/539b1a9434de/vc-r65-native-lease-private-stage`.
- Stage receipt SHA 79ba012b3a16b17550ca06718c6b0a1316d08e2b7bd8d1de1e8a3253ad38f5c5; 1,045 files, 202,565,033 bytes excluding receipt. Exact new PCK only, no old launcher.
- Actual entry `frontier-four-r65-native-lease-private.html` SHA a87c7750f643882f2bb8d484027bc0e65a4d367c6728dd6771d5a717a103f1f8.
- Actual filled host/boot syntax checks PASS. Browser GPU proof pending.

## Future one-shot real browser proof

```sh
timeout 400 python3 /tmp/vc-r65-prep/native-lease-web/smoke_r65.py \
 /workspace/scratch/539b1a9434de/vc-r65-native-lease-private-stage \
 /workspace/scratch/539b1a9434de/vc-r65-native-lease-browser-proof \
 --stage-sha256 79ba012b3a16b17550ca06718c6b0a1316d08e2b7bd8d1de1e8a3253ad38f5c5 \
 --chromium /tmp/chromium --preview-timeout 180
```

The harness serves only exact stage manifest paths, verifies the new content addressed pack, blocks nonlocal network, uses actual trusted touch (not direct commands), accepts real ARM/ACTIVATE/RENEW evidence only, attempts a safe isolated visible actor selection if one exists, then sends actual native pause through displayed command HUD and checks same-model/session real native 3D restoration. Actual screenshots only; each screenshot records whether real browser state remained qualified on both sides of capture. No automated retries. A software Chromium result is not physical iPhone evidence. No main push/deploy.
