using System;
using System.IO;
using System.Linq;
using Forms = System.Windows.Forms;
using System.Globalization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using Microsoft.Win32;

namespace Boncuk {
    internal enum Activity { Calm, Normal, Active }
    internal enum Appearance { System, Light, Dark }

    internal sealed class Preferences {
        internal int Size = 100;
        internal Activity ActivityLevel = Activity.Normal;
        internal Appearance Theme = Appearance.System;
        internal bool AlwaysOnTop = true;
        internal bool ClickReaction = true;
        internal bool HideInFullscreen = false;
        internal bool SaverEnabled = false, SaverKeepAwake = false, SaverLockOnExit = false;
        internal int SaverDelayMinutes = 5;
        internal static readonly int[] SaverMinutes = {1, 3, 5, 10, 15, 30};
        internal string Monitor = "Primary";
        internal static readonly int[] Sizes = {75, 100, 125, 150};
        internal double Scale { get { return Size / 100.0; } }
        internal Preferences Copy() { return (Preferences)MemberwiseClone(); }

        internal static string DefaultPath {
            get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Boncuk", "preferences.ini"); }
        }

        internal static Preferences Parse(string[] lines) {
            var p = new Preferences();
            foreach (string line in lines) {
                int split = line.IndexOf('=');
                if (split < 1) continue;
                string key = line.Substring(0, split).Trim(), value = line.Substring(split + 1).Trim();
                int n; bool flag;
                switch (key) {
                    case "size":
                        if (Int32.TryParse(value, NumberStyles.None, CultureInfo.InvariantCulture, out n) &&
                            Array.IndexOf(Sizes, n) >= 0) p.Size = n;
                        break;
                    case "activity":
                        if (value == "Calm") p.ActivityLevel = Activity.Calm;
                        else if (value == "Normal") p.ActivityLevel = Activity.Normal;
                        else if (value == "Active") p.ActivityLevel = Activity.Active;
                        break;
                    case "theme":
                        if (value == "System") p.Theme = Appearance.System;
                        else if (value == "Light") p.Theme = Appearance.Light;
                        else if (value == "Dark") p.Theme = Appearance.Dark;
                        break;
                    case "monitor": if (value == "Primary" || (value.Length <= 100 && value.StartsWith(@"\\.\DISPLAY", StringComparison.OrdinalIgnoreCase) && value.All(ch => !Char.IsControl(ch)))) p.Monitor = value; break;
                    case "topmost": if (Boolean.TryParse(value, out flag)) p.AlwaysOnTop = flag; break;
                    case "hideInFullscreen": if (Boolean.TryParse(value, out flag)) p.HideInFullscreen = flag; break;
                    case "saverEnabled": if (Boolean.TryParse(value, out flag)) p.SaverEnabled = flag; break;
                    case "saverKeepAwake": if (Boolean.TryParse(value, out flag)) p.SaverKeepAwake = flag; break;
                    case "saverLockOnExit": if (Boolean.TryParse(value, out flag)) p.SaverLockOnExit = flag; break;
                    case "saverDelayMinutes": if (Int32.TryParse(value, out n) && Array.IndexOf(SaverMinutes,n) >= 0) p.SaverDelayMinutes = n; break;
                    case "clickReaction": if (Boolean.TryParse(value, out flag)) p.ClickReaction = flag; break;
                }
            }
            return p;
        }

        internal static Preferences Load(string path) {
            try {
                if (!File.Exists(path) || new FileInfo(path).Length > 16384) return new Preferences();
                return Parse(File.ReadAllLines(path));
            } catch (IOException) { return new Preferences(); }
              catch (UnauthorizedAccessException) { return new Preferences(); }
        }

        internal void Save(string path) {
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            string temp = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
            try {
                File.WriteAllLines(temp, new[] {"size=" + Size.ToString(CultureInfo.InvariantCulture),
                    "activity=" + ActivityLevel, "theme=" + Theme, "topmost=" + AlwaysOnTop,
                    "clickReaction=" + ClickReaction, "monitor=" + Monitor, "hideInFullscreen=" + HideInFullscreen,
                    "saverEnabled=" + SaverEnabled, "saverDelayMinutes=" + SaverDelayMinutes.ToString(CultureInfo.InvariantCulture),
                    "saverKeepAwake=" + SaverKeepAwake, "saverLockOnExit=" + SaverLockOnExit});
                if (File.Exists(path)) File.Replace(temp, path, null);
                else File.Move(temp, path);
            } finally { if (File.Exists(temp)) File.Delete(temp); }
        }

        internal static double ActivityMultiplier(Activity activity, PetState state) {
            if (activity == Activity.Normal) return 1;
            if (state == PetState.Walk) return activity == Activity.Calm ? .65 : 1.5;
            if (state == PetState.Stretch || state == PetState.Belly) return 1;
            return activity == Activity.Calm ? 1.5 : .65;
        }

