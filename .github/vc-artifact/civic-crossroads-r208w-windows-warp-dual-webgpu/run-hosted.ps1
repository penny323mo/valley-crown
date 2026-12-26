param([Parameter(Mandatory=$true)][string]$Out)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows') { throw 'Hosted Windows Actions only' }
$S=$PSScriptRoot
if (Test-Path -LiteralPath $Out) { throw 'Expected new isolated output' }
New-Item -ItemType Directory -Path "$Out/actual" -Force | Out-Null
python -c "import hashlib,pathlib,sys;p=pathlib.Path(sys.argv[1]);[(None if hashlib.sha256((p/l.split('  ',1)[1]).read_bytes()).hexdigest()==l.split('  ',1)[0] else (_ for _ in ()).throw(ValueError(l))) for l in (p/'SHA256SUMS').read_text().splitlines()]" "$S"
if ($LASTEXITCODE -ne 0) { throw 'Exact source manifest mismatch' }
$registry='HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe'
$chrome=$null
if (Test-Path $registry) { $chrome=(Get-Item -LiteralPath $registry).GetValue('') }
if ([string]::IsNullOrWhiteSpace($chrome)) { $chrome=Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe' }
if (!(Test-Path -LiteralPath $chrome -PathType Leaf)) { throw 'Stock installed Chrome absent' }
$chrome=(Resolve-Path -LiteralPath $chrome).Path
$sig=Get-AuthenticodeSignature -LiteralPath $chrome
$version=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion
$hash=(Get-FileHash -LiteralPath $chrome -Algorithm SHA256).Hash.ToLowerInvariant()
$os=Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture
$video=@(Get-CimInstance Win32_VideoController | Select-Object Name,AdapterCompatibility,DriverVersion,PNPDeviceID)
$subject=if($sig.SignerCertificate){$sig.SignerCertificate.Subject}else{$null}
$proof=[ordered]@{schema='vc-r208w-stock-signed-chrome-windows-source-v1';runnerOs=$env:RUNNER_OS;imageOs=$env:ImageOS;imageVersion=$env:ImageVersion;chromePath=$chrome;chromeVersion=$version;chromeSha256=$hash;signatureStatus=[string]$sig.Status;signatureSubject=$subject;os=$os;video=$video;physicalHardwareClaim=$false;public=$false}
$proof | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$Out/actual/stock-signed-chrome.json" -Encoding utf8
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'CN=Google LLC' -or [int]($version.Split('.')[0]) -lt 150) { throw 'Current signed stock Chrome required (post WARP-default era)' }
$env:VC_ACTUAL_CHROME_SHA256=$hash
$env:VC_ACTUAL_CHROME_VERSION=$version
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$pt="$Out/browser-tools";New-Item -ItemType Directory -Path $pt | Out-Null
Copy-Item -LiteralPath "$S/package.json" -Destination "$pt/package.json"
Push-Location $pt
try { npm.cmd install --ignore-scripts --no-audit --no-fund; if ($LASTEXITCODE -ne 0){throw 'npm exact tool install failed'} } finally { Pop-Location }
$env:NODE_PATH="$pt/node_modules"
python "$S/run-windows-arms.py" "$S" "$Out" "$chrome" "$pt"
if ($LASTEXITCODE -ne 0) { throw 'No actual Windows same-tab compositor admission or runner proof failure; retain all artifacts' }
