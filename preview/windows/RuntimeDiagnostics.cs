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
        private static readonly uint ownPid = CurrentPid();
        private static uint CurrentPid() { using (var p = Process.GetCurrentProcess()) return (uint)p.Id; }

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

    // Samples the actual running desktop process only on explicit request.
    // No file, machine identifier, title, network, or automatic clipboard access.
    internal sealed class RuntimeSample : IDisposable {
        private readonly Process process = Process.GetCurrentProcess();
        private readonly Stopwatch clock = Stopwatch.StartNew();
        private readonly TimeSpan startCpu;
        private readonly string initialState;
        private readonly int processors = Math.Max(1, Environment.ProcessorCount);
        private bool mixed;
        private int samples;
        private long wsMin = long.MaxValue, wsMax, privateMin = long.MaxValue, privateMax;
        private long wsFirst, wsLast, privateFirst, privateLast, managedFirst, managedLast;
        private double wsTotal, privateTotal;
        private readonly int[] startCollections = new int[GC.MaxGeneration+1];
        private readonly int[] collections = new int[GC.MaxGeneration+1];
        private double cpuMs;
        private readonly long startAnimationTicks, startSpriteUpdates;
        private long animationTicks, spriteUpdates;
        internal double ElapsedSeconds { get { return clock.Elapsed.TotalSeconds; } }
        internal RuntimeSample(string state, long ticks, long updates) {
            initialState = state; startAnimationTicks = ticks; startSpriteUpdates = updates;
            for (int i=0;i<startCollections.Length;i++) startCollections[i] = GC.CollectionCount(i);
            try { process.Refresh(); startCpu = process.TotalProcessorTime; Capture(state,ticks,updates); }
            catch { process.Dispose(); throw; }
        }
        internal void Capture(string state, long ticks, long updates) {
            animationTicks = ticks - startAnimationTicks; spriteUpdates = updates - startSpriteUpdates;
            process.Refresh();
            long ws = process.WorkingSet64, pv = process.PrivateMemorySize64;
            cpuMs = (process.TotalProcessorTime - startCpu).TotalMilliseconds;
            long managed = GC.GetTotalMemory(false);
            if (samples == 0) { wsFirst = ws; privateFirst = pv; managedFirst = managed; }
            wsLast = ws; privateLast = pv; managedLast = managed;
            wsTotal += ws; privateTotal += pv;
            for (int i=0;i<collections.Length;i++) collections[i] = GC.CollectionCount(i)-startCollections[i];
            wsMin = Math.Min(wsMin, ws); wsMax = Math.Max(wsMax, ws);
            privateMin = Math.Min(privateMin, pv); privateMax = Math.Max(privateMax, pv);
            mixed |= state != initialState;
            samples++;
        }
        internal static double CpuPercent(double cpu, double wall, int cores) {
            return wall > 0 && cores > 0 ? 100 * Math.Max(0, cpu) / wall / cores : 0;
        }
        private static string Number(double n) { return n.ToString("F3", CultureInfo.InvariantCulture); }
        internal string Report() {
            double seconds = ElapsedSeconds;
            return String.Join(Environment.NewLine, new[] {
                "version=" + VersionInfo.Label,
                "scope=running desktop process; sampling overhead included",
                "duration_seconds=" + Number(seconds),
                "samples=" + samples.ToString(CultureInfo.InvariantCulture),
                "initial_state=" + initialState,
                "sampled_state_changed=" + mixed.ToString(),
                "logical_processors=" + processors.ToString(CultureInfo.InvariantCulture),
                "cpu_total_ms=" + Number(cpuMs),
                "cpu_percent_all_logical_processors=" + Number(CpuPercent(cpuMs,seconds*1000,processors)),
                "animation_ticks=" + animationTicks.ToString(CultureInfo.InvariantCulture),
                "sprite_updates=" + spriteUpdates.ToString(CultureInfo.InvariantCulture),
                "animation_ticks_per_second=" + Number(seconds > 0 ? animationTicks/seconds : 0),
                "sprite_updates_per_second=" + Number(seconds > 0 ? spriteUpdates/seconds : 0),
                "working_set_first_mib=" + Number(wsFirst/1048576.0),
                "working_set_last_mib=" + Number(wsLast/1048576.0),
                "working_set_mean_mib=" + Number(wsTotal/Math.Max(1,samples)/1048576.0),
                "private_first_mib=" + Number(privateFirst/1048576.0),
                "private_last_mib=" + Number(privateLast/1048576.0),
                "private_mean_mib=" + Number(privateTotal/Math.Max(1,samples)/1048576.0),
                "managed_first_mib=" + Number(managedFirst/1048576.0),
                "managed_last_mib=" + Number(managedLast/1048576.0),
                "gc_collections_by_generation=" + String.Join(",", Array.ConvertAll(collections, n => n.ToString(CultureInfo.InvariantCulture))),
                "working_set_min_mib=" + Number(wsMin/1048576.0),
                "working_set_max_mib=" + Number(wsMax/1048576.0),
                "private_min_mib=" + Number(privateMin/1048576.0),
                "private_max_mib=" + Number(privateMax/1048576.0)
            });
        }
        public void Dispose() { process.Dispose(); }
        internal static bool SelfTest() {
            return Math.Abs(CpuPercent(1000,2000,4)-12.5) < .0001 &&
                CpuPercent(0,2000,4) == 0 && CpuPercent(1000,0,4) == 0 &&
                CpuPercent(-1,2000,4) == 0;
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
