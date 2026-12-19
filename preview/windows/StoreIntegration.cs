#if STORE_BUILD
using System;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Interop;
using Windows.ApplicationModel;
using Windows.Services.Store;

namespace Boncuk {
    internal sealed class LicenseGate {
        internal bool Blocked { get; private set; }
        internal void Apply(bool? active) {
            if (active.HasValue) Blocked = !active.Value;
        }

        internal static bool SelfTest() {
            var gate = new LicenseGate();
            gate.Apply(null);
            if (gate.Blocked) return false;
            gate.Apply(true);
            gate.Apply(null);
            if (gate.Blocked) return false;
            gate.Apply(false);
            gate.Apply(null);
            if (!gate.Blocked) return false;
            gate.Apply(true);
            return !gate.Blocked;
        }
    }

    internal static class PackagedStartup {
        private const string TaskId = "BoncukStartup";

        internal static async Task<StartupTaskState> State() {
            return (await StartupTask.GetAsync(TaskId)).State;
        }

        internal static async Task<StartupTaskState> SetEnabled(bool enabled) {
            StartupTask task = await StartupTask.GetAsync(TaskId);
            if (enabled) return await task.RequestEnableAsync();
            task.Disable();
            return task.State;
        }
    }

    [ComImport, Guid("3E68D4BD-7135-4D10-8018-9FB6D9F33FA1"),
        InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IInitializeWithWindow {
        void Initialize(IntPtr hwnd);
    }

    internal sealed class StoreLicense {
        private readonly StoreContext context;

        internal StoreLicense(PetWindow owner) {
            context = StoreContext.GetDefault();
            ((IInitializeWithWindow)(object)context).Initialize(new WindowInteropHelper(owner).Handle);
        }

        internal async Task<bool> IsActive() {
            StoreAppLicense license = await context.GetAppLicenseAsync();
            if (license == null) throw new InvalidOperationException("Store returned no license.");
            return license.IsActive;
        }

        internal async Task Purchase() {
            StoreProductResult product = await context.GetStoreProductForCurrentAppAsync();
            if (product.ExtendedError != null) throw product.ExtendedError;
            if (product.Product == null) throw new InvalidOperationException("Store product is unavailable.");
            StorePurchaseResult result = await product.Product.RequestPurchaseAsync();
            if (result.ExtendedError != null) throw result.ExtendedError;
        }

    }
}
#endif
