using System;
using System.Windows.Media;
using System.Windows.Media.Imaging;

namespace Boncuk {
    // Local inverse raster deformation of the original approved character art.
    // Generated once at load; no network, external files or per-tick allocations.
    internal static class PoseMotion {
        internal const int Count = 20;
        internal const int StretchFrameMs = 90;
        internal const int BellyFrameMs = 75;

        internal static int Index(PetState state, double elapsed) {
            if (state == PetState.Stretch) {
                if (elapsed >= Count * StretchFrameMs) return 0;
                return (int)(Math.Max(0, elapsed) / StretchFrameMs);
            }
            return (int)((Math.Max(0, elapsed) % (Count * BellyFrameMs)) / BellyFrameMs);
        }

        private static double Gaussian(double x, double y, double cx, double cy, double wx, double wy) {
            double a = (x - cx) / wx, b = (y - cy) / wy;
            return Math.Exp(-a*a-b*b);
        }

        private static double[] Field(int width, int height, double cx, double cy, double wx, double wy) {
            var values = new double[width * height];
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++) values[y*width+x] = Gaussian(x,y,cx,cy,wx,wy);
            return values;
        }

        internal static BitmapSource[] Build(BitmapSource source, PetState state) {
            if (state != PetState.Stretch && state != PetState.Belly) throw new ArgumentException("Unsupported motion");
            BitmapSource converted = source.Format == PixelFormats.Pbgra32 ? source :
                new FormatConvertedBitmap(source, PixelFormats.Pbgra32, null, 0);
            int width = converted.PixelWidth, height = converted.PixelHeight, stride = width * 4;
            if (width != 240 || height != 176) throw new ArgumentException("Unexpected motion canvas");
            byte[] original = new byte[stride * height];
            converted.CopyPixels(original, stride, 0);
            var frames = new BitmapSource[Count];
            frames[0] = source;
            // Preserve the original Gaussian arithmetic exactly, but evaluate
            // each spatial field once per clip rather than once per frame.
            bool stretch = state == PetState.Stretch;
            var g1 = stretch ? Field(width,height,155,105,55,52) : Field(width,height,83,92,24,30);
            var g2 = stretch ? Field(width,height,80,20,32,30) : Field(width,height,128,100,23,25);
            var g3 = stretch ? Field(width,height,125,95,62,43) : Field(width,height,114,135,52,30);
            var g4 = stretch ? Field(width,height,80,78,40,38) : null;
            var dest = new byte[original.Length];
            for (int i = 1; i < Count; i++) {
                double phase = 2 * Math.PI * i / Count;
                double a = (1 - Math.Cos(phase)) / 2, s = Math.Sin(phase);
                Array.Clear(dest,0,dest.Length);
                for (int y = 0; y < height; y++) {
                    double ground = Math.Max(0, Math.Min(1, (172.0-y)/24));
                    for (int x = 0; x < width; x++) {
                        double dx, dy;
                        int n = y*width+x;
                        if (stretch) {
                            dx = (4*a*g1[n] + 3*s*g2[n])*ground;
                            dy = (3*a*g3[n] - 2*a*g4[n])*ground;
                        } else {
                            dx = (3*s*g1[n] - 3*s*g2[n])*ground;
                            dy = (4*s*g1[n] - 3*s*g2[n] - 2*a*g3[n])*ground;
                        }
                        int sx = (int)Math.Floor(x-dx+.5), sy = (int)Math.Floor(y-dy+.5);
                        if (sx < 0 || sx >= width || sy < 0 || sy >= height) continue;
                        Buffer.BlockCopy(original, sy*stride+sx*4, dest, y*stride+x*4, 4);
                    }
                }
                var bitmap = BitmapSource.Create(width,height,source.DpiX,source.DpiY,PixelFormats.Pbgra32,null,dest,stride);
                bitmap.Freeze();
                frames[i] = bitmap;
            }
            return frames;
        }

        internal static BitmapSource[] InterleaveMidpoints(BitmapSource[] source) {
            if (source.Length != 4) throw new ArgumentException("Expected four source poses");
            var frames = new BitmapSource[8];
            for (int i=0;i<4;i++) {
                BitmapSource a = source[i], b = source[(i+1)%4];
                if (a.PixelWidth != 240 || a.PixelHeight != 176 || b.PixelWidth != 240 || b.PixelHeight != 176)
                    throw new ArgumentException("Unexpected pose canvas");
                byte[] first = Pixels(a), next = Pixels(b), mid = new byte[first.Length];
                for (int j=0;j<mid.Length;j++) mid[j] = (byte)((first[j]+next[j])/2);
                var bitmap = BitmapSource.Create(240,176,a.DpiX,a.DpiY,PixelFormats.Pbgra32,null,mid,960);
                bitmap.Freeze();
                frames[2*i] = a; frames[2*i+1] = bitmap;
            }
            return frames;
        }

        internal static bool VerifyMidpoints(BitmapSource[] frames) {
            if (frames.Length != 8) return false;
            for (int i=0;i<4;i++) {
                byte[] a = Pixels(frames[2*i]), b = Pixels(frames[(2*i+2)%8]), m = Pixels(frames[2*i+1]);
                if (!frames[2*i+1].IsFrozen) return false;
                for (int j=0;j<m.Length;j++) if (m[j] != (a[j]+b[j])/2) return false;
            }
            return true;
        }

        internal static bool SelfTest() {
            if (Index(PetState.Stretch,0) != 0 || Index(PetState.Stretch,900) != 10 ||
                Index(PetState.Stretch,1799) != 19 || Index(PetState.Stretch,1800) != 0 ||
                Index(PetState.Stretch,60000) != 0 ||
                Index(PetState.Belly,1499) != 19 || Index(PetState.Belly,1500) != 0) return false;
            for (int t=0;t<6000;t+=17)
                if (Index(PetState.Stretch,t) < 0 || Index(PetState.Stretch,t) >= Count ||
                    Index(PetState.Belly,t) < 0 || Index(PetState.Belly,t) >= Count) return false;
            return true;
        }

        private static byte[] Pixels(BitmapSource b) {
            BitmapSource converted = b.Format == PixelFormats.Pbgra32 ? b :
                new FormatConvertedBitmap(b, PixelFormats.Pbgra32, null, 0);
            byte[] pixels = new byte[b.PixelWidth*b.PixelHeight*4];
            converted.CopyPixels(pixels,b.PixelWidth*4,0);
            return pixels;
        }

        internal static bool Verify(BitmapSource[] frames, bool requireMotion) {
            if (frames.Length != Count) return false;
            byte[] first = Pixels(frames[0]);
            bool changed = false;
            for (int i=1;i<frames.Length;i++) {
                var frame=frames[i];
                if (frame.PixelWidth!=240 || frame.PixelHeight!=176 || !frame.IsFrozen) return false;
                byte[] pixels=Pixels(frame);
                for (int n=0;n<pixels.Length;n++) {
                    if (pixels[n] == first[n]) continue;
                    if (n >= 172*240*4) return false; // ground rows immutable
                    changed=true;
                }
            }
            return !requireMotion || changed;
        }
    }
}
