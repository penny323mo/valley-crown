param($o,$m829,$chrome,$gate,$transfer,$w,$q)
$ErrorActionPreference='Stop'
$p=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-market-proof-path-ready-private'
$prior=Join-Path $env:GITHUB_WORKSPACE '.github/vc-artifact/civic-crossroads-current-r285-833-live-paid-market-private'
$base=Join-Path $o 'actual-final-829/package'
$oldM=Join-Path $o 'actual-r285-market-833-manifest.json'
$m=Join-Path $o 'actual-r285-market-833-corrected-manifest.json'
if((Get-FileHash -LiteralPath (Join-Path $prior 'approved.json') -Algorithm SHA256).Hash.ToLowerInvariant() -ne '86fc768f2c18891a0231817d6f8c11e956b2599746982f08ea755159f078094e'){throw 'Exact previous 833 marker HOLD'}
python (Join-Path $prior 'bind-market-833.py') $prior $base $m829 $oldM
if($LASTEXITCODE -ne 0){throw 'Exact prior 833 source closure HOLD'}
python (Join-Path $p 'bind-proof-path.py') $p $base $oldM $m
if($LASTEXITCODE -ne 0){throw 'Exact corrected 833 proof path closure HOLD'}
node (Join-Path $p 'run-market-init-ready.cjs') $base $m $gate $chrome (Join-Path $o 'actual') 844x390 (Join-Path $transfer 'runtime/crossroads-slot-inspect.cjs') '891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb' '391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0' 2>&1 | Tee-Object -FilePath (Join-Path $o 'actual.log')
$rc=$LASTEXITCODE; "$rc" | Set-Content -Encoding ascii (Join-Path $o 'actual.exit')
if($rc -ne 0){throw "Actual 833 market proof path opening HOLD: $rc"}
