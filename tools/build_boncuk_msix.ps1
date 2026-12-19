# Create an unsigned MSIX; supply actual Partner Center identity values for submission.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(Mandatory=$true)][string]$Icon,
    [Parameter(Mandatory=$true)][string]$Output,
    [Parameter(Mandatory=$true)][string]$IdentityName,
    [Parameter(Mandatory=$true)][string]$Publisher,
    [Parameter(Mandatory=$true)][string]$PublisherDisplayName,
    [Parameter(Mandatory=$true)][string]$Version,
    [string]$MakeAppx = ''
)
$ErrorActionPreference = 'Stop'
if ($Version -notmatch '^\d+\.\d+\.\d+\.\d+
if ($IdentityName -notmatch '^[A-Za-z0-9.-]{3,50}$') { throw 'Invalid package identity name.' }
if ([string]::IsNullOrWhiteSpace($Publisher) -or [string]::IsNullOrWhiteSpace($PublisherDisplayName)) { throw 'Publisher information is required.' }
$exePath = (Resolve-Path -LiteralPath $Executable).Path
$iconPath = (Resolve-Path -LiteralPath $Icon).Path
if (Test-Path -LiteralPath $Output) { throw 'Choose a new output path.' }
$outputPath = [IO.Path]::GetFullPath($Output)
if ([IO.Path]::GetExtension($outputPath) -ne '.msix') { throw 'Output must end in .msix.' }
if (-not $MakeAppx) {
    $sdkBin = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Windows Kits\10\bin'
    $candidate = Get-ChildItem -LiteralPath $sdkBin -Filter makeappx.exe -Recurse -File |
        Where-Object { $_.FullName -match '\\x64\\makeappx\.exe$' } |
        Sort-Object FullName -Descending | Select-Object -First 1
    if (-not $candidate) { throw 'Windows SDK makeappx.exe was not found.' }
    $MakeAppx = $candidate.FullName
}
$stage = Join-Path ([IO.Path]::GetTempPath()) ('BoncukMsix-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
try {
    $assets = Join-Path $stage 'Assets'
    New-Item -ItemType Directory -Path $assets | Out-Null
    Copy-Item -LiteralPath $exePath -Destination (Join-Path $stage 'Boncuk.exe')
    Add-Type -AssemblyName System.Drawing
    $iconObject = New-Object System.Drawing.Icon($iconPath)
    try {
        $source = $iconObject.ToBitmap()
        try {
            foreach ($spec in @(@('Square44x44Logo.png',44), @('Square150x150Logo.png',150), @('StoreLogo.png',50))) {
                $bitmap = New-Object System.Drawing.Bitmap([int]$spec[1], [int]$spec[1])
                try {
                    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
                    try {
                        $graphics.Clear([System.Drawing.Color]::Transparent)
                        $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
                        $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
                        $graphics.DrawImage($source, 0, 0, [int]$spec[1], [int]$spec[1])
                    } finally { $graphics.Dispose() }
                    $bitmap.Save((Join-Path $assets $spec[0]), [System.Drawing.Imaging.ImageFormat]::Png)
                } finally { $bitmap.Dispose() }
            }
        } finally { $source.Dispose() }
    } finally { $iconObject.Dispose() }
    $escapedName = [Security.SecurityElement]::Escape($IdentityName)
    $escapedPublisher = [Security.SecurityElement]::Escape($Publisher)
    $escapedDisplay = [Security.SecurityElement]::Escape($PublisherDisplayName)
    $manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="$escapedName" Publisher="$escapedPublisher" Version="$Version" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>Boncuk</DisplayName>
    <PublisherDisplayName>$escapedDisplay</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>
  <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.22621.0" /></Dependencies>
  <Resources><Resource Language="en-us" /></Resources>
  <Applications>
    <Application Id="Boncuk" Executable="Boncuk.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Boncuk" Description="Offline desktop cat companion"
        BackgroundColor="transparent" Square150x150Logo="Assets\Square150x150Logo.png"
        Square44x44Logo="Assets\Square44x44Logo.png" />
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust" /></Capabilities>
</Package>
"@
    [IO.File]::WriteAllText((Join-Path $stage 'AppxManifest.xml'), $manifest, (New-Object System.Text.UTF8Encoding($false)))
    & $MakeAppx pack /d $stage /p $outputPath /o
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $outputPath)) { throw 'MSIX packaging failed.' }
    Write-Host "Unsigned MSIX created: $outputPath"
} finally {
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
 -or @($Version.Split('.') | Where-Object { [int]$_ -gt 65535 }).Count) { throw 'MSIX version must have four numeric components, each at most 65535.' }
