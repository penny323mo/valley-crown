# R361 actual entry-aligned pack reuse experiment

The old anchored method introduced five 32 MiB fixed offsets inside a region of many unchanged actual resources following a small insertion. This alternative uses the authenticated PCK-v3 directory: put cuts before and after each entry whose payload is at least 1 MiB, retaining small name-hash cuts between those entries. All native padding belongs to the preceding extent. No fixed-size split is needed in either actual pack. The proof refuses unsupported PCK shapes, overlap, nonpositive/ambiguous entries, excessive max extent or count rather than inventing missing bytes.

Verified from exact R354/R361 exclusive adopted PCKs:
- R354 has 127 extents; R361 has 128; maximum is 8,365,824 B.
- R361 reuses 121 exact digest/length extents, 275,371,200 B (97.24965%).
- Seven novel extents total 7,787,864 B, compared with 181,426,248 B using the previous method (95.7074% less).
- All 283,159,064 B are streamed from their exact R354 or R361 sources and compared byte-for-byte with the actual current pack. Complete SHA256 equals 9a197325eedf719e774c0b8f53e65e0702f90d88f6dbba3e60071a7c4fd656b5.
- Theoretical unique content storage for both releases is 287,172,668 B in 134 objects versus 562,543,868 B of whole packs.

**Migration and runtime caveats:** the 7.79 MB warm increment requires R354 to have been retained under this same proposed scheme. Old 38-extent R354 metadata shares only 33,593,584 B of exact object keys with the new R361 plan; no old-cache subrange migration is implemented. The current public R15 version is unchunked; first visit to any future chunked version remains cold. More objects (128 vs 38) may affect request overhead; no latency, hosted cache, billing, Safari, or runtime performance claim. This experiment creates metadata only. It does not write binary chunks or duplicate PCKs, alter boot code, publish, trigger CI, or change any existing deployment.
