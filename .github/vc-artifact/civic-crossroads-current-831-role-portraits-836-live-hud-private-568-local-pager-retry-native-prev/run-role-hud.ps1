param($o,$m829,$chrome,$gate,$transfer,$w,$q,$viewport,$arm)
$ErrorActionPreference='Stop'
$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-armour-831-live-paid-private'
$refs=Join-Path $env:RUNNER_TEMP 'armour-831-refs'
$root831=Join-Path $o 'actual-final-831'
$m831=Join-Path $root831 'candidate-manifest.json'
python (Join-Path $p 'bind-armour-831-lf-retry.py') (Join-Path $o 'actual-final-829/package') $m829 (Join-Path $p 'overlay') (Join-Path $refs 'reference.zip') (Join-Path $refs 'proof.zip') (Join-Path $refs 'detached.zip') $root831
if ($LASTEXITCODE -ne 0) {throw 'Exact current armour source closure HOLD'}
if ((Get-FileHash -LiteralPath $m831 -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2'){throw 'Exact candidate 831 manifest HOLD'}
$n=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-831-role-portraits-836-live-hud-private'
$src=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-two-role-portraits-front-r2-private'
$retry=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-831-role-portraits-836-live-hud-private-568-local-pager-retry-native-prev'
$roleRefs=Join-Path $env:RUNNER_TEMP 'role-portrait-hud-refs'
$rootUse=$root831;$mUse=$m831;$expected='a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2'
if ($arm -eq 'candidate'){
 $rootUse=Join-Path $o 'actual-final-836'
 python (Join-Path $n 'bind-selected-role-portraits-836.py') (Join-Path $root831 'package') $m831 $src $roleRefs (Join-Path $n 'independent-selected-actual-studio-pin.json') $rootUse
 if($LASTEXITCODE -ne 0){throw 'Exact actual selected role portrait source binder HOLD'}
 $mUse=Join-Path $rootUse 'manifest.json';$expected='9a33284de4e3711c986899a9c262ac4794d245989345d6430b4931a6019fa89e'
} elseif($arm -ne 'baseline'){throw 'Invalid role portrait HUD arm'}
if((Get-FileHash -LiteralPath $mUse -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected){throw 'Exact actual role portrait HUD manifest HOLD'}
$fixture=Join-Path $o 'actual-role-portrait-hud-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
Copy-Item -LiteralPath (Join-Path $n 'run-actual-role-portrait-hud.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $retry 'actual-role-portrait-hud.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $w 'actual-three-build.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $q 'actual-integrated-native-controls.cjs') -Destination $fixture
foreach($row in @(@('actual-three-build.cjs','f44b8012f3e6f77cd13702ca6629677c6bbb0f49f2fb210ca8a206b0a66f27a9'),@('actual-integrated-native-controls.cjs','284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'),@('actual-role-portrait-hud.cjs','34e1bc5eb7c905a8eb97104b40a8d92072214d16237970df54649081f29e8a75'),@('run-actual-role-portrait-hud.cjs','925718da57f1501485687318f0fe02e48f9163fb5d73cf4bc30eb3523c48b790'))){
 if((Get-FileHash -LiteralPath (Join-Path $fixture $row[0]) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row[1]){throw 'Exact actual role portrait HUD fixture digest HOLD'}
 node --check (Join-Path $fixture $row[0]);if($LASTEXITCODE -ne 0){throw 'Actual role portrait HUD fixture syntax HOLD'}
}
node (Join-Path $fixture 'run-actual-role-portrait-hud.cjs') (Join-Path $rootUse 'package') $mUse $gate $chrome (Join-Path $o 'actual') $viewport (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') $expected '2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8' $arm 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual raw role portrait HUD HOLD: $rc"}
