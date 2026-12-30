# R281 source-only, 4P actual-native construction rejection explanation

Expected actual R276 file: project/frontier_r51_spacing_view.gd; repo destination rebuild/frontier_r51_spacing_view.gd.
Original SHA256 a2d6e6567927dfcec06954436962c4df3a877a3f5947e393742f5439ec13b4a6.
Candidate SHA256 69135d8040752c02a4363c34970109b31b1552c2b99283c9e99fb8768b81ee08.
Apply r281-forward.patch (strip one directory component) to a separately authorized composition root with rebuild/ layout. Never apply to the actual R276 reference. If a parallel candidate modified this view elsewhere, preserve its changes and insert the one R281 hunk at the exact original point(screen) wrapper; reject any overlapping edits. Validate only the point-wrapper/hint changes and retain the unchanged model checksums in receipt.json. Use r281-inverse.patch to reverse the exact R281 hunk after composition; no release/commit reset needed.
Isolated source replay completed: forward output matched candidate SHA and inverse output matched original SHA. This is text patch verification only, not Godot/import/runtime validation.
Do not infer R281 runtime or remote build proof. R139 raw receipt attached; R44 is historical recorded evidence only because no matching raw file is present in this workspace.
