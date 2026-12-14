"""Map pictures with marks for the puzzle page: numbered dots, a drawn path, a cut-out.

Also the walkable area of a map (collision bits of the block data) and a search over the
warp pads of one map (the teleporter rooms), so a route can be computed instead of written
down by hand.
"""
import json
import struct
from collections import deque

from PIL import Image, ImageDraw, ImageFont

from . import maprender, repo_path

BLOCK = maprender.BLOCK_PX
MARK = (231, 76, 60)          # red dot
MARK2 = (52, 152, 219)        # blue dot
PATH = (255, 214, 10)         # yellow line


def _map_json(map_dir):
    with open(repo_path("data/maps/%s/map.json" % map_dir), encoding="utf-8") as f:
        return json.load(f)


def collision(map_dir):
    """2D list [y][x]: True where the block cannot be walked on."""
    layout = maprender._layout_of(map_dir)
    w, h = int(layout["width"]), int(layout["height"])
    with open(repo_path(layout["blockdata_filepath"]), "rb") as f:
        raw = f.read()
    b = struct.unpack("<%dH" % (w * h), raw[:w * h * 2])
    return [[((b[y * w + x] >> 10) & 3) != 0 for x in range(w)] for y in range(h)]


def _area(grid, x, y):
    h, w = len(grid), len(grid[0])
    seen = {(x, y)}
    q = deque([(x, y)])
    while q:
        a, b = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (a + dx, b + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and not grid[n[1]][n[0]] and n not in seen:
                seen.add(n)
                q.append(n)
    return frozenset(seen)


def reach(map_dir, start, blocked=(), grid=None):
    """Set of blocks the player can walk to from `start` (blocks in `blocked` are taken as walls)."""
    grid = grid or collision(map_dir)
    stop = set(blocked)
    h, w = len(grid), len(grid[0])
    seen = {tuple(start)}
    q = deque([tuple(start)])
    while q:
        a, b = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (a + dx, b + dy)
            if 0 <= n[0] < w and 0 <= n[1] < h and not grid[n[1]][n[0]] and n not in stop and n not in seen:
                seen.add(n)
                q.append(n)
    return seen


def objects(map_dir):
    """Blocks taken by object events (people, items, trees)."""
    return {(e["x"], e["y"]) for e in _map_json(map_dir)["object_events"]}


def warps(map_dir):
    return _map_json(map_dir)["warp_events"]


def teleport_route(map_dir, const, start, goal):
    """Shortest list of warp pads (x, y, arrival x, arrival y) from tile `start` to tile `goal`
    over the warps of the map that lead into the same map (`const`, its MAP_ constant). ValueError when there is none."""
    m = _map_json(map_dir)
    grid = collision(map_dir)
    warps = m["warp_events"]
    first = _area(grid, *start)
    prev = {first: None}
    q = deque([first])
    while q:
        r = q.popleft()
        if tuple(goal) in r:
            out = []
            while prev[r]:
                r, step = prev[r]
                out.append(step)
            return out[::-1]
        for w in warps:
            if (w["x"], w["y"]) not in r or w["dest_map"] != const:
                continue
            d = warps[int(w["dest_warp_id"])]
            nr = _area(grid, d["x"], d["y"])
            if nr not in prev:
                prev[nr] = (r, (w["x"], w["y"], d["x"], d["y"]))
                q.append(nr)
    raise ValueError("%s: no route from %s to %s" % (map_dir, start, goal))


def _font(size):
    return ImageFont.load_default(size=size)


def draw(map_dir, marks=(), path=(), crop=None, scale=2, tiles=()):
    """The map with marks [(x, y, label, colour)] and a path [(x, y), ...] (block coordinates).
    crop: (x0, y0, x1, y1) in blocks, both ends included."""
    img = maprender.render(map_dir).convert("RGB")
    if crop:
        x0, y0, x1, y1 = crop
        img = img.crop((x0 * BLOCK, y0 * BLOCK, (x1 + 1) * BLOCK, (y1 + 1) * BLOCK))
        ox, oy = x0, y0
    else:
        ox = oy = 0
    img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    d = ImageDraw.Draw(img)
    s = BLOCK * scale

    def centre(x, y):
        return ((x - ox) * s + s // 2, (y - oy) * s + s // 2)

    if tiles:
        over = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(over)
        for x, y in tiles:
            cx, cy = centre(x, y)
            od.rectangle((cx - s // 2 + 2, cy - s // 2 + 2, cx + s // 2 - 3, cy + s // 2 - 3),
                         fill=PATH + (120,), outline=PATH + (255,), width=2)
        img = Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")
        d = ImageDraw.Draw(img)
    if len(path) > 1:
        pts = [centre(x, y) for x, y in path]
        d.line(pts, fill=(0, 0, 0), width=7, joint="curve")
        d.line(pts, fill=PATH, width=4, joint="curve")
    font = _font(int(s * 0.55))
    r = int(s * 0.42)
    for x, y, label, colour in marks:
        cx, cy = centre(x, y)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=colour or MARK, outline=(255, 255, 255), width=2)
        if label:
            d.text((cx, cy), str(label), fill=(255, 255, 255), font=font, anchor="mm")
    return img


def save(ctx, name, img):
    """Write assets/puzzles/<name>.png and return its URL."""
    import os
    rel = "assets/puzzles/%s.png" % name
    if rel not in ctx.written_assets:
        os.makedirs(os.path.dirname(ctx._path(rel)), exist_ok=True)
        maprender.save_png(img, ctx._path(rel))
        ctx.written_assets.add(rel)
    return ctx.asset("puzzles", name)
