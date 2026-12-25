"""All aircraft for pixelkit. x forward, y to the right, z up; 0 is the middle of the 1x cell and the fuselage axis.

Airliners share one builder: a round fuselage with flat tone bands, plates for wings and tail, pods for engines.
A plate is a list of (y, leading edge x, trailing edge x). All sizes were read off the 1x sprites.
"""
import numpy as np
from pixelkit import IDS, RAMPS, Pen, between, dimetric
from spritekit import box, cut, cyl, ellipsoid, intersect, mirror_y, prism, smooth_union, union

SIZE = (80, 80)


# --- shapes ---
class Body:
    """Fuselage: elliptical nose, straight middle, tail cone that keeps its back straight."""

    def __init__(self, tail, nose, r, ln, lt, rt=.5, lift=.75, droop=0.0, flat=1.0):
        self.__dict__.update(tail=tail, nose=nose, r=r, ln=ln, lt=lt, rt=rt, lift=lift, droop=droop, flat=flat)
        ex = ellipsoid((nose - ln, 0, 0), (ln, r, r * flat))

        def f(p):
            x, y, z = p.T
            rad, mid = self.radius(x), self.axis(x)
            d = np.hypot(y, (z - mid) / flat) - rad
            tube = np.maximum(np.maximum(d, x - (nose - ln)), tail - x) * .8
            q = np.column_stack([x, y, z - np.where(x > nose - ln, mid, 0)])
            return np.minimum(tube, ex(q) * .9)
        self.sdf = f

    def radius(self, x):
        t = np.clip((self.tail + self.lt - x) / self.lt, 0, 1)
        u = np.clip((x - self.nose + self.ln) / self.ln, 0, .995)
        return (self.rt + (self.r - self.rt) * (1 - t ** 1.7)) * np.sqrt(1 - u ** 2)

    def axis(self, x):
        t = np.clip((self.tail + self.lt - x) / self.lt, 0, 1)
        back = (self.r - (self.rt + (self.r - self.rt) * (1 - t ** 1.7))) * self.lift
        u = np.clip((x - self.nose + self.ln) / self.ln, 0, 1)
        return back - self.droop * u ** 2


def edges(sect, y):
    ys, le, te = np.array(sect, float).T
    return np.interp(y, ys, le), np.interp(y, ys, te)


def plate(sect, z0, dihedral=0.0, t=.32):
    """Left and right half of a wing."""
    pts = [(le, y) for y, le, _ in sect] + [(te, y) for y, _, te in reversed(sect)]
    pts = [(le, y - (5 if i in (0, len(pts) - 1) else 0)) for i, (le, y) in enumerate(pts)]
    flat = prism(2, pts, -t, t, .08)

    def f(p):
        a = np.abs(p[:, 1])
        return flat(np.column_stack([p[:, 0], a, p[:, 2] - z0 - dihedral * a])) * .95
    return f


def upright(poly, t=.35, y=0.0):
    return prism(1, poly, y - t, y + t, .08)


def shift(f, x=0, y=0, z=0):
    return lambda p: f(p - np.array([x, y, z], float))


def pod(x0, x1, y, z, r, hollow=True):
    """Engine nacelle along x, open at the front."""
    body = intersect(ellipsoid(((x0 * .4 + x1 * .6), y, z), ((x1 - x0) * .95, r, r)), box(x0, x1, y - 9, y + 9, z - 9, z + 9))
    return cut(body, cyl(0, (x1, y, z), r * .62, .8)) if hollow else body


# --- paint ---
def white(p, where, base=10.6):
    p.shade(where, "grey", base, 1.8, 2.6, .8)


def blue(p, where, base=3.0):
    p.shade(where, "cc", base, 1.5, 1.9, .1)


def tone(p, where, ramp, base):
    if ramp == "cc":
        blue(p, where, base)
    else:
        p.shade(where, ramp, base, 1.8, 2.6, .8)


def paint_plate(p, who, sect, base=7, ramp="grey", tip=None, root=0.0, flap=.26, rim=3, cuts=()):
    """Flat tone, a light leading edge, one hinge line, a shadow along the fuselage."""
    here = p.who == who
    y = np.abs(p.y)
    le, te = edges(sect, y)
    chord = np.maximum(le - te, .1)
    c = (p.x - te) / chord
    top = here & (p.nz > .5)
    p.put(here, ramp, base - (4 if ramp == "grey" else 2))
    tilt = np.rint(1.6 * p.east) if ramp == "grey" else np.rint(p.east)
    p.put(top, ramp, base + tilt)
    if root:
        p.add(top & (y < root), -2 if ramp == "grey" else -1)
    out = max(s[0] for s in sect)
    if flap:
        p.add(top & (c < flap), 1)
        line = top & between(p.x, te + flap * chord - .02, te + flap * chord + .27) & between(y, root, out * .96)
        p.add(line, -3 if ramp == "grey" else -2)
        for at in cuts:
            p.add(top & (c < flap) & between(y, at * out, at * out + .27), -3)
    p.add(top & (p.x > le - .42), rim)
    if tip:
        end = here & (y > out - tip[2])
        p.put(end, tip[0], tip[1] + tilt)
        p.add(p.border(end & top, "t"), 1)


def paint_fin(p, who, base=2, ramp="cc", hinge=None, light=2):
    here = p.who == who
    p.shade(here, ramp, base, 1.4 if ramp == "cc" else 2.4, .6, 0)
    if hinge:
        (x0, z0), (x1, z1) = hinge
        x = x0 + (p.z - z0) / (z1 - z0) * (x1 - x0)
        p.add(here & (np.abs(p.ny) > .6) & between(p.x, x, x + .27), -1 if ramp == "cc" else -3)
    front = "t" if not p.flank else "tr" if p.flank > 0 else "tl"
    p.add(p.border(here, front), light)


