# Build a local, isolated experimental Windows bundle. No system installation.
param(
    [Parameter(Mandatory=$true)][string]$Output,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Windows is required' }
$root = Split-Path -Parent $PSScriptRoot
$destination = [System.IO.Path]::GetFullPath($Output)
if (Test-Path -LiteralPath $destination) { throw 'Choose a new output directory' }
& $Python -c "import sys; assert sys.version_info[:2] == (3,12), 'Python 3.12 required'"
if ($LASTEXITCODE -ne 0) { throw 'Python check failed' }
New-Item -ItemType Directory -Path $destination | Out-Null
$venv = Join-Path $destination 'build-venv'
& $Python -m venv $venv
if ($LASTEXITCODE -ne 0) { throw 'Virtual environment failed' }
$py = Join-Path $venv 'Scripts/python.exe'
Push-Location $root
$oldQpa = $env:QT_QPA_PLATFORM
try {
    & $py -m pip install -r tools/requirements-qt-build.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
    $dist = Join-Path $destination 'dist'
    & $py -m PyInstaller --noconfirm --clean --onedir --console --name BoncukShared --distpath $dist --workpath (Join-Path $destination 'work') --specpath (Join-Path $destination 'spec') tools/boncuk_qt_host.py
    if ($LASTEXITCODE -ne 0) { throw 'Frozen build failed' }
    $bundle = Join-Path $dist 'BoncukShared'
    & $py tools/export_boncuk_runtime.py (Join-Path $bundle 'runtime') --extended
    if ($LASTEXITCODE -ne 0) { throw 'Runtime export failed' }
    Copy-Item LICENSE,LICENSE-ASSETS.md,VERSION $bundle
    Copy-Item docs/WINDOWS_SHARED_PORTABLE.md (Join-Path $bundle 'README.md')
    Copy-Item docs/THIRD_PARTY_SHARED_HOST.md $bundle
    & $py tools/collect_shared_host_notices.py (Join-Path $bundle 'THIRD_PARTY_LICENSES')
    if ($LASTEXITCODE -ne 0) { throw 'Notice collection failed' }
    & $py tools/audit_shared_host.py $bundle (Join-Path $destination 'dependency-audit.json')
    if ($LASTEXITCODE -ne 0) { throw 'Dependency audit failed' }
    $env:QT_QPA_PLATFORM = 'offscreen'
    $exe = Join-Path $bundle 'BoncukShared.exe'
    Push-Location $destination
    try {
        & $exe --smoke
        if ($LASTEXITCODE -ne 0) { throw 'Frozen smoke failed' }
    } finally { Pop-Location }
    $manifest = Join-Path $destination 'SHA256SUMS.txt'
    Get-ChildItem $bundle -Recurse -File | ForEach-Object {
        $relative = $_.FullName.Substring($bundle.Length+1).Replace('\','/')
        "$((Get-FileHash -Algorithm SHA256 $_.FullName).Hash.ToLowerInvariant())  $relative"
    } | Set-Content -Encoding utf8 $manifest
    Write-Host "PASS: local frozen smoke. Candidate: $exe"
    Write-Host 'Local evaluation only; redistribution gate remains closed.'
} finally {
    $env:QT_QPA_PLATFORM = $oldQpa
    Pop-Location
}
