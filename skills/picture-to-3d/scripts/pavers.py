#!/usr/bin/env python3
"""Interlocking paving, as a seamless tile with colour, height and roughness.  python3 pavers.py folder [brick_cm=20x10] [colour=#a89f93] [seed=1]   covers 1.6 x 1.6 m"""
import sys, os
import numpy as np
import cv2


def main(out, brick='20x10', colour='#a89f93', seed='1'):
    os.makedirs(out, exist_ok=True)
    L, W = (float(q) / 100 for q in brick.split('x'))
    N, T = 1600, 1.6
    y, x = np.mgrid[0:N, 0:N] / N * T
    zig = lambda t, p, a: a * (2 * np.abs(2 * ((t / p) % 1) - 1) - 1)      # the toothed edge that locks one into the next
    yy = y + zig(x, L, .014)
    row = np.floor(yy / W)
    xx = x + (row % 2) * L / 2 + zig(yy, W, .010)
    col = np.floor(xx / L)
    d = np.minimum(np.minimum(yy % W, W - yy % W), np.minimum(xx % L, L - xx % L))
    rows, cols = int(round(T / W)), int(round(T / L))
    r = np.random.default_rng(int(seed))
    tone = r.normal(0, 1, (rows, cols))[row.astype(int) % rows, col.astype(int) % cols]
    f = cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 1.2, borderType=cv2.BORDER_REFLECT)
    f /= f.std()
    joint = np.clip((d - .0025) / .004, 0, 1)
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    rgb = c * (1 + .055 * tone[..., None] + .05 * f[..., None])
    rgb = rgb * joint[..., None] + np.array([62, 56, 50]) * (1 - joint[..., None])
    cv2.imwrite(out + '/colour.png', np.clip(rgb, 0, 255).astype(np.uint8)[..., ::-1])
    h = np.clip((d - .001) / .009, 0, 1) ** .5 + .03 * f
    gx, gy = np.gradient(h, axis=1) * 5.5, np.gradient(h, axis=0) * 5.5
    n = np.stack([-gx, gy, np.ones_like(h)], 2)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(out + '/normal.png', ((n * .5 + .5) * 255).astype(np.uint8)[..., ::-1])


if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