def paint_pods(p, who, ramp="cc", base=2.4, dark=0, ring=None):
    here = p.who == who
    tone(p, here, ramp, base)
    front = here & (p.nx > .75)
    p.add(front, 2)
    p.put(front & ~p.border(front), "grey", dark)
    p.put(here & (p.nx < -.75), "grey", 2)
    if ring is not None:
        p.add(p.seam(ring, here), -2)


def portholes(p, who, where, x0, x1, pitch=1.5, wide=.78, high=3, ramp="glass", value=0):
    """A row of windows, all of the same shape, on the side we look at. where(x) gives (y, z) of the row.
    The pitch is bent to whole pixels, so that a diagonal row climbs in even steps."""
    if not p.flank:
        return
    diagonal = p.view % 2
    px = 2 * round(pitch * 2.828 / 2) if diagonal else round(pitch * 4)
    pitch, w = px / (2.828 if diagonal else 4), max(round(wide * (2.9 if diagonal else 4)), 2)
    for k in range(int((x1 - x0) / pitch)):
        x = x0 + k * pitch
        y, z = where(x)
        if k == 0:
            fx, fy = p.project((x, p.flank * y, z)) % 1  # one rounding for the whole row
        sx, sy = p.project((x, p.flank * y, z)) - (fx, fy)
        i, j = int(round(sx)), int(round(sy))
        for a in range(w):
            for b in range(high):
                if 0 <= j + b < p.h and 0 <= i + a < p.w and p.who[j + b, i + a] == who and abs(p.x[j + b, i + a] - x) < 2:
                    p.kind[j + b, i + a], p.val[j + b, i + a] = IDS.index(ramp), value


def cabin(p, b, who, top=("cc", 3), stripe=None, belly=("grey", 6), windows=(.02, .24), start=None, stop=None, glass=(.3, .68),
          pitch=1.5, wide=.78, doors=(), split=-.18, brow=.72, pane_=("glass", 0)):
    """The fuselage: tone bands, window line, doors and the flight deck."""
    here = p.who == who
    r, mid = np.maximum(b.radius(p.x), .1), b.axis(p.x)
    h = (p.z - mid) / (r * b.flat)
    tone(p, here, *top)
    tone(p, here & (h < split), *belly)
    if stripe:
        band = here & between(h, stripe[2], stripe[3])
        p.put(band, stripe[0], np.maximum(stripe[1] + np.rint(1.2 * p.east), 0))
    side = here & (np.abs(p.ny) > .4)
    start = b.tail + b.lt * .85 if start is None else start
    stop = b.nose - b.ln * 1.05 if stop is None else stop
    top_ = windows[1]
    high = max(int(round((windows[1] - windows[0]) * b.r * b.flat * 3.6)), 2)
    portholes(p, who, lambda x: (float(b.radius(x)) * (1 - top_ ** 2) ** .5, float(b.axis(x) + top_ * b.radius(x) * b.flat)),
              start, stop, pitch, wide, high, *pane_)
    for at in doors:
        door = side & between(p.x, at, at + 1.15) & between(h, windows[0] - .3, windows[1] + .28)
        tone(p, door, *top)
        p.add(p.border(door), -2)
    # flight deck: a dark band around the nose, with posts
    g = (p.z - mid) / (b.r * b.flat)  # against the full radius, so that the band runs level around the nose
    pane = here & between(g, *glass) & between(p.x, b.nose - b.ln * brow, b.nose)
    p.put(pane, "glass", np.where(p.border(pane, "t"), 0, 1))
    a = np.abs(np.arctan2(p.y, np.maximum(p.x - (b.nose - b.ln), .01)))
    p.put(pane & (np.abs(p.y) < .16), "glass", 5)
    p.put(pane & between(a, .62, .74), "glass", 5)


def liner(view, b, wing, tail, fin, pods=None, extra=(), zw=0.0, dw=.06, zt=0.0, dt=.03, hang=True):
    """Parts in fixed order: 0 body, 1 wing, 2 tail plane, 3 fin, 4 engines, 5 pylons, then extra ones."""
    nothing = box(200, 201, 200, 201, 200, 201)
    shapes = [b.sdf, plate(wing, zw, dw), plate(tail, zt, dt, .28), upright(fin, .48)]
    if pods:
        shapes.append(mirror_y(union(*[pod(*q) for q in pods])))
        pylons = []
        for x0, x1, y, z, _ in pods:
            at = zw + dw * y
            if not hang:  # on the side of the fuselage
                pylons.append(box(x0 + 1.5, x1 - 2, 2, y, z - .4, z + .4))
                continue
            pylons.append(box(x0 + .6, x0 * .3 + x1 * .7, y - .22, y + .22, min(z, at), max(z, at) + .01))
        shapes.append(mirror_y(union(*pylons)))
    else:
        shapes += [nothing, nothing]
    p = Pen(shapes + list(extra), view, matrix=dimetric(view, SIZE), size=SIZE)
    p.put(p.who == 5, "grey", 4)
    return p


def props(p, pods, value=2):
    """Spinner in front of each engine."""
    for x0, x1, y, z, _ in pods:
        for s in (-1, 1):
            p.wire([(x1 + .1, s * y, z), (x1 + 1.0, s * y, z)], "grey", value, 2, only=p.who != 0)


