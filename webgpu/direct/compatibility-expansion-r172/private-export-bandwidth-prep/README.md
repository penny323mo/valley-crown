# R172: retired payload omission from private export only
Source-only, exact R166 baseline. No source/repo deletion, no runtime, no export,
no browser, no deployment, no change to Web admission or native modes, no altered
quality or license metadata. Estimated archive payload omission 14,902,476 bytes
(6.059%) of real 245,943,428-byte PCK, plus minor framing/alignment. 231 MB decimal
rather than 246 MB expected. This is not measured new download latency.

## Why the seven and only seven
- Four R95 lead files: current pinned `frontier_r95_native_lead_roof.gd` is R154
  slate treatment, wholly shares `r82_native_architecture` current CC0 source
  texture objects. No `FileAccess` here. Current slate 2K/1K maps preserved.
  Original lead photographic *derivative archive* and its 256px aux files can
  remain in full source/history; credits/provenance still packed.
- Two old derived 1K ground normal archives: current 4P `r82_native_environment`
  NORMALS exclusively lists original 2K leaf/path normals, loaded by exact path,
  byte/hash/dimensions. 2P `r67_duel_product_materials` explicitly maps the
  same original 2K names through finite `R122_SHARED_SOURCE_PATHS`; 6P
  `r142_six_materials` explicitly pins the same 2K paths. Both original
  ground diffuse maps also stay.
- Old unused full Scots pine RGBA mip archive: current `r82_native_environment`
  TREES and BARKS only spruce/beech; exact FOREST_LOAD_ORDER is the four
  selected species/role combinations. Current 2K leaves+bark and all imported
  forest scenes stay. Visible pine fallback is a distinct `r93_pine_photo_detail`
  exact path trio, all preserved. No runtime filename assembled for Scots
  pine archive. Provenance JSON remains packed.

Offline inspection checked all 2,538 source-file hashes, 797 script/scene/
shader/config/resource text rows, 77 FileAccess/DirAccess/resource-pack/
directory callsite lines. No candidate stem referenced in runtime source.
Directory-specific raw-path dispatch owners above are each independently
hash bound in the receipt; user:// save enumeration unchanged. This is a
conservative exact source audit, not a general proof of arbitrary dynamic
code for future revisions. Only this exact source is admissible. All routes
including 2/6 remain in source and exact packed dependency payloads; no
runtime admission changed. No imported resource or executable script is
removed, even if likely unreferenced.

Original 85 byte-identical payload groups total 15,375,917 possible duplicate
bytes; DO NOT subtract this from the estimate: distinct import/remap or
compiled paths remain meaningful. A future pack offset aliasing design may
deduplicate payloads without changing logical names but would require new
official/runtime compatibility proof. Likewise do not remove historical
.scn/.res based on basename or absence of literal references. Raw JPEG/PNG
and Zstd mips are already compressed; offline gzip level1 of full real
PCK measured 238,249,179 bytes (only 3.13% reduction). Actual Pages content
encoding/cache/latency is not audited. No server config recommended now.

## Parent-only future actual export
1. Reuse **exact R166 source/import/engine** and existing recipe (not a newer
   source). Do not edit canonical preset or old recipe/receipt. In distinct
   recipe's private export copy only, wrap current `preset(p,source)`
   return value via `archive_filter.filter_private_preset(original,source)`.
   New exact final preset hash listed in receipt; compare actual written bytes.
   Existing fixture exclusions remain.
2. In *same distinct* recipe's existing pack audit, after building raw source
   dict, wrap with `archive_filter.filter_runtime_raw(raw)`; raw .bin count
   66→59 only, all previous remaining exact hash assertions, licenses,
   imported remaps, native scripts, UID/audit and scope unchanged. Do not
   retrofit old actual R166 audit or stamp a new PASS without export.
3. Before any stage, one actual future target4.6.3 export. Run:
   `python archive_filter.py verify /path/to/actual/new.pck`
   It checks *every* remaining logical pack entry by SHA256 and byte length
   against exact real R166 packed bytes (2493 entries), rejects any unexpected
   addition/removal/difference and outputs actual measured PCK bytes only then.
   Whole new engine JS/config/fileSizes/manifest digest route must match new
   pack as usual; no old stage/entry/cache fallback.
4. Distinct private stage and one actual title/opening + verified native
   4P storage/Continue witness if needed before playability claims. Native
   2/6 source remains exact but Web admission still 4 only; no public promise.
   No automatic retries. A new source that changes any runtime scripts or
   archive owners must be re-audited; the exact preset/delta verifier rejects
   the wrong pack rather than adapting opportunistically.
