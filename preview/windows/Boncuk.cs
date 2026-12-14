using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Reflection;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using Forms = System.Windows.Forms;
using Drawing = System.Drawing;

[assembly: AssemblyVersion("0.0.6.0")]
[assembly: AssemblyFileVersion("0.0.6.0")]

namespace Boncuk {
    internal static class Program {
        [STAThread]
        private static int Main(string[] args) {
            try {
                string path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "frames");
                BitmapSource[] frames = LoadFrames(path);
                if (args.Contains("--validate")) return 0;
                if (args.Contains("--self-test")) {
                    using (var icon = PawIcon.Create()) {
                        if (icon.Width != 32 || icon.Height != 32) return 1;
                    }
                    if (WalkCadence.FrameCount != 24 || WalkCadence.Duration(0) != 30 ||
                        WalkCadence.Duration(23) != 30 || WalkCadence.CycleMs != 720 ||
                        Math.Abs(WalkCadence.DistancePerFrame - 2.0) > 0.001) return 1;
                    return 0;
                }
                Application app = new Application();
                app.ShutdownMode = ShutdownMode.OnMainWindowClose;
                return app.Run(new PetWindow(frames));
            } catch (Exception ex) {
                if (!args.Contains("--validate") && !args.Contains("--self-test")) MessageBox.Show(ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Error);
                return 1;
            }
        }