# --- the airliners ---
def lb8(view):
    b = Body(-20.5, 21, 3.6, 6.5, 13, .7)
    wing = [(0, 9, .4), (4, 8.6, .4), (19.5, 3, -1.2)]
    tail = [(0, -16.5, -21), (7.4, -18.6, -21.6)]
    fin = [(-8.6, 3), (-13, 5), (-16, 11.6), (-21, 11.6), (-20, 2)]
    pods = [(3.6, 9.6, 6.2, -.2, 1.35), (2.8, 8.4, 10.6, -.3, 1.35)]
    p = liner(view, b, wing, tail, fin, pods, zw=2.6, dw=-.06, zt=11.6, dt=-.02)
    cabin(p, b, 0, ("cc", 3), belly=("cc", 1.6), doors=(12.4, -9), split=-.3)
    paint_plate(p, 1, wing, 7, tip=("grey", 12, .7), cuts=(.55,))
    paint_plate(p, 2, tail, 8, flap=.3)
    paint_fin(p, 3, 10, "grey", ((-18.4, 3), (-19.6, 11.6)))
    paint_pods(p, 4, "grey", 10.4)
    return p


def darwin300(view):
    b = Body(-32, 33.6, 4.3, 8, 19, .8)
    wing = [(0, 17, -5), (4, 15, -5), (12, 6.6, -5.4), (32.4, -12.4, -16)]
    tail = [(0, -21, -29), (3, -22, -29), (12.8, -29, -32.4)]
    fin = [(-17, 3), (-20, 4.4), (-29.4, 14.6), (-34, 14.6), (-31, 2.6)]
    pods = [(5.6, 13, 12.4, -3.5, 1.7), (-2.6, 4.6, 21.6, -2.9, 1.7)]
    b.sdf = smooth_union(1.6, b.sdf, ellipsoid((18.4, 0, 2.6), (12.5, 2.9, 3.0)))
    p = liner(view, b, wing, tail, fin, pods, zw=-2.2, dw=.1, zt=1.2, dt=.08)
    cabin(p, b, 0, ("cc", 4.6), stripe=("grey", 13, -.3, -.12), windows=(-.08, .1), doors=(23.4, 8, -9, -20.4), split=-.42,
          glass=(.52, .84), brow=.78)
    portholes(p, 0, lambda x: (2.9 * (1 - ((x - 18.4) / 12.5) ** 2) ** .5, 3.7), 11, 25.6)
    paint_plate(p, 1, wing, 6, tip=("cc", 3, 1.9), root=6, cuts=(.42, .7))
    paint_plate(p, 2, tail, 5, flap=.3, root=3)
    paint_fin(p, 3, 1.8, hinge=((-28.6, 3), (-32.4, 14.6)))
    paint_pods(p, 4, "cc", 2)
    return p


def haugan(view):
    b = Body(-37, 36.6, 2.15, 15, 20, .3, .35, 1.0)
    wing = [(0, 20, -21), (2.5, 14, -21), (5.5, 2, -21), (9, -4.5, -21), (14, -10.5, -21.2), (17.8, -16.6, -21.6)]
    nowhere = [(0, -100, -101), (1, -100, -101)]
    fin = [(-12, 1.6), (-20, 4), (-26.6, 11.4), (-31.6, 11.4), (-31, 1.2)]
    boxes = mirror_y(box(-22.2, -11, 5.4, 9.2, -2.9, -1.1, .1))
    p = liner(view, b, wing, nowhere, fin, None, [boxes], zw=-.9, dw=-.03)
    cabin(p, b, 0, ("grey", 11.4), belly=("grey", 11), stripe=("cc", 3, -.45, .3), pane_=("grey", 1), windows=(-.2, .12), start=-18, stop=21,
          glass=(.4, .8), brow=.62, pitch=1.4, wide=.7, doors=(17, -3), split=-.45)
    blue(p, (p.who == 0) & (p.x > 29), 2.6)
    p.add(p.seam(29, p.who == 0), -1)
    paint_plate(p, 1, wing, 13, flap=.09, rim=1, cuts=(.33, .62), root=2.8)
    paint_fin(p, 3, 2, hinge=((-28.6, 1.4), (-30.2, 11.4)))
    here = p.who == 6
    p.put(here, "grey", 3)
    ends = here & (np.abs(p.nx) > .7)
    p.put(ends, "grey", 0)
    p.put(p.border(ends, "lr"), "grey", 4)
    return p


def count_(view):
    b = Body(-19.5, 20.6, 3.35, 6, 13, .7)
    wing = [(0, 6.4, -3.6), (4, 6, -3.2), (23.4, 3.2, -.2)]
    tail = [(0, -13.8, -18.4), (8.4, -16.6, -18.8)]
    fin = [(-9, 3), (-13.6, 4.6), (-16.2, 10.6), (-19.4, 10.8), (-20.6, 8), (-19, 2.2)]
    pods = [(1, 9.4, 6.8, -.9, 1.15), (0, 8.4, 11.9, -.5, 1.15)]
    p = liner(view, b, wing, tail, fin, pods, zw=-1.7, dw=.08, zt=1.8, dt=.1)
    cabin(p, b, 0, ("grey", 11.6), belly=("cc", 3), pane_=("grey", 0), windows=(-.14, .14), doors=(12, -10.4), split=.24, glass=(.36, .74))
    paint_plate(p, 1, wing, 7, root=4.6, cuts=(.55,))
    paint_plate(p, 2, tail, 6, flap=.35)
    paint_fin(p, 3, 2.2, hinge=((-17, 3), (-17.8, 10.6)))
    paint_pods(p, 4, "grey", 8, dark=2)
    props(p, pods)
    return p


