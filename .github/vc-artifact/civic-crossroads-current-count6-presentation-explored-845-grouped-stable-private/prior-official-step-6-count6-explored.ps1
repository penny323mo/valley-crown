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
$env:VC_R206_MODE='paid-cold'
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
$n=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-v25-ash-800-scout-retreat-private'
$a=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-native-12m-ash-daylight-identity-retry-private'
python (Join-Path $n 'bind.py') (Join-Path $o 'actual-final-727/package') $manifest727 (Join-Path $n 'v3') (Join-Path $n 'overlay') (Join-Path $a 'runtime') (Join-Path $o 'ash-source') (Join-Path $o 'ash-daylight-proof.json') (Join-Path $o 'native-v25.zip') (Join-Path $o 'native-v25-meta.json') (Join-Path $o 'native-v25-job.json') (Join-Path $n 'independent-pin.json') (Join-Path $o 'actual-final-800')
if ($LASTEXITCODE -ne 0) {throw 'Actual v25 current Ash 800 package HOLD'}
$manifest800=Join-Path $o 'actual-final-800/actual-v25-ash-800-candidate-manifest.json'
$sha800=(Get-FileHash -LiteralPath $manifest800 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha800 -ne '4ed968dc40cc015e146c7192f249884b539c507e6f226bf40c13d2e57355c1db') {throw 'Exact actual Ash 800 manifest HOLD'}
$v=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-v3-ash-800-single-paid-private'
python (Join-Path $v 'bind-v3.py') (Join-Path $o 'actual-final-800/package') $manifest800 (Join-Path $o 'native-v3') (Join-Path $o 'v3-proof') (Join-Path $o 'actual-final-v3-800')
if ($LASTEXITCODE -ne 0) {throw 'Exact actual V3 Ash 800 materialization HOLD'}
$manifestV3=Join-Path $o 'actual-final-v3-800/actual-v3-ash-800-candidate-manifest.json'
$shaV3=(Get-FileHash -LiteralPath $manifestV3 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($shaV3 -ne '66093cd865173a8fd78374afb4ce5fceb783eea43a9f03a6c7302bec325efc7b') {throw 'Exact current V3 800 candidate manifest HOLD'}
$w=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-v3-ash-811-single-paid-physical-cold-private'
$src=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-actual-native-completed-storehouse-phase4-detached-webgpu-private'
python (Join-Path $w 'generate-runtime.py') (Join-Path $o 'actual-final-v3-800/package') $src (Join-Path $o 'warehouse-overlay')
if ($LASTEXITCODE -ne 0) {throw 'Exact warehouse runtime overlay HOLD'}
python (Join-Path $w 'bind.py') (Join-Path $o 'actual-final-v3-800/package') $manifestV3 (Join-Path $o 'warehouse-overlay') (Join-Path $w 'overlay-pins.json') $src (Join-Path $o 'warehouse-native') (Join-Path $o 'warehouse-detached') (Join-Path $o 'actual-final-807')
if ($LASTEXITCODE -ne 0) {throw 'Exact 807 source closure HOLD'}
$manifest807=Join-Path $o 'actual-final-807/actual-v3-ash-807-candidate-manifest.json'
$sha807=(Get-FileHash -LiteralPath $manifest807 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha807 -ne 'e566acfee9c220ff3b7e70ae452afedd92d7c0751e8bb1582e4e165eb500d9ce') {throw 'Exact current 807 manifest HOLD'}
$sW1=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-original-warden-hall-close-pair'
$sW2=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-original-warden-hall-v2-frozen-pair'
$sCold=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-seeded-cold-lifecycle-repair-private'
python (Join-Path $w 'bind-warden.py') (Join-Path $o 'actual-final-807/package') $manifest807 $sW1 (Join-Path $o 'warden-v1/outer.zip') (Join-Path $o 'actual-final-810')
if ($LASTEXITCODE -ne 0) {throw 'Exact current 810 Warden V1 source closure HOLD'}
$manifest810=Join-Path $o 'actual-final-810/actual-v3-ash-810-candidate-manifest.json'
if ((Get-FileHash -LiteralPath $manifest810 -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'd0319615057c3ede7d9f014fb522b3ed349216ed9f0a914ec93997f0714b537a') {throw 'Exact 810 manifest HOLD'}
python (Join-Path $w 'bind-811.py') (Join-Path $o 'actual-final-810/package') $manifest810 $sW2 (Join-Path $o 'warden-v2/outer.zip') (Join-Path $sCold 'cold-lifecycle-exact-launch-patch.json') (Join-Path $o 'prior-seeded-cold/receipt.json') (Join-Path $o 'actual-final-811')
if ($LASTEXITCODE -ne 0) {throw 'Exact 811 Warden V2 plus prior seeded lifecycle source closure HOLD'}
$manifest811=Join-Path $o 'actual-final-811/actual-v3-ash-811-candidate-manifest.json'
$sha811=(Get-FileHash -LiteralPath $manifest811 -Algorithm SHA256).Hash.ToLowerInvariant()
if ($sha811 -ne '74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873') {throw 'Exact 811 manifest HOLD'}
$p=Join-Path $env:GITHUB_WORKSPACE ".github/vc-artifact/civic-crossroads-current-native-v3-ash-811-count-product-opening-private"
python (Join-Path $p 'bind-product.py') (Join-Path $o 'actual-final-811/package') $manifest811 $p (Join-Path $o 'count-product-832')
if ($LASTEXITCODE -ne 0) {throw 'Exact 832 private count product binder HOLD'}
$r=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private'
$rr=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-square2-paid-v3-webgpu-physical-cold-private-lf-manifest-retry'
python (Join-Path $rr 'bind-paid-product-recovered-lf.py') (Join-Path $o 'actual-final-811/package') $manifest811 $p (Join-Path $o 'square2-reference/outer.zip') (Join-Path $r 'actual-recovery-proof.json') (Join-Path $o 'actual-837-paid') $r
if ($LASTEXITCODE -ne 0) {throw 'Actual square2 native PCK product exact binder HOLD'}
python (Join-Path $r 'apply-web-proof.py') (Join-Path $o 'actual-837-paid')
if ($LASTEXITCODE -ne 0) {throw 'Actual square2 current reply/category overlay HOLD'}

$hx=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-native-hex6-paid-v3-webgpu-physical-cold-private'
python (Join-Path $hx 'bind-hex6-paid-product.py') (Join-Path $o 'actual-837-paid/package') (Join-Path $o 'actual-837-paid/manifest.json') (Join-Path $o 'hex6-reference/reference.zip') (Join-Path $o 'hex6-reference/logs.zip') (Join-Path $o 'actual-843-hex6-paid')
if ($LASTEXITCODE -ne 0) {throw 'Exact new hex6 source binder HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-843-hex6-paid/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '83ceebe45089b9147b2cf98f746ffe0f8d0543f2c3195a384d2e8abadb94029e') {throw 'Exact new hex6 source manifest mismatch'}

$pool=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-count2-six-verified-decoder-pool-844-opening-private'
python (Join-Path $pool 'bind-decoder-overlay.py') (Join-Path $o 'actual-843-hex6-paid/package') (Join-Path $o 'actual-843-hex6-paid/manifest.json') (Join-Path $o 'actual-844-decoder-pool')
if ($LASTEXITCODE -ne 0) {throw 'Exact count verified decoder source overlay HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-844-decoder-pool/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'b0804d858b5e6b8504937851ec33d467b0b07e15c4a9e7b93b83269afc88a447') {throw 'Exact count decoder source manifest mismatch'}

$group=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-count2-six-grouped-decoder-844-native-rails-private'
python (Join-Path $group 'bind-count-grouped.py') (Join-Path $o 'actual-844-decoder-pool/package') (Join-Path $o 'actual-844-decoder-pool/manifest.json') (Join-Path $o 'actual-844-grouped-decoder')
if ($LASTEXITCODE -ne 0) {throw 'Exact count grouped source overlay HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-844-grouped-decoder/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '6640da68b83a78b140c4943122016d1de20d5947f82f7ac65a24c9eebe820da9') {throw 'Exact count grouped source manifest mismatch'}

$stable=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-count2-six-grouped-stable-compact-decoder-844-private'
python (Join-Path $stable 'bind-count-stable-compact.py') (Join-Path $o 'actual-844-grouped-decoder/package') (Join-Path $o 'actual-844-grouped-decoder/manifest.json') (Join-Path $o 'actual-844-stable-compact-decoder')
if ($LASTEXITCODE -ne 0) {throw 'Exact stable compact grouped source overlay HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-844-stable-compact-decoder/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1') {throw 'Exact stable compact source manifest mismatch'}

$six=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-count6-presentation-explored-845-grouped-stable-private'
python (Join-Path $six 'bind-count6-explored.py') (Join-Path $o 'actual-844-stable-compact-decoder/package') (Join-Path $o 'actual-844-stable-compact-decoder/manifest.json') (Join-Path $o 'actual-845-count6-explored')
if ($LASTEXITCODE -ne 0) {throw 'Exact count6 explored source overlay HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-845-count6-explored/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'c05bdf4eef9f835a75f589ba78b3e76d12f918d75917d2c6b2792e09471cfeb3') {throw 'Exact count6 explored source manifest mismatch'}
node --check (Join-Path $six 'run-count6-physical-explored-grouped.cjs')
if ($LASTEXITCODE -ne 0) {throw 'Actual count6 explored runner syntax HOLD'}
node (Join-Path $six 'run-count6-physical-explored-grouped.cjs') (Join-Path $o 'actual-845-count6-explored/package') (Join-Path $o 'actual-845-count6-explored/manifest.json') $env:VC_R208_ACTUAL_ADMISSION_FILE $chrome (Join-Path $o 'actual') 6 $env:VC_VIEWPORT 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if ($rc -ne 0) {throw "Actual count6 physical explored grouped native rails HOLD: $rc"}
