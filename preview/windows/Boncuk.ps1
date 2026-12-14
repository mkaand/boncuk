param([switch]$ValidateOnly)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework, PresentationCore, WindowsBase, System.Windows.Forms, System.Drawing
$frames = @(Get-ChildItem (Join-Path $PSScriptRoot 'frames') -Filter '*.png' | Sort-Object Name)
if ($frames.Count -ne 6) { throw 'Expected six PNG frames.' }
$bitmaps = @($frames | ForEach-Object {
    $bitmap = New-Object Windows.Media.Imaging.BitmapImage
    $bitmap.BeginInit(); $bitmap.CacheOption = 'OnLoad'
    $bitmap.UriSource = [Uri]$_.FullName; $bitmap.EndInit(); $bitmap.Freeze(); $bitmap
})
foreach ($bitmap in $bitmaps) {
    if ($bitmap.PixelWidth -ne 240 -or $bitmap.PixelHeight -ne 176) { throw 'Unexpected frame dimensions.' }
}
if ($ValidateOnly) { Write-Output 'PASS: six frames loaded by WPF'; return }
$window = New-Object Windows.Window
$window.Title = 'Boncuk Preview'; $window.WindowStyle = 'None'; $window.ResizeMode = 'NoResize'
$window.AllowsTransparency = $true; $window.Background = [Windows.Media.Brushes]::Transparent
$window.Topmost = $true; $window.ShowInTaskbar = $false; $window.ShowActivated = $false
$window.Width = 180; $window.Height = 132
$image = New-Object Windows.Controls.Image
$image.Source = $bitmaps[0]; $image.Stretch = 'Fill'; $image.RenderTransformOrigin = New-Object Windows.Point(0.5,0.5)
[Windows.Media.RenderOptions]::SetBitmapScalingMode($image, 'NearestNeighbor')
$window.Content = $image
$script:direction = 1; $script:paused = $false; $script:frame = 0; $script:elapsed = 0
$area = [Windows.SystemParameters]::WorkArea
$window.Left = $area.Left; $window.Top = $area.Bottom - $window.Height
$tray = New-Object System.Windows.Forms.NotifyIcon
$tray.Icon = [System.Drawing.SystemIcons]::Application; $tray.Text = 'Boncuk Preview'; $tray.Visible = $true
$menu = New-Object System.Windows.Forms.ContextMenuStrip
$pause = $menu.Items.Add('Pause / Resume'); $quit = $menu.Items.Add('Quit Boncuk'); $tray.ContextMenuStrip = $menu
$pause.add_Click({ $script:paused = -not $script:paused })
$quit.add_Click({ $window.Close() })
$window.add_MouseRightButtonUp({ $window.Close() })
$timer = New-Object Windows.Threading.DispatcherTimer
$timer.Interval = [TimeSpan]::FromMilliseconds(40)
$timer.add_Tick({
    if ($script:paused) { return }
    $area = [Windows.SystemParameters]::WorkArea
    $window.Top = $area.Bottom - $window.Height
    $next = $window.Left + 2.6 * $script:direction
    $max = [Math]::Max($area.Left, $area.Right - $window.Width)
    if ($next -ge $max) { $next = $max; $script:direction = -1 }
    elseif ($next -le $area.Left) { $next = $area.Left; $script:direction = 1 }
    $window.Left = $next
    $image.RenderTransform = New-Object Windows.Media.ScaleTransform($script:direction,1)
    $script:elapsed += 40
    if ($script:elapsed -ge 160) { $script:elapsed = 0; $script:frame = ($script:frame + 1) % $bitmaps.Count; $image.Source = $bitmaps[$script:frame] }
})
$window.add_Closed({ $timer.Stop(); $tray.Visible = $false; $tray.Dispose(); $menu.Dispose() })
try { $timer.Start(); $null = $window.ShowDialog() } finally { $timer.Stop(); $tray.Dispose() }
