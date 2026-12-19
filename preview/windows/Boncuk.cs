using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Reflection;
using System.Threading;
using System.Security.Principal;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Documents;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using Forms = System.Windows.Forms;
using Drawing = System.Drawing;

namespace Boncuk {
    internal static class AboutView {
        internal const string GitHubUrl = "https://github.com/mkaand/boncuk";
        internal const string Story = "I created this application inspired by my British Shorthair boy, Boncuk, who was born on January 3, 2024.\n\n" +
            "Boncuk is a very special part of my family, bringing love and joy into my life. Every day I spend with him means so much to me.\n\n" +
            "With this little application, I wanted to bring Boncuk onto my screen and share some of the happiness he brings me. I hope he brings a smile to your face, too.\n\n" +
            "I’m so glad you’re in my life, Boncuk. ❤️";

        internal static StackPanel Build(Action<string> openLink, out Hyperlink link) {
            var panel = new StackPanel { Margin = new Thickness(18) };
            using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("Boncuk.Photo")) {
                if (stream == null) throw new InvalidDataException("Missing Boncuk photograph");
                var image = new JpegBitmapDecoder(stream, BitmapCreateOptions.PreservePixelFormat, BitmapCacheOption.OnLoad).Frames[0];
                image.Freeze();
                panel.Children.Add(new Image { Source = image, Height = 180, Stretch = Stretch.Uniform });
            }
            panel.Children.Add(new TextBlock { Text = "Boncuk v" + VersionInfo.Label + "\nA little purr in every pixel.", Margin = new Thickness(0, 12, 0, 0), TextAlignment = TextAlignment.Center, TextWrapping = TextWrapping.Wrap });
            panel.Children.Add(new TextBlock { Text = Story, Margin = new Thickness(0, 16, 0, 0), TextAlignment = TextAlignment.Center, TextWrapping = TextWrapping.Wrap });
            panel.Children.Add(new TextBlock { Text = "Developed with ChatGPT, directed by mkaand.\nFork of DeskLoaf by freakme83.\nMIT source code.", Margin = new Thickness(0, 16, 0, 0), TextAlignment = TextAlignment.Center, TextWrapping = TextWrapping.Wrap });
            link = new Hyperlink(new Run(GitHubUrl)) { NavigateUri = new Uri(GitHubUrl) };
            link.Click += delegate(object sender, RoutedEventArgs e) { openLink(GitHubUrl); e.Handled = true; };
            var linkText = new TextBlock { TextAlignment = TextAlignment.Center, Margin = new Thickness(0, 8, 0, 0) };
            linkText.Inlines.Add(link); panel.Children.Add(linkText);
            return panel;
        }

