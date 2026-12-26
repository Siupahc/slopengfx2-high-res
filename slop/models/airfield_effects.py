"""The windsock and the turning radar aerial of the airports at 4x. All positions were read off the 1x frames, times 4."""
import numpy as np

COMPANY = [(8, 24, 88), (12, 36, 104), (20, 52, 124), (28, 68, 140), (40, 92, 164), (56, 120, 188), (72, 152, 216), (100, 172, 224)]
LIGHT, GREY, MID, DARK, DEEP, BLACK = (176, 184, 196), (148, 148, 148), (116, 116, 116), (68, 76, 92), (36, 40, 68), (32, 24, 0)
RED, RED2, RED3 = (212, 52, 52), (160, 0, 0), (128, 0, 0)

# Middle line of the sock in every frame, from the pole to its tail, in 1x pixels.
SOCKS = [[(15, 9.4), (11.5, 9.8), (8.5, 11.6), (5.4, 13.8)], [(15, 8.4), (12, 9.2), (9, 11.6), (6.6, 14.6)],
         [(15, 9.4), (11.5, 9.4), (8, 10.9), (5.6, 13.8)], [(15, 9.2), (11.5, 10.3), (8.5, 11.2), (5.4, 12.6)]]


def curve(points, n=400):
    """A smooth line through the points."""
    p = np.array(points, float) * 4
    t, k = np.linspace(0, len(p) - 1, n), np.arange(len(p))
    fit = [np.polyfit(k, p[:, i], len(p) - 1) for i in (0, 1)]
    return np.stack([np.polyval(f, t) for f in fit], 1)


def windsock(frame):
    c = np.zeros((128, 128, 3), np.uint8)
    c[:] = (0, 0, 255)
    y, x = np.mgrid[0:128, 0:128] + .5
    line = curve(SOCKS[frame])
    step = np.gradient(line, axis=0)
    step /= np.hypot(*step.T)[:, None]
    d = np.hypot(x[..., None] - line[:, 0], y[..., None] - line[:, 1])
    k = d.argmin(-1)
    side = (x - line[k, 0]) * -step[k, 1] + (y - line[k, 1]) * step[k, 0]  # across the sock
    side = -side if step[0, 0] < 0 else side
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])[k]
    total = along.max()
    r = 7.6 - 2.4 * along / total
    inside = (np.abs(side) < r) & (k > 0) & (k < len(line) - 1)
    v = side / r
    tone = np.select([v < -.72, v < -.2, v < .35, v < .75], [5, 6, 5, 4], 3)
    seam = (along % 11 < 1.2) & (along > 4)
    tone = np.where(seam, tone - 1, tone)
    tone = np.where(along > total - 3, 2, tone)  # the open tail
    for t in range(8):
        c[inside & (tone == t)] = COMPANY[t]
    # Pole: light on the left, darker towards the ground.
    for i in range(36, 108):
        low = (i > 72) + (i > 100)
        c[i, 64:68] = [((200, 168, 148)[low],) * 3, ((168, 148, 132)[low],) * 3, ((148, 132, 116)[low],) * 3, (116,) * 3]
    c[34:37, 64:68] = (200, 200, 200)
    # Ring that holds the sock.
    a, b = line[0]
    ring = (np.abs(x - a - 1) < 1.2) & (np.abs(y - b) < 7.8)
    c[ring] = (80, 80, 80)
    c[int(b) - 5:int(b) - 3, int(a) + 1:65] = (80, 80, 80)
    c[int(b) + 4:int(b) + 6, int(a) + 1:65] = (80, 80, 80)
    return c


# Where the aerial points in every frame. Not even steps: the 1x draws the slanting frames along the 2:1 lines.
TURNS = [0, 26, 45, 90, 135, 154, 180, 206, 225, 270, 315, 334]


def radar(frame):
    """A slightly curved lattice of red and white bars, 104 wide and 44 high, on a post."""
    c = np.zeros((160, 160, 3), np.uint8)
    c[:] = (0, 0, 255)
    depth = np.full((160, 160), -1e9)

    def dot(x, y, d, colour, w=1, h=1):
        i, j = int(np.floor(y)), int(np.floor(x))
        for a in range(i, i + h):
            for b in range(j, j + w):
                if 0 <= a < 160 and 0 <= b < 160 and d >= depth[a, b]:
                    c[a, b], depth[a, b] = colour, d
    t = np.radians(TURNS[frame])
    axis, out = (np.sin(t), -np.cos(t)), (-np.cos(t), -np.sin(t))  # on the ground; y points at us

    def place(s, z):
        deep = 5 + 11 * np.cos(t) ** 8  # the 1x shows the curve only when it is seen from the side
        bulge = deep * (1 - (s / 52) ** 2) - deep / 4
        gx, gy = axis[0] * s + out[0] * bulge, axis[1] * s + out[1] * bulge
        return 80 + gx, 128 + gy / 2 - z, gy
    # Post.
    for z in range(0, 34):
        for k, colour in enumerate((DARK, DARK, GREY, LIGHT, LIGHT, MID)):
            low = z < 9
            dot(77 + k, 127 - z, -3, DEEP if low and k < 3 else DARK if low else colour)
    for k in range(-6, 7):
        dot(80 + k, 127, -2, BLACK)
        dot(80 + k, 126, -2, DEEP)
    # Thin upright ribs, then the bars across them, then both ends.
    for s in np.linspace(-52, 52, 14)[1:-1]:
        for z in np.arange(26, 67, .5):
            x, y, d = place(s, z)
            dot(x, y, d - 1, DARK)
    for k, z in enumerate((25, 33, 41, 49, 57, 66)):
        edge = k in (0, 5)
        for s in np.arange(-51 if edge else -52, 51.01 if edge else 52, .25):
            red = int((s + 52) // 8) % 2 == 0
            x, y, d = place(s, z)
            tones = ((RED, RED, RED2) if edge else (RED, RED2, RED3)) if red else ((LIGHT, LIGHT, GREY) if edge else (LIGHT, GREY, MID))
            if not edge and k > 2:  # the upper rows lie in the shade of the rim
                tones = (RED2, RED3, RED3) if red else (GREY, MID, DARK)
            for h, colour in enumerate(tones):
                dot(x, y - 1 + h, d, colour)
    for s, colours in ((-52, (GREY, LIGHT)), (52, (RED2, RED))):
        for z in np.arange(25, 67, .5):
            x, y, d = place(s, z)
            top = z > 52
            dot(x - 1, y, d + .5, (DARK if top else MID) if s < 0 else RED3)
            dot(x, y, d + .5, colours[0] if top else colours[1])
            dot(x + 1, y, d + .5, colours[0])
    return c


def sheet(small, draw, n, w):
    """All frames in the layout of the 1x sheet."""
    from PIL import Image
    out = np.kron(np.asarray(small.convert("RGB")), np.ones((4, 4, 1), np.uint8))
    for k in range(n):
        out[4:4 + w, 4 + k * (w + 4):4 + k * (w + 4) + w] = draw(k)
    return Image.fromarray(out)
