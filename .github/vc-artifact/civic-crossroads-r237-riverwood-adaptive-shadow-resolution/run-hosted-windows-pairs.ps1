param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$t=Join-Path $o 'transfer';$s=Join-Path $o 'source';$a=Join-Path $t 'assets';$three=Join-Path $t 'node_modules/three';$gatePath=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-r218-webgpu-resource-paid-visual/actual-windows-webgpu-gate.json';$gate=Get-Content $gatePath -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:VC_R218_ACTUAL_GPU_GATE=$gatePath;$env:VC_ACTUAL_CHROME_VERSION=$version;$env:NODE_PATH=Join-Path $t 'node_modules';$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$env:VC_R221_NATIVE_PIN=Join-Path $q 'native-actual-pin.json';$env:VC_R221_SOURCE_DELTA=Join-Path $q 'source-delta.json'
$result=0
foreach($label in @('paid-home','village-river-corridor')){
 $d=Join-Path $o $label;New-Item -ItemType Directory -Path $d|Out-Null
 $pkt=Join-Path $o "native/$label-packet.json";$png=Join-Path $o "native/$label-native.png"
 foreach($arm in @('old','new')){
  node (Join-Path $q 'render_riverwood_actual_pair.cjs') $s $a $three $pkt $png (Join-Path $o 'native/receipt.json') $chrome (Join-Path $d $arm) $arm $label 2>&1 | Tee-Object -FilePath (Join-Path $d "$arm.log")
  $rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $d "$arm.exit");if($rc -ne 0){$result=1}
 }
 if((Get-Content (Join-Path $d 'old.exit') -Raw).Trim() -eq '0' -and (Get-Content (Join-Path $d 'new.exit') -Raw).Trim() -eq '0'){
  node (Join-Path $q 'compare_riverwood_actual_pair.cjs') $d $pkt $label;if($LASTEXITCODE -ne 0){$result=1}
 }
}
if($result -ne 0){throw 'Actual Riverwood same-packet WebGPU HOLD; preserve original evidence'}