        internal static bool SelfTest() {
            string opened = null; Hyperlink link;
            var panel = Build(url => opened = url, out link);
            link.RaiseEvent(new RoutedEventArgs(Hyperlink.ClickEvent));
            return panel.Children.Count == 5 && panel.Children[0] is Image &&
                ((TextBlock)panel.Children[2]).Text == Story && link.NavigateUri.AbsoluteUri == GitHubUrl && opened == GitHubUrl;
        }
    }
    internal static class LegacyCustomCleanup {
        internal static void Run() {
            string parent = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Boncuk");
            try {
                RemoveFrom(parent);
            } catch (IOException ex) {
                MessageBox.Show("Boncuk could not remove its old custom cat data: " + ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Warning);
            } catch (UnauthorizedAccessException ex) {
                MessageBox.Show("Boncuk could not remove its old custom cat data: " + ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }
        private static void RemoveFrom(string parent) {
            string root = Path.Combine(parent, "characters");
            if (!Directory.Exists(root)) return;
            if ((File.GetAttributes(parent) & FileAttributes.ReparsePoint) != 0 ||
                (File.GetAttributes(root) & FileAttributes.ReparsePoint) != 0)
                throw new IOException("The old character folder is a link.");
            foreach (string file in Directory.GetFiles(root)) {
                string name = Path.GetFileName(file);
                bool zip = name.Length == 68 && name.EndsWith(".zip", StringComparison.Ordinal) &&
                    name.Substring(0, 64).All(c => (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'));
                if ((zip || name == "selected.txt") && (File.GetAttributes(file) & FileAttributes.ReparsePoint) == 0)
                    File.Delete(file);
            }
            if (!Directory.EnumerateFileSystemEntries(root).Any()) Directory.Delete(root);
        }
        internal static bool SelfTest() {
            string parent = Path.Combine(Path.GetTempPath(), "Boncuk-cleanup-test-" + Guid.NewGuid().ToString("N"));
            string root = Path.Combine(parent, "characters");
            try {
                Directory.CreateDirectory(root);
                string zip = Path.Combine(root, new string('a', 64) + ".zip");
                string selection = Path.Combine(root, "selected.txt"), keep = Path.Combine(root, "keep.txt");
                File.WriteAllText(zip, "fixture"); File.WriteAllText(selection, "fixture"); File.WriteAllText(keep, "keep");
                RemoveFrom(parent); RemoveFrom(parent);
                return !File.Exists(zip) && !File.Exists(selection) && File.ReadAllText(keep) == "keep";
            } finally { if (Directory.Exists(parent)) Directory.Delete(parent, true); }
        }
    }
    internal static class Program {
        [STAThread]
        private static int Main(string[] args) {
            try {
                if (args.Length == 2 && args[0] == "--export-icon") {
                    using (var icon = PawIcon.Create())
                    using (var stream = File.Create(args[1])) icon.Save(stream);
                    return 0;
                }
                if (args.Length == 2 && args[0] == "--benchmark") return Benchmark.Run(Path.GetFullPath(args[1]));
                if (args.Length == 1 && args[0] == "--self-test-about") return AboutView.SelfTest() ? 0 : 1;
                bool diagnostic = args.Contains("--validate") || args.Contains("--self-test");
                string fixtureRoot = null;
                if (args.Length == 3 && diagnostic && args[1] == "--fixture-dir") fixtureRoot = Path.GetFullPath(args[2]);
                else if (args.Length != 0 && !(args.Length == 1 && diagnostic)) return 1;
                if (fixtureRoot != null && Assembly.GetExecutingAssembly().GetManifestResourceNames().Any(n => n.StartsWith("Boncuk.Sprite.", StringComparison.Ordinal))) return 1;
                if (diagnostic) return Validate(fixtureRoot, args.Contains("--self-test"));
                string sid;
                using (var identity = WindowsIdentity.GetCurrent()) sid = identity.User.Value;
                bool created;
                using (var instance = new Mutex(true, @"Local\Boncuk.Desktop." + sid, out created)) {
                    if (!created) {
                        MessageBox.Show("Boncuk is already running. Look for the paw icon in the system tray.", "Boncuk", MessageBoxButton.OK, MessageBoxImage.Information);
                        return 0;
                    }
                    try {
                        LegacyCustomCleanup.Run();
                        BitmapSource[] frames = LoadFrames("frames", "", WalkCadence.FrameCount);
                        var rest = new RestFrames("rest");
                        Application app = new Application();
                        app.ShutdownMode = ShutdownMode.OnMainWindowClose;
                        return app.Run(new PetWindow(frames, rest));
                    } finally { instance.ReleaseMutex(); }
                }
            } catch (Exception ex) {
                if (!args.Contains("--validate") && !args.Contains("--self-test") && !args.Contains("--self-test-about") && !args.Contains("--export-icon") && !args.Contains("--benchmark")) MessageBox.Show(ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Error);
                return 1;
            }
        }

        private static int Validate(string fixtureRoot, bool selfTest) {
                BitmapSource[] frames = LoadFrames("frames", "", WalkCadence.FrameCount, fixtureRoot);
                var rest = new RestFrames("rest", fixtureRoot);
                // Touch both sets so compiler warnings remain errors.
                if (frames.Length != WalkCadence.FrameCount || rest.Get(PetState.Seated, 0) == null ||
                    frames.Any(frame => !frame.IsFrozen || frame.Format != PixelFormats.Pbgra32)) return 1;
                if (!selfTest) return 0;
                {
                    using (var icon = PawIcon.Create()) {
                        if (icon.Width != 32 || icon.Height != 32) return 1;
                    }
                    if (!LegacyCustomCleanup.SelfTest() || WalkCadence.FrameCount != 24 || WalkCadence.Duration(0) != 30 ||
                        WalkCadence.Duration(23) != 30 || WalkCadence.CycleMs != 720 ||
                        Math.Abs(WalkCadence.DistancePerFrame - 2.0) > 0.001 || !Behavior.SelfTest() || !Behavior.TimingSelfTest() || !SpritePixels.SelfTest() || !Transition.SelfTest() || !WalkClock.SelfTest() || !Fullscreen.SelfTest() || !RuntimeSample.SelfTest() || !Preferences.SelfTest() || !AmbientSaver.SelfTest() || !InstanceSelfTest() || !DisplayGeometry.SelfTest() || !Startup.SelfTest() || !PoseMotion.SelfTest() || !rest.VerifyMotion(fixtureRoot == null)) return 1;
                    return 0;
                }
        }

        private static bool InstanceSelfTest() {
            string name = @"Local\Boncuk.Test." + Guid.NewGuid().ToString("N");
            bool first, second;
            using (var owner = new Mutex(true, name, out first)) {
                if (!first) return false;
                try {
                    using (var other = new Mutex(true, name, out second)) {
                        if (second) { other.ReleaseMutex(); return false; }
                    }
                } finally { owner.ReleaseMutex(); }
            }
            using (var reopened = new Mutex(true, name, out first)) {
                if (!first) return false;
                reopened.ReleaseMutex();
            }
            return true;
        }

        internal static BitmapSource[] LoadFrames(string path, string prefix, int count, string fixtureRoot = null) {
            var frames = new BitmapSource[count];
            bool correctWalk = fixtureRoot == null && path == "frames" && prefix == "" && count == WalkCadence.FrameCount;
            byte[] buffer = new byte[240*176*4];
            for (int i = 0; i < frames.Length; i++) {
                string name = prefix + i.ToString("D2") + ".png";
                string file = path + "/" + name;
                using (var stream = fixtureRoot == null ?
                    Assembly.GetExecutingAssembly().GetManifestResourceStream("Boncuk.Sprite." + file) :
                    File.OpenRead(Path.Combine(fixtureRoot, path, name))) {
                    if (stream == null) throw new InvalidDataException("Missing embedded sprite: " + file);
                    var decoder = new PngBitmapDecoder(stream, BitmapCreateOptions.PreservePixelFormat, BitmapCacheOption.OnLoad);
                    var bitmap = decoder.Frames[0];
                    if (bitmap.PixelWidth != 240 || bitmap.PixelHeight != 176)
                        throw new InvalidDataException("Unexpected sprite dimensions: " + file);
                    bitmap.Freeze();
                    frames[i] = correctWalk ? bitmap : SpritePixels.Flatten(bitmap,buffer);
                }
            }
            if (correctWalk) WalkContour.Apply(frames);
            return frames;
        }
    }

    // Materialize a compact, frozen, premultiplied raster. Do not retain a
    // PNG decoder or conversion graph behind each frequently displayed image.
    internal static class SpritePixels {
        internal static BitmapSource Flatten(BitmapSource source, byte[] buffer) {
            BitmapSource converted = source.Format == PixelFormats.Pbgra32 ? source :
                new FormatConvertedBitmap(source, PixelFormats.Pbgra32, null, 0);
            int stride = source.PixelWidth * 4;
            if (buffer.Length < stride * source.PixelHeight) throw new ArgumentException("Pixel buffer too small");
            converted.CopyPixels(buffer, stride, 0);
            var result = BitmapSource.Create(source.PixelWidth, source.PixelHeight, source.DpiX, source.DpiY,
                PixelFormats.Pbgra32, null, buffer, stride);
            result.Freeze();
            return result;
        }
        internal static bool SelfTest() {
            var source = BitmapSource.Create(2,1,96,96,PixelFormats.Bgra32,null,
                new byte[] { 200,100,50,128, 1,2,3,0 },8);
            var expected = new FormatConvertedBitmap(source,PixelFormats.Pbgra32,null,0);
            byte[] reference = new byte[8], scratch = new byte[8], actual = new byte[8];
            expected.CopyPixels(reference,8,0);
            var result = Flatten(source,scratch);
            Array.Clear(scratch,0,scratch.Length);
            result.CopyPixels(actual,8,0);
            return result.IsFrozen && result.Format == PixelFormats.Pbgra32 && reference.SequenceEqual(actual);
        }
    }

    // The accepted source PNGs remain intact. A small, reviewed, shared
    // per-frame mask removes only the protruding contour pixels on load.
    internal static class WalkContour {
        private static bool SeamRegion(int x, int y) {
            return (x>=65 && x<=125 && y>=122 && y<=151) ||
                (x>=145 && x<=201 && y>=110 && y<=151) ||
                (x>=30 && x<=50 && y>=100 && y<=130);
        }
        private static int SoftenSeamColors(byte[] pixels) {
            const int w=240, h=176;
            var source = (byte[])pixels.Clone();
            var inner = new bool[w*h];
            int changed=0;
            for (int y=1;y<h-1;y++) for (int x=1;x<w-1;x++) {
                bool opaque = true;
                for (int dy=-1;dy<=1;dy++) for (int dx=-1;dx<=1;dx++)
                    if (source[((y+dy)*w+x+dx)*4+3] != 255) opaque=false;
                inner[y*w+x]=opaque;
            }
            for (int y=100;y<=151;y++) for (int x=30;x<=201;x++) {
                if (!SeamRegion(x,y)) continue;
                int index=y*w+x, pos=index*4;
                if (source[pos+3]!=255 || source[pos+2]>=145 || inner[index]) continue;
                int best=-1, bestDistance=17;
                for (int dy=-4;dy<=4;dy++) for (int dx=-4;dx<=4;dx++) {
                    int distance=dx*dx+dy*dy, donor=(y+dy)*w+x+dx;
                    if (distance<=0 || distance>=bestDistance || !inner[donor] ||
                        source[donor*4+2]<Math.Max(150,source[pos+2]+20)) continue;
                    best=donor*4; bestDistance=distance;
                }
                if (best>=0) {
                    for (int k=0;k<3;k++) pixels[pos+k]=(byte)((source[pos+k]+2*source[best+k]+1)/3);
                    changed++;
                }
            }
            return changed;
        }
        internal static void Apply(BitmapSource[] frames) {
            using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("Boncuk.WalkContourMask")) {
                if (stream == null) throw new InvalidDataException("Missing walk contour mask");
                using (var reader = new StreamReader(stream)) {
                    int total = 0, retinted = 0;
                    byte[] pixels = new byte[240*176*4];
                    byte[] premultiplied = new byte[pixels.Length];
                    for (int i = 0; i < frames.Length; i++) {
                        string line = reader.ReadLine();
                        if (String.IsNullOrEmpty(line)) throw new InvalidDataException("Missing walk contour row");
                        byte[] mask = Convert.FromBase64String(line);
                        if (mask.Length == 0 || mask.Length % 2 != 0 || mask.Length > 80)
                            throw new InvalidDataException("Invalid walk contour row");
                        var original = frames[i];
                        var converted = new FormatConvertedBitmap(original, PixelFormats.Bgra32, null, 0);
                        converted.CopyPixels(pixels,240*4,0);
                        int previous = -1;
                        for (int j = 0; j < mask.Length; j += 2) {
                            int index = mask[j] + (mask[j+1]<<8);
                            int x = index % 240, y = index / 240;
                            bool allowed = (x>=65 && x<=125 && y>=122 && y<=151) ||
                                (x>=145 && x<=201 && y>=110 && y<=151) ||
                                (x>=30 && x<=50 && y>=100 && y<=130);
                            if (!allowed || index <= previous || pixels[index*4+3] == 0)
                                throw new InvalidDataException("Invalid contour pixel");
                            previous = index;
                            Array.Clear(pixels,index*4,4);
                            total++;
                        }
                        retinted += SoftenSeamColors(pixels);
                        var bitmap = BitmapSource.Create(240,176,original.DpiX,original.DpiY,
                            PixelFormats.Bgra32,null,pixels,240*4);
                        bitmap.Freeze(); frames[i] = SpritePixels.Flatten(bitmap,premultiplied);
                    }
                    if (reader.ReadLine() != null || total != 707 || retinted != 1559) throw new InvalidDataException("Unexpected walk contour inventory");
                }
            }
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

    // One premultiplied raster is drawn at a time. Unlike stacking two
    // translucent images, matching opaque pixels remain opaque.
    internal sealed class Transition {
        internal const double DurationMs = 180.0;
        internal const double WalkSeatMs = 300.0;
        private readonly BitmapSource from, to;
        private readonly byte[] a, b, scratch;
        private readonly int count;
        private readonly double duration;
        private double elapsed;
        private int lastIndex = -1;
        private BitmapSource current;
        internal bool Complete { get { return elapsed >= duration; } }
        internal double NextFrameMs { get { return Math.Max(1, Math.Min(duration - elapsed, 30 - elapsed % 30)); } }
        internal BitmapSource Current {
            get {
                int index = Math.Min(count - 1, (int)(elapsed / 30.0));
                if (index == lastIndex) return current;
                if (index == 0) current = from;
                else if (index == count - 1) current = to;
                else {
                    double w = Opacity((double)index / (count - 1));
                    for (int j = 0; j < scratch.Length; j++)
                        scratch[j] = (byte)Math.Round(a[j] + (b[j] - a[j]) * w);
                    current = BitmapSource.Create(from.PixelWidth, from.PixelHeight, from.DpiX, from.DpiY,
                        PixelFormats.Pbgra32, null, scratch, from.PixelWidth * 4);
                    current.Freeze();
                }
                lastIndex = index;
                return current;
            }
        }
        internal static double Opacity(double t) {
            t = Math.Max(0, Math.Min(1, t));
            return t * t * (3 - 2 * t);
        }
        internal static double Duration(PetState from, PetState to) {
            return (from == PetState.Walk && to == PetState.Seated) ||
                (from == PetState.Seated && to == PetState.Walk) ? WalkSeatMs : DurationMs;
        }
        private static byte[] Pixels(BitmapSource source) {
            BitmapSource b = source.Format == PixelFormats.Pbgra32 ? source :
                new FormatConvertedBitmap(source, PixelFormats.Pbgra32, null, 0);
            byte[] pixels = new byte[b.PixelWidth * b.PixelHeight * 4];
            b.CopyPixels(pixels, b.PixelWidth * 4, 0);
            return pixels;
        }
        internal Transition(BitmapSource from, BitmapSource to, double ms) {
            if (from.PixelWidth != to.PixelWidth || from.PixelHeight != to.PixelHeight ||
                (ms != DurationMs && ms != WalkSeatMs)) throw new ArgumentException("Invalid transition");
            duration = ms;
            this.from = from; this.to = to;
            count = (int)(ms / 30) + 1;
            a = Pixels(from); b = Pixels(to); scratch = new byte[a.Length];
        }
        internal void Advance(double dt) { elapsed = Math.Min(duration, elapsed + dt); }
        internal static bool SelfTest() {
            if (Opacity(-1) != 0 || Opacity(2) != 1 || Opacity(.5) != .5 ||
                Duration(PetState.Walk, PetState.Seated) != 300 ||
                Duration(PetState.Seated, PetState.Walk) != 300 ||
                Duration(PetState.Loaf, PetState.Sleep) != 180) return false;
            for (int i = 1; i <= 100; i++) if (Opacity(i/100.0) < Opacity((i-1)/100.0)) return false;
            var a = BitmapSource.Create(1, 1, 96, 96, PixelFormats.Pbgra32, null, new byte[] {10,20,30,255}, 4);
            var b = BitmapSource.Create(1, 1, 96, 96, PixelFormats.Pbgra32, null, new byte[] {30,40,50,255}, 4);
            a.Freeze(); b.Freeze();
            var clip = new Transition(a, b, 180);
            if (!Object.ReferenceEquals(clip.Current, a) || clip.Complete) return false;
            clip.Advance(90);
            BitmapSource midpoint = clip.Current;
            byte[] mid = Pixels(midpoint);
            if (!Object.ReferenceEquals(midpoint, clip.Current)) return false;
            if (mid[0] != 20 || mid[1] != 30 || mid[2] != 40 || mid[3] != 255) return false;
            var interrupted = new Transition(clip.Current, a, 180);
            if (!Object.ReferenceEquals(interrupted.Current, clip.Current)) return false;
            clip.Advance(30);
            if (Pixels(midpoint)[0] != 20) return false;
            clip.Advance(1000);
            return clip.Complete && Object.ReferenceEquals(clip.Current, b);
        }
    }

    // Split elapsed time at every frame boundary; stop precisely on a
    // completed walk cycle if the behavior selects a new state.
    internal sealed class WalkClock {
        internal int Index { get; private set; }
        private double carry;
        internal double NextFrameMs { get { return Math.Max(1, WalkCadence.Duration(Index) - carry); } }
        internal void Reset() { Index = 0; carry = 0; }
        internal bool Advance(double dt, Behavior behavior, Action step) {
            while (dt > 0) {
                double remaining = WalkCadence.Duration(Index) - carry;
                double slice = Math.Min(dt, remaining);
                dt -= slice; carry += slice;
                bool boundary = false;
                if (carry >= WalkCadence.Duration(Index)) {
                    carry = 0; Index = (Index + 1) % WalkCadence.FrameCount;
                    step(); boundary = Index == 0;
                }
                if (behavior.Advance(slice, boundary)) { Reset(); return true; }
            }
            return false;
        }
        internal static bool SelfTest() {
            var b = new Behavior(42); b.SetMode(PetMode.Demo);
            var phase = new WalkClock(); int steps = 0;
            if (phase.Advance(3590, b, () => steps++) || steps != 119 || phase.Index != 23) return false;
            if (!phase.Advance(100, b, () => steps++) || steps != 120 ||
                b.State != PetState.Seated || b.Elapsed != 0 || phase.Index != 0) return false;
            b.Select(PetState.Walk); steps = 0;
            if (phase.Advance(719, b, () => steps++) || steps != 23 ||
                phase.Advance(1, b, () => steps++) || steps != 24 || phase.Index != 0) return false;
            return b.Elapsed == 720;
        }
    }

    internal enum PetState { Walk, Seated, Loaf, Sleep, Stretch, Belly, Groom, Box }
    internal enum PetMode { Auto, Demo, Manual }

    // No platform or renderer dependency; seeded simulation exercises the
    // same state selection and phase-gated walk exits used by the window.
    internal sealed class Behavior {
        private static readonly PetState[] DemoOrder = {
            PetState.Walk, PetState.Seated, PetState.Loaf, PetState.Sleep,
            PetState.Stretch, PetState.Belly, PetState.Groom, PetState.Box
        };
        private readonly Random random;
        private double duration;
        private bool interaction;
        private PetState? lastNonseated;
        internal Activity ActivityLevel = Activity.Normal;
        internal bool IsInteracting { get { return interaction; } }
        internal PetState State { get; private set; }
        internal PetMode Mode { get; private set; }
        internal double Elapsed { get; private set; }

        internal Behavior(int seed) { random = new Random(seed); SetMode(PetMode.Auto); }
        private double Seconds(int min, int max) { return random.Next(min, max + 1) * 1000.0; }
        private void Enter(PetState state) {
            State = state; Elapsed = 0; interaction = false;
            if (Mode == PetMode.Auto && state != PetState.Seated) lastNonseated = state;
            if (Mode == PetMode.Manual) duration = double.PositiveInfinity;
            else if (Mode == PetMode.Demo) duration = state == PetState.Walk ? 3600 : 4500;
            else {
                switch (state) {
                    case PetState.Walk: duration = Seconds(5, 12); break;
                    case PetState.Seated: duration = Seconds(8, 18); break;
                    case PetState.Loaf: duration = Seconds(12, 30); break;
                    case PetState.Sleep: duration = Seconds(20, 60); break;
                    case PetState.Stretch: duration = Seconds(2, 3); break;
                    case PetState.Groom: duration = Seconds(5, 10); break;
                    case PetState.Box: duration = Seconds(15, 35); break;
                    default: duration = Seconds(4, 7); break;
                }
                duration *= Preferences.ActivityMultiplier(ActivityLevel, state);
                int cycle = state == PetState.Sleep ? 1800 : state == PetState.Belly ? 1500 : state == PetState.Groom ? 2200 : 0;
                if (cycle > 0) duration = Math.Ceiling(duration / cycle) * cycle;
            }
        }
        internal void SetMode(PetMode mode) { Mode = mode; lastNonseated = null; Enter(PetState.Walk); }
        internal void Select(PetState state) { Mode = PetMode.Manual; Enter(state); }
        // Interaction only interrupts autonomy; manual and demo are explicit overrides.
        internal bool ReactToPet() {
            if (Mode != PetMode.Auto) return false;
            Enter(PetState.Seated); interaction = true; duration = 2400;
            return true;
        }
        private static readonly PetState[] SeatedChoices = {PetState.Walk,PetState.Loaf,PetState.Sleep,PetState.Stretch,PetState.Belly,PetState.Groom,PetState.Box};
        private static readonly int[] SeatedWeights = {34,19,15,7,7,11,7};
        private PetState Next() {
            if (Mode == PetMode.Demo)
                return DemoOrder[(Array.IndexOf(DemoOrder, State) + 1) % DemoOrder.Length];
            if (State == PetState.Walk) return PetState.Seated;
            if (State == PetState.Sleep) return random.Next(100) < 60 ? PetState.Stretch : PetState.Seated;
            if (State == PetState.Stretch || State == PetState.Belly || State == PetState.Groom || State == PetState.Box) return PetState.Seated;
            if (State == PetState.Loaf) return random.Next(100) < 55 ? PetState.Sleep : PetState.Seated;
            int total = 0;
            for (int i=0;i<SeatedChoices.Length;i++)
                if (SeatedChoices[i] != lastNonseated) total += SeatedWeights[i];
            int n = random.Next(total);
            for (int i=0;i<SeatedChoices.Length;i++) {
                if (SeatedChoices[i] == lastNonseated) continue;
                if (n < SeatedWeights[i]) return SeatedChoices[i];
                n -= SeatedWeights[i];
            }
            throw new InvalidOperationException("Invalid seated weights");
        }
        internal bool Advance(double dt, bool walkCycleBoundary) {
            if (dt < 0 || double.IsNaN(dt) || double.IsInfinity(dt)) throw new ArgumentOutOfRangeException("dt");
            Elapsed += dt;
            if (Mode == PetMode.Manual || Elapsed < duration ||
                (State == PetState.Walk && !walkCycleBoundary)) return false;
            Enter(Next()); return true;
        }
        private static readonly int[] GroomEnds = {400,500,1050,1150,1650,1750,2100,2200};
        private int GroomIndex() {
            double phase = Elapsed % 2200;
            for (int i=0;i<GroomEnds.Length;i++) if (phase < GroomEnds[i]) return i;
            return 0;
        }
        internal double NextRestMs() {
            double next = 1000;
            if (interaction) {
                next = Elapsed < 350 ? 350-Elapsed : Elapsed < 1200 ? 1200-Elapsed :
                    Elapsed < 1400 ? 1400-Elapsed : 2400-Elapsed;
            } else if (State == PetState.Seated || State == PetState.Loaf || State == PetState.Box) {
                double phase = Elapsed % 5000;
                next = (phase < 4800 ? 4800 : 5000) - phase;
            } else if (State == PetState.Sleep) next = 225 - Elapsed % 225;
            else if (State == PetState.Stretch && Elapsed < PoseMotion.Count * PoseMotion.StretchFrameMs) next = PoseMotion.StretchFrameMs - Elapsed % PoseMotion.StretchFrameMs;
            else if (State == PetState.Belly) next = PoseMotion.BellyFrameMs - Elapsed % PoseMotion.BellyFrameMs;
            else if (State == PetState.Groom) {
                double phase = Elapsed % 2200;
                next = GroomEnds[GroomIndex()] - phase;
            }
            if (Mode != PetMode.Manual) next = Math.Min(next, duration - Elapsed);
            return Math.Max(1, Math.Min(1000, next));
        }
        internal static bool TimingSelfTest() {
            var b = new Behavior(42);
            b.Select(PetState.Sleep);
            if (b.NextRestMs() != 225) return false;
            b.Advance(224,false);
            if (b.NextRestMs() != 1 || b.RestIndex() != 0) return false;
            b.Advance(1,false);
            if (b.NextRestMs() != 225 || b.RestIndex() != 1) return false;
            b.Advance(225,false);
            if (b.RestIndex() != 2) return false;
            b.Select(PetState.Seated); b.Advance(4750,false);
            if (b.NextRestMs() != 50) return false;
            b.Advance(50,false);
            if (b.NextRestMs() != 200 || b.RestIndex() != 1) return false;
            b.Select(PetState.Belly);
            if (b.NextRestMs() != PoseMotion.BellyFrameMs) return false;
            b.Advance(75,false);
            if (b.RestIndex() != 1 || b.NextRestMs() != 75) return false;
            b.Select(PetState.Stretch);
            if (b.NextRestMs() != PoseMotion.StretchFrameMs) return false;
            b.Advance(90,false);
            if (b.RestIndex() != 1 || b.NextRestMs() != 90) return false;
            b.Advance(1710,false);
            return b.NextRestMs() == 1000 && b.RestIndex() == 0;
        }
        internal int RestIndex() {
            if (interaction) return Elapsed < 350 || (Elapsed >= 1200 && Elapsed < 1400) ? 1 : 0;
            if (State == PetState.Seated || State == PetState.Loaf) return Elapsed % 5000 >= 4800 ? 1 : 0;
            if (State == PetState.Sleep) return (int)(Elapsed / 225) % 8;
            if (State == PetState.Stretch || State == PetState.Belly) return PoseMotion.Index(State, Elapsed);
            if (State == PetState.Groom) {
                return GroomIndex();
            }
            if (State == PetState.Box) return Elapsed % 5000 >= 4800 ? 1 : 0;
            return 0;
        }
        internal static bool SelfTest() {
            var a = new Behavior(42);
            var b = new Behavior(42);
            var seen = new System.Collections.Generic.HashSet<PetState>();
            for (int i = 0; i < 10000; i++) {
                bool x = a.Advance(720, true), y = b.Advance(720, true);
                if (x != y || a.State != b.State || a.Elapsed != b.Elapsed) return false;
                seen.Add(a.State);
                int max = a.State == PetState.Sleep ? 7 : a.State == PetState.Groom ? 7 : (a.State == PetState.Stretch || a.State == PetState.Belly ? PoseMotion.Count - 1 : 1);
                if (a.RestIndex() < 0 || a.RestIndex() > max) return false;
            }
            if (seen.Count != DemoOrder.Length) return false;
            a.SetMode(PetMode.Auto);
            a.Advance(100000,true);
            if (a.State != PetState.Seated || a.Next() == PetState.Walk) return false;
            foreach (PetState state in new[]{PetState.Sleep,PetState.Belly,PetState.Groom}) {
                a.Enter(state);
                int cycle = state == PetState.Sleep ? 1800 : state == PetState.Belly ? 1500 : 2200;
                if (a.duration % cycle != 0 || a.Advance(a.duration-1,true) || !a.Advance(1,true)) return false;
            }
            a.SetMode(PetMode.Demo);
            if (a.Advance(4000, false) || !a.Advance(1, true) || a.State != PetState.Seated) return false;
            for (int i = 1; i < DemoOrder.Length; i++) {
                if (a.State != DemoOrder[i] || !a.Advance(4500, true)) return false;
            }
            if (a.State != PetState.Walk) return false;
            a.Select(PetState.Stretch);
            if (a.Advance(900, true) || a.RestIndex() != 10) return false;
            if (a.Advance(900, true) || a.RestIndex() != 0) return false;
            a.Select(PetState.Belly);
            if (a.Advance(750, true) || a.RestIndex() != 10) return false;
            a.Select(PetState.Groom);
            int[] groomDurations = {400,100,550,100,500,100,350,100};
            for (int i=0;i<8;i++) {
                if (a.RestIndex() != i || a.NextRestMs() != groomDurations[i]) return false;
                if (a.Advance(groomDurations[i]-1,true) || a.RestIndex() != i || a.NextRestMs() != 1) return false;
                if (a.Advance(1,true) || a.RestIndex() != (i+1)%8) return false;
            }
            a.Select(PetState.Box);
            if (a.Advance(4850, true) || a.RestIndex() != 1 || a.Advance(150, true) || a.RestIndex() != 0) return false;
            a.Select(PetState.Sleep);
            if (a.Advance(100000, true) || a.State != PetState.Sleep) return false;
            a.Select(PetState.Seated);
            a.Advance(4850, true);
            if (a.RestIndex() != 1) return false;
            a.Advance(150, true);
            if (a.RestIndex() != 0 || a.ReactToPet()) return false;
            a.SetMode(PetMode.Demo);
            if (a.ReactToPet()) return false;
            a.SetMode(PetMode.Auto);
            if (!a.ReactToPet() || !a.IsInteracting || a.State != PetState.Seated || a.RestIndex() != 1) return false;
            if (a.Advance(500, false) || a.RestIndex() != 0) return false;
            if (a.Advance(750, false) || a.RestIndex() != 1) return false;
            if (!a.Advance(1150, false) || a.IsInteracting || a.Mode != PetMode.Auto) return false;
            return true;
        }
    }

    internal sealed class RestFrames {
        private readonly BitmapSource[] seated, loaf, sleep, groom, box;
        private readonly BitmapSource stretchBase, bellyBase;
        private BitmapSource[] motion;
        private PetState motionState;
        internal RestFrames(string path, string fixtureRoot = null) {
            seated = Program.LoadFrames(path, "seated-", 2, fixtureRoot);
            loaf = Program.LoadFrames(path, "loaf-", 2, fixtureRoot);
            sleep = PoseMotion.InterleaveMidpoints(Program.LoadFrames(path, "sleep-", 4, fixtureRoot));
            stretchBase = Program.LoadFrames(path, "stretch-", 1, fixtureRoot)[0];
            bellyBase = Program.LoadFrames(path, "belly-", 1, fixtureRoot)[0];
            groom = PoseMotion.InterleaveMidpoints(Program.LoadFrames(path, "groom-", 4, fixtureRoot));
            box = Program.LoadFrames(path, "box-", 2, fixtureRoot);
        }
        private BitmapSource[] Motion(PetState state) {
            if (motion == null || motionState != state) {
                motion = PoseMotion.Build(state == PetState.Stretch ? stretchBase : bellyBase, state);
                motionState = state;
            }
            return motion;
        }
        internal bool VerifyMotion(bool requireMotion) {
            bool ok = sleep.Length == 8 && PoseMotion.VerifyMidpoints(sleep) && PoseMotion.VerifyMidpoints(groom) && PoseMotion.Verify(Motion(PetState.Stretch), requireMotion) &&
                PoseMotion.Verify(Motion(PetState.Belly), requireMotion);
            motion = null;
            return ok;
        }
        internal BitmapSource Get(PetState state, int index) {
            switch (state) {
                case PetState.Seated: return seated[index];
                case PetState.Loaf: return loaf[index];
                case PetState.Sleep: return sleep[index];
                case PetState.Stretch: return Motion(state)[index];
                case PetState.Belly: return Motion(state)[index];
                case PetState.Groom: return groom[index];
                case PetState.Box: return box[index];
                default: throw new InvalidOperationException("Walking uses separate frames.");
            }
        }
    }

    internal static class DisplayGeometry {
        internal static Rect ToDip(Drawing.Rectangle area, double sx, double sy) {
            if (sx <= 0 || sy <= 0 || Double.IsNaN(sx) || Double.IsNaN(sy) || Double.IsInfinity(sx) || Double.IsInfinity(sy))
                throw new ArgumentOutOfRangeException("scale");
            return new Rect(area.X / sx, area.Y / sy, area.Width / sx, area.Height / sy);
        }
        internal static bool SelfTest() {
            Rect a = ToDip(new Drawing.Rectangle(-1920, -40, 1920, 1040), 1.25, 1.25);
            return a.Left == -1536 && a.Top == -32 && a.Width == 1536 && a.Bottom == 800;
        }
    }

    internal sealed class PetWindow : Window {
        private readonly BitmapSource[] frames;
        private readonly RestFrames rest;
        private readonly Behavior behavior = new Behavior(Environment.TickCount);
        private readonly Image sprite;
        private PetState displayedState = PetState.Walk;
        private Transition transition;
        private readonly WalkClock walk = new WalkClock();
        private readonly Action walkStep;
        private readonly ScaleTransform facing = new ScaleTransform(1, 1);
        private readonly DispatcherTimer timer, fullscreenTimer, sampleTimer, areaTimer;
#if STORE_BUILD
        private DispatcherTimer licenseTimer;
        private StoreLicense storeLicense;
        private bool licenseBlocked, licenseCheckRunning, purchaseDialogOpen, licensePromptShown;
#endif
        private readonly AmbientSaver saver;
        private long animationTicks, spriteUpdates;
        private RuntimeSample sample;
        private string lastReport;
        private readonly Forms.ToolStripMenuItem measureItem, cancelMeasureItem, reportItem;
        private readonly Stopwatch clock = new Stopwatch();
        private readonly Forms.NotifyIcon tray;
        private readonly Drawing.Icon pawIcon;
        private readonly Forms.ContextMenuStrip menu;
        private readonly Forms.ToolStripMenuItem pauseItem;
        private readonly Forms.ToolStripMenuItem autoItem, demoItem;
        private bool paused, hidden, autoHidden, pointerDown, dragging, settingsOpen;
        private Preferences preferences = Preferences.Load(Preferences.DefaultPath);
        private Point pointerOrigin;
        private double dragOrigin;
        private Forms.ToolStripMenuItem hideItem;
        private int direction = 1;
        private Rect stepArea;
        private double stepLeft;
        private Rect cachedArea;
        private readonly Stopwatch displayClock = new Stopwatch();

        internal PetWindow(BitmapSource[] images, RestFrames resting) {
            frames = images; rest = resting; walkStep = StepWalk;
            Title = "Boncuk Preview";
            WindowStyle = WindowStyle.None;
            ResizeMode = ResizeMode.NoResize;
            AllowsTransparency = true;
            Background = Brushes.Transparent;
            Topmost = true;
            ShowInTaskbar = false;
            ShowActivated = false;
            WindowStartupLocation = WindowStartupLocation.Manual;
            Width = 180 * preferences.Scale; Height = 132 * preferences.Scale;
            Topmost = preferences.AlwaysOnTop; behavior.ActivityLevel = preferences.ActivityLevel;
            behavior.SetMode(PetMode.Auto);
            sprite = new Image { Source = frames[0], Stretch = Stretch.Fill,
                RenderTransformOrigin = new Point(.5, .5), RenderTransform = facing };
            RenderOptions.SetBitmapScalingMode(sprite, BitmapScalingMode.NearestNeighbor);
            Content = sprite;
            Rect area = CurrentArea();
            Left = area.Left;
            Top = area.Bottom - Height;
            menu = new Forms.ContextMenuStrip();
            pauseItem = new Forms.ToolStripMenuItem("Pause");
            pauseItem.Click += delegate { Dispatcher.BeginInvoke(new Action(TogglePause)); };
            menu.Items.Add(pauseItem);
            autoItem = new Forms.ToolStripMenuItem("Autonomous") { Checked = true };
            demoItem = new Forms.ToolStripMenuItem("Demo Mode");
            autoItem.Click += delegate { Dispatcher.BeginInvoke(new Action(() => ChangeMode(PetMode.Auto))); };
            demoItem.Click += delegate { Dispatcher.BeginInvoke(new Action(() => ChangeMode(PetMode.Demo))); };
            menu.Items.Add(autoItem); menu.Items.Add(demoItem);
            var poses = new Forms.ToolStripMenuItem("Animation");
            foreach (PetState state in Enum.GetValues(typeof(PetState))) {
                PetState selected = state;
                poses.DropDownItems.Add(state.ToString(), null, delegate {
                    Dispatcher.BeginInvoke(new Action(() => SelectPose(selected)));
                });
            }
            menu.Items.Add(poses);
            hideItem = new Forms.ToolStripMenuItem("Hide Boncuk");
            hideItem.Click += delegate { Dispatcher.BeginInvoke(new Action(ToggleHidden)); };
            menu.Items.Add(hideItem);
            menu.Items.Add("Settings...", null, delegate { Dispatcher.BeginInvoke(new Action(OpenSettings)); });
            var saverMenu = new Forms.ToolStripMenuItem("Screen Saver Mode");
            saverMenu.DropDownItems.Add("Preview now", null, delegate {
                Dispatcher.BeginInvoke(new Action(() => saver.Preview()));
            });
            menu.Items.Add(saverMenu);
            var startup = new Forms.ToolStripMenuItem("Start with Windows");
            var enableStartup = new Forms.ToolStripMenuItem("Enable for this copy");
            var disableStartup = new Forms.ToolStripMenuItem("Disable");
            startup.DropDownItems.Add(enableStartup);
            startup.DropDownItems.Add(disableStartup);
            startup.DropDownOpening += delegate {
#if STORE_BUILD
                enableStartup.Text = "Enable";
                enableStartup.Enabled = true;
                disableStartup.Enabled = true;
#else
                try {
                    bool enabled = Startup.IsEnabled();
                    startup.Checked = enabled;
                    bool current = enabled && Startup.MatchesCurrent();
                    enableStartup.Text = enabled && !current ? "Update path to this copy" : "Enable for this copy";
                    enableStartup.Enabled = !current;
                    disableStartup.Enabled = enabled;
                } catch (Exception) { enableStartup.Enabled = false; disableStartup.Enabled = false; }
#endif
            };
            enableStartup.Click += delegate { Dispatcher.BeginInvoke(new Action(() => ChangeStartup(true))); };
            disableStartup.Click += delegate { Dispatcher.BeginInvoke(new Action(() => ChangeStartup(false))); };
            menu.Items.Add(startup);
#if STORE_BUILD
            menu.Items.Add("Check Store license / purchase...", null, delegate {
                Dispatcher.BeginInvoke(new Action(ShowPurchasePrompt));
            });
#endif
            var diagnostics = new Forms.ToolStripMenuItem("Diagnostics");
            measureItem = new Forms.ToolStripMenuItem("Measure resources (60 seconds)");
            cancelMeasureItem = new Forms.ToolStripMenuItem("Cancel measurement") { Enabled = false };
            reportItem = new Forms.ToolStripMenuItem("View last report") { Enabled = false };
            measureItem.Click += delegate { Dispatcher.BeginInvoke(new Action(StartMeasurement)); };
            cancelMeasureItem.Click += delegate { Dispatcher.BeginInvoke(new Action(StopMeasurement)); };
            reportItem.Click += delegate { Dispatcher.BeginInvoke(new Action(ViewMeasurement)); };
            diagnostics.DropDownItems.Add(measureItem);
            diagnostics.DropDownItems.Add(cancelMeasureItem);
            diagnostics.DropDownItems.Add(reportItem);
            menu.Items.Add(diagnostics);
            menu.Items.Add("About Boncuk", null, delegate { Dispatcher.BeginInvoke(new Action(ShowAbout)); });
            menu.Items.Add(new Forms.ToolStripSeparator());
            menu.Items.Add("Quit Boncuk", null, delegate { Dispatcher.BeginInvoke(new Action(Close)); });
            pawIcon = PawIcon.Create();
            tray = new Forms.NotifyIcon { Icon = pawIcon, Text = "Boncuk v" + VersionInfo.Label,
                ContextMenuStrip = menu, Visible = true };
            MouseRightButtonUp += delegate { TogglePause(); };
            MouseLeftButtonDown += OnPointerDown;
            MouseMove += OnPointerMove;
            MouseLeftButtonUp += OnPointerUp;
            LostMouseCapture += delegate { pointerDown = false; dragging = false; RestartAnimation(); };
            timer = new DispatcherTimer(DispatcherPriority.Render);
            timer.Interval = TimeSpan.FromMilliseconds(10);
            timer.Tick += Tick;
            fullscreenTimer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromMilliseconds(500) };
            fullscreenTimer.Tick += delegate { CheckFullscreen(); };
            sampleTimer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromSeconds(1) };
            sampleTimer.Tick += delegate { SampleTick(); };
            areaTimer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromSeconds(1) };
            areaTimer.Tick += delegate { ClampArea(CurrentArea()); };
            saver = new AmbientSaver(this, () => preferences, () => !AnimationSuspended && IsLoaded,
                message => tray.ShowBalloonTip(5000,"Boncuk",message,Forms.ToolTipIcon.Warning));
            Loaded += delegate { saver.Configure(); displayClock.Reset(); Rect selected = CurrentArea(); Left = selected.Left; Top = selected.Bottom - Height; RestartAnimation(); UpdateFullscreenPolling();
#if STORE_BUILD
                StartStoreLicense();
#endif
            };
            Closing += delegate { saver.Dispose(); };
            Closed += delegate {
#if STORE_BUILD
                if (licenseTimer != null) licenseTimer.Stop();
                if (storeLicense != null) storeLicense.Dispose();
#endif
                StopMeasurement(); timer.Stop(); areaTimer.Stop(); fullscreenTimer.Stop(); tray.Visible = false; tray.Dispose(); menu.Dispose(); pawIcon.Dispose(); };
        }

        // WPF's system-DPI transform is used consistently with WinForms
        // screen coordinates. Per-monitor DPI transitions are not yet supported.
        private Rect CurrentArea() {
            if (displayClock.IsRunning && displayClock.ElapsedMilliseconds < 1000) return cachedArea;
            cachedArea = SystemParameters.WorkArea;
            if (preferences.Monitor != "Primary") {
                var source = PresentationSource.FromVisual(this);
                if (source != null && source.CompositionTarget != null) {
                    var chosen = Forms.Screen.AllScreens.FirstOrDefault(s =>
                        String.Equals(s.DeviceName, preferences.Monitor, StringComparison.OrdinalIgnoreCase));
                    if (chosen != null) {
                        Matrix m = source.CompositionTarget.TransformToDevice;
                        cachedArea = DisplayGeometry.ToDip(chosen.WorkingArea, m.M11, m.M22);
                    }
                }
            }
            displayClock.Restart();
            return cachedArea;
        }

        private
#if STORE_BUILD
            async
#endif
            void ChangeStartup(bool enabled) {
#if STORE_BUILD
            if (enabled && MessageBox.Show("Start Boncuk when you sign in to Windows?", "Boncuk Startup", MessageBoxButton.YesNo, MessageBoxImage.Question) != MessageBoxResult.Yes) return;
            try {
                var state = await PackagedStartup.SetEnabled(enabled);
                if (enabled && state != Windows.ApplicationModel.StartupTaskState.Enabled)
                    MessageBox.Show("Windows did not enable startup (" + state + "). Check Windows Startup settings.", "Boncuk Startup", MessageBoxButton.OK, MessageBoxImage.Information);
                else
                    MessageBox.Show(enabled ? "Boncuk startup enabled." : "Boncuk startup disabled.", "Boncuk Startup", MessageBoxButton.OK, MessageBoxImage.Information);
            } catch (Exception ex) { MessageBox.Show("Could not change startup: " + ex.Message, "Boncuk Startup", MessageBoxButton.OK, MessageBoxImage.Warning); }
#else
            if (enabled && MessageBox.Show("Start this copy of Boncuk when you sign in to Windows? Keep the EXE in a permanent folder. You can disable this at any time from the tray.", "Boncuk Startup", MessageBoxButton.YesNo, MessageBoxImage.Question) != MessageBoxResult.Yes) return;
            try {
                Startup.SetEnabled(enabled);
                MessageBox.Show(enabled ? "Startup entry registered for this Windows user. Windows startup policy still applies." : "Boncuk startup entry removed.",
                    "Boncuk Startup", MessageBoxButton.OK, MessageBoxImage.Information);
            } catch (Exception ex) {
                MessageBox.Show("Could not change startup: " + ex.Message, "Boncuk Startup", MessageBoxButton.OK, MessageBoxImage.Warning);
            }
#endif
        }

#if STORE_BUILD
        private void StartStoreLicense() {
            licenseTimer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromMinutes(1) };
            licenseTimer.Tick += delegate { CheckStoreLicense(); };
            licenseTimer.Start();
            CheckStoreLicense();
        }

        private async void CheckStoreLicense() {
            if (licenseCheckRunning) return;
            licenseCheckRunning = true;
            try {
                if (storeLicense == null) {
                    storeLicense = new StoreLicense(this);
                    storeLicense.Changed += delegate { Dispatcher.BeginInvoke(new Action(CheckStoreLicense)); };
                }
                bool active = await storeLicense.IsActive();
                licenseBlocked = !active;
                RestartAnimation();
                if (active) licensePromptShown = false;
                else if (!licensePromptShown) {
                    licensePromptShown = true;
                    ShowPurchasePrompt();
                }
            } catch (Exception) {
                // An unavailable Store is not evidence that an active license expired.
            } finally { licenseCheckRunning = false; }
        }

        private async void ShowPurchasePrompt() {
            if (purchaseDialogOpen || storeLicense == null) return;
            purchaseDialogOpen = true;
            try {
                if (MessageBox.Show(licenseBlocked ?
                    "Your Boncuk license is no longer active. Purchase Boncuk to continue?" :
                    "Open the Microsoft Store purchase window for Boncuk?",
                    "Boncuk", MessageBoxButton.YesNo, MessageBoxImage.Information) == MessageBoxResult.Yes) {
                    await storeLicense.Purchase();
                    CheckStoreLicense();
                }
            } catch (Exception ex) {
                MessageBox.Show("Could not open the Store purchase window: " + ex.Message, "Boncuk", MessageBoxButton.OK, MessageBoxImage.Warning);
            } finally { purchaseDialogOpen = false; }
        }
#endif

        private string SampleState() {
            if (hidden) return "ManualHidden";
            if (autoHidden) return "FullscreenHidden";
            if (settingsOpen) return "Settings";
            if (paused) return "Paused";
            if (pointerDown) return "PointerInteraction";
            return IsTransitioning ? "Transition" : behavior.State.ToString();
        }
        private void StartMeasurement() {
            if (sample != null) return;
            try {
                sample = new RuntimeSample(SampleState(), animationTicks, spriteUpdates);
                measureItem.Text = "Measuring resources...";
                measureItem.Enabled = false; cancelMeasureItem.Enabled = true;
                sampleTimer.Start();
            } catch (Exception ex) {
                MessageBox.Show("Could not start measurement: " + ex.Message, "Boncuk Diagnostics");
            }
        }
        private void StopMeasurement() {
            sampleTimer.Stop();
            if (sample != null) { sample.Dispose(); sample = null; }
            measureItem.Text = "Measure resources (60 seconds)";
            measureItem.Enabled = true; cancelMeasureItem.Enabled = false;
        }
        private void SampleTick() {
            if (sample == null) return;
            try {
                sample.Capture(SampleState(), animationTicks, spriteUpdates);
                if (sample.ElapsedSeconds >= 60) {
                    lastReport = sample.Report(); reportItem.Enabled = true;
                    StopMeasurement();
                } else {
                    measureItem.Text = "Measuring (" + Math.Ceiling(60 - sample.ElapsedSeconds) + " s left)";
                }
            } catch (Exception ex) {
                StopMeasurement();
                lastReport = "Measurement failed: " + ex.GetType().Name;
                reportItem.Enabled = true;
            }
        }
        private void ViewMeasurement() {
            if (lastReport == null) return;
            var window = new Window { Title = "Boncuk Diagnostics", Width = 500, Height = 390,
                WindowStartupLocation = WindowStartupLocation.CenterScreen };
            window.Content = new TextBox { Text = lastReport, IsReadOnly = true, TextWrapping = TextWrapping.Wrap,
                VerticalScrollBarVisibility = ScrollBarVisibility.Auto, Margin = new Thickness(12),
                FontFamily = new FontFamily("Consolas") };
            window.ShowDialog();
        }
        private void ShowAbout() {
            Hyperlink link;
            var panel = AboutView.Build(url => {
                try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); }
                catch (Exception ex) { MessageBox.Show("Could not open the link: " + ex.Message, "About Boncuk", MessageBoxButton.OK, MessageBoxImage.Warning); }
            }, out link);
            link.ToolTip = "Open Boncuk on GitHub";
            var scroll = new ScrollViewer { Content = panel, VerticalScrollBarVisibility = ScrollBarVisibility.Auto, HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled };
            new Window { Title = "About Boncuk", Width = 500, Height = Math.Min(720, Math.Max(300, SystemParameters.WorkArea.Height - 40)), WindowStartupLocation = WindowStartupLocation.CenterScreen, ResizeMode = ResizeMode.CanResize, Content = scroll }.ShowDialog();
        }

        private void OpenSettings() {
            if (settingsOpen) return;
            settingsOpen = true; saver.Stop(false); RestartAnimation();
            try {
                var dialog = new SettingsWindow(preferences);
                if (dialog.ShowDialog() == true) {
                    var chosen = dialog.Result;
                    try { chosen.Save(Preferences.DefaultPath); }
                    catch (Exception ex) {
                        MessageBox.Show("Could not save preferences: " + ex.Message, "Boncuk Settings", MessageBoxButton.OK, MessageBoxImage.Warning);
                        return;
                    }
                    double center = Left + Width / 2;
                    preferences = chosen;
                    displayClock.Reset();
                    Width = 180 * preferences.Scale; Height = 132 * preferences.Scale;
                    Topmost = preferences.AlwaysOnTop;
                    behavior.ActivityLevel = preferences.ActivityLevel;
                    Rect area = CurrentArea();
                    Left = Math.Max(area.Left, Math.Min(Math.Max(area.Left, area.Right - Width), center - Width / 2));
                    Top = area.Bottom - Height;
                }
            } finally { settingsOpen = false; RestartAnimation(); UpdateFullscreenPolling(); saver.Configure(); }
        }

        private void ApplyVisibility() {
            if (hidden || autoHidden) {
                if (IsMouseCaptured) ReleaseMouseCapture();
                if (IsVisible) Hide();
                timer.Stop(); areaTimer.Stop();
            } else {
                if (!IsVisible) { Show(); displayClock.Reset(); ClampArea(CurrentArea()); }
            }
            RestartAnimation();
            hideItem.Text = hidden ? "Show Boncuk" : "Hide Boncuk";
        }
        private void CheckFullscreen() {
            if (saver != null && saver.Active) return;
            bool next = preferences.HideInFullscreen && !hidden && !settingsOpen && !pointerDown && Fullscreen.Detect(preferences.Monitor);
            if (next == autoHidden) return;
            autoHidden = next; ApplyVisibility();
        }
        private void UpdateFullscreenPolling() {
            if (preferences.HideInFullscreen && !hidden) fullscreenTimer.Start();
            else fullscreenTimer.Stop();
            CheckFullscreen();
        }
        private void ToggleHidden() {
            hidden = !hidden;
            UpdateFullscreenPolling();
            ApplyVisibility();
        }

        private void OnPointerDown(object sender, System.Windows.Input.MouseButtonEventArgs e) {
            if (!CaptureMouse()) return;
            pointerDown = true; dragging = false;
            pointerOrigin = PointToScreen(e.GetPosition(this)); dragOrigin = Left;
            RestartAnimation();
            e.Handled = true;
        }

        private void OnPointerMove(object sender, System.Windows.Input.MouseEventArgs e) {
            if (!pointerDown || e.LeftButton != System.Windows.Input.MouseButtonState.Pressed) return;
            Point current = PointToScreen(e.GetPosition(this));
            var source = PresentationSource.FromVisual(this);
            double scale = source != null && source.CompositionTarget != null ?
                source.CompositionTarget.TransformToDevice.M11 : 1.0;
            double dx = (current.X - pointerOrigin.X) / scale;
            double dy = (current.Y - pointerOrigin.Y) / scale;
            if (!dragging && Math.Abs(dx) < 4 && Math.Abs(dy) < 4) return;
            dragging = true;
            Rect area = CurrentArea();
            Left = Math.Max(area.Left, Math.Min(Math.Max(area.Left, area.Right - Width), dragOrigin + dx));
            Top = area.Bottom - Height;
            e.Handled = true;
        }

        private void OnPointerUp(object sender, System.Windows.Input.MouseButtonEventArgs e) {
            if (!pointerDown) return;
            bool wasDrag = dragging;
            pointerDown = false; dragging = false;
            ReleaseMouseCapture(); RestartAnimation();
            if (!wasDrag && !paused && preferences.ClickReaction && behavior.ReactToPet()) {
                walk.Reset(); ShowPose();
            }
            e.Handled = true;
        }

        private void TogglePause() {
            paused = !paused;
            pauseItem.Text = paused ? "Resume" : "Pause";
            RestartAnimation();
        }

        private void RefreshMode() {
            autoItem.Checked = behavior.Mode == PetMode.Auto;
            demoItem.Checked = behavior.Mode == PetMode.Demo;
            walk.Reset();
            if (paused || hidden || autoHidden) transition = null;
            ShowPose(); RestartAnimation();
        }
        private void ChangeMode(PetMode mode) { behavior.SetMode(mode); RefreshMode(); }
        private void SelectPose(PetState state) { behavior.Select(state); RefreshMode(); }
        private bool IsTransitioning { get { return transition != null; } }
        private void AdvanceTransition(double dt) {
            transition.Advance(dt);
            BitmapSource target = transition.Current;
            if (!Object.ReferenceEquals(sprite.Source, target)) { sprite.Source = target; spriteUpdates++; }
            if (transition.Complete) transition = null;
        }
        private void ShowPose() {
            BitmapSource next = behavior.State == PetState.Walk ? frames[walk.Index] :
                rest.Get(behavior.State, behavior.RestIndex());
            if (displayedState != behavior.State) {
                // Interrupt from the actual currently displayed raster, not an
                // obsolete endpoint. Explicit paused/hidden selection snaps.
                transition = paused || hidden || autoHidden ? null :
                    new Transition((BitmapSource)sprite.Source, next, Transition.Duration(displayedState, behavior.State));
                displayedState = behavior.State;
            }
            BitmapSource target = transition == null ? next : transition.Current;
            if (!Object.ReferenceEquals(sprite.Source, target)) { sprite.Source = target; spriteUpdates++; }
            UpdateTimerInterval();
        }
        private void StepWalk() {
            double max = Math.Max(stepArea.Left, stepArea.Right - Width);
            double next = stepLeft + WalkCadence.DistancePerFrame * preferences.Scale * direction;
            if (next >= max) { next = max; direction = -1; }
            else if (next <= stepArea.Left) { next = stepArea.Left; direction = 1; }
            stepLeft = next;
        }
        private bool AnimationSuspended { get { return paused || hidden || autoHidden || pointerDown || settingsOpen
#if STORE_BUILD
            || licenseBlocked
#endif
            ; } }
        private void RestartAnimation() {
            if (!IsLoaded) return;
            if (saver != null && AnimationSuspended) saver.Stop(false);
            clock.Restart();
            if (hidden || autoHidden) areaTimer.Stop();
            else if (!areaTimer.IsEnabled) areaTimer.Start();
            UpdateTimerInterval();
        }
        private void UpdateTimerInterval() {
            if (!IsLoaded || AnimationSuspended) { timer.Stop(); return; }
            double next = IsTransitioning ? transition.NextFrameMs :
                behavior.State == PetState.Walk ? walk.NextFrameMs : behavior.NextRestMs();
            TimeSpan interval = TimeSpan.FromMilliseconds(Math.Max(1, Math.Ceiling(next)));
            if (timer.Interval != interval) timer.Interval = interval;
            if (!timer.IsEnabled) timer.Start();
        }
        private void ClampArea(Rect area) {
            double max = Math.Max(area.Left, area.Right - Width);
            double ground = area.Bottom - Height;
            double clamped = Math.Max(area.Left, Math.Min(max, Left));
            if (Top != ground) Top = ground;
            if (Left != clamped) Left = clamped;
        }
        private void Tick(object sender, EventArgs e) {
            animationTicks++;
            double limit = IsTransitioning || behavior.State == PetState.Walk ? 100 : 1100;
            double dt = Math.Min(clock.Elapsed.TotalMilliseconds, limit);
            clock.Restart();
            if (AnimationSuspended) { timer.Stop(); return; }
            if (IsTransitioning) {
                AdvanceTransition(dt); ShowPose(); return;
            }
            if (behavior.State == PetState.Walk) {
                stepArea = CurrentArea();
                ClampArea(stepArea);
                stepLeft = Left;
                walk.Advance(dt, behavior, walkStep);
                if (Left != stepLeft) Left = stepLeft;
                if (facing.ScaleX != direction) facing.ScaleX = direction;
            } else if (behavior.Advance(dt, false)) {
                walk.Reset();
            }
            ShowPose();
        }
    }
}

