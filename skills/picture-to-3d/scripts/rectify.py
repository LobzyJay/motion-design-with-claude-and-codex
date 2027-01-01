#!/usr/bin/env python3
"""Straighten flat things out of a picture, so print (signs, posters, screens, labels, art) keeps its real content.

  python3 rectify.py picture.png out_folder list.json        list.json: {"sign": [[u,v] top left, [u,v] top right, [u,v] bottom right, [u,v] bottom left], ...}

Each becomes out_folder/<name>.png, enlarged to at least 512 pixels across. Only as sharp as the picture: for a logo seen close, ask for the real file."""
import json, os, sys
import numpy as np
import cv2


def main(src, out, lst):
    im = cv2.imread(src)
    os.makedirs(out, exist_ok=True)
    for name, c in json.load(open(lst)).items():
        c = np.float32(c)
        w = max(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[3]))
        h = max(np.linalg.norm(c[3] - c[0]), np.linalg.norm(c[2] - c[1]))
        k = max(1, 512 / w)
        W, H = int(w * k), int(h * k)
        M = cv2.getPerspectiveTransform(c, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
        cv2.imwrite('%s/%s.png' % (out, name), cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
