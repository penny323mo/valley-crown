param(
 [Parameter(Mandatory=$true)][string]$Source,
 [Parameter(Mandatory=$true)][string]$PriorProfileSource,
 [Parameter(Mandatory=$true)][string]$PriorProfilePackage,
 [Parameter(Mandatory=$true)][string]$PriorProfileManifest,
 [Parameter(Mandatory=$true)][string]$PriorOfficialAudit,
 [Parameter(Mandatory=$true)][string]$ActualNativeFixtureRoot,
 [Parameter(Mandatory=$true)][string]$ControlsSource,
 [Parameter(Mandatory=$true)][string]$Transfer,
 [Parameter(Mandatory=$true)][string]$Chrome,
 [Parameter(Mandatory=$true)][string]$OutRoot
)
$ErrorActionPreference='Stop'
$pin=Join-Path $Source 'actual-native-observer-official-pin.json'
$pinSha=(Get-FileHash -LiteralPath $pin -Algorithm SHA256).Hash.ToLowerInvariant()
$np=Join-Path $OutRoot 'actual-native-observer-official'
python (Join-Path $Source 'materialize-observer-official-for-browser.py') $pin $np $pinSha
if($LASTEXITCODE -ne 0){throw 'Exact actual native observational official transport HOLD'}
$target=Join-Path $OutRoot 'actual-final-829-native-readback-observer'
python (Join-Path $Source 'bind-actual-native-readback-observer-profile.py') $PriorProfilePackage $PriorProfileManifest (Join-Path $np 'index.pck') $PriorOfficialAudit (Join-Path $np 'reference-audit.json') $pin $target $pinSha
if($LASTEXITCODE -ne 0){throw 'Exact actual native observer static closure HOLD'}
$mf=Join-Path $target 'manifest.json'
$sha=(Get-FileHash -LiteralPath $mf -Algorithm SHA256).Hash.ToLowerInvariant()
$m=Get-Content -LiteralPath $mf -Raw -Encoding utf8|ConvertFrom-Json
$pck=$m.actual_native_readback_observer_official_pack.sha256
Get-Content -LiteralPath (Join-Path $target 'package/vc-launch.js') -Raw -Encoding utf8 | node --input-type=module --check
if($LASTEXITCODE -ne 0){throw 'Exact native observer launch syntax HOLD'}
$fixture=Join-Path $ActualNativeFixtureRoot 'actual-native-readback-observer-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
$driver=Join-Path $fixture 'run-actual-native-observer-profile.cjs'
python (Join-Path $Source 'generate-native-observer-browser-driver-with-tail.py') (Join-Path $PriorProfileSource 'run-actual-optimized-stage-profile.cjs') $mf $driver
if($LASTEXITCODE -ne 0){throw 'Exact actual native observer driver rebind HOLD'}
Copy-Item (Join-Path $Source 'actual-native-webgl-getter-observer.cjs') $fixture
Copy-Item (Join-Path $ControlsSource 'actual-integrated-native-controls.cjs') $fixture
if((Get-FileHash -LiteralPath (Join-Path $fixture 'actual-native-webgl-getter-observer.cjs') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '44b707f5b1eacd638b71f3c04433ad7dc680c85b227a789bb73b001f33fb8568' -or (Get-FileHash -LiteralPath (Join-Path $fixture 'actual-integrated-native-controls.cjs') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'){throw 'Exact native observational helper bytes HOLD'}
node --check $driver
if($LASTEXITCODE -ne 0){throw 'Exact native readback diagnostic driver syntax HOLD'}
$out=Join-Path $OutRoot 'actual-native-readback-profile'
New-Item -ItemType Directory -Path $out | Out-Null
node $driver (Join-Path $target 'package') $mf $env:VC_R208_ACTUAL_ADMISSION_FILE $Chrome (Join-Path $out 'actual') 844x390 (Join-Path $Transfer 'runtime/crossroads-slot-inspect.cjs') $sha $pck 2>&1 | Tee-Object -FilePath (Join-Path $out 'actual.log')
$rc=$LASTEXITCODE
"$rc"|Set-Content -Encoding ascii (Join-Path $out 'actual.exit')
if($rc -ne 0){throw "Actual native getter observation HOLD $rc"}
python (Join-Path $Source 'analyze-actual-native-observer-profile-with-tail.py') (Join-Path $out 'actual') $mf
if($LASTEXITCODE -ne 0){throw 'Exact independent native readback and foreground tail analysis HOLD'}
