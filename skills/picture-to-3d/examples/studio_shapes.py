"""Route B, shapes on white from a measured outline.  Blender -b --python studio_shapes.py -- clay|lit out.png [save.blend]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from kit import *
A = argv(); MODE, OUT = A[0], A[1]
new()
X = lambda u: (u - 1027) / 200                                    # 200 pixels = 1 m; the floor is the foot of the big column
Z = lambda v: (1733 - v) / 200
# ---- materials, colours read off the picture
BLUE = dict(rough=.36, coat=.18)
blue = M('blue', '#0a2ab8', **BLUE).noise('Roughness', 1.2, .30, .42).edge('#5a78ff', 2.3, 1, .62).m
granite = M('granite', '#07082a', rough=.34, coat=.35).specks([(9, .11, '#5a60a8'), (15, .085, '#aab0ee')]).m
terrazzo = M('terrazzo', '#dedde9', rough=.24, coat=.7).specks([(7, .22, '#b3b2cc'), (10, .19, '#6b6a84'), (12, .20, '#2b2a40'), (19, .17, '#45445c')], rough=.8).m
steel = M('steel', '#a5a6bd', rough=.28, metal=1).noise('Roughness', 3, .2, .45, space='object').m
line = M('line', '#e9eaff', rough=.2, metal=1).m
# ---- the big column: turned, its waist and belly as measured
P = [(0, 0), (298, 1733), (159, 1485), (330, 1231), (159, 975), (303, 727), (303, 720), (0, 720)]
lathe('column', soften([(0, 0), (1.49, 0), (.795, Z(1485)), (1.65, Z(1231)), (.795, Z(975)), (1.515, Z(727)), (1.515, Z(720)), (0, Z(720))], [0, .02, .025, .03, .025, .012, .012, 0]), blue, n=200)
# ---- the M ring: an even band bent like an M, turned a little so its left side shows
yaw = .34
c = math.cos(yaw)
Cx = 1038
g = lambda u, v: ((u - Cx) / 200 / c, Z(v))
path = soften([g(806, 652), g(1292, 652), g(1292, 178), g(1046, 424), g(806, 170)], [.74, .74, .40, .34, .40], n=14, closed=True)
outer, inner = band(path, .238)
ring = prism('ring', outer, .80, blue, .10, [inner], seg=6)
ring.rotation_euler = (math.pi / 2, 0, yaw)
ring.location = (X(Cx) - .08, .05, 0)
# ---- small cone, and the steel diamond on it
k = X(600)
lathe('cone', soften([(0, 0), (.02, 0), (.585, Z(1034) - Z(1264)), (.585, Z(1027) - Z(1264)), (0, Z(1027) - Z(1264))], [0, 0, .008, .008, 0]), blue, (k, -.55, Z(1264)), 160)
zc, a = Z(951), .378
Vt = [(k, -.55, zc + a), (k, -.55, zc - a), (k + a, -.55, zc), (k, -.55 + a, zc), (k - a, -.55, zc), (k, -.55 - a, zc)]
mesh('diamond', Vt, [(0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 2), (1, 3, 2), (1, 4, 3), (1, 5, 4), (1, 2, 5)], steel, bevel=.004)
for i, j in ((0, 5), (1, 5), (2, 5), (4, 5), (0, 2), (0, 4), (1, 2), (1, 4)):
    tube('diamond_line', [Vt[i], Vt[j]], .0065, line, 8)
# ---- granite hexagon, seen from its front left
hx = [(445, 1268), (612, 1268), (694, 1498), (610, 1731), (445, 1731), (363, 1498)]
yw = -.50
cw = math.cos(yw)
h0 = 528
o = prism('hexagon', soften([((u - h0) / 200 / cw, Z(v)) for u, v in hx], .07, closed=True), 1.46, granite, .03, seg=5)
o.rotation_euler, o.location = (math.pi / 2, 0, yw), (X(h0) + .345, -.55 + .02, 0)
# ---- the jack: three thick rods through one point, and the ridged ball resting in it
J = V((X(1497), -.75, Z(1484)))
r = .40
RODS = []
def rod(u0, v0, y0, u1, v1, y1):
    a_, b_ = V((X(u0), J.y + y0, Z(v0))), V((X(u1), J.y + y1, Z(v1)))
    d = (b_ - a_).normalized()
    RODS.append(tube('rod', [a_ - d * .345, b_ + d * .345], r, terrazzo, 48, .62))
rod(1236, 1276, .10, 1716, 1676, -.25)
rod(1284, 1650, -.30, 1686, 1312, .30)
rod(1568, 1308, -.75, 1424, 1658, .75)
fuse(RODS, .022, 9, 'jack')
B = ball('ball', (X(1497), -.45, Z(1217)), .69, None, ridges=(13, .026, (-.50, -.42, .76), .30))
B.data.materials.append(M('ball', '#1230c4', **BLUE).edge('#5a78ff', 2.3, 1, .5).m)
# the polished rim down the granite's front edge
n_ = V((math.sin(-yw) * -1, -math.cos(yw), 0))
o.rotation_euler
M0 = Matrix.Translation(o.location) @ Matrix.Rotation(yw, 4, 'Z')
E = [M0 @ V(((u - h0) / 200 / cw, -.73 + .012, Z(v))) for u, v in ((606, 1273), (688, 1498), (605, 1727))]
tube('rim', [E[0], E[1]], .024, line, 12)
tube('rim', [E[1], E[2]], .024, line, 12)
# ---- studio light: tall soft boxes each side draw the bright outlines; a soft front fill
world((.66, .74, 1), .26, seen=(1, 1, 1))
softbox((-8, .5, 4.5), (0, 0, 3.5), (1.8, 9), 520, (.84, .89, 1))      # left: the long soft stripe
softbox((8, 1.5, 4.5), (0, 0, 3.5), (1.8, 9), 560, (.84, .89, 1))      # right
softbox((-3, 7, 9), (0, 0, 3), (6, 3), 420, (.84, .89, 1))             # behind and above: the bright outlines
softbox((-3.4, -8, 9), (.5, 0, 2.5), (1.6, 1.6), 260)                  # small key: the sharp glints on the stone
softbox((-6.5, -7, 9), (1, 0, 1.5), (1.1, 6), 380)                      # the long stripe on each stone rod
softbox((1, -12, 3), (0, 0, 3), (8, 6), 380, seen=False)               # front fill, kept out of the reflections
camera((X(1000), -150, Z(1000)), (X(1000), 0, Z(1000)), 540)
finish(OUT, MODE, 720, 720, 32, view='Standard', save=A[2] if len(A) > 2 else None)
