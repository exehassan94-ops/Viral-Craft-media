"""Rebuild the Phase 1A walnut maps using Python, NumPy and Pillow.

The texture spans 650 x 1600 mm. Orient V along the grain. Load the
albedo as sRGB and the roughness as non-color linear data.
"""
from pathlib import Path

import numpy as np
from PIL import Image


OUT = Path(__file__).resolve().parents[2] / "assets-source/textures/MAT-01"
W, H = 768, 1536


def cubic(grid, t, axis):
    """Periodic Catmull-Rom interpolation."""
    i = np.floor(t).astype(np.int32)
    f = t - i
    a, b, c, d = (np.take(grid, i + n, axis=axis, mode="wrap")
                  for n in (-1, 0, 1, 2))
    if axis == 0:
        f = f[:, None]
    return b + 0.5*f*(c-a + f*(2*a-5*b+4*c-d + f*(3*(b-c)+d-a)))


def textures():
    rng = np.random.default_rng(41873)
    u = np.arange(W) / W
    v = np.arange(H) / H

    def field(nx, ny, offset=0):
        lattice = rng.standard_normal((ny, nx))
        slab = cubic(lattice, v*ny, 0)
        if np.ndim(offset) == 0:
            return cubic(slab, u*nx, 1)
        # Shift each scanline independently, wrapping its endpoints.
        x = (u + offset)*nx
        i = np.floor(x).astype(np.int32)
        f = x - i
        row = np.arange(H)[:, None]
        return slab[row, i % nx]*(1-f) + slab[row, (i+1) % nx]*f

    # Bow through the cut. Keep capillaries closely aligned even
    # where the growth rings bend back toward the centre of the tree.
    warp = (.010*field(4, 3) + .002*field(10, 6)
            + .0008*field(24, 15) + .00025*field(56, 38))
    x = u + warp
    y = v[:, None]
    phase = (11*np.cos(2*np.pi*x) + 4*np.cos(2*np.pi*(y+.12))
             + 1.5*field(3, 2, warp) + .22*field(9, 5, warp)
             + .065*field(33, 14, warp))
    rings = .5 + .5*np.cos(2*np.pi*phase)
    latewood = (rings**4 - .28) * np.clip(.8 + .55*field(9, 5), 0, 1.7)
    ribbons = 4.8*field(12, 2, warp) + 3*field(43, 4, warp)
    fibre = (2.8*field(109, 6, warp) + 3*field(278, 18, warp)
             + 3.7*field(715, 75, warp))
    pores = np.clip(field(726, 245, warp) - 1.02, 0, 2)
    fleck = field(W, H)
    tone = ribbons + fibre - 11*latewood - 17*pores + 2.4*fleck
    tone -= np.median(tone)
    color = (tone[..., None]*[1, .77, .52] + [132, 72, 39]
             + field(17, 4, warp)[..., None]*[1, -.6, -1.6])
    rough = .39 + .002*fibre + .068*pores + .013*latewood + .009*fleck
    rough += .39 - rough.mean()
    return color, rough


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    color, rough = textures()
    for filename, array in (("walnut.png", color), ("roughness.png", rough*255)):
        pixels = np.rint(array).clip(0, 255).astype(np.uint8)
        path = OUT / filename
        Image.fromarray(pixels).save(path)
        with Image.open(path) as image:
            assert image.size == (W, H)
            assert np.array_equal(np.asarray(image), pixels)
        print(filename, path.stat().st_size, np.median(pixels, axis=(0, 1)),
              "mean", pixels.mean(axis=(0, 1)))
        for axis in (0, 1):
            delta = np.abs(array - np.roll(array, 1, axis=axis))
            ratio = delta.take(0, axis=axis).mean()/delta.mean()
            print("edge/interior variation", axis, round(ratio, 3))
            assert ratio < 1.5