def u52(view):
    b = Body(-14, 13.2, 2.75, 2.6, 13, .6, flat=1.1)
    wing = [(0, 6.4, -.4), (4, 6, -.4), (15, 3.4, .2), (15.8, 2.4, .8)]
    tail = [(0, -10, -13.4), (5.8, -11, -13.6)]
    fin = [(-8, 2.2), (-11.4, 8), (-13.6, 8.6), (-14.6, 6.6), (-13.8, 1.6)]
    pods = [(3, 9.2, 5.2, -1.3, 1.25)]
    nose = cyl(0, (13.4, 0, -.2), 1.9, 1.3, .5)
    gear = mirror_y(union(cyl(1, (6.6, 3.4, -4.2), 1.15, .4, .1), box(6.1, 7.1, 3.2, 3.6, -4, -1)))
    p = liner(view, b, wing, tail, fin, pods, [nose, gear], zw=-1.7, dw=.09, zt=2, dt=.02)
    cabin(p, b, 0, ("cc", 2.6), belly=("cc", 1), windows=(.02, .3), pitch=1.9, wide=1.0, doors=(-5.4,), split=-.4,
          glass=(.4, .82), brow=1.35, start=-3)
    skin = (p.who == 0) & (p.nz > .45)  # corrugated skin: a few lengthwise lines
    for at in (-1.5, 0, 1.5):
        p.add(p.level(p.y, at, skin) if p.view in (2, 6) else p.upright(p.y, at, skin), -1)
    paint_plate(p, 1, wing, 10, root=3.4, flap=.3, rim=2, cuts=(.5,))
    top = (p.who == 1) & (p.nz > .5)
    for at in (6.6, 9.2, 11.8):
        p.add(top & between(np.abs(p.y), at, at + .27), -1)
    paint_plate(p, 2, tail, 10, flap=.4, rim=2)
    paint_fin(p, 3, 1.6, hinge=((-12, 2), (-12.4, 8.4)))
    paint_pods(p, 4, "grey", 3.2, dark=1)
    p.shade(p.who == 6, "grey", 2.4, 1.5, 2, 0)
    p.put((p.who == 6) & (p.nx > .8), "grey", 1)
    p.put(p.who == 7, "grey", 1)
    p.put((p.who == 7) & (np.abs(p.ny) > .7) & (np.hypot(p.x - 6.6, p.z + 4.2) < .5), "grey", 6)
    props(p, pods, 4)
    p.wire([(14.8, 0, -.2), (15.6, 0, -.2)], "grey", 4, 2)
    return p


def dart(view):
    b = Body(-26, 27.4, 3.05, 7, 14, .9)
    wing = [(0, 8, -6.4), (4, 5.2, -6.4), (18.8, -6.6, -10)]
    tail = [(0, -20.4, -26), (5.9, -24, -27.2)]
    fin = [(-11, 2.4), (-15, 4.2), (-21.6, 11.6), (-26.4, 11.6), (-24.6, 2)]
    pods = [(-19.2, -10.2, 4.0, 1.0, 1.35)]
    duct = intersect(ellipsoid((-17, 0, 3.7), (12, 1.5, 1.6)), box(-24, -10.4, -3, 3, 0, 9))
    p = liner(view, b, wing, tail, fin, pods, [duct], zw=-1.7, dw=.05, zt=11.6, dt=-.02, hang=False)
    cabin(p, b, 0, ("cc", 3.3), belly=("grey", 7), windows=(.0, .24), start=-8, doors=(18.4, -9.6), split=-.3, glass=(.34, .74))
    p.shade(p.who == 5, "cc", 2, 1, 1, 0)
    paint_plate(p, 1, wing, 7, root=4.2, cuts=(.56,))
    paint_plate(p, 2, tail, 8, flap=.35)
    paint_fin(p, 3, 2, hinge=((-22.8, 2.6), (-25, 11.6)))
    paint_pods(p, 4, "cc", 2.8, ring=-13)
    blue(p, p.who == 6, 2.8)
    p.put((p.who == 6) & (p.nx > .75), "grey", 0)
    return p


def lb10(view):
    b = Body(-29, 31.4, 4.05, 8, 18, .8)
    wing = [(0, 13.4, -6), (4, 11, -6), (11, 4.6, -6.2), (27, -10, -14)]
    tail = [(0, -17.6, -26), (3, -19, -26), (12.8, -26.4, -30)]
    fin = [(-21, 6.6), (-26.4, 15), (-30.6, 15), (-28.2, 6)]
    pods = [(3.8, 11, 10.4, -2.9, 1.65)]
    duct = cut(union(cyl(0, (-21.6, 0, 5.7), 1.75, 6.6, .3), box(-26, -16.4, -.35, .35, 2, 5)), cyl(0, (-14.8, 0, 5.7), 1.2, 1))
    p = liner(view, b, wing, tail, fin, pods, [duct], zw=-2, dw=.1, zt=1, dt=.12)
    cabin(p, b, 0, ("cc", 2.9), belly=("grey", 7), windows=(-.02, .18), doors=(22, 7, -9), split=-.34, glass=(.4, .74))
    paint_plate(p, 1, wing, 7, root=5.4, cuts=(.45, .72))
    paint_plate(p, 2, tail, 6, flap=.3, root=2.6)
    paint_fin(p, 3, 1.8, hinge=((-26.4, 6.4), (-29.2, 15)))
    paint_pods(p, 4, "grey", 11, ring=6.4)
    blue(p, p.who == 6, 2.8)
    p.put((p.who == 6) & (p.nx > .75) & (np.hypot(p.y, p.z - 5.7) < 1.25), "grey", 0)
    p.put((p.who == 6) & (p.nx < -.75), "grey", 2)
    p.add(p.seam(-17.6, p.who == 6), -1)
    return p


