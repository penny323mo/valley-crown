param($o,$m829,$chrome,$gate,$transfer,$w,$q)
$ErrorActionPreference='Stop'
$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-live-paid-market-private'
$m833=Join-Path $o 'actual-r285-market-833-manifest.json'
python (Join-Path $p 'bind-market-833.py') $p (Join-Path $o 'actual-final-829/package') $m829 $m833
if ($LASTEXITCODE -ne 0) {throw 'Exact current market source closure HOLD'}
$fixture=Join-Path $o 'actual-market-833-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
Copy-Item -LiteralPath (Join-Path $p 'run-actual-market-paid-warm.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $p 'actual-market-ordinary-age2.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $w 'actual-three-build.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $q 'actual-integrated-native-controls.cjs') -Destination $fixture
foreach($row in @(@('actual-three-build.cjs','f44b8012f3e6f77cd13702ca6629677c6bbb0f49f2fb210ca8a206b0a66f27a9'),@('actual-integrated-native-controls.cjs','284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'),@('actual-market-ordinary-age2.cjs','178e689513d4097ea1bd84a64f761dd9774aa0024db219cc313839eb25d0959a'),@('run-actual-market-paid-warm.cjs','32e72653971a4e9d996057135430b6983484d17d4b84ffbaf48c6daadcb12809'))){
 if ((Get-FileHash -LiteralPath (Join-Path $fixture $row[0]) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row[1]) {throw 'Exact actual market fixture digest HOLD'}
 node --check (Join-Path $fixture $row[0]);if ($LASTEXITCODE -ne 0){throw 'Actual market fixture syntax HOLD'}
}
node (Join-Path $fixture 'run-actual-market-paid-warm.cjs') (Join-Path $o 'actual-final-829/package') $m833 $gate $chrome (Join-Path $o 'actual') 844x390 (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') '54c56418871b42b4c80ec9a7cebffa668ab5edd636435a3c57df0fa197f70771' '391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0' 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE
"$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual 833 raw paid market warm HOLD: $rc"}
