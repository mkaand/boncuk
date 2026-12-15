using System;
using System.IO;
using System.Reflection;
using Microsoft.Win32;

namespace Boncuk {
    internal static class Startup {
        private const string KeyPath = @"Software\Microsoft\Windows\CurrentVersion\Run";
        private const string ValueName = "Boncuk.Desktop";

        internal static string Command(string path) {
            if (String.IsNullOrWhiteSpace(path) || path.IndexOf('"') >= 0 ||
                !Path.IsPathRooted(path) || !String.Equals(Path.GetExtension(path), ".exe", StringComparison.OrdinalIgnoreCase))
                throw new ArgumentException("Expected an absolute executable path.");
            string command = "\"" + Path.GetFullPath(path) + "\"";
            if (command.Length > 260) throw new ArgumentException("Move Boncuk to a shorter permanent path before enabling startup.");
            return command;
        }

        private static string CurrentCommand() {
            return Command(Assembly.GetExecutingAssembly().Location);
        }

        internal static bool IsEnabled() {
            using (var key = Registry.CurrentUser.OpenSubKey(KeyPath, false))
                return key != null && key.GetValue(ValueName, null, RegistryValueOptions.DoNotExpandEnvironmentNames) != null;
        }

        internal static bool MatchesCurrent() {
            using (var key = Registry.CurrentUser.OpenSubKey(KeyPath, false))
                return key != null && String.Equals(key.GetValue(ValueName, null, RegistryValueOptions.DoNotExpandEnvironmentNames) as string,
                    CurrentCommand(), StringComparison.OrdinalIgnoreCase);
        }

        private static void Write(RegistryKey key, bool enabled, string command) {
            if (enabled) key.SetValue(ValueName, command, RegistryValueKind.String);
            else key.DeleteValue(ValueName, false);
        }

        // Only explicit tray actions call this. Never reconcile on startup,
        // preference load, or ordinary Save. Do not touch other Run values.
        internal static void SetEnabled(bool enabled) {
            if (!enabled) {
                using (var key = Registry.CurrentUser.OpenSubKey(KeyPath, true))
                    if (key != null) Write(key, false, null);
                return;
            }
            string command = CurrentCommand();
            using (var key = Registry.CurrentUser.CreateSubKey(KeyPath)) {
                if (key == null) throw new IOException("Could not open the current-user startup key.");
                Write(key, true, command);
            }
        }

        internal static bool SelfTest() {
            string path = Path.Combine(Path.GetTempPath(), "Boncuk Test", "Boncuk.exe");
            string cmd = Command(path);
            if (cmd != "\"" + path + "\"") return false;
            try { Command("relative.exe"); return false; } catch (ArgumentException) {}
            try { Command(path + "\""); return false; } catch (ArgumentException) {}
            // Isolated test registry subtree; never modify the real Run key.
            string test = @"Software\Boncuk.Tests." + Guid.NewGuid().ToString("N");
            try {
                using (var key = Registry.CurrentUser.CreateSubKey(test)) {
                    if (key == null) return false;
                    key.SetValue("Unrelated", "keep");
                    Write(key, true, cmd);
                    if (!String.Equals(key.GetValue(ValueName) as string, cmd) ||
                        key.GetValueKind(ValueName) != RegistryValueKind.String) return false;
                    Write(key, false, null);
                    return key.GetValue(ValueName) == null && (string)key.GetValue("Unrelated") == "keep";
                }
            } finally { Registry.CurrentUser.DeleteSubKeyTree(test, false); }
        }
    }
}
