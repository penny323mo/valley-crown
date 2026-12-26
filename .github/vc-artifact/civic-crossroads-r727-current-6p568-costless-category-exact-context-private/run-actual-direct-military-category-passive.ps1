$ErrorActionPreference='Stop'
$o=Join-Path $env:RUNNER_TEMP 'integrated-727-source-art-single-windows'
$t=Join-Path $o 'transfer'
$gate=Get-Content (Join-Path $t 'actual-windows-webgpu-gate.json') -Raw | ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'
$sig=Get-AuthenticodeSignature -LiteralPath $chrome
$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion
$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
$proof=@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}
$proof | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if ($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256) {throw 'Exact admitted signed stock Chrome drift; no GPU gameplay claim'}
$env:VC_R206_MODE=$env:VC_MATRIX_MODE
$env:VC_R208_ACTUAL_ADMISSION_FILE=Join-Path $t 'actual-windows-webgpu-gate.json'
$env:VC_ACTUAL_CHROME_VERSION=$version
$env:NODE_PATH=Join-Path $t 'node_modules'
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
node (Join-Path $t 'runtime/run-actual-box-clock-canary.cjs') $chrome $env:VC_R208_ACTUAL_ADMISSION_FILE (Join-Path $o 'actual-clock-canary')
if ($LASTEXITCODE -ne 0) {throw 'Actual same signed Chrome freshness guard canary HOLD; no gameplay attempt'}
$canary=Get-Content (Join-Path $o 'actual-clock-canary/receipt.json') -Raw | ConvertFrom-Json
if (-not $canary.complete -or $canary.arms.Count -ne 3 -or -not $canary.arms[0].delivery.ok -or $canary.arms[1].delivery.ok -or $canary.arms[2].delivery.ok) {throw 'Actual freshness canary incomplete; no gameplay attempt'}
$d=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private'
$base=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-endpoint-private'
python (Join-Path $base 'build-exact-static.py') $t (Join-Path $t 'node_modules/three') (Join-Path $o 'static-package')
if ($LASTEXITCODE -ne 0) {throw 'Exact private static package closure HOLD'}
python (Join-Path $base 'bind-private-static-candidate.py') (Join-Path $o 'static-package') (Join-Path $o 'combined-package')
if ($LASTEXITCODE -ne 0) {throw 'Exact combined static package closure HOLD'}
$actual=(Get-FileHash -LiteralPath (Join-Path $o 'combined-package-materialization.json') -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne 'cfd8bf5d442246a7dcb4247cb4d83c6549253a264ebdd2e7d1ff63cfcf46346d') {throw 'Combined exact materialization digest HOLD'}
$old=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r272-premium-current-iron-gather-private'
python (Join-Path $old 'materialize-exact-current-gather.py') (Join-Path $o 'combined-package') (Join-Path $o 'actual-telemetry.zip') (Join-Path $o 'actual-current-gather-package')
if ($LASTEXITCODE -ne 0) {throw 'Exact current gather 684-file materialization HOLD'}
$actualGather=(Get-FileHash -LiteralPath (Join-Path $o 'actual-gather-static-manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualGather -ne '6c98311df70cae8c6713baf716edf822deb8b81c2ec46c1cb3a000ac421c2a39') {throw 'Actual exact current gather manifest HOLD'}
$ad=Get-Content (Join-Path $d 'final-donor-admission.json') -Raw|ConvertFrom-Json
python (Join-Path $d 'materialize-final-integrated-706.py') $env:GITHUB_WORKSPACE (Join-Path $o 'actual-current-gather-package') (Join-Path $o 'source-assets') (Join-Path $o 'generated-roles') (Join-Path $o 'source-assets/final-native.zip') (Join-Path $d 'final-native-official-pin.json') (Join-Path $d 'final-native-paid-audit.json') (Join-Path $d 'final-donor-admission.json') (Join-Path $o 'actual-final-package')
if ($LASTEXITCODE -ne 0) {throw 'Exact final 706 package HOLD'}
node --check (Join-Path $o 'actual-final-package/vc-launch.js')
if ($LASTEXITCODE -ne 0) {throw 'Actual exact static source syntax HOLD'}
$q=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-stage-actual-live-717-r4-utf8-private'
python (Join-Path $q 'materialize-current-stage-R4.py') (Join-Path $o 'actual-final-package') (Join-Path $o 'actual-integrated-706-final-manifest.json') $q (Join-Path $o 'actual-stage-textures.zip') (Join-Path $q 'independent-actual-native-paid-stage-transport-official-pin.json') (Join-Path $o 'actual-stage-official.zip') (Join-Path $o 'actual-stage-frozen.zip') (Join-Path $o 'actual-stage-frozen-meta.json') (Join-Path $o 'actual-stage-frozen-job.json') (Join-Path $o 'actual-final-717') full
if ($LASTEXITCODE -ne 0) {throw 'Exact verified actual current717 stage package HOLD'}
$manifest=Join-Path $o 'actual-final-717/actual-integrated-717-stage-final-manifest.json'
$sha=(Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha -ne '40677241fbfeac19b79980784aa3b8bdba04ce7d5c39c43e1de5f849e2de89ae') {throw 'Exact current717 actual manifest HOLD'}
$f=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-six-flag-actual-live-724-private'
python (Join-Path $f 'generate.py') (Join-Path $o 'actual-final-717/package') $f (Join-Path $o 'actual-six-flags.zip') (Join-Path $f 'frontier_team_landmark.gd') (Join-Path $o 'actual-flag-overlay') | Set-Content -Encoding ascii (Join-Path $o 'actual-flag-overlay-receipt.json')
if ($LASTEXITCODE -ne 0) {throw 'Exact six source flag factory overlay HOLD'}
$actualOverlay=Get-Content (Join-Path $o 'actual-flag-overlay-receipt.json') -Raw | ConvertFrom-Json
if (!$actualOverlay.source_only -or !$actualOverlay.private -or $actualOverlay.public -or !$actualOverlay.actual_native_claim_pending) {throw 'Six flag exact overlay receipt HOLD'}
python -c "import json,sys;assert json.load(open(sys.argv[1]))==json.load(open(sys.argv[2]))" (Join-Path $o 'actual-flag-overlay-receipt.json') (Join-Path $f 'prospective-source-manifest.json')
if ($LASTEXITCODE -ne 0) {throw 'Six flag generated exact 11-file source manifest HOLD'}
python (Join-Path $f 'bind-prospective-724.py') (Join-Path $o 'actual-final-717/package') $manifest (Join-Path $o 'actual-flag-overlay') (Join-Path $o 'actual-flag-overlay-receipt.json') (Join-Path $o 'actual-final-724') | Set-Content -Encoding ascii (Join-Path $o 'actual-flag-bind-receipt.json')
if ($LASTEXITCODE -ne 0) {throw 'Exact 724 source package closure HOLD'}
$manifest724=Join-Path $o 'actual-final-724/prospective-724-manifest.json'
$sha724=(Get-FileHash -LiteralPath $manifest724 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha724 -ne 'fecde45e468e47bc70bb48952c7fa2a0bc06bd7584fdfc229867809545d4e32a') {throw 'Exact 724 prospective manifest mismatch'}
$m=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-private'
python (Join-Path $m 'bind-two-source-private-product.py') (Join-Path $o 'actual-final-724/package') $manifest724 (Join-Path $m 'overlay') (Join-Path $o 'actual-two-source-official.zip') (Join-Path $o 'actual-two-source-meta.json') (Join-Path $o 'actual-two-source-job.json') (Join-Path $m 'independent-two-source-official-pin.json') (Join-Path $o 'actual-final-727')
if ($LASTEXITCODE -ne 0) {throw 'Exact actual current727 merged source package HOLD'}
$manifest727=Join-Path $o 'actual-final-727/actual-727-integrated-candidate-manifest.json'
$sha727=(Get-FileHash -LiteralPath $manifest727 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha727 -ne 'aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796') {throw 'Exact current727 actual manifest HOLD'}
$z=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-private'
$n=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-marker-retry-private'
$p=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-five-canopy-frozen-pair-private"
$r=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-mature-canopy-live-opening-private"
$candidate=Join-Path $o 'prior-frozen-qualified-count-woods.mjs'
python (Join-Path $p 'generate-mature-count.py') (Join-Path $z 'delta/runtime/current-woods-pilot-count.mjs') (Join-Path $o 'actual-final-724/package/runtime/current-woods-pilot.mjs') $candidate
if ($LASTEXITCODE -ne 0) {throw 'Exact prior frozen actual canopy source HOLD'}
$patch=Join-Path $o 'current-live-canopy-patch'
python (Join-Path $r 'generate-live-canopy.py') $candidate (Join-Path $z 'delta/runtime/hosted-integrate-count-safe.mjs') (Join-Path $z 'delta/runtime/dynamic-battle-scene-count-safe.mjs') $patch
if ($LASTEXITCODE -ne 0) {throw 'Exact current bounded live canopy source HOLD'}
$source=Join-Path $patch 'source-receipt.json'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'f736edcc7d05beab446354b9f2df4e79975cb1af6dae08b575e601eef2800710') {throw 'Exact live source receipt HOLD'}
$live=Join-Path $o 'live-canopy-overlay'
python (Join-Path $r 'bind-live-overlay.py') (Join-Path $z 'delta') (Join-Path $z 'count-renderer-source-receipt.json') $patch $source $live
if ($LASTEXITCODE -ne 0) {throw 'Exact additive 16-file actual live count source closure HOLD'}
$receipt=Join-Path $live 'count-live-overlay-receipt.json'
if ((Get-FileHash -LiteralPath $receipt -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'f85cddaa5c0a6abff32f93c28390fd6d461d41277550a62dcf6a969e87adc971') {throw 'Exact updated overlay receipt HOLD'}
$u=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-combined-canopy-road-compact844-private"
$ui=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-count-compact-console-private"
$k=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-combined-canopy-road-fixed-console-private"
$fix=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-count-compact-console-private-568-presentation-fix"
$rd=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-connected-road-continuity-frozen-private"
$boundary=Join-Path $rd 'current-physical-connected-road-continuity.mjs'
$connected=Join-Path $o 'candidate-count-connected-road.mjs'
python (Join-Path $rd 'generate-connected-shader.py') (Join-Path $z 'delta/runtime/current-terrain-pbr-r199.mjs') $connected
if ($LASTEXITCODE -ne 0) {throw 'Exact prior actual connected road shader HOLD'}
$combined=Join-Path $o 'combined-count-private'
python (Join-Path $u 'bind-combined.py') (Join-Path $live 'delta') $receipt $connected $boundary (Join-Path $ui 'delta') (Join-Path $ui 'console-source-receipt.json') $combined
if ($LASTEXITCODE -ne 0) {throw 'Exact combined count and compact UI source closure HOLD'}
$co=Join-Path $combined 'combined-count-overlay-receipt.json'
$cu=Join-Path $combined 'combined-compact-ui-receipt.json'
if ((Get-FileHash -LiteralPath $co -Algorithm SHA256).Hash.ToLowerInvariant() -ne '4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' -or (Get-FileHash -LiteralPath $cu -Algorithm SHA256).Hash.ToLowerInvariant() -ne '070ed69981c3c385498c4d3bd0f95df4b1c84ce50abb3bd98dd8a4e989b88fbd') {throw 'Exact combined 18+3-file receipts HOLD'}
$fixed=Join-Path $o 'combined-count-fixed-private'
python (Join-Path $k 'rebind-fixed-ui.py') $combined (Join-Path $fix 'delta') (Join-Path $fix 'console-source-receipt.json') $fixed
if ($LASTEXITCODE -ne 0) {throw "Exact qualified costless presentation single module rebind HOLD"}
$co=Join-Path $fixed 'combined-count-overlay-receipt.json'
$cu=Join-Path $fixed 'combined-compact-ui-receipt.json'
if ((Get-FileHash -LiteralPath $co -Algorithm SHA256).Hash.ToLowerInvariant() -ne '4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' -or (Get-FileHash -LiteralPath $cu -Algorithm SHA256).Hash.ToLowerInvariant() -ne '43ff3244e10306667a58af9ab8859f2334b638dd394980834ea181bd315ab512') {throw "Exact same world 18 source and fixed UI receipt HOLD"}
$categoryFix=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r727-current-6p568-costless-category-exact-context-private'
$categoryModule=Join-Path $categoryFix 'battle-console-count-v2.mjs'
if ((Get-FileHash -LiteralPath $categoryModule -Algorithm SHA256).Hash.ToLowerInvariant() -ne '74cddb8ca46d6ab1d0e33f859656d80929e4a6196a4e0189d71ea2f6b6dbc4ce') {throw 'Exact measured costless category source HOLD'}
node --check $categoryModule
if ($LASTEXITCODE -ne 0) {throw 'Exact measured costless category source syntax HOLD'}
$categoryOut=Join-Path $o 'combined-count-category-context-fixed-private'
python (Join-Path $categoryFix 'rebind-costless-category.py') $fixed $categoryModule $categoryOut
if ($LASTEXITCODE -ne 0) {throw 'Exact one-module category rebind HOLD'}
$fixed=$categoryOut
$co=Join-Path $fixed 'combined-count-overlay-receipt.json'
$cu=Join-Path $fixed 'combined-compact-ui-receipt.json'
if ((Get-FileHash -LiteralPath $co -Algorithm SHA256).Hash.ToLowerInvariant() -ne '4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' -or (Get-FileHash -LiteralPath $cu -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'aa0574a72b135f5cad471387bb72983648f7bc1a719c64ce152ea662349e389e') {throw 'Exact candidate count/UI receipts HOLD'}
node (Join-Path $categoryFix 'test-exact-costless-category-context.cjs') $categoryModule
if ($LASTEXITCODE -ne 0) {throw 'Exact actual source adverse CPU signature HOLD'}
Get-ChildItem (Join-Path $fixed 'count-delta/runtime'),(Join-Path $fixed 'ui-delta/runtime') -Filter '*.mjs' | ForEach-Object {node --check $_.FullName;if ($LASTEXITCODE -ne 0) {throw 'Combined fixed runtime syntax HOLD'}}
Get-ChildItem (Join-Path $combined 'count-delta/runtime'),(Join-Path $combined 'ui-delta/runtime') -Filter '*.mjs' | ForEach-Object {node --check $_.FullName;if ($LASTEXITCODE -ne 0) {throw 'Combined runtime syntax HOLD'}}
$driver=Join-Path $o 'run-combined-fixed-count-context.cjs'
python (Join-Path $k 'generate-combined-fixed-runner.py') (Join-Path $fix 'run-actual-count-console-ab.cjs') $driver
if ($LASTEXITCODE -ne 0) {throw 'Combined current native 844 fixture HOLD'}
if ((Get-FileHash -LiteralPath $driver -Algorithm SHA256).Hash.ToLowerInvariant() -ne '89ced00db40099ec4955e9182c1080ba00802b269694cb7253c9839e45335470') {throw 'Exact combined fixed driver SHA HOLD'}
node --check $driver
if ($LASTEXITCODE -ne 0) {throw 'Combined raw 844 driver syntax HOLD'}
$extra=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-combined-568-extra-context-price-private"
$extraDriver=Join-Path $o 'run-extra-context-price.cjs'
python (Join-Path $extra 'extend-context-pager-price.py') $driver $extraDriver
if ($LASTEXITCODE -ne 0) {throw "Exact combined extra pager and native price fixture HOLD"}
if ((Get-FileHash -LiteralPath $extraDriver -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'a19a9b391f92e0a7017df5688583df2d0e92bedb61bd5065d101c103594f59f4') {throw "Exact extra native context source SHA HOLD"}
node --check $extraDriver
if ($LASTEXITCODE -ne 0) {throw "Exact extra context syntax HOLD"}
$fresh=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-combined-568-extra-context-fresh-box-private"
$persist=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-2-6-combined-2p844-persisted-fresh-retry-private"
$persistDriver=Join-Path $o 'run-signed-persisted-precontext.cjs'
python (Join-Path $persist 'generate-retry.py') $driver $persistDriver
if ($LASTEXITCODE -ne 0) {throw "Exact signed persisted pre-context driver HOLD"}
$freshDriver=Join-Path $o 'run-extra-context-fresh-retry.cjs'
python (Join-Path $fresh 'generate-fresh-retry.py') $extraDriver $driver $persistDriver $freshDriver
if ($LASTEXITCODE -ne 0) {throw "Exact safe bounded persisted raw worker box fixture HOLD"}
if ((Get-FileHash -LiteralPath $freshDriver -Algorithm SHA256).Hash.ToLowerInvariant() -ne '7f4a35ce10017b853b68033731004704f489d509af2fdabeeb3a5557f505966e') {throw "Exact safe raw box driver SHA HOLD"}
node --check $freshDriver
if ($LASTEXITCODE -ne 0) {throw "Exact persisted raw box fixture syntax HOLD"}
$catalog=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r203-count-aware-live/actual-native-title-anchor-catalog.json'
$anchors=Join-Path $o 'count-anchors-exact.json'
python (Join-Path $ui 'derive-exact-anchors-for-viewport.py') $catalog $anchors $env:VC_MATRIX_VIEWPORT
if ($LASTEXITCODE -ne 0) {throw 'Exact qualified prior 844 title catalogue HOLD'}
$category=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-r727-current-6p568-costless-category-exact-context-private/run-direct-military-category-passive.cjs"
if ((Get-FileHash -LiteralPath $category -Algorithm SHA256).Hash.ToLowerInvariant() -ne "79d786db028a29f5634565cf9568b26cdef5ad453f592637490ff6a7f231115c") {throw 'Exact passive category driver SHA HOLD'}
node --check $category
if ($LASTEXITCODE -ne 0) {throw 'Exact passive category syntax HOLD'}
Copy-Item -LiteralPath $category -Destination (Join-Path $o 'run-direct-military-category-passive.cjs')
node $category (Join-Path $o 'actual-final-727/package') $manifest727 $env:VC_R208_ACTUAL_ADMISSION_FILE $chrome (Join-Path $o 'actual') $env:VC_MATRIX_COUNT $anchors (Join-Path $fixed 'count-delta') $co $env:VC_MATRIX_VIEWPORT (Join-Path $fixed 'ui-delta') $cu 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if ($rc -ne 0) {throw "Actual combined current count 844 raw selected context HOLD: $rc"}
