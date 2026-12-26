param($o,$m829,$chrome,$gate,$transfer,$w,$q)
$ErrorActionPreference='Stop'
$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-armour-831-live-paid-private'
$refs=Join-Path $env:RUNNER_TEMP 'armour-831-refs'
$root831=Join-Path $o 'actual-final-831'
$m831=Join-Path $root831 'candidate-manifest.json'
python (Join-Path $p 'bind-armour-831-lf-retry.py') (Join-Path $o 'actual-final-829/package') $m829 (Join-Path $p 'overlay') (Join-Path $refs 'reference.zip') (Join-Path $refs 'proof.zip') (Join-Path $refs 'detached.zip') $root831
if ($LASTEXITCODE -ne 0) {throw 'Exact current armour source closure HOLD'}
if ((Get-FileHash -LiteralPath $m831 -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2'){throw 'Exact candidate 831 manifest HOLD'}
$fixture=Join-Path $o 'actual-armour-831-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
Copy-Item -LiteralPath (Join-Path $p 'run-actual-armour-paid-warm.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $p 'actual-armour-ordinary-age2.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $w 'actual-three-build.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $q 'actual-integrated-native-controls.cjs') -Destination $fixture
foreach($row in @(@('actual-three-build.cjs','f44b8012f3e6f77cd13702ca6629677c6bbb0f49f2fb210ca8a206b0a66f27a9'),@('actual-integrated-native-controls.cjs','284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'),@('actual-armour-ordinary-age2.cjs','6b1d9c23f15faa4c36064c6e5d0436ff7eef9925c20079982dc595f34b527947'),@('run-actual-armour-paid-warm.cjs','35eff560872774866df1cf555ea8802d9c3a2970a10dc6f31ff26277d761d3f8'))){
 if ((Get-FileHash -LiteralPath (Join-Path $fixture $row[0]) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row[1]) {throw 'Exact actual armour fixture digest HOLD'}
 node --check (Join-Path $fixture $row[0]);if ($LASTEXITCODE -ne 0){throw 'Actual armour fixture syntax HOLD'}
}
node (Join-Path $fixture 'run-actual-armour-paid-warm.cjs') (Join-Path $root831 'package') $m831 $gate $chrome (Join-Path $o 'actual') 844x390 (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') 'a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2' '2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8' 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual 831 raw paid armour warm HOLD: $rc"}
