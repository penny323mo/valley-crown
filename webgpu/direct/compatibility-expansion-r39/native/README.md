# R39 separate six-player native render bridge (private research)
This extends the exact R38 standalone six-player Godot route, not the live
four-player route. Native authority still owns all ticks, AI, fog, camera,
actual visible native command callbacks, input and slot. The renderer is an
opt-in external presentation host; no host means the original native canvas
remains usable. This source lane never disables native 3D, never grants a
legacy renderer recovery lease, and never fabricates terrain shader authority.
No hosted CI, push, Pages or Vercel deployment.

## Inputs and source reconstruction
Use the exact R38 installed six-player clone whose source/import manifests are
1833/93c9ab6f... and 458/87def4e2.... Its original R37-derived route already
uses the private six-player title, strict FoodScope model/AI, save slot and
mobile sizing. The recipe checks both exact manifests and Godot 4.6.3/template
pins, then patches only a disposable clone.

```sh
python build_private_web.py /path/to/qualified-r38-native-project /path/to/fresh-native-output /path/to/godot-4.6.3 /path/to/web_nothreads_release.zip
```

The actual isolated export had exit 0, nine generated native route files.
The separate PCK is 58,262,604 bytes, SHA-256
`64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1`.
Active four-player pack remains
`76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe`.
A detached source replay of the deterministic patch exactly matched all four
new/changed source files. The recipe includes the actual Godot-generated text
UIDs for reproducible inputs; no second costly full export was run. Real
export hashes and original proof report are in export-receipt.json.

## Exact transport
A separately named JS host must set:
- enabled === true
- protocol === 'vc-crossroads-render/1'
- six_authority_profile === 'vc-r39-food-access-six/1'

The host's attach callback is mounted only by the cloned private scene on Web.
The native scene's own title New and Continue remain the actual native controls.
No active data is emitted before native New and exact controller/geometry
admission. Session, sequence, native input and actual selected/command/lifecycle
tokens retain existing wire conventions; distinct lineage 39, exact six-player
geometry v35_civic_crossroads_6p_food_access_geometry_v1, radius 168, width337,
hex true, axial basis [[.85,0],[.425,.736121593216773]]. Unlike the legacy core
4P allied exception, this independent adapter emits actors, keeps, sites, stocks
and flags only where current human sight AND native model visibility agree.
Selected IDs/facility are filtered correspondingly. Unknown terrain and off-map
codes are unchanged; all art rows require complete current native support.
No private army positions, unknown atlas, road beyond current cells, fake
native terrain shader authority, save data, or other player private state.
The settlement authority includes exact current Warden footprints and poses;
the stock authority includes exact positive current wood masks and current
food/iron masks. Browser rendering may omit unsupported or partial rows.
Direct-native rendering intentionally stays on; a Three overlay does not itself
replace or prove native viewport recovery, nor is it a gameplay input path.

## Native proof, exact bridge
One first probe exposed inherited 4P-only pocket_busy and console_page field
access. Scoped fix uses actual private save_busy getter and native compact deck
open/close callback, not fabricated console state. A later bounded actual
Godot headless run passed 17/17:
- exact native six-seat scene, no active packet before New, lineage39;
- actual 337² current/explored native fog equal bytes, correct unknown/off-map
  known map codes, zero hidden violations in all entities and art support;
- first active actual packet 629,601 bytes; 27 visible actors, 3 current
  visible keeps (NOT all six hidden keeps), 30 current stocks, 18 wood masks,
  12 food/ore masks, 3 complete current settlement rows;
- actual native camera size change and native pause/resume, invalid zoom,
  replay and paused input rejected; ordinary native tick advanced 0→1.

The receipt is headless proof, not browser GPU or actual iPhone play proof.
Private generated route is frontier-six-r39.html; renderer host/staging and
actual browser test are separate root/renderer responsibility.
