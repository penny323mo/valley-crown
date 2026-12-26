param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$t=Join-Path $o 'transfer';$s=Join-Path $o 'source';$a=Join-Path $t 'assets';$three=Join-Path $t 'node_modules/three';$gatePath=Join-Path $q 'actual-windows-webgpu-gate.json';$gate=Get-Content $gatePath -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:VC_R218_ACTUAL_GPU_GATE=$gatePath;$env:VC_ACTUAL_CHROME_VERSION=$version;$env:NODE_PATH=Join-Path $t 'node_modules';$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$d=Join-Path $o 'mature-pair'
$failed=$false
foreach($arm in @('paid-house','paid-barracks','paid-market')){
 $ad=Join-Path $d $arm;New-Item -ItemType Directory -Path $ad | Out-Null
 foreach($variant in @('old','new')){
  node (Join-Path $q 'render_actual_mature_frontage.cjs') $s $a $three (Join-Path $o "native-close/$arm.json") (Join-Path $o 'native/actual-armour-stage.json') (Join-Path $q 'independent-actual-native-close-architecture-HOLD.json') (Join-Path $s 'manifest.json') $chrome (Join-Path $ad $variant) 4 $arm $variant 2>&1 | Tee-Object -FilePath (Join-Path $ad "$variant.log")
  $rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $ad "$variant.exit")
  if($rc -ne 0){$failed=$true}
 }
 if((Get-Content (Join-Path $ad 'old.exit') -Raw).Trim() -eq '0' -and (Get-Content (Join-Path $ad 'new.exit') -Raw).Trim() -eq '0'){
  node (Join-Path $q 'compare_actual_mature_frontage.cjs') $ad (Join-Path $o "native-close/$arm.json") $arm 2>&1 | Tee-Object -FilePath (Join-Path $ad 'comparison.log')
  $rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $ad 'comparison.exit')
  if($rc -ne 0){$failed=$true}
 }
}
if($failed){throw 'Actual private mature frontage visual pair HOLD; preserve originals'}
