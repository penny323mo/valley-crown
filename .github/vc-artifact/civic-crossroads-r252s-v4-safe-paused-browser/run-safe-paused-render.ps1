param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out,[Parameter(Mandatory=$true)][string]$CountReviewed)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$t=Join-Path $o 'materialized/transfer';$gate=Get-Content (Join-Path $t 'actual-windows-webgpu-gate.json') -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$review=Resolve-Path (Join-Path $q '../civic-crossroads-r252h-v4-live-cold-render/reviewed-riverwood-picker-844.json');$countReview=Resolve-Path $CountReviewed
$args=@((Join-Path $q 'run-safe-paused-render.cjs'),(Join-Path $o 'materialized'),$chrome,(Join-Path $o 'actual'))
if(!(Test-Path $review)){throw 'Missing root-reviewed actual v4 picker'};$args+=@($review,$countReview)
& node @args 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual-browser.log')
$rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $o 'actual-browser.exit')
if($rc -ne 0){throw 'Actual private v4 browser HOLD; preserve exact original evidence'}
