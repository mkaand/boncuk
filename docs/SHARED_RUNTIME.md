# Shared character runtime — stage 1

Build the core-only package from the original Boncuk Windows asset inventory using Python 3.10+ and the repository's Pillow dependency:

    python -m pip install -r tools/requirements.txt
    python tools/export_boncuk_runtime.py /tmp/boncuk-runtime
    python tools/validate_runtime.py /tmp/boncuk-runtime
    python -m unittest discover -s tools -p test_boncuk_runtime.py -v

Choose a fresh output directory. The exporter validates all 40 tracked source hashes before creating the package. It preserves exact decoded RGBA pixels of the accepted right-walk and seated frames, and mirrors the right walk for the left direction, as Windows does.

The existing DeskLoaf runtime schema is used unchanged: 240×176 canvas, center-bottom anchor [120,176] (based on Windows window placement; native platform registration pending), 24 frames at 30 ms for each walk, two seated frames at 4800/200 ms. At 180 DIP canvas width the 2 DIP stride corresponds to 88.89 source pixels/s. The adjacent behavior profile is a core-only approximation; Windows random scheduling is not yet shared.

Output: runtime.json, behavior.json, boncuk-provenance.json, and three transparent sprite sheets. No Yoko assets or private references. The package's artwork is subject to the original Boncuk asset notice; source-code MIT does not grant a separate artwork reuse license.

Upstream requires complete sleep and loaf transition sets, so those clips are deliberately not exported as compatible core clips. Stretch, belly, grooming and box also remain pending portable support. No native loader or Linux/macOS app has been delivered in stage 1. Windows continues to use its unchanged embedded sprites and scheduler. CI validates the portable package and Windows regression checks separately.