def darwin200(view):
    b = Body(-32, 32.4, 4.0, 8, 19, .8)
    wing = [(0, 15.4, -6), (4, 13, -6), (11, 5.6, -6), (32, -9.8, -13.4)]
    tail = [(0, -20.6, -28), (3, -21.6, -28), (10.6, -27.6, -31)]
    fin = [(-16, 2.8), (-20, 4.2), (-27.6, 14.4), (-32.2, 14.4), (-30, 2.4)]
    pods = [(6.4, 14.2, 10, -2.7, 1.8)]
    p = liner(view, b, wing, tail, fin, pods, zw=-2, dw=.11, zt=1.4, dt=.1)
    cabin(p, b, 0, ("grey", 11.6), stripe=("cc", 2.4, -.12, .22), belly=("grey", 7), windows=(-.04, .15), doors=(22.6, 5, -10, -20),
          split=-.32, glass=(.36, .7))
    paint_plate(p, 1, wing, 7, tip=("cc", 3, 1.9), root=5.4, cuts=(.45, .72))
    paint_plate(p, 2, tail, 3, "cc", flap=.3, rim=1, root=2.6)
    paint_fin(p, 3, 1.8, hinge=((-27.6, 2.8), (-30.8, 14.4)))
    paint_pods(p, 4, "cc", 2.2, ring=9)
    return p


def lb3(view):
    b = Body(-15.6, 17.2, 2.6, 5.4, 11, .5)
    wing = [(0, 6.4, -3), (4.6, 6.2, -3), (22.6, 1.2, -1.9)]
    tail = [(0, -11.4, -15.2), (6, -13.4, -15.4)]
    fin = [(-7.6, 2), (-10.6, 3.2), (-13.2, 7.8), (-15.6, 8), (-16.4, 6), (-15.2, 1.2)]
    pods = [(-.6, 9.2, 5.3, -1.0, 1.35)]
    p = liner(view, b, wing, tail, fin, pods, zw=-1.5, dw=.09, zt=1.2, dt=.03)
    cabin(p, b, 0, ("cc", 3.2), belly=("grey", 8), windows=(-.06, .24), doors=(-7.6,), split=-.3, glass=(.34, .78))
    paint_plate(p, 1, wing, 7, tip=("cc", 3, 1.6), root=3.4, cuts=(.55,))
    paint_plate(p, 2, tail, 7, flap=.4)
    paint_fin(p, 3, 2.2, hinge=((-13.4, 2), (-14, 7.8)))
    paint_pods(p, 4, "grey", 5.6, dark=2)
    props(p, pods)
    return p


# --- helicopters; the rotor is a separate sprite ---
def start(view, parts):
    return Pen(parts, view, matrix=dimetric(view, SIZE), size=SIZE)


def tricario(view):
    b = Body(-13, 11.4, 3.4, 5, 13, 1.5, .55, .4)
    boom = prism(1, [(-5, 2.4), (-5, -1.6), (-18.6, 1.6), (-20.6, 5.8), (-19, 5.8), (-16.6, 2.9)], -.75, .75, .35)
    hump = ellipsoid((1.6, 0, 3.0), (5.2, 2.0, 2.1))
    pods = mirror_y(union(ellipsoid((2.4, 5.1, -2.2), (3.6, 1.1, 1.2)), box(1.4, 3.6, 2, 5, -2.5, -1.8)))
    wheel = cyl(1, (8, 0, -3.7), .6, .3)
    mast = cyl(2, (1.6, 0, 5.2), .4, .7)
    p = start(view, [b.sdf, boom, hump, pods, wheel, mast])
    cabin(p, b, 0, ("grey", 11.6), belly=("cc", 2.4), windows=(-.02, .32), pitch=1.9, wide=1.1, start=-4.6, stop=5.4, split=.02,
          glass=(.05, .78), brow=.7)
    white(p, p.who == 1)
    blue(p, (p.who == 1) & (p.z < .2 - (p.x + 5) * .2), 2.4)
    blue(p, p.who == 2, 2.2)
    p.put((p.who == 2) & between(p.x, 4.4, 6) & (p.z > 3.2), "grey", 1)
    p.add(p.seam(-.4, p.who == 2), -1)
    blue(p, p.who == 3, 2.2)
    p.put(p.who == 4, "grey", 1)
    p.shade(p.who == 5, "grey", 4, 2, 2, 0)
    for a, b_, ramp, v in ((-1.2, 3.2, "grey", 13), (3.2, 4.6, "cc", 3)):  # tail rotor
        p.wire([(-20, a, 6.1 - .1 * a), (-20, b_, 6.1 - .1 * b_)], ramp, v, 2)
    return p


def guru_x2(view):
    b = Body(-11, 13.8, 3.6, 5, 9, 1.5, .5, .6, 1.12)
    boom = prism(1, [(-5, 2.6), (-5, -1.4), (-14, .2), (-16, 1.2), (-20.6, 6.8), (-18.6, 6.8), (-14.6, 2.9)], -.7, .7, .3)
    roof = ellipsoid((1.6, 0, 3.7), (6, 2.2, 1.7))
    hub = union(cyl(2, (2.4, 0, 5.7), .9, .7, .2), box(-3.6, -1.0, -.6, .6, 3.4, 5.2, .3))
    pods = mirror_y(intersect(ellipsoid((.6, 3.7, -2.7), (7, 1.7, 1.4)), box(-5, 7, 0, 9, -9, 9)))
    wheel = union(cyl(1, (9.4, 0, -4), .6, .3), mirror_y(cyl(1, (-2.4, 3.9, -4.4), .6, .3)))
    p = start(view, [b.sdf, boom, roof, hub, pods, wheel])
    cabin(p, b, 0, ("cc", 4), belly=("cc", 2), windows=(-.02, .3), pitch=1.9, wide=1.1, start=-5.6, stop=6.6, split=-.35,
          glass=(-.05, .74), brow=.55)
    blue(p, p.who == 1, 3.2)
    p.add(p.border(p.who == 1, "t"), 1)
    white(p, p.who == 2, 10.4)
    p.put((p.who == 2) & (p.nx > .55), "grey", 2)
    blue(p, p.who == 3, 3)
    p.shade(p.who == 4, "grey", 7.6, 2.6, 2.4, 1)
    p.put(p.who == 5, "grey", 1)
    return p


