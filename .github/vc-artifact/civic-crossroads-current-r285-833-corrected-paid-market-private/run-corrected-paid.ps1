param($o,$m829,$chrome,$gate,$transfer,$w,$q)
$ErrorActionPreference='Stop'
$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-corrected-paid-market-private'
$prior=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-live-paid-market-private'
$ready=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-market-proof-path-ready-private'
$base=Join-Path $o 'actual-final-829/package'
$oldM=Join-Path $o 'actual-r285-market-833-manifest.json'
$m=Join-Path $o 'actual-r285-market-833-corrected-manifest.json'
if((Get-FileHash -LiteralPath (Join-Path $prior 'approved.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '86fc768f2c18891a0231817d6f8c11e956b2599746982f08ea755159f078094e'){throw 'Exact original 833 marker HOLD'}
if((Get-FileHash -LiteralPath (Join-Path $ready 'approved.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '18b0fe6f99e43b77be97419e8c388d441f8e6dccebfd12474458fd21311a67ef'){throw 'Exact corrected 833 marker HOLD'}
$mark=Get-Content -Raw (Join-Path $p 'approved.json') | ConvertFrom-Json
foreach($f in $mark.source_files.PSObject.Properties){if((Get-FileHash -LiteralPath (Join-Path $p $f.Name) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $f.Value){throw 'Exact corrected paid source closure HOLD'}}
python (Join-Path $prior 'bind-market-833.py') $prior $base $m829 $oldM
if($LASTEXITCODE -ne 0){throw 'Exact prior 833 source closure HOLD'}
python (Join-Path $ready 'bind-proof-path.py') $ready $base $oldM $m
if($LASTEXITCODE -ne 0){throw 'Exact corrected 833 proof path closure HOLD'}
$fixture=Join-Path $o 'actual-market-833-corrected-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
Copy-Item -LiteralPath (Join-Path $p 'run-market-paid-corrected.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $prior 'actual-market-ordinary-age2.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $w 'actual-three-build.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $q 'actual-integrated-native-controls.cjs') -Destination $fixture
foreach($row in @(@('actual-three-build.cjs','f44b8012f3e6f77cd13702ca6629677c6bbb0f49f2fb210ca8a206b0a66f27a9'),@('actual-integrated-native-controls.cjs','284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'),@('actual-market-ordinary-age2.cjs','178e689513d4097ea1bd84a64f761dd9774aa0024db219cc313839eb25d0959a'),@('run-market-paid-corrected.cjs','2c69614dc4278530ba8a6014ba5d263cc7489b20e219c6391999fd714d50783f'))){
 if ((Get-FileHash -LiteralPath (Join-Path $fixture $row[0]) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row[1]) {throw 'Exact actual market fixture digest HOLD'}
 node --check (Join-Path $fixture $row[0]);if ($LASTEXITCODE -ne 0){throw 'Actual market fixture syntax HOLD'}
}
node (Join-Path $fixture 'run-market-paid-corrected.cjs') $base $m $gate $chrome (Join-Path $o 'actual') 844x390 (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') '891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb' '391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0' 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE; "$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual corrected 833 fresh market warm HOLD: $rc"}