        internal static bool SelfTest() {
            var p = Parse(new[] {"size=125", "activity=Active", "theme=Dark", "topmost=False", "clickReaction=false", "hideInFullscreen=true", @"monitor=\\.\DISPLAY2"});
            if (p.Size != 125 || p.ActivityLevel != Activity.Active || p.Theme != Appearance.Dark ||
                p.AlwaysOnTop || p.ClickReaction || !p.HideInFullscreen || p.Monitor != @"\\.\DISPLAY2" || Math.Abs(p.Scale * WalkCadence.DistancePerFrame - 2.5) > .0001) return false;
            var saver = Parse(new[] {"saverEnabled=true","saverDelayMinutes=10","saverKeepAwake=true","saverLockOnExit=true"});
            if (!saver.SaverEnabled || saver.SaverDelayMinutes != 10 || !saver.SaverKeepAwake || !saver.SaverLockOnExit) return false;
            if (Parse(new[]{"saverDelayMinutes=0"}).SaverDelayMinutes != 5 || new Preferences().SaverEnabled || new Preferences().SaverKeepAwake || new Preferences().SaverLockOnExit) return false;
            var bad = Parse(new[] {"size=999", "activity=42", "theme=bad", "topmost=bad"});
            if (bad.Size != 100 || bad.ActivityLevel != Activity.Normal || bad.Theme != Appearance.System || !bad.AlwaysOnTop || bad.HideInFullscreen) return false;
            if (ActivityMultiplier(Activity.Calm, PetState.Walk) >= 1 ||
                ActivityMultiplier(Activity.Active, PetState.Sleep) >= 1) return false;
            string dir = Path.Combine(Path.GetTempPath(), "Boncuk-test-" + Guid.NewGuid().ToString("N"));
            string path = Path.Combine(dir, "preferences.ini");
            try {
                if (Load(path).Size != 100) return false;
                p.SaverEnabled = true; p.SaverDelayMinutes = 10; p.SaverKeepAwake = true; p.SaverLockOnExit = true;
                p.Save(path);
                var q = Load(path);
                if (q.Size != 125 || q.Theme != Appearance.Dark || q.ClickReaction || !q.HideInFullscreen || q.Monitor != p.Monitor || !q.SaverEnabled || q.SaverDelayMinutes != 10 || !q.SaverKeepAwake || !q.SaverLockOnExit) return false;
                q.Size = 75; q.Save(path);
                return Load(path).Size == 75;
            } finally { if (Directory.Exists(dir)) Directory.Delete(dir, true); }
        }
    }

    internal sealed class SettingsWindow : Window {
        private readonly ComboBox size, activity, theme, monitor, saverDelay;
        private readonly string[] monitorIds;
        private readonly CheckBox topmost, reaction, fullscreen, saverEnabled, saverAwake, saverLock;
        private readonly StackPanel panel;
        private readonly TextBlock note;
        internal Preferences Result { get; private set; }

