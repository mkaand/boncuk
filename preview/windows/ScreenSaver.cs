using System;
using System.Collections.Generic;
using System.Drawing.Drawing2D;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using Microsoft.Win32;
using Forms = System.Windows.Forms;
using Drawing = System.Drawing;

namespace Boncuk {
    // Decorative ambient mode: never a substitute for the OS secure desktop.
    // No global hooks, synthetic input, power-setting changes or disk capture.
    internal sealed class AmbientSaver : IDisposable {
        [StructLayout(LayoutKind.Sequential)]
        private struct LastInput { internal uint Size, Tick; }
        [DllImport("user32.dll")] private static extern bool GetLastInputInfo(ref LastInput value);
        [DllImport("user32.dll")] private static extern bool LockWorkStation();
        [DllImport("kernel32.dll")] private static extern uint SetThreadExecutionState(uint flags);
        [DllImport("gdi32.dll")] private static extern bool DeleteObject(IntPtr handle);
        [DllImport("dwmapi.dll")] private static extern int DwmFlush();
        private const uint Continuous = 0x80000000, DisplayRequired = 0x00000002;
        private readonly Window pet;
        private readonly Func<Preferences> preferences;
        private readonly Func<bool> allowed;
        private readonly Action<string> report;
        private readonly DispatcherTimer timer, previewTimer;
        private readonly List<Window> backgrounds = new List<Window>();
        private bool awake, locked, suspended, disposed, starting, previewActive;
        private Drawing.Rectangle[] activeAreas;
        private uint? blockedInput, enteredInput;
        internal bool Active { get { return backgrounds.Count != 0; } }

