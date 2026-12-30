# R331 optional native Web forge roof asset bank — source-only

No actual PCK generation, Godot parser/import, browser or deployment. The native
pin placeholder deliberately fails closed until an approved companion PCK is
actually generated and audited. Default flag off keeps complete main PCK and
normal native behavior.

1. Exact three existing forge roof raw paths in R329 audit, total 8,173,751 B.
   Original files/source/history, raw SHA/dimensions, donor GLB, imported scenes,
   shared materials, notices remain untouched. No content removed from union.
2. Future distinct private packaging: official Godot PCKPacker tool
   pack-roof-bank.gd writes exactly the three raw paths. Never include tool in
   game PCK. Independently inspect actual PCK version/path/byte framing; fail
   closed if unsupported. Name forge-roof-<actual-full-sha>.pck. Write actual
   digest/size into a new copied pin source; no guessed digest. Exclude ONLY
   these three paths from distinct private main export copy. Keep original preset.
   Explicit private flag --r331-forge-roof-bank-private and fresh no-store stage
   manifest pin exact companion bytes/hash/path. No public release.
3. New two GDScript resources and patched forge presentation loader only.
   Union verifier fails closed on any unsupported framing/unexplained old
   payload or path delta. It requires main+companion exact baseline logical
   union, only changed forge compiled payload and UID cache plus two new
   compiled/remap resources. Future actual exported source/compile/UID receipts
   must independently qualify all changes. Audit any other changed official
   metadata separately; no wildcard exceptions.
4. Native async HTTPRequest same-origin digest URL, no redirects, 200/length/SHA
   checks, one request per view, bounded body/timeout. Verify temporary file SHA
   then mount using ProjectSettings.load_resource_pack(path, false), verify
   three original raw hashes after mount. Never overwrite partial existing
   paths. Explicit HOLD on unavailable/corrupt data. AgeII prefetch, existing
   AgeIII save route gate before authored art reads. No economy, commands,
   AI, fog, paid-site, age or save authority changes. Existing native geometry
   remains unchanged until exact authored mount; never label it new HD result.
5. Actual GDScript parser/browser support NOT verified. In particular official
   PCKPacker framing, HTTPRequest Web same-origin transfer, JavaScriptBridge URL,
   temporary pack mount/lifecycle require separate actual private proof. Saved
   AgeIII should verify mount before authored art; no false success if late.
   No new browser JS command bridge. Only test after separate approval.
6. Potential cold-opening payload shift 8.17MB, not measured network saving.
   Complete content stays available on demand. Do not weaken quality.
