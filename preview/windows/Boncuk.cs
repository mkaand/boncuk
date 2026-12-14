using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using Forms = System.Windows.Forms;
using Drawing = System.Drawing;

namespace Boncuk {
    internal static class Program {
        [STAThread]
        private static int Main(string[] args) {
            try {
                string path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "frames");
                BitmapSource[] frames = LoadFrames(path);
                if (args.Contains("--validate")) return 0;
                Application app = new Application();
                app.ShutdownMode = ShutdownMode.OnMainWindowClose;
                return app.Run(new PetWindow(frames));
            } catch (Exception ex) {
                if (!args.Contains("--validate")) MessageBox.Show(ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Error);
                return 1;
            }
        }

        private static BitmapSource[] LoadFrames(string path) {
            var frames = new BitmapSource[6];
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

    internal sealed class PetWindow : Window {
        private readonly BitmapSource[] frames;
        private readonly Image sprite;
        private readonly ScaleTransform facing = new ScaleTransform(1, 1);
        private readonly DispatcherTimer timer;
        private readonly Stopwatch clock = new Stopwatch();
        private readonly Forms.NotifyIcon tray;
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
            tray = new Forms.NotifyIcon { Icon = Drawing.SystemIcons.Application, Text = "Boncuk Preview",
                ContextMenuStrip = menu, Visible = true };
            MouseRightButtonUp += delegate { TogglePause(); };
            timer = new DispatcherTimer(DispatcherPriority.Render);
            timer.Interval = TimeSpan.FromMilliseconds(40);
            timer.Tick += Tick;
            Loaded += delegate { clock.Restart(); timer.Start(); };
            Closed += delegate { timer.Stop(); tray.Visible = false; tray.Dispose(); menu.Dispose(); };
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
            double next = Left + 65 * dt / 1000 * direction;
            if (next >= max) { next = max; direction = -1; }
            else if (next <= area.Left) { next = area.Left; direction = 1; }
            Left = next;
            facing.ScaleX = direction;
            animationMs += dt;
            if (animationMs >= 160) {
                int steps = (int)(animationMs / 160);
                animationMs -= steps * 160;
                frameIndex = (frameIndex + steps) % frames.Length;
                sprite.Source = frames[frameIndex];
            }
        }
    }
}
