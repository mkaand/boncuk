using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Media.Imaging;
using Forms = System.Windows.Forms;
using Drawing = System.Drawing;

namespace Boncuk {
    internal static class Fullscreen {
        [StructLayout(LayoutKind.Sequential)]
        private struct NativeRect { internal int Left, Top, Right, Bottom; }
        [DllImport("user32.dll")] private static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] private static extern IntPtr GetShellWindow();
        [DllImport("user32.dll")] private static extern IntPtr GetDesktopWindow();
        [DllImport("user32.dll")] private static extern bool GetWindowRect(IntPtr hwnd, out NativeRect rect);
        [DllImport("user32.dll")] private static extern bool IsWindowVisible(IntPtr hwnd);
        [DllImport("user32.dll")] private static extern bool IsIconic(IntPtr hwnd);
        [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint pid);
        private static readonly uint ownPid = (uint)Process.GetCurrentProcess().Id;

        internal static bool Covers(Drawing.Rectangle window, Drawing.Rectangle screen) {
            return screen.Width > 0 && screen.Height > 0 &&
                window.Left <= screen.Left + 2 && window.Top <= screen.Top + 2 &&
                window.Right >= screen.Right - 2 && window.Bottom >= screen.Bottom - 2;
        }
        internal static bool Detect(string monitor) {
            IntPtr hwnd = GetForegroundWindow();
            if (hwnd == IntPtr.Zero || hwnd == GetShellWindow() || hwnd == GetDesktopWindow() ||
                !IsWindowVisible(hwnd) || IsIconic(hwnd)) return false;
            uint pid;
            if (GetWindowThreadProcessId(hwnd, out pid) == 0 || pid == ownPid) return false;
            NativeRect rect;
            if (!GetWindowRect(hwnd, out rect)) return false;
            Forms.Screen selected = Forms.Screen.PrimaryScreen;
            foreach (var screen in Forms.Screen.AllScreens)
                if (String.Equals(screen.DeviceName, monitor, StringComparison.OrdinalIgnoreCase)) { selected = screen; break; }
            if (selected == null || !String.Equals(Forms.Screen.FromHandle(hwnd).DeviceName, selected.DeviceName, StringComparison.OrdinalIgnoreCase)) return false;
            return Covers(Drawing.Rectangle.FromLTRB(rect.Left,rect.Top,rect.Right,rect.Bottom),selected.Bounds);
        }
        internal static bool SelfTest() {
            var screen = new Drawing.Rectangle(-1920,0,1920,1080);
            return Covers(screen,screen) &&
                Covers(new Drawing.Rectangle(-1921,-1,1922,1082),screen) &&
                !Covers(new Drawing.Rectangle(-1920,0,1920,1040),screen) &&
                !Covers(new Drawing.Rectangle(0,0,1920,1080),screen);
        }
    }

    internal static class Benchmark {
        // Local diagnostic, not desktop rendering or a physical idle benchmark.
        internal static int Run(string path) {
            var clock = Stopwatch.StartNew();
            using (var process = Process.GetCurrentProcess()) {
                TimeSpan cpu = process.TotalProcessorTime;
                BitmapSource[] walk = Program.LoadFrames("frames", "", WalkCadence.FrameCount);
                var rest = new RestFrames("rest");
                long load = clock.ElapsedMilliseconds;
                var seat = rest.Get(PetState.Seated,0);
                clock.Restart();
                for (int i=0;i<20;i++) {
                    var t = new Transition(walk[0],seat,Transition.WalkSeatMs);
                    for (int j=0;j<10;j++) {
                        t.Advance(30);
                        if (t.Current == null) return 1;
                    }
                    if (!t.Complete) return 1;
                }
                long blend = clock.ElapsedMilliseconds;
                process.Refresh();
                string[] lines = {
                    "version=" + VersionInfo.Label,
                    "scope=asset load and 20 transition clips; no desktop rendering",
                    "asset_load_ms=" + load.ToString(CultureInfo.InvariantCulture),
                    "transition_20_ms=" + blend.ToString(CultureInfo.InvariantCulture),
                    "process_cpu_ms=" + (process.TotalProcessorTime-cpu).TotalMilliseconds.ToString("F3",CultureInfo.InvariantCulture),
                    "working_set_bytes=" + process.WorkingSet64.ToString(CultureInfo.InvariantCulture),
                    "private_bytes=" + process.PrivateMemorySize64.ToString(CultureInfo.InvariantCulture)
                };
                File.WriteAllLines(path,lines);
            }
            return 0;
        }
    }
}
