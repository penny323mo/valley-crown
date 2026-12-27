param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$m=Join-Path $o 'materialized';$t=Join-Path $m 'transfer';$gate=Get-Content (Join-Path $t 'actual-windows-webgpu-gate.json') -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:VC_ACTUAL_CHROME_VERSION=$version
$p=Join-Path $m 'actual-native-close';$e=Join-Path $o 'actual';New-Item -ItemType Directory -Path $e|Out-Null
foreach($arm in @('A0','B','A1')){
 & node (Join-Path $q 'run-replay-pair.cjs') $m $p (Join-Path $e $arm) $chrome $arm 2>&1 | Tee-Object -FilePath (Join-Path $o "actual-$arm-browser.log")
 $rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $o "actual-$arm-browser.exit");if($rc -ne 0){throw "Actual $arm WebGPU replay HOLD; preserve exact originals"}
}
& python (Join-Path $q 'audit-weathered-pair.py') $m $e
if($LASTEXITCODE -ne 0){throw 'Actual independent replay pair HOLD; preserve originals'}
