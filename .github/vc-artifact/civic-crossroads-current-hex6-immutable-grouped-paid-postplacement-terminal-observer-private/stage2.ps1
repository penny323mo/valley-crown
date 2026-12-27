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
$six=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-count6-presentation-explored-845-grouped-stable-private'
python (Join-Path $six 'bind-count6-explored.py') (Join-Path $o 'actual-844-stable-compact-decoder/package') (Join-Path $o 'actual-844-stable-compact-decoder/manifest.json') (Join-Path $o 'actual-845-count6-explored')
if ($LASTEXITCODE -ne 0) {throw 'Exact count6 explored source overlay HOLD'}
if ((Get-FileHash -LiteralPath (Join-Path $o 'actual-845-count6-explored/manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'c05bdf4eef9f835a75f589ba78b3e76d12f918d75917d2c6b2792e09471cfeb3') {throw 'Exact count6 explored source manifest mismatch'}

$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-hex6-immutable-grouped-paid-postplacement-terminal-observer-private'
node --check (Join-Path $p 'terminal-observer.cjs')
if ($LASTEXITCODE -ne 0) {throw 'Exact terminal observer syntax HOLD'}
node --check (Join-Path $p 'run-count6-paid-warm-observe-terminal.cjs')
if ($LASTEXITCODE -ne 0) {throw 'Exact count6 warm runner syntax HOLD'}
node (Join-Path $p 'run-count6-paid-warm-observe-terminal.cjs') (Join-Path $o 'actual-845-count6-explored/package') (Join-Path $o 'actual-845-count6-explored/manifest.json') $env:VC_R208_ACTUAL_ADMISSION_FILE $chrome (Join-Path $o 'actual') 6 '844x390' 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if ($rc -ne 0) {throw "Actual count6 paid warm HOLD: $rc"}