$parts = $Version.Split('.')
if ([int]$parts[0] -eq 0 -or [int]$parts[3] -ne 0) { throw 'Store versions require a nonzero major component and revision 0.' }
if ($IdentityName -notmatch '^[A-Za-z0-9.-]{3,50}$') { throw 'Invalid package identity name.' }
if ([string]::IsNullOrWhiteSpace($Publisher) -or [string]::IsNullOrWhiteSpace($PublisherDisplayName)) { throw 'Publisher information is required.' }
$exePath = (Resolve-Path -LiteralPath $Executable).Path
$iconPath = (Resolve-Path -LiteralPath $Icon).Path
if (Test-Path -LiteralPath $Output) { throw 'Choose a new output path.' }
$outputPath = [IO.Path]::GetFullPath($Output)
if ([IO.Path]::GetExtension($outputPath) -ne '.msix') { throw 'Output must end in .msix.' }
if (-not $MakeAppx) {
    $sdkBin = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Windows Kits\10\bin'
    $candidate = Get-ChildItem -LiteralPath $sdkBin -Filter makeappx.exe -Recurse -File |
        Where-Object { $_.FullName -match '\\x64\\makeappx\.exe$' } |
        Sort-Object FullName -Descending | Select-Object -First 1
    if (-not $candidate) { throw 'Windows SDK makeappx.exe was not found.' }
    $MakeAppx = $candidate.FullName
}
$stage = Join-Path ([IO.Path]::GetTempPath()) ('BoncukMsix-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
try {
    $assets = Join-Path $stage 'Assets'
    New-Item -ItemType Directory -Path $assets | Out-Null
    Copy-Item -LiteralPath $exePath -Destination (Join-Path $stage 'Boncuk.exe')
    Add-Type -AssemblyName System.Drawing
    $iconObject = New-Object System.Drawing.Icon($iconPath)
    try {
        $source = $iconObject.ToBitmap()
        try {
            foreach ($spec in @(@('Square44x44Logo.png',44), @('Square150x150Logo.png',150), @('StoreLogo.png',50))) {
                $bitmap = New-Object System.Drawing.Bitmap([int]$spec[1], [int]$spec[1])
                try {
                    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
                    try {
                        $graphics.Clear([System.Drawing.Color]::Transparent)
                        $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
                        $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
                        $graphics.DrawImage($source, 0, 0, [int]$spec[1], [int]$spec[1])
                    } finally { $graphics.Dispose() }
                    $bitmap.Save((Join-Path $assets $spec[0]), [System.Drawing.Imaging.ImageFormat]::Png)
                } finally { $bitmap.Dispose() }
            }
        } finally { $source.Dispose() }
    } finally { $iconObject.Dispose() }
    $escapedName = [Security.SecurityElement]::Escape($IdentityName)
    $escapedPublisher = [Security.SecurityElement]::Escape($Publisher)
    $escapedDisplay = [Security.SecurityElement]::Escape($PublisherDisplayName)
    $manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="$escapedName" Publisher="$escapedPublisher" Version="$Version" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>Boncuk</DisplayName>
    <PublisherDisplayName>$escapedDisplay</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>
  <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.22621.0" /></Dependencies>
  <Resources><Resource Language="en-us" /></Resources>
  <Applications>
    <Application Id="Boncuk" Executable="Boncuk.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Boncuk" Description="Offline desktop cat companion"
        BackgroundColor="transparent" Square150x150Logo="Assets\Square150x150Logo.png"
        Square44x44Logo="Assets\Square44x44Logo.png" />
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust" /></Capabilities>
</Package>
"@
    [IO.File]::WriteAllText((Join-Path $stage 'AppxManifest.xml'), $manifest, (New-Object System.Text.UTF8Encoding($false)))
    & $MakeAppx pack /d $stage /p $outputPath /o
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $outputPath)) { throw 'MSIX packaging failed.' }
    Write-Host "Unsigned MSIX created: $outputPath"
} finally {
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