        internal AmbientSaver(Window pet, Func<Preferences> preferences, Func<bool> allowed, Action<string> report) {
            this.pet = pet; this.preferences = preferences; this.allowed = allowed; this.report = report;
            timer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromMilliseconds(250) };
            timer.Tick += delegate { Poll(); };
            previewTimer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromMilliseconds(1500) };
            previewTimer.Tick += delegate { previewTimer.Stop(); StartPreview(); };
            SystemEvents.SessionSwitch += SessionSwitch;
            SystemEvents.PowerModeChanged += PowerChanged;
            SystemEvents.DisplaySettingsChanged += DisplaysChanged;
        }
        internal static uint IdleMilliseconds(uint now, uint last) { return unchecked(now - last); }
        internal static bool ShouldEnter(bool enabled, bool permitted, uint idle, int minutes) {
            return enabled && permitted && Array.IndexOf(Preferences.SaverMinutes, minutes) >= 0 && idle >= (uint)minutes * 60000;
        }
        internal static bool SelfTest() {
            return IdleMilliseconds(2, UInt32.MaxValue - 2) == 5 &&
                !ShouldEnter(false, true, 300000, 5) && !ShouldEnter(true, false, 300000, 5) &&
                !ShouldEnter(true, true, 299999, 5) && ShouldEnter(true, true, 300000, 5) &&
                !ShouldEnter(true, true, 300000, 0) &&
                !ShouldStop(false, true, true) && ShouldStop(false, false, true) &&
                ShouldStop(true, true, false) && !ShouldStop(true, false, true) &&
                WorkArea(new Drawing.Rectangle(-1920, 0, 1920, 1080), new Drawing.Rectangle(-1920, 0, 1920, 1040)) == new Drawing.Rectangle(-1920, 0, 1920, 1040) &&
                WorkArea(new Drawing.Rectangle(0, 0, 1920, 1080), new Drawing.Rectangle(48, 24, 1872, 1056)) == new Drawing.Rectangle(48, 24, 1872, 1056);
        }
        internal static bool ShouldStop(bool enabled, bool isPreview, bool permitted) {
            return !permitted || (!isPreview && !enabled);
        }
        internal static Drawing.Rectangle WorkArea(Drawing.Rectangle monitor, Drawing.Rectangle available) {
            var area = Drawing.Rectangle.Intersect(monitor, available);
            if (area.Width <= 0 || area.Height <= 0) throw new InvalidOperationException("Invalid display work area");
            return area;
        }
        private static Drawing.Rectangle[] CurrentAreas() {
            var screens = Forms.Screen.AllScreens;
            if (screens.Length == 0 || screens.Length > 16) throw new InvalidOperationException("Unsupported display layout");
            var result = new Drawing.Rectangle[screens.Length];
            for (int i = 0; i < screens.Length; ++i)
                result[i] = WorkArea(screens[i].Bounds, screens[i].WorkingArea);
            return result;
        }
        private bool AreasUnchanged() {
            try {
                var current = CurrentAreas();
                if (activeAreas == null || current.Length != activeAreas.Length) return false;
                for (int i = 0; i < current.Length; ++i) if (current[i] != activeAreas[i]) return false;
                return true;
            } catch (Exception) { return false; }
        }

        internal void Configure() {
            if (disposed) return;
            if (!preferences().SaverEnabled && !previewActive) { timer.Stop(); Stop(false); }
            else if (!timer.IsEnabled) timer.Start();
            if (!Allowed()) Stop(false);
        }
        private bool Allowed() { return !locked && !suspended && allowed(); }
        private void Poll() {
            if (disposed || starting) return;
            var value = new LastInput { Size = (uint)Marshal.SizeOf(typeof(LastInput)), Tick = 0 };
            if (!GetLastInputInfo(ref value)) { Stop(false); return; }
            var pref = preferences();
            if (Active) {
                if (ShouldStop(pref.SaverEnabled, previewActive, Allowed())) Stop(false);
                else if (enteredInput != value.Tick) Stop(true);
                else if (!AreasUnchanged()) Stop(false);
                return;
            }
            if (!pref.SaverEnabled) { timer.Stop(); return; }
            if (blockedInput == value.Tick) return;
            if (!ShouldEnter(pref.SaverEnabled, Allowed(), IdleMilliseconds(unchecked((uint)Environment.TickCount), value.Tick), pref.SaverDelayMinutes)) return;
            blockedInput = value.Tick; // On a failed capture, retry only after actual input.
            try { Start(value.Tick, pref); }
            catch (Exception ex) { Stop(false); report("Screen Saver Mode could not start: " + ex.Message); }
        }

        internal void Preview() {
            if (disposed) return;
            previewTimer.Stop(); Stop(false);
            // Allow the tray menu to close before capturing the desktop.
            previewTimer.Start();
        }
        private void StartPreview() {
            if (disposed) return;
            if (!Allowed()) { report("Preview unavailable while Boncuk is paused, hidden or the session is locked."); return; }
            var value = new LastInput { Size = (uint)Marshal.SizeOf(typeof(LastInput)), Tick = 0 };
            if (!GetLastInputInfo(ref value)) { report("Preview could not read session activity."); return; }
            blockedInput = value.Tick;
            try {
                previewActive = true;
                Start(value.Tick, preferences());
                if (!timer.IsEnabled) timer.Start();
            } catch (Exception ex) {
                Stop(false); report("Screen Saver preview could not start: " + ex.Message);
            }
        }

        private static BitmapSource Blur(Drawing.Rectangle bounds) {
            // Capture transiently, then retain only a strongly downsampled image.
            if (bounds.Width < 1 || bounds.Height < 1 || (long)bounds.Width * bounds.Height > 32000000)
                throw new InvalidOperationException("Unsupported display dimensions");
            using (var full = new Drawing.Bitmap(bounds.Width, bounds.Height, Drawing.Imaging.PixelFormat.Format32bppRgb)) {
                using (var g = Drawing.Graphics.FromImage(full))
                    g.CopyFromScreen(bounds.X, bounds.Y, 0, 0, bounds.Size);
                using (var reduced = new Drawing.Bitmap(Math.Max(1, bounds.Width / 32), Math.Max(1, bounds.Height / 32))) {
                    using (var g = Drawing.Graphics.FromImage(reduced)) {
                        g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                        g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                        g.DrawImage(full, 0, 0, reduced.Width, reduced.Height);
                    }
                    IntPtr handle = reduced.GetHbitmap();
                    try {
                        var src = Imaging.CreateBitmapSourceFromHBitmap(handle, IntPtr.Zero, Int32Rect.Empty, BitmapSizeOptions.FromEmptyOptions());
                        src.Freeze(); return src;
                    } finally { DeleteObject(handle); }
                }
            }
        }
        private void Start(uint input, Preferences pref) {
            starting = true;
            bool wasVisible = pet.IsVisible;
            try {
                var source = PresentationSource.FromVisual(pet);
                if (source == null || source.CompositionTarget == null) throw new InvalidOperationException("Display unavailable");
                System.Windows.Media.Matrix dpi = source.CompositionTarget.TransformToDevice;
                var areas = CurrentAreas();
                // Do not capture a frozen duplicate of the pet.
                if (wasVisible) pet.Hide();
                DwmFlush();
                var captures = new List<KeyValuePair<Rect,BitmapSource>>();
                foreach (var area in areas)
                    captures.Add(new KeyValuePair<Rect,BitmapSource>(DisplayGeometry.ToDip(area,dpi.M11,dpi.M22), Blur(area)));
                foreach (var capture in captures) {
                    var window = new Window {
                        WindowStyle = WindowStyle.None, ResizeMode = ResizeMode.NoResize,
                        WindowStartupLocation = WindowStartupLocation.Manual,
                        ShowInTaskbar = false, ShowActivated = false, Topmost = true,
                        Left = capture.Key.Left, Top = capture.Key.Top, Width = capture.Key.Width, Height = capture.Key.Height,
                        Background = Brushes.Black
                    };
                    var grid = new Grid();
                    var image = new Image { Source = capture.Value, Stretch = Stretch.Fill };
                    RenderOptions.SetBitmapScalingMode(image, BitmapScalingMode.HighQuality);
                    grid.Children.Add(image);
                    grid.Children.Add(new Border { Background = new SolidColorBrush(Color.FromArgb(52,0,0,0)) });
                    window.Content = grid;
                    // Global idle polling catches keyboard as well as pointer activity.
                    // Consume direct clicks on the decorative background.
                    window.PreviewMouseDown += delegate(object sender, System.Windows.Input.MouseButtonEventArgs e) { e.Handled = true; Stop(true); };
                    window.PreviewKeyDown += delegate(object sender, System.Windows.Input.KeyEventArgs e) { e.Handled = true; Stop(true); };
                    backgrounds.Add(window); window.Show();
                }
                enteredInput = input; activeAreas = areas;
                if (pref.SaverKeepAwake && !previewActive) {
                    awake = SetThreadExecutionState(Continuous | DisplayRequired) != 0;
                    if (!awake) report("Display wake assertion unavailable; system monitor timeout remains active.");
                }
                // Focus one background so the first key doesn't type into an open app.
                backgrounds[0].Activate();
                pet.Topmost = true;
                if (wasVisible) pet.Show();
                // Force a z-order update even if Topmost was already true.
                pet.Topmost = false; pet.Topmost = true;
            } finally {
                if (wasVisible && !pet.IsVisible) pet.Show();
                starting = false;
            }
        }

        internal void Stop(bool userActivity) {
            previewTimer.Stop();
            bool wasPreview = previewActive;
            previewActive = false;
            if (!preferences().SaverEnabled) timer.Stop();
            if (!Active && !awake) return;
            // Ask Windows to lock before removing the decorative overlay. This
            // is a convenience action, not a guarantee of authentication.
            if (userActivity && !wasPreview && preferences().SaverLockOnExit && !locked && !LockWorkStation())
                report("Windows could not lock the session. Use Win+L to lock it.");
            if (awake) { SetThreadExecutionState(Continuous); awake = false; }
            var windows = backgrounds.ToArray(); backgrounds.Clear(); enteredInput = null; activeAreas = null;
            foreach (var w in windows) { try { w.Content = null; w.Close(); } catch (InvalidOperationException) { } }
            if (!disposed) pet.Topmost = preferences().AlwaysOnTop;
        }

        private void Queue(Action action) {
            if (!disposed && !pet.Dispatcher.HasShutdownStarted) pet.Dispatcher.BeginInvoke(action);
        }
        private void SessionSwitch(object sender, SessionSwitchEventArgs e) {
            Queue(delegate {
                if (disposed) return;
                if (e.Reason == SessionSwitchReason.SessionLock || e.Reason == SessionSwitchReason.SessionLogoff || e.Reason == SessionSwitchReason.ConsoleDisconnect || e.Reason == SessionSwitchReason.RemoteDisconnect) { locked = true; Stop(false); }
                else if (e.Reason == SessionSwitchReason.SessionUnlock || e.Reason == SessionSwitchReason.ConsoleConnect || e.Reason == SessionSwitchReason.RemoteConnect) locked = false;
            });
        }
        private void PowerChanged(object sender, PowerModeChangedEventArgs e) {
            Queue(delegate {
                if (disposed) return;
                if (e.Mode == PowerModes.Suspend) { suspended = true; Stop(false); }
                else if (e.Mode == PowerModes.Resume) suspended = false;
            });
        }
        private void DisplaysChanged(object sender, EventArgs e) { Queue(delegate { if (!disposed) Stop(false); }); }

        public void Dispose() {
            if (disposed) return;
            disposed = true; previewTimer.Stop(); timer.Stop(); Stop(false);
            SystemEvents.SessionSwitch -= SessionSwitch;
            SystemEvents.PowerModeChanged -= PowerChanged;
            SystemEvents.DisplaySettingsChanged -= DisplaysChanged;
        }
    }
}
