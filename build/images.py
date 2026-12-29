# -*- coding: utf-8 -*-
"""Responsive, self hosted images.

At build time each Pexels photo is downloaded once (kept in .imgcache, which
GitHub Actions caches between runs), converted to WebP at a few widths and
written to _site/assets/img/p/. Pages then serve the photos from our own
domain with srcset and sizes, so phones download a phone sized file.

If a download fails (no network), the page falls back to the Pexels URL, so a
build never breaks because of images.
"""
import os, io, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CACHE = os.path.join(ROOT, ".imgcache")
WIDTHS = (400, 640, 960, 1280, 1800)
# Byte budget per width: quality steps down until the file fits, so noisy photos
# (metal, scrap heaps) don't end up 3 to 5 times heavier than calm ones.
BUDGET = {400: 28_000, 640: 52_000, 960: 90_000, 1280: 140_000, 1800: 230_000}
QUALITIES = (72, 64, 56, 48, 42, 36)
_done = {}

try:
    from PIL import Image, ImageFilter
except ImportError:  # Pillow missing: keep the old behaviour
    Image = None


def _source(pid):
    """Path of the original JPEG for a Pexels photo id, or None."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{pid}.jpg")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    local = os.environ.get("PT_IMG_SOURCE_DIR")  # for offline testing only
    if local and os.path.exists(os.path.join(local, f"{pid}.jpg")):
        return os.path.join(local, f"{pid}.jpg")
    url = f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=2000"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site build)"})
        data = urllib.request.urlopen(req, timeout=30).read()
        if len(data) < 1000:
            return None
        with open(path, "wb") as f:
            f.write(data)
        return path
    except Exception as e:  # network blocked or photo removed
        print(f"WARNING: could not download photo {pid}: {e}")
        return None


def _fit(im, budget):
    """Highest quality WebP that fits the byte budget (or the lowest quality tried)."""
    for q in QUALITIES:
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=q, method=5)
        if buf.tell() <= budget:
            break
    return buf


def variants(pid, out_dir, scale=1.0):
    """Return [(width, file name)] for a photo, writing WebP files into out_dir.
    scale < 1 tightens the byte budget (used for the dimmed hero background)."""
    if Image is None:
        return []
    if pid in _done:
        return _done[pid]
    src = _source(pid)
    if not src:
        _done[pid] = []
        return []
    os.makedirs(out_dir, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        full = im.width
        res = []
        for w in WIDTHS:
            if w > full and res:
                break
            w = min(w, full)
            name = f"{pid}-{w}.webp"
            cached = os.path.join(CACHE, name)
            if not os.path.exists(cached):
                h = round(im.height * w / full)
                small = im.resize((w, h), Image.LANCZOS)
                budget = BUDGET.get(w, 230_000) * scale
                buf = _fit(small, budget)
                if buf.tell() > budget:  # very grainy photo: a light denoise, then try again
                    buf = _fit(small.filter(ImageFilter.GaussianBlur(0.7)), budget)
                with open(cached, "wb") as f:
                    f.write(buf.getvalue())
            with open(cached, "rb") as fi, open(os.path.join(out_dir, name), "wb") as fo:
                fo.write(fi.read())
            res.append((w, name))
    _done[pid] = res
    return res