# --- the far future ---
def pale(p, where, base=9.4):
    p.shade(where, "grey", base, 1.8, 2.2, .4)


def hyperdart(view):
    body = union(ellipsoid((8, 0, 0), (15, 6.2, 5.2)), intersect(ellipsoid((6, 0, 0), (19, 6.2, 5.2)), box(-8, 8, -9, 9, -9, 9)))
    wing = [(0, 11, -3), (5, 9, -3.6), (12, 3.4, -5.4), (16, .6, -6), (18, -3, -5)]
    tail = [(0, -7.4, -11.6), (5, -8.6, -12.8), (8.6, -11.4, -14)]
    struts = mirror_y(upright([(-4, 2), (-8.6, 9.6), (-12, 9.8), (-7.6, 0)], .45, 4.0))
    pods = mirror_y(union(*[pod(x - 4.6, x + .6, y, -2.4 + .02 * y, .85, False) for x, y in ((7.6, 9.6), (5.4, 12.2), (3.6, 14.8))]))
    p = start(view, [body, plate(wing, -1.6, .02), plate(tail, 9.7, .02), struts, pods])
    here = p.who == 0
    pale(p, here, 8.8)
    edge = 6.4 + .16 * p.y ** 2 - np.where(np.abs(p.y) < .9, 9, 0) * (p.nz > .3)
    front = here & (p.x > edge)
    blue(p, front, 3.2)
    p.put(here & (p.z < -2.6), "grey", 2)
    p.put(here & (p.nx < -.7), "grey", 4)
    p.put(here & (p.nx < -.7) & (np.hypot(np.abs(p.y) - 2.9, p.z) < 1.9), "grey", 1)
    p.put(front & between(p.x, 17.4, 20.6) & between(p.z, .8, 2.2), "glass", 0)
    p.add(p.seam(-1.4, here & (p.nz > .4)), -2)
    paint_plate(p, 1, wing, 10, root=6, rim=2, cuts=(.6,))
    paint_plate(p, 2, tail, 10, rim=2)
    p.shade(p.who == 3, "grey", 4, 2, 1, 0)
    blue(p, p.who == 4, 3)
    p.put((p.who == 4) & (p.nx < -.75), "grey", 0)
    return p


def dinger200(view):
    head = ellipsoid((12.6, 0, 0), (10.6, 6.6, 5.6))
    lobes = mirror_y(ellipsoid((-6.8, 6.3, 0), (12, 5.7, 5.3)))
    neck = ellipsoid((1, 0, -.6), (9, 4.4, 3.8))
    keel = union(ellipsoid((13.4, 0, -3.2), (9.2, 5.7, 4.6)), mirror_y(ellipsoid((-6, 6, -3.2), (10.6, 4.9, 4.4))))
    rail = union(prism(1, [(-24.6, 9.4), (5.8, 7.6), (11, 4.6), (11, 3.6), (4.6, 6.4), (-20.6, 8)], -.7, .7, .2),
                 prism(1, [(-24.6, 9.4), (-20.4, 9.2), (-16, 0), (-19.4, -1)], -.7, .7, .2))
    wing = [(0, 1, -11.6), (12, -1, -12), (18, -5, -12.6), (21.6, -8.6, -12.6)]
    p = start(view, [head, lobes, neck, keel, rail, plate(wing, -6.6, .1)])
    for k, base in ((0, 4), (1, 4.2), (2, 1.2)):
        blue(p, p.who == k, base)
    p.add(p.seam(-13.6, p.who == 1), -1)
    p.add(p.seam(-.6, p.who == 1), -1)
    p.shade(p.who == 3, "grey", 2.4, 1, 1, 0)
    blue(p, p.who == 4, 1.8)
    p.add(p.border(p.who == 4, "t"), 2)
    pane = (p.who == 0) & between(p.z, .9, 2.4) & (p.x > 17.6)
    p.put(pane, "glass", 0)
    p.put(p.border(pane, "b"), "cc", 6)
    portholes(p, 0, lambda x: (6.6 * (1 - ((x - 12.6) / 10.6) ** 2) ** .5, .3), 7, 17)
    portholes(p, 1, lambda x: (6.3 + 5.7 * (1 - ((x + 6.8) / 12) ** 2) ** .5, .3), -14, 0)
    paint_plate(p, 5, wing, 10, rim=2)
    return p


