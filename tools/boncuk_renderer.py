"""Portable raster reference renderer for Boncuk.

No desktop APIs. A platform adapter presents the returned RGBA frame at the
package anchor. Treat returned images as read-only.
"""
from collections import OrderedDict
from PIL import Image, ImageOps


class Renderer:
    def __init__(self, engine, directory, frame_limit=16, atlas_limit=2):
        if type(frame_limit) is not int or not 1 <= frame_limit <= 110:
            raise ValueError("invalid frame cache limit")
        if type(atlas_limit) is not int or not 1 <= atlas_limit <= 9:
            raise ValueError("invalid atlas cache limit")
        from pathlib import Path
        self.root = Path(directory).resolve()
        # Reuse only validated engine metadata, and bind to its package root.
        if self.root != engine.root:
            raise ValueError("renderer package differs from engine package")
        self.clips = engine.clips
        self.hashes = engine.sheet_hashes
        self.frame_limit, self.atlas_limit = frame_limit, atlas_limit
        self.frames, self.atlases = OrderedDict(), OrderedDict()
        self.visible = None
        self.key = None
        self.source = None
        self.transition_id = None
        self.direction = 1

    @staticmethod
    def _store(cache, key, image, limit):
        cache[key] = image
        cache.move_to_end(key)
        while len(cache) > limit:
            cache.popitem(last=False)
        return image

    def _atlas(self, relative):
        if relative in self.atlases:
            self.atlases.move_to_end(relative)
            return self.atlases[relative]
        import hashlib
        import io
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("atlas escapes package")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != self.hashes[relative]:
            raise ValueError("atlas changed after validation")
        with Image.open(io.BytesIO(data)) as image:
            atlas = image.copy()
        return self._store(self.atlases, relative, atlas, self.atlas_limit)

    def frame(self, clip, index, direction):
        if type(direction) is not int or direction not in (-1,1):
            raise ValueError("invalid facing")
        animation = self.clips[clip]
        if type(index) is not int or not 0 <= index < len(animation["frames"]):
            raise ValueError("invalid frame index")
        # Walk-left is already mirrored in the atlas; do not mirror twice.
        mirror = direction == -1 and clip not in ("walk-left","walk-right")
        key = (clip,index,mirror)
        if key in self.frames:
            self.frames.move_to_end(key)
            return self.frames[key]
        image = self._atlas(animation["path"]).crop(animation["frames"][index]["rect"])
        if mirror:
            image = ImageOps.mirror(image)
        return self._store(self.frames,key,image,self.frame_limit)

    @staticmethod
    def blend(source, target, fraction):
        if fraction <= 0:
            return source
        if fraction >= 1:
            return target
        weight = fraction * fraction * (3-2*fraction)
        # Pillow's premultiplied RGBA interpolation has its own integer rounding.
        # No claim of byte-for-byte equivalence to WPF's conversion.
        return Image.blend(source.convert("RGBa"),target.convert("RGBa"),weight).convert("RGBA")

    def render(self, snapshot):
        target = self.frame(snapshot.clip,snapshot.frame,snapshot.direction)
        elapsed, duration = snapshot.transition_elapsed_ms,snapshot.transition_duration_ms
        active = duration > 0 and elapsed < duration
        changed_direction = self.visible is not None and snapshot.direction != self.direction
        if changed_direction:
            self.visible = ImageOps.mirror(self.visible)
            if self.source is not None:
                self.source = ImageOps.mirror(self.source)
            self.key = None
        if snapshot.transition_id != self.transition_id:
            # Reuse the last actually presented raster, including an interrupted blend.
            self.source = self.visible if active else None
            self.transition_id = snapshot.transition_id
            self.key = None
        self.direction = snapshot.direction
        if active and self.source is not None:
            # Match the Windows 30 ms transition sampling cadence.
            phase = min(duration, (elapsed // 30)*30)
            key = (snapshot.transition_id,snapshot.clip,snapshot.frame,snapshot.direction,phase)
            if self.key != key:
                self.visible = self.blend(self.source,target,phase/duration)
                self.key = key
        else:
            self.source = None
            self.visible = target
            self.key = None
        return self.visible
