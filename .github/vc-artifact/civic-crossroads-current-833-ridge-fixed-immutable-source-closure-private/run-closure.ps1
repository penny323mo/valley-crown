param($o,$m829,$tools,$coldGate,$closure)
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
$nativeFixed=Join-Path $o 'actual-native-cold-fixed-833'
python (Join-Path $coldGate 'bind-native.py') $integrated $manifest $nativeFixed
if($LASTEXITCODE -ne 0){throw 'Exact native cold gate signed donor binding HOLD'}
$integrated=Join-Path $nativeFixed 'package'
$manifest=Join-Path $nativeFixed 'manifest.json'
$archive=Join-Path $o 'actual-compiled-833-reviewed-cold.zip'
$meta=gh api "repos/$env:GITHUB_REPOSITORY/actions/artifacts/17947003068" | ConvertFrom-Json
if($LASTEXITCODE -ne 0){throw 'Exact reviewed cold artifact metadata HOLD'}
$j=gh api "repos/$env:GITHUB_REPOSITORY/actions/jobs/160902140656" | ConvertFrom-Json
if($LASTEXITCODE -ne 0){throw 'Exact reviewed cold job metadata HOLD'}
if($meta.id -ne 17947003068 -or $meta.expired -or $meta.size_in_bytes -ne 1089772 -or $meta.digest -ne 'sha256:968ba5a3dffe3df83ad84531272fa2d60e53fa9b2cb9b5cd913864105cf1da9b' -or $meta.workflow_run.id -ne 52038707558 -or $meta.workflow_run.head_sha -ne 'cda7f1299a62339032040398dd3a0429fcc7994a' -or $j.id -ne 160902140656 -or $j.run_id -ne 52038707558 -or $j.status -ne 'completed' -or $j.conclusion -ne 'success'){throw 'Exact reviewed actual cold metadata HOLD'}
python -c "import os,subprocess,sys;f=open(sys.argv[1],'wb');subprocess.run(['gh','api','repos/'+os.environ['GITHUB_REPOSITORY']+'/actions/artifacts/17947003068/zip'],stdout=f,check=True);f.close()" $archive
if($LASTEXITCODE -ne 0){throw 'Exact reviewed cold actual archive HOLD'}
python (Join-Path $closure 'package-closure.py') build $integrated $manifest $archive (Join-Path $o 'private-833-closure')
if($LASTEXITCODE -ne 0){throw 'Exact immutable private 833 closure HOLD'}
