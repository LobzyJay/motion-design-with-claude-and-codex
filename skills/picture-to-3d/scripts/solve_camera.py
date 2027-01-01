#!/usr/bin/env python3
"""Find the camera that took a photo, and the unknown sizes of what is in it, from points you can name.

  python3 solve_camera.py points.json camera.json

points.json
{ "image": [1448, 1086],                       width, height of the picture in pixels
  "unknown": {"W": 14, "H": 5, "D": 8},        sizes to solve, with a rough guess in metres
  "points": [ ["left top",  0, 0, "H",  89, 261],       name, X, Y, Z (numbers or sums of the unknowns), then the pixel u, v
              ["right top", "W", 0, "H", 1254, 101], ... ],
  "guess": {"eye": [10, -9, 1.6], "look": [7, 0, 2], "lens": 28},     optional
  "level": false }                              true keeps the camera from rolling

Z is up. At least one real size must be a number (a door is about 2.1 m), or the scale is free. Needs about 6 points, not all on one plane.
Prints the miss of every point in pixels: a miss over 1% of the width means a wrong point or a wrong idea of the object, not bad luck."""
import json, sys
import numpy as np
from scipy.optimize import least_squares


def rot(r):
    a = np.linalg.norm(r)
    if a < 1e-12:
        return np.eye(3)
    k = r / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def look_at(eye, to):
    """columns: right, up, back, as Blender's camera"""
    b = np.asarray(eye, float) - np.asarray(to, float)
    b /= np.linalg.norm(b)
    r = np.cross([0, 0, 1.0], b)
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(b, r), b], 1)


def main(src, dst):
    d = json.load(open(src))
    w, h = d['image']
    names = list(d.get('unknown', {}))
    codes = [[compile(str(q), 'p', 'eval') for q in p[1:4]] for p in d['points']]
    uv = np.array([p[4:6] for p in d['points']], float)
    wt = np.array([p[6] if len(p) > 6 else 1 for p in d['points']], float)

    def world(vals):
        env = dict(zip(names, vals))
        return np.array([[eval(c, {'__builtins__': {}}, env) for c in q] for q in codes], float)

    def project(x):
        n = len(names)
        X, eye, r, f = world(x[:n]), x[n:n + 3], x[n + 3:n + 6], np.exp(x[n + 6])
        P = (X - eye) @ (R0 @ rot(r))
        z = np.maximum(-P[:, 2], 1e-3)
        return np.stack([w / 2 + P[:, 0] / z * f, h / 2 - P[:, 1] / z * f], 1)

    def miss(x):
        e = ((project(x) - uv) * wt[:, None]).ravel()
        n = len(names)
        up = (R0 @ rot(x[n + 3:n + 6]))[:, 0]
        return np.r_[e, [up[2] * 1e4 if d.get('level') else up[2] * 30]]      # a hand-held picture is nearly level
    v0 = [float(d['unknown'][k]) for k in names]
    X = world(v0)
    g = d.get('guess', {})
    mid, size = X.mean(0), np.ptp(X, 0).max()
    eyes = [g['eye']] if 'eye' in g else [mid + np.array([np.sin(a) * size * k, -np.cos(a) * size * k, size * e]) for a in np.linspace(-1.2, 1.2, 7) for k in (.8, 1.6) for e in (.05, .4)]
    best = None
    for eye in eyes:
        for lens in ([g['lens']] if 'lens' in g else (24, 40, 70)):
            R0 = look_at(eye, g.get('look', mid))
            s = least_squares(miss, np.r_[v0, eye, 0, 0, 0, np.log(lens / 36 * w)], loss='soft_l1', f_scale=w * .004, x_scale='jac', max_nfev=400)
            if best is None or s.cost < best[0]:
                best = (s.cost, s.x, R0)
    _, x, R0 = best
    n = len(names)
    R, eye, f = R0 @ rot(x[n + 3:n + 6]), x[n:n + 3], np.exp(x[n + 6])
    e = np.linalg.norm(project(x) - uv, axis=1)
    for p, q in zip(d['points'], e):
        print('%-26s miss %6.1f px%s' % (p[0], q, '   <-- look again' if q > w * .01 else ''))
    print('sizes', {k: round(float(v), 3) for k, v in zip(names, x)}, '| eye', eye.round(2), '| lens %.1f mm' % (f / w * 36), '| mean miss %.1f px' % e.mean())
    json.dump(dict(image=[w, h], eye=eye.tolist(), R=R.tolist(), f=float(f), lens=float(f / w * 36), sizes={k: float(v) for k, v in zip(names, x)}, miss=float(e.mean())), open(dst, 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
