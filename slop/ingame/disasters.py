"""Cheats in an uncompressed savegame (savegame_format = none) to see the vehicles of disasters.
python disasters.py start SAVE OUT DAYS [SEED]   starts a disaster the next day; the month ends DAYS days later, when the game saves again
python disasters.py look SAVE [NUMBER]           moves the main view to disaster vehicle NUMBER and prints all of them"""
import datetime
import sys

SIZES = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 6: 4, 7: 8, 8: 8, 9: 2}  # kinds of numbers, bytes
SIGNED = 1, 3, 5, 7
KINDS = {0: "zeppelin", 2: "small UFO", 4: "fighter", 6: "helicopter", 9: "big UFO", 11: "big UFO destroyer", 13: "small submarine", 14: "big submarine"}
mode, path = sys.argv[1:3]
data = bytearray(open(path, "rb").read())
assert data[:4] == b"OTTN", "not an uncompressed savegame"


def gamma(at):
    """OpenTTD's numbers of variable length: value, place after it."""
    b = data[at]
    n = 1 if b < 0x80 else 2 if b < 0xC0 else 3 if b < 0xE0 else 4 if b < 0xF0 else 5
    v = b & (0xFF >> n) if n < 5 else 0
    for k in range(1, n):
        v = v << 8 | data[at + k]
    return v, at + n


def header(at):
    """The list of fields of a table, with those of the structs in it: [(name, kind, fields)]."""
    fields = []
    while data[at]:
        kind = data[at]
        n, at = gamma(at + 1)
        fields.append([data[at:at + n].decode(), kind, None])
        at += n
    at += 1
    for f in fields:
        if f[1] & 15 == 11:
            f[2], at = header(at)
    return fields, at


def record(fields, at):
    """One object: {name: (value, place, size, signed)}, structs as lists of such."""
    out = {}
    for name, kind, inner in fields:
        k = kind & 15
        if k == 11:
            n, at = gamma(at)
            out[name] = []
            for _ in range(n):
                r, at = record(inner, at)
                out[name].append(r)
        elif k == 10:
            n, at = gamma(at)
            at += n
        else:
            n, at = gamma(at) if kind & 16 else (1, at)
            out[name] = int.from_bytes(data[at:at + SIZES[k]], "big", signed=k in SIGNED), at, SIZES[k], k in SIGNED
            at += n * SIZES[k]
    return out, at


def table(name):
    """All objects of a chunk."""
    for kind in (b"\3", b"\4"):  # table, sparse table
        at = data.find(name + kind)
        if at > 0:
            break
    assert at > 0, name
    n, at = gamma(at + 5)
    fields, at = header(at)
    out = []
    while data[at]:
        n, at = gamma(at)
        end = at + n - 1
        if n > 1:
            if kind == b"\4":
                _, at = gamma(at)
            out.append(record(fields, at)[0])
        at = end
    return out


def put(entry, v):
    data[entry[1]:entry[1] + entry[2]] = v.to_bytes(entry[2], "big", signed=entry[3])


if mode == "start":
    date = table(b"DATE")[0]
    days, seed = int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 0
    today = datetime.date.fromordinal(date["date"][0] - 365)
    end = (today.replace(day=1) + datetime.timedelta(32)).replace(day=1)
    for name in ("date", "economy_date"):
        put(date[name], date["date"][0] + (end - today).days - days)
    put(date["next_disaster_start"], 1)
    for name in ("random_state[0]", "random_state[1]"):
        put(date[name], (date[name][0] + seed * 2654435761) % 2 ** 32)
    open(sys.argv[3], "wb").write(data)
else:
    found = []
    for v in table(b"VEHS"):
        for d in v.get("disaster", []):
            x, y, z, kind = (d[n][0] for n in ("x_pos", "y_pos", "z_pos", "subtype"))
            if kind in KINDS:  # not the shadows and rotors
                found.append((KINDS[kind], x, y, z))
    print("disaster vehicles:", found)
    number = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    if found:
        _, x, y, z = found[min(number, len(found) - 1)]
        view = table(b"VIEW")[0]
        put(view["zoom"], 0)
        put(view["x"], (y - x) * 8 - 1400)
        put(view["y"], (y + x - z) * 4 - 600)
        open(path, "wb").write(data)