        internal SettingsWindow(Preferences current) {
            Title = "Boncuk Settings";
            Width = 440; SizeToContent = SizeToContent.Height; MaxHeight = SystemParameters.WorkArea.Height;
            ResizeMode = ResizeMode.NoResize; WindowStartupLocation = WindowStartupLocation.CenterScreen;
            ShowInTaskbar = true;
            panel = new StackPanel { Margin = new Thickness(24) };
            Content = new ScrollViewer { Content = panel, VerticalScrollBarVisibility = ScrollBarVisibility.Auto };
            panel.Children.Add(new TextBlock { Text = "Boncuk", FontSize = 26, FontWeight = FontWeights.SemiBold });
            panel.Children.Add(new TextBlock { Text = "A little purr in every pixel.", Margin = new Thickness(0,2,0,18) });
            size = Choice("Size", new[] {"75%", "100%", "125%", "150%"}, Array.IndexOf(Preferences.Sizes, current.Size));
            activity = Choice("Activity", Enum.GetNames(typeof(Activity)), (int)current.ActivityLevel);
            theme = Choice("Appearance", Enum.GetNames(typeof(Appearance)), (int)current.Theme);
            var screens = Forms.Screen.AllScreens;
            monitorIds = new[] {"Primary"}.Concat(screens.Select(s => s.DeviceName)).ToArray();
            string[] labels = new[] {"Primary display (automatic)"}.Concat(screens.Select(s => s.DeviceName + " (" + s.Bounds.Width + " x " + s.Bounds.Height + ")")).ToArray();
            int selectedMonitor = Array.FindIndex(monitorIds, id => String.Equals(id,current.Monitor,StringComparison.OrdinalIgnoreCase));
            if (selectedMonitor < 0) {
                selectedMonitor = monitorIds.Length;
                monitorIds = monitorIds.Concat(new[] { current.Monitor }).ToArray();
                labels = labels.Concat(new[] { current.Monitor + " (unavailable; primary fallback)" }).ToArray();
            }
            monitor = Choice("Display", labels, selectedMonitor);
            topmost = new CheckBox { Content = "Keep Boncuk above other windows", IsChecked = current.AlwaysOnTop, Margin = new Thickness(0,12,0,8) };
            reaction = new CheckBox { Content = "React when clicked", IsChecked = current.ClickReaction, Margin = new Thickness(0,0,0,12) };
            fullscreen = new CheckBox { Content = "Hide during fullscreen applications (experimental)", IsChecked = current.HideInFullscreen, Margin = new Thickness(0,0,0,12) };
            panel.Children.Add(topmost); panel.Children.Add(reaction); panel.Children.Add(fullscreen);
            saverEnabled = new CheckBox { Content = "Screen Saver Mode (experimental)", IsChecked = current.SaverEnabled, Margin = new Thickness(0,4,0,8) };
            panel.Children.Add(saverEnabled);
            saverDelay = Choice("Start after inactivity", Preferences.SaverMinutes.Select(m => m + " min").ToArray(), Array.IndexOf(Preferences.SaverMinutes,current.SaverDelayMinutes));
            saverAwake = new CheckBox { Content = "Keep display awake during Screen Saver Mode", IsChecked = current.SaverKeepAwake, Margin = new Thickness(0,0,0,8) };
            saverLock = new CheckBox { Content = "Lock Windows when leaving Screen Saver Mode", IsChecked = current.SaverLockOnExit, Margin = new Thickness(0,0,0,8) };
            panel.Children.Add(saverAwake); panel.Children.Add(saverLock);
            panel.Children.Add(new TextBlock { Text = "When display wake is unchecked, Windows keeps its existing power timeout. Ambient mode is not a secure lock screen.", TextWrapping = TextWrapping.Wrap, FontSize = 12, Margin = new Thickness(0,0,0,12) });
            note = new TextBlock { Text = "Activity changes walk/rest duration, not the accepted gait speed. Appearance affects this window only. Display selection is experimental; mixed-DPI displays are not yet verified.", TextWrapping = TextWrapping.Wrap, FontSize = 12, Margin = new Thickness(0,0,0,18) };
            panel.Children.Add(note);
            var buttons = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right };
            var reset = new Button { Content = "Defaults", Padding = new Thickness(12,6,12,6), Margin = new Thickness(0,0,8,0) };
            reset.Click += delegate { size.SelectedIndex = 1; activity.SelectedIndex = 1; theme.SelectedIndex = 0; monitor.SelectedIndex = 0; topmost.IsChecked = true; reaction.IsChecked = true; fullscreen.IsChecked = false; saverEnabled.IsChecked = false; saverDelay.SelectedIndex = 2; saverAwake.IsChecked = false; saverLock.IsChecked = false; };
            var cancel = new Button { Content = "Cancel", IsCancel = true, Padding = new Thickness(12,6,12,6), Margin = new Thickness(0,0,8,0) };
            var save = new Button { Content = "Save", IsDefault = true, Padding = new Thickness(16,6,16,6) };
            save.Click += delegate {
                Result = new Preferences { Size = Preferences.Sizes[size.SelectedIndex], ActivityLevel = (Activity)activity.SelectedIndex,
                    Theme = (Appearance)theme.SelectedIndex, Monitor = monitorIds[monitor.SelectedIndex], AlwaysOnTop = topmost.IsChecked == true, ClickReaction = reaction.IsChecked == true, HideInFullscreen = fullscreen.IsChecked == true,
                    SaverEnabled = saverEnabled.IsChecked == true, SaverDelayMinutes = Preferences.SaverMinutes[saverDelay.SelectedIndex],
                    SaverKeepAwake = saverAwake.IsChecked == true, SaverLockOnExit = saverLock.IsChecked == true };
                DialogResult = true;
            };
            buttons.Children.Add(reset); buttons.Children.Add(cancel); buttons.Children.Add(save); panel.Children.Add(buttons);
            theme.SelectionChanged += delegate { ApplyTheme(); };
            ApplyTheme();
        }

        private ComboBox Choice(string title, string[] options, int selected) {
            panel.Children.Add(new TextBlock { Text = title, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0,0,0,5) });
            var box = new ComboBox { ItemsSource = options, SelectedIndex = Math.Max(0, selected), Padding = new Thickness(6), Margin = new Thickness(0,0,0,10) };
            panel.Children.Add(box); return box;
        }

        private void ApplyTheme() {
            bool dark = theme.SelectedIndex == (int)Appearance.Dark;
            if (theme.SelectedIndex == (int)Appearance.System) {
                try {
                    object v = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", "AppsUseLightTheme", 1);
                    dark = v is int && (int)v == 0;
                } catch (Exception) { dark = false; }
            }
            Background = new SolidColorBrush(dark ? Color.FromRgb(30,30,33) : Color.FromRgb(248,248,250));
            Foreground = dark ? Brushes.WhiteSmoke : Brushes.Black;
            foreach (UIElement child in panel.Children) {
                var text = child as TextBlock; if (text != null) text.Foreground = Foreground;
                var check = child as CheckBox; if (check != null) check.Foreground = Foreground;
            }
            // Native combo and button chrome retains its system palette for legibility.
        }
    }
}
