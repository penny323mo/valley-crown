param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$gate=Get-Content (Join-Path $q 'actual-windows-webgpu-gate.json') -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:NODE_PATH=Join-Path $o 'transfer/node_modules';$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
node (Join-Path $q 'render-articulated.cjs') $q $o $chrome 2>&1|Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw 'Actual articulated mounted cavalry private studio HOLD'}