def dinger1000(view):
    mid = Body(-26.4, 35.6, 2.8, 12, 9, 1.2, .1).sdf
    side = mirror_y(shift(Body(-21, 20.8, 2.6, 8, 8, 1.1, .1).sdf, y=9.1))
    fins = [upright([(-10, 2), (-19.6, 11), (-22.6, 11), (-20.6, 1.6)], .5),
            mirror_y(upright([(-7, 1.8), (-16.4, 9), (-19.2, 9), (-17, 1.4)], .5, 9.1))]
    wing = [(0, 17, -16), (7, 14, -15.6), (11, 6, -14), (15, 3.4, -12.6), (20, 3.2, -9.6), (23, 5.4, -4), (24.8, 9.6, 5)]
    p = start(view, [mid, side, *fins, plate(wing, -1.4, 0)])
    for k in (0, 1):
        here = p.who == k
        blue(p, here, 3.6)
        p.put(here & (p.nx < -.75), "grey", 1)
        p.put(here & (p.z < 0) & (p.x > (13 if k == 0 else 0)) & (np.abs(p.ny) > .2), "glass", 0)
        p.add(p.seam(-4, here), -1)
    p.put((p.who == 0) & between(p.x, 27, 31) & (p.z > -.6), "glass", np.where(p.nz > .8, 1, 0))
    portholes(p, 0, lambda x: (2.7, .9), -14, 23)
    paint_fin(p, 2, 1)
    paint_fin(p, 3, 1)
    paint_plate(p, 4, wing, 12, rim=2)
    return p


def shuttle(view):
    body = ellipsoid((3, 0, 0), (21.8, 6.6, 5.0))
    wing = [(0, 13, -16), (8, 8.4, -15.6), (14, 4.6, -15.4), (19, 1.6, -14.6), (21.6, -2, -12.4), (22.8, -6, -9.6)]
    pods = mirror_y(cut(intersect(ellipsoid((-6.4, 16, 1.1), (9.4, 2.7, 2.1)), box(-13.4, .8, 0, 30, -9, 9)), box(-.4, 2, 14.4, 17.6, .2, 2)))
    p = start(view, [body, plate(wing, -1.4, .02, .4), pods])
    here = p.who == 0
    pale(p, here, 9)
    side = np.where(p.x > 3, p.nz - .25 * np.clip(p.nx, 0, 1), p.nz)
    p.put(here & (side < .5) & (p.x > -12), "glass", 0)
    p.put(here & (side < .02) & (p.x > 4), "grey", 3)
    spine = here & (np.abs(p.y) < 1.7) & between(p.x, -11, 13) & (p.z > 0)
    p.put(spine, "cc", 2)
    p.put(spine & (np.abs(p.y) < .85), "cc", 6)
    paint_plate(p, 1, wing, 6, "cc", rim=1, root=7.4, cuts=(.55,))
    pale(p, p.who == 2, 9.6)
    p.put((p.who == 2) & (p.nx > .75), "grey", 1)
    p.put((p.who == 2) & (p.nx < -.75), "grey", 2)
    p.add(p.seam(-9, p.who == 2), -2)
    return p


def a34(view):
    body = ellipsoid((3, 0, .6), (21, 6.4, 4.4))
    wing = [(0, 19, -22.6), (6, 13, -22.4), (10, 6.4, -22), (16, 1.4, -21), (23, -2, -19), (28, -5, -15.6), (31, -8, -12.4)]
    lets = mirror_y(prism(1, [(-8, .4), (-12.6, 5), (-14, 5), (-13, .4)], 30.2, 30.9, .1))
    pods = mirror_y(cut(intersect(ellipsoid((-10.6, 13.4, 1.8), (11, 2.6, 2.1)), box(-19.4, -3.2, 0, 30, -9, 9)), box(-4.4, 0, 11.9, 14.9, 1, 2.8)))
    p = start(view, [body, plate(wing, -1, .03, .5), lets, pods])
    here = p.who == 0
    blue(p, here, 3.0)
    p.add(here & (np.abs(p.y) < 1.3) & (p.nz > .8), 2)
    p.put(here & between(p.nz, .18, .5) & (p.x > -10), "glass", 0)
    p.put(here & (p.nz < .18) & (p.x > -10), "cc", 1)
    paint_plate(p, 1, wing, 6, "cc", rim=1, root=7, flap=.16, cuts=(.6, .8))
    blue(p, p.who == 2, 1)
    pale(p, p.who == 3, 9.6)
    p.put((p.who == 3) & (p.nx > .75), "grey", 1)
    p.put((p.who == 3) & (p.nx < -.75), "grey", 2)
    p.add(p.seam(-14.6, p.who == 3), -2)
    return p


def k6(view):
    b = Body(-23, 31, 3.6, 7, 10, 2.0)
    up = [(0, 8, -4), (4, 7.4, -4.2), (12, 3, -6.8), (20, -4, -11), (23, -8.6, -13)]
    low = [(0, 12, 0), (4, 11.2, -.4), (12, 6.6, -3), (20, -.4, -7.4), (23, -5, -9.6)]
    tail = [(0, -18, -23.4), (5, -19.6, -24.4), (8, -23, -25.6)]
    fin = upright([(-13, 2.6), (-20, 10.6), (-23.6, 10.6), (-19, 2)], .5)
    struts = mirror_y(union(*[box(x - 1.6, x + 1.4, y - .3, y + .3, -3.8, 1.8) for x, y in ((-1, 11), (-6, 17.6))]))
    p = start(view, [b.sdf, plate(up, 1.4, .05), plate(low, -4.0, .03), plate(tail, 10.7, .02), fin, struts])
    cabin(p, b, 0, ("cc", 4.4), belly=("cc", 1), windows=(-.05, .2), split=-.4, glass=(-.2, .55), brow=.9, stop=22)
    p.put((p.who == 0) & (p.x > 23) & (p.z < -.8), "grey", 3)
    paint_plate(p, 1, up, 10, rim=2, cuts=(.6,))
    paint_plate(p, 2, low, 9, rim=2, cuts=(.6,))
    paint_plate(p, 3, tail, 12, rim=1)
    p.shade(p.who == 4, "grey", 4, 1.6, .6, 0)
    blue(p, p.who == 5, 1.4)
    return p