        private static BitmapSource[] LoadFrames(string path) {
            var frames = new BitmapSource[WalkCadence.FrameCount];
            for (int i = 0; i < frames.Length; i++) {
                string file = Path.Combine(path, i.ToString("D2") + ".png");
                using (var stream = File.OpenRead(file)) {
                    var decoder = new PngBitmapDecoder(stream, BitmapCreateOptions.PreservePixelFormat, BitmapCacheOption.OnLoad);
                    var bitmap = decoder.Frames[0];
                    if (bitmap.PixelWidth != 240 || bitmap.PixelHeight != 176)
                        throw new InvalidDataException("Unexpected sprite dimensions: " + file);
                    bitmap.Freeze();
                    frames[i] = bitmap;
                }
            }
            return frames;
        }
    }

    // The registered gait and movement share one phase clock. Each
    // raster pose advances exactly 2 DIP at 0.75 display/source scale.
    internal static class WalkCadence {
        internal const int FrameCount = 24;
        internal const int FrameMs = 30;
        internal const double DistancePerFrame = 2.0;
        internal const double Speed = DistancePerFrame * 1000.0 / FrameMs;
        internal static int Duration(int index) { return FrameMs; }
        internal static int CycleMs { get { return FrameCount * FrameMs; } }
    }

    internal static class PawIcon {
        [DllImport("user32.dll", SetLastError = true)]
        private static extern bool DestroyIcon(IntPtr handle);

        internal static Drawing.Icon Create() {
            using (var bitmap = new Drawing.Bitmap(32, 32, Drawing.Imaging.PixelFormat.Format32bppArgb))
            using (var g = Drawing.Graphics.FromImage(bitmap))
            using (var fill = new Drawing.SolidBrush(Drawing.Color.FromArgb(255, 255, 181, 83)))
            using (var outline = new Drawing.Pen(Drawing.Color.FromArgb(255, 104, 54, 22), 1.5f))
            using (var pad = new Drawing.Drawing2D.GraphicsPath()) {
                g.Clear(Drawing.Color.Transparent);
                g.SmoothingMode = Drawing.Drawing2D.SmoothingMode.AntiAlias;
                g.PixelOffsetMode = Drawing.Drawing2D.PixelOffsetMode.HighQuality;
                var toes = new[] {
                    new Drawing.RectangleF(3, 8, 6, 8),
                    new Drawing.RectangleF(10, 3, 6, 9),
                    new Drawing.RectangleF(17, 3, 6, 9),
                    new Drawing.RectangleF(24, 8, 5, 8)
                };
                foreach (var toe in toes) { g.FillEllipse(fill, toe); g.DrawEllipse(outline, toe); }
                pad.StartFigure();
                pad.AddBezier(6, 24, 6, 20, 11, 17, 13, 15);
                pad.AddBezier(13, 15, 15, 13, 17, 13, 19, 15);
                pad.AddBezier(19, 15, 21, 17, 26, 20, 26, 24);
                pad.AddBezier(26, 24, 26, 30, 20, 29, 16, 27);
                pad.AddBezier(16, 27, 12, 29, 6, 30, 6, 24);
                pad.CloseFigure();
                g.FillPath(fill, pad); g.DrawPath(outline, pad);
                IntPtr handle = bitmap.GetHicon();
                try {
                    using (var borrowed = Drawing.Icon.FromHandle(handle))
                        return (Drawing.Icon)borrowed.Clone();
                } finally { DestroyIcon(handle); }
            }
        }
    }

    internal sealed class PetWindow : Window {
        private readonly BitmapSource[] frames;
        private readonly Image sprite;
        private readonly ScaleTransform facing = new ScaleTransform(1, 1);
        private readonly DispatcherTimer timer;
        private readonly Stopwatch clock = new Stopwatch();
        private readonly Forms.NotifyIcon tray;
        private readonly Drawing.Icon pawIcon;
        private readonly Forms.ContextMenuStrip menu;
        private readonly Forms.ToolStripMenuItem pauseItem;
        private bool paused;
        private int direction = 1;
        private double animationMs;
        private int frameIndex;

        internal PetWindow(BitmapSource[] images) {
            frames = images;
            Title = "Boncuk Preview";
            WindowStyle = WindowStyle.None;
            ResizeMode = ResizeMode.NoResize;
            AllowsTransparency = true;
            Background = Brushes.Transparent;
            Topmost = true;
            ShowInTaskbar = false;
            ShowActivated = false;
            WindowStartupLocation = WindowStartupLocation.Manual;
            Width = 180; Height = 132;
            sprite = new Image { Source = frames[0], Stretch = Stretch.Fill,
                RenderTransformOrigin = new Point(.5, .5), RenderTransform = facing };
            RenderOptions.SetBitmapScalingMode(sprite, BitmapScalingMode.NearestNeighbor);
            Content = sprite;
            Rect area = SystemParameters.WorkArea;
            Left = area.Left;
            Top = area.Bottom - Height;
            menu = new Forms.ContextMenuStrip();
            pauseItem = new Forms.ToolStripMenuItem("Pause");
            pauseItem.Click += delegate { Dispatcher.BeginInvoke(new Action(TogglePause)); };
            menu.Items.Add(pauseItem);
            menu.Items.Add("Quit Boncuk", null, delegate { Dispatcher.BeginInvoke(new Action(Close)); });
            pawIcon = PawIcon.Create();
            tray = new Forms.NotifyIcon { Icon = pawIcon, Text = "Boncuk v0.0.6",
                ContextMenuStrip = menu, Visible = true };
            MouseRightButtonUp += delegate { TogglePause(); };
            timer = new DispatcherTimer(DispatcherPriority.Render);
            timer.Interval = TimeSpan.FromMilliseconds(10);
            timer.Tick += Tick;
            Loaded += delegate { clock.Restart(); timer.Start(); };
            Closed += delegate { timer.Stop(); tray.Visible = false; tray.Dispose(); menu.Dispose(); pawIcon.Dispose(); };
        }

        private void TogglePause() {
            paused = !paused;
            pauseItem.Text = paused ? "Resume" : "Pause";
            clock.Restart();
        }

        private void Tick(object sender, EventArgs e) {
            double dt = Math.Min(clock.Elapsed.TotalMilliseconds, 100);
            clock.Restart();
            Rect area = SystemParameters.WorkArea;
            double max = Math.Max(area.Left, area.Right - Width);
            Top = area.Bottom - Height;
            Left = Math.Max(area.Left, Math.Min(max, Left));
            if (paused) return;
            animationMs += dt;
            while (animationMs >= WalkCadence.Duration(frameIndex)) {
                animationMs -= WalkCadence.Duration(frameIndex);
                double next = Left + WalkCadence.DistancePerFrame * direction;
                if (next >= max) { next = max; direction = -1; }
                else if (next <= area.Left) { next = area.Left; direction = 1; }
                Left = next;
                facing.ScaleX = direction;
                frameIndex = (frameIndex + 1) % frames.Length;
                sprite.Source = frames[frameIndex];
            }
        }
    }
}
