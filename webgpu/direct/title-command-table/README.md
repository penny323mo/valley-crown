# Cloud-direct command table — private source candidate 1

This is a substantial, local-first redesign of the actual 862 runtime's
Crossroads title and variant selection screens. It changes the rendering of
three existing native player-count rows into a compact command table, with
team-size schematics, square/hex dimensions from the pinned topology, visible
availability, and large physical touch targets. Square/hex badges are roster
diagrams, not terrain screenshots. The 4-player Timber route remains the
only qualified route on this particular 862 private package; the disabled
2/6-player, Standard and absent-save controls cannot issue native commands.

It changes no native PCK, input authority, save namespace, token generation,
rules, resource allocation, actual terrain, or battle renderer. The historical
862 source package and proof remain untouched. This is not the public game,
a battlefield art change, or a physical-phone test.

## Apply and test without a workflow

Use a copy of the independently verified 862 package directory (containing
`manifest.json` and `package/`). Run `python apply.py /path/to/copy`.
All 862 file bytes and the parent manifest are verified before applying three
exact changes. The new manifest is explicitly private, nonpublishing and
keeps the original file set. The old source hash requirements stay explicit.

Run `node --check` on the two changed JS files. For browser validation run
`python test_browser.py <package-dir> <output-dir> <baseline|candidate> 844 390
--chrome /path/to/chromium` and again at 568x320. This uses a localhost
COOP/COEP server, real native title bridge, real emulated touchscreen taps,
native reply acceptance, 44px active touch targets, and captures both mode
selection and variant pages. The test stops before battlefield startup and
does not claim GPU rendering or game visual comparison. It does not deploy.

When carrying this candidate forward, use the updated candidate manifest and
new test receipts; do not pretend historical 862 proof covers modified bytes.
