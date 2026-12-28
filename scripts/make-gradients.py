#!/usr/bin/env python3
"""Soft, grainy, flowing gradient images for JohnsCreekList.com ("Light River" palette).
Usage: python3 scripts/make-gradients.py   (writes src/covers/*.jpg and src/events/*.jpg)
Requires numpy and Pillow."""
import os, zlib
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
PAL = {"ice": (229, 241, 249), "leaf": (154, 196, 75), "river": (95, 161, 207), "moss": (94, 134, 71),
       "forest": (25, 57, 36), "navy": (18, 52, 74), "deep": (11, 34, 49), "teal": (38, 104, 128)}

def field(rng, w, h, scale):
    """Smooth random field in 0..1 made from a tiny random grid blown up with bicubic resampling."""
    g = rng.random((scale, int(scale * w / h) + 1)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(w / 40))
    a = np.asarray(im, dtype=np.float32) / 255
    return (a - a.min()) / (a.max() - a.min() + 1e-6)

def make(path, colors, w=1600, h=900, seed=None, grain=6, base="navy", q=74):
    seed = zlib.crc32(os.path.basename(path).encode()) if seed is None else seed
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # warp coordinates so the colour bands flow like water
    wx = field(rng, w, h, 3) - .5; wy = field(rng, w, h, 3) - .5
    img = np.empty((h, w, 3), np.float32); img[:] = PAL[base]
    for i, c in enumerate(colors):
        ang = rng.uniform(0, np.pi); f = rng.uniform(.45, .9); ph = rng.uniform(0, 6.28)
        u = (xx / w + wx * .5) * np.cos(ang) + (yy / h + wy * .5) * np.sin(ang)
        m = (np.sin(u * f * np.pi * 2 + ph) * .5 + .5) * (.35 + .65 * field(rng, w, h, 3))
        m = np.clip(m * 1.25 - .1, 0, 1) ** 1.6 * rng.uniform(.55, .85)
        img = img * (1 - m[..., None]) + np.array(PAL[c], np.float32) * m[..., None]
    # heavy blur keeps every edge soft, then film grain goes on top
    img = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 28)), dtype=np.float32)
    img += rng.normal(0, grain, (h, w, 1)).astype(np.float32)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path, quality=q, optimize=True)

if __name__ == "__main__":
    C = os.path.join(ROOT, "covers"); E = os.path.join(ROOT, "events")
    make(os.path.join(C, "home-hero.jpg"), ["teal", "river", "moss", "leaf", "river", "deep"], w=1800, h=1000, seed=7)
    make(os.path.join(C, "hero-flow.jpg"), ["teal", "river", "deep", "moss", "river"], seed=21)
    sets = [["river", "teal", "moss", "deep"], ["teal", "leaf", "river", "deep"], ["moss", "river", "teal", "forest"], ["river", "teal", "leaf", "navy"], ["leaf", "teal", "river", "navy"]]
    areas = ["medley", "medlock-crossing", "medlock-bridge", "state-bridge", "johns-creek-town-center", "jones-bridge", "abbotts-bridge", "old-alabama",
             "mcginnis-ferry", "peachtree-pkwy", "newtown", "technology-park", "ocee", "duluth", "suwanee"]
    for i, a in enumerate(areas):
        make(os.path.join(C, f"area-{a}.jpg"), sets[i % len(sets)], w=1200, h=675)
    for i, n in enumerate(["directory", "restaurants", "things-to-do", "services", "events", "news", "jobs"]):
        make(os.path.join(C, f"head-{n}.jpg"), sets[(i + 2) % len(sets)])
    # themed fallbacks for events that arrive without a photo
    for i, n in enumerate(["festival", "ice", "jazz", "lights", "market", "menorah", "santa", "tree"]):
        make(os.path.join(E, f"{n}.jpg"), sets[(i + 1) % len(sets)], w=800, h=600)
