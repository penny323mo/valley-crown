# R375 / R366: inactive latest-release binding (source only)

This package binds the actual R366 native adopted PCK and 128 entry-aligned chunks to the **exact previously reviewed R367 bounded two-stream loader** and the same generic latest selector. It neither creates a site/release folder nor activates a pointer. It does not fetch network data, write chunks or copy a full PCK. It does not change native engine/flags or new gameplay. It is not a playable link.

- Current exact PCK: 283,176,184 bytes. Independently re-streamed all 128 extents into SHA-256 without writing a second copy: 124 reused R361 extents (281,171,216 bytes), four novel (2,004,968 bytes); every extent byte-compared to actual R366.
- The potential warm pack delta is **2,004,968 bytes (PCK only)** if all previous same-scheme shared chunks remain cached. No actual browser cache, CDN cache, billing or performance has been measured. Release-local WASM/JS and other metadata may download again. Old public R15 first upgrade is cold: pack + WASM = **320,876,850 bytes** (excludes ancillary assets).
- Immutable release folder is derived from exact candidate manifest SHA-256; manifest is under 131,072-byte cap; boot pins exact manifest bytes & SHA, entry pins boot and unchanged engine via SRI. Two streams share the single engine-owned ArrayBuffer; individual chunk and whole digests, bounded offsets, fail-closed abort; no retry, service worker, old version fallback, or bypass of native authority.
- The unchanged latest selector fetches latest.json with a unique query and no-store, validates the exact manifest, refuses service workers, then redirects to immutable same-origin entry. This reduces stale client/CDN reuse but does not guarantee an origin/CDN is current. Future release requires separately authorized materialization, verification and pointer activation after immutable dependencies are available; no active latest.json or deploy command is included here.

Read-only verification:

    python vc-r375-r366-entry-loader-prep/bind.py verify
    node vc-r375-r366-entry-loader-prep/validate_source.mjs

The original stage, prior actual pack, export, and plan proofs must be present and exact. Node checks are local source validation only, not actual engine/Safari/browser execution.
