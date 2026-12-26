param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$t=Join-Path $o 'transfer';$s=Join-Path $o 'source';$a=Join-Path $t 'assets';$three=Join-Path $t 'node_modules/three';$gatePath=Join-Path $q 'actual-windows-webgpu-gate.json';$gate=Get-Content $gatePath -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:VC_R218_ACTUAL_GPU_GATE=$gatePath;$env:VC_ACTUAL_CHROME_VERSION=$version;$env:NODE_PATH=Join-Path $t 'node_modules';$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$result=0
foreach($scope in @('resource','paid')){
 $d=Join-Path $o "$scope-pair"
 foreach($arm in @('old','new')){
  if($scope -eq 'resource'){
   node (Join-Path $q 'render_actual_gpu_nonwood_pair.cjs') $s $a $three (Join-Path $o 'native/resource-packet.json') (Join-Path $o 'native/resource-receipt.json') (Join-Path $q 'native-artifact-pins.json') (Join-Path $s 'manifest.json') $chrome (Join-Path $d $arm) 4 $arm 2>&1 | Tee-Object -FilePath (Join-Path $d "$arm.log")
  }else{
   node (Join-Path $q 'render_actual_gpu_paid_mass_pair.cjs') $s $a $three (Join-Path $o 'native/actual-native-packet.json') (Join-Path $o 'native/actual-native-same-state.png') (Join-Path $o 'native/receipt.json') $chrome (Join-Path $d $arm) $arm 2>&1 | Tee-Object -FilePath (Join-Path $d "$arm.log")
  }
  $rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $d "$arm.exit");if($rc -ne 0){$result=1}
 }
 if((Get-Content (Join-Path $d 'old.exit') -Raw).Trim() -eq '0' -and (Get-Content (Join-Path $d 'new.exit') -Raw).Trim() -eq '0'){
  if($scope -eq 'resource'){node (Join-Path $q 'compare_actual_gpu_nonwood_pair.cjs') (Join-Path $o 'native/resource-packet.json') $d}else{node (Join-Path $q 'compare_actual_gpu_paid_mass_pair.cjs') $d (Join-Path $q 'actual-paid-cpu-mass-proof.json')};if($LASTEXITCODE -ne 0){$result=1}
 }
}
if($result -ne 0){throw 'Actual WebGPU source-pair HOLD; preserve original evidence'}