def wide(view, ry, spine_end, fin_ramp, wing, outlets, dot):
    body = union(ellipsoid((8, 0, -.6), (17, ry, 4.5)), intersect(ellipsoid((8, 0, -.6), (24, ry, 4.5)), box(-9, 8, -20, 20, -9, 9)))
    spine = Body(-26, spine_end, 2.5, 9, 14, .5, .3)

    def up(p):
        return spine.sdf(p - np.array([0, 0, 3.0]))
    fin = upright([(-9, 4), (-17.6, 11.4), (-21.4, 11.4), (-19, 3)], .45)
    pipes = mirror_y(union(*[cyl(0, (-10.4, y, -1.4), 1.7, 3.6, .3) for y in outlets]))
    p = start(view, [body, up, fin, pipes, plate(wing, -3.4, .05, .4)])
    here = p.who == 0
    pale(p, here, 8.8)
    p.put(here & (p.nz < .42) & (p.x > -8), "grey", 5)
    p.put(here & (p.nz < .24) & (p.x > -8), "grey", 3)
    p.put(here & (p.nz < .24) & between(p.x, -8, 14), "glass", 0)
    p.add(p.seam(-4, here & (p.nz > .4)), -2)
    p.put(here & (p.nx < -.75), "grey", 4)
    blue(p, p.who == 1, 3.4)
    p.add(p.border(p.who == 1, "b"), -1)
    if dot:  # a blue hatch in front of the spine
        hatch = here & (np.hypot((p.x - 15) / 1.9, p.y / 1.5) < 1.5)
        blue(p, hatch, 3.6)
        p.add(p.border(hatch, "b"), -1)
    paint_fin(p, 2, 1.2 if fin_ramp == "cc" else 4, fin_ramp)
    pale(p, p.who == 3, 7.6)
    p.put((p.who == 3) & (p.nx < -.75), "grey", 1)
    p.add(p.seam(-12.4, p.who == 3), -2)
    paint_plate(p, 4, wing, 6, "cc", rim=1, flap=.2)
    return p


def k7(view):
    return wide(view, 8.6, 20.6, "cc", [(0, 14, -7), (7, 11, -8), (11, 4, -9.4), (13.4, -3, -9)], (4.9,), False)


def darwin700(view):
    return wide(view, 10.6, 9.6, "grey", [(0, 20, -3), (9, 18, -5), (14, 10, -7), (17.4, 1, -6.4)], (4.4, 8.4), True)


def k1(view):
    b = Body(-15.6, 19, 3.4, 6, 11, 1.4, .3, .8)
    wing = [(0, 7, -16), (6, 8, -15), (12, 9, -11.6), (17, 9.6, -6.4), (20.6, 10, 0), (22, 9.6, 5.6)]
    nose = ellipsoid((18.2, 0, -2.4), (5.8, 3.7, 3.0))
    lets = plate([(0, 20, 17), (6.6, 19, 17)], -2.8, 0, .3)
    pods = mirror_y(union(*[pod(6, 12, y, -3, 1.15) for y in (5.6, 8.8)]))
    p = start(view, [b.sdf, plate(wing, -.8, .02, .4), nose, lets, pods])
    cabin(p, b, 0, ("cc", 3.8), belly=("cc", 1), windows=(-.05, .2), split=-.3, glass=(2, 3), stop=9)
    p.put((p.who == 0) & between(p.x, 11, 16.6) & (p.z < 1.8), "glass", 0)
    p.put((p.who == 0) & (np.abs(p.y) < .8) & between(p.x, 0, 12) & (p.z > 0), "grey", 9)
    paint_plate(p, 1, wing, 11, rim=1, flap=.12, cuts=(.45, .7))
    blue(p, p.who == 2, .8)
    pale(p, p.who == 3, 8)
    paint_pods(p, 4, "grey", 8)
    return p


def rotor(frame):
    """Main rotor in plan, squashed 2:1: two blades, and the disc they sweep as a checkerboard like in 1x."""
    y, x = np.mgrid[0:320, 0:320]
    u, v = (x + .5) / 4 - 41, ((y + .5) / 4 - 42) * 2  # in the plane of the rotor
    blade = np.radians((-35, 40, 95, -38)[frame])
    along, across = u * np.cos(blade) + v * np.sin(blade), v * np.cos(blade) - u * np.sin(blade)
    r = np.hypot(u, v)
    img = np.empty((320, 320, 3), int)
    img[:] = (0, 0, 255)
    grey = np.array(RAMPS["grey"])
    behind = (np.arctan2(v, u) - blade) % np.pi  # angle behind either blade
    if frame:
        swept = (r < 14.6) & (r > 2.5) & (behind > np.pi - np.radians(42))
        img[swept & ((x + y) % 2 == 0)] = grey[2]
        img[(r < 14.6) & (r > 13.9) & (behind > np.pi - np.radians(42))] = grey[4]
    on = (np.abs(across) < .85) & (np.abs(along) < 14.2)
    img[on] = grey[8]
    img[on & (np.abs(along) > 12.6)] = grey[12]
    low = on & ~np.roll(on, -1, 0)
    img[low] = grey[4]
    hub = r < 1.9
    img[hub] = grey[11]
    img[hub & ~np.roll(hub, -1, 0)] = grey[3]
    return img


REAL = [lb8, darwin300, haugan, count_, u52, dart, lb10, darwin200, lb3, tricario, guru_x2]
FUTURE = [hyperdart, dinger200, dinger1000, shuttle, a34, k6, k7, darwin700, k1]
