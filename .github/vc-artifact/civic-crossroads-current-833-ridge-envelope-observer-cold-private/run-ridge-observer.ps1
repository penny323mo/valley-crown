param($o,$m829,$chrome,$gate,$transfer,$w,$q,$tools,$retry,$diagnostic)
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
$convergenceRoot=Join-Path $o 'actual-convergence'
if((Get-FileHash -LiteralPath $m -Algorithm SHA256).Hash.ToLowerInvariant() -ne '891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb'){throw 'Exact corrected market source HOLD'}
python (Join-Path $tools 'materialize-exact-market-convergence-hosted.py') $base $m $tools $convergenceRoot
if($LASTEXITCODE -ne 0){throw 'Exact integrated source convergence HOLD'}
$integrated=Join-Path $convergenceRoot 'integrated/package'
$manifest=Join-Path $convergenceRoot 'integrated/manifest.json'
if((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -ne '725e82eb669e1f0390ca1060a57ee4b25b959395eb8c2e0f48624aad5f8a447f'){throw 'Exact integrated manifest HOLD'}
python (Join-Path $diagnostic 'bind-diagnostic.py') $integrated $manifest $diagnostic (Join-Path $o 'actual-ridge-observer-manifest.json')
if($LASTEXITCODE -ne 0){throw 'Exact diagnostic observer source binding HOLD'}
$manifest=Join-Path $o 'actual-ridge-observer-manifest.json'
$seed=Join-Path $o 'actual-original-market-warm.transport.json'
python (Join-Path $tools 'extract-exact-market-seed.py') (Join-Path $convergenceRoot 'proofs/market.zip') $seed
if($LASTEXITCODE -ne 0){throw 'Exact warm slot transfer HOLD'}
$fixture=Join-Path $o 'actual-integrated-cold-fixture'
New-Item -ItemType Directory -Path $fixture | Out-Null
Copy-Item -LiteralPath (Join-Path $diagnostic 'run-integrated-seeded-cold.cjs') -Destination $fixture
Copy-Item -LiteralPath (Join-Path $q 'actual-integrated-native-controls.cjs') -Destination $fixture
foreach($row in @(@('run-integrated-seeded-cold.cjs','338a26e69ba7cc4968db0db2a134528d4a86057ce4edff6c9a8a17ddeecd4aba'),@('actual-integrated-native-controls.cjs','284fd4249983d561b3ead48c10dfe3adac3bdf360c40a08c48b2f131e8395058'))){
 if((Get-FileHash -LiteralPath (Join-Path $fixture $row[0]) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row[1]){throw 'Exact integrated cold fixture hash HOLD'}
 node --check (Join-Path $fixture $row[0]);if($LASTEXITCODE -ne 0){throw 'Integrated cold fixture syntax HOLD'}
}
node (Join-Path $fixture 'run-integrated-seeded-cold.cjs') $integrated $manifest $gate $chrome (Join-Path $o 'actual') 844x390 (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') 'cced277faad7e8bd991bc563cfb7bb04b80d43f38d3e2617b38f09d62b4cf713' '391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0' $seed 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE; "$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual integrated 833 physical seeded cold HOLD: $rc"}
