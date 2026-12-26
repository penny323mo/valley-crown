param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
$q=Resolve-Path $Source;$o=Resolve-Path $Out;$t=Join-Path $o 'transfer';$s=Join-Path $o 'source';$a=Join-Path $t 'assets';$three=Join-Path $t 'node_modules/three';$gatePath=Join-Path $q 'actual-windows-webgpu-gate.json';$gate=Get-Content $gatePath -Raw|ConvertFrom-Json
$chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe';$sig=Get-AuthenticodeSignature -LiteralPath $chrome;$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion;$sha=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
@{actual_stock_chrome=$chrome;chrome_version=$version;chrome_sha256=$sha;signature_status=[string]$sig.Status;signature_subject=$sig.SignerCertificate.Subject;runner_os=$env:RUNNER_OS;actual_prior_same_tab_gate=$gate.actual_independent_scope_sha256;physical_hardware_claim=$false;public=$false}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $o 'actual-stock-chrome.json')
if($env:RUNNER_OS -ne 'Windows' -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or $version -ne $gate.chrome_version -or $sha -ne $gate.chrome_sha256){throw 'Exact admitted signed stock Chrome changed; no fallback GPU claim'}
$env:VC_R218_ACTUAL_GPU_GATE=$gatePath;$env:VC_ACTUAL_CHROME_VERSION=$version;$env:NODE_PATH=Join-Path $t 'node_modules';$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$d=Join-Path $o 'siege-render'
node (Join-Path $q 'render_actual_gpu_siege.cjs') $s $a $three (Join-Path $o 'siege-native/actual-native-packet.json') (Join-Path $o 'siege-native/receipt.json') (Join-Path $q 'independent-actual-static-ram-wire-guard.json') (Join-Path $s 'manifest.json') $chrome (Join-Path $d 'actual') 4 siege 2>&1 | Tee-Object -FilePath (Join-Path $d 'actual.log')
$rc=$LASTEXITCODE;"$rc"|Set-Content -Encoding ascii (Join-Path $d 'actual.exit')
if($rc -ne 0){throw 'Actual WebGPU genuine native static ram and farm/workshop visual HOLD; preserve original'}
