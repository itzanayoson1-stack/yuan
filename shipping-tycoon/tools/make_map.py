"""Generates the satellite-style terrain map the route chart sits on (python3 tools/make_map.py).
Self-made imagery, no map tiles: land shapes come from engine.js's LAND/ISLES polygons, the rest is
coherent noise (relief, forests, fields), hill shading, beaches, shallow and deep sea, and the rivers.
Coordinates are the chart's own units: x = (lon - 119.5) * 80.9, y = (40.5 - lat) * 100.
Output: assets/map_world.jpg (whole North-East Asia) and assets/map_korea.jpg (sharper Korea)."""
import os, re, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
src = open(os.path.join(ROOT, 'engine.js'), encoding='utf-8').read()
def js_array(name):
    m = re.search(r'const %s = (\[.*?\]);\n' % name, src, re.S)
    return json.loads(re.sub(r',\s*\]', ']', m.group(1)))
LAND, ISLES = js_array('LAND'), js_array('ISLES')
WPS = {k: (float(a), float(b)) for k, a, b in re.findall(r'(\w+): \[([\d.]+), ([\d.]+)\]', src[src.index('const WPS'):src.index('const EDGES')])}
PORTS = {k: (float(a), float(b)) for k, a, b in re.findall(r"(\w+):\s+\{ name: '[^']+'(?:, sub: '[^']+')?, lat: ([\d.]+), lon: ([\d.]+)", src)}
NODES = {**PORTS, **WPS}
RIVERS = re.findall(r"\['(\w+)', '(\w+)', 'r'\]", src)
proj = lambda la, lo: ((lo - 119.5) * 80.9, (40.5 - la) * 100)

def hash2(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0
def vnoise(X, Y, f, seed):
    x, y = X * f, Y * f; ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy; ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = hash2(ix, iy, seed), hash2(ix + 1, iy, seed); c, d = hash2(ix, iy + 1, seed), hash2(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux) * (1 - uy) + (c + (d - c) * ux) * uy
def fbm(X, Y, f, n, seed):
    v, amp, tot = 0, 1, 0
    for i in range(n): v = v + amp * vnoise(X, Y, f * 2 ** i, seed + i); tot += amp; amp *= 0.5
    return v / tot

def render(x0, y0, w, h, ppu, out):
    W, H = int(w * ppu), int(h * ppu)
    X, Y = np.meshgrid(x0 + (np.arange(W) + 0.5) / ppu, y0 + (np.arange(H) + 0.5) / ppu)
    mask = np.zeros((H, W), np.uint8)
    for poly in LAND:
        pts = np.array([[(proj(la, lo)[0] - x0) * ppu, (proj(la, lo)[1] - y0) * ppu] for la, lo in poly], np.int32)
        cv2.fillPoly(mask, [pts], 255)
    for la, lo, rx, ry in ISLES:
        cx, cy = proj(la, lo); cv2.ellipse(mask, (int((cx - x0) * ppu), int((cy - y0) * ppu)), (int(rx * 80.9 * ppu), int(ry * 100 * ppu)), 0, 0, 360, 255, -1)
    # signed distance (chart units), then a ragged coastline from noise
    din = cv2.distanceTransform(mask, cv2.DIST_L2, 5) / ppu; dout = cv2.distanceTransform(255 - mask, cv2.DIST_L2, 5) / ppu
    sd = din - dout + (fbm(X, Y, 0.06, 5, 11) - 0.5) * 9
    land = sd > 0
    m2 = land.astype(np.uint8) * 255
    din = cv2.distanceTransform(m2, cv2.DIST_L2, 5) / ppu; dout = cv2.distanceTransform(255 - m2, cv2.DIST_L2, 5) / ppu
    # relief: rises inland, ridged noise for ranges, an east-coast spine for Korea's mountains
    ridge = 1 - np.abs(fbm(X, Y, 0.02, 5, 21) * 2 - 1)
    spine = np.exp(-((X - 712) / 38) ** 2) * np.clip((Y - 80) / 60, 0, 1) * np.clip((480 - Y) / 90, 0, 1)
    e = (1 - np.exp(-din / 28)) * (0.35 + 0.65 * ridge ** 2) + 0.8 * spine * (1 - np.exp(-din / 14)) + 0.12 * fbm(X, Y, 0.15, 4, 31)
    e = np.where(land, e, 0)
    # rivers carve valleys and are painted on top
    riv = np.zeros((H, W), np.uint8)
    for a, b in RIVERS:
        (xa, ya), (xb, yb) = proj(*NODES[a]), proj(*NODES[b])
        cv2.line(riv, (int((xa - x0) * ppu), int((ya - y0) * ppu)), (int((xb - x0) * ppu), int((yb - y0) * ppu)), 255, max(1, int(1.4 * ppu)), cv2.LINE_AA)
    rv = cv2.GaussianBlur(riv.astype(np.float32) / 255, (0, 0), 4 * ppu)
    e = e * (1 - 0.7 * np.clip(rv * 3, 0, 1))
    # hill shading, light from the north-west
    gy, gx = np.gradient(cv2.GaussianBlur(e.astype(np.float32), (0, 0), 0.8 * ppu) * 60 * ppu / max(ppu, 1))
    shade = np.clip(0.75 + (-gx * 0.7 - gy * 0.7) * 0.9, 0.35, 1.35)[..., None]
    n2 = fbm(X, Y, 0.35, 3, 41)[..., None]; n3 = fbm(X, Y, 1.2, 2, 51)[..., None]
    c = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    E = e[..., None]
    lowland = c('#8fa765') * (1 - n2 * 0.35) + c('#b8aa6e') * n2 * 0.35       # fields and paddies
    forest = c('#3f6334') * (0.85 + 0.3 * n3)
    high = c('#8c7d60'); peak = c('#b3a892')
    col = np.where(E < 0.18, lowland + (forest - lowland) * (E / 0.18), np.where(E < 0.8, forest + (high - forest) * np.clip((E - 0.18) / 0.62, 0, 1) ** 2.2, high + (peak - high) * np.clip((E - 0.8) / 0.4, 0, 1)))
    col = col * shade
    beach = np.clip(1 - din / 1.1, 0, 1)[..., None]
    col = col * (1 - beach) + c('#d9c99a') * beach
    # sea: turquoise shallows → deep blue, a little ripple, white surf on the shore
    depth = np.clip(dout / 55, 0, 1)[..., None]
    sea = c('#5cbcb8') * (1 - depth) ** 1.5 + c('#2b6f98') * (1 - (1 - depth) ** 1.5)
    sea = sea * (1 - depth * 0.35) + c('#183e66') * depth * 0.35
    sea = sea * (0.96 + 0.08 * fbm(X, Y, 0.5, 3, 61)[..., None])
    surf = np.clip(1 - dout / 0.7, 0, 1)[..., None] * (1 - land[..., None])
    sea = sea * (1 - surf * 0.6) + 255 * surf * 0.6
    img = np.where(land[..., None], col, sea)
    rvp = np.clip(cv2.GaussianBlur(riv.astype(np.float32) / 255, (0, 0), 0.4 * ppu) * 1.2, 0, 1)[..., None]
    img = img * (1 - rvp) + c('#4f9ccc') * rvp
    out_img = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    cv2.imwrite(os.path.join(ROOT, 'assets', out), out_img, [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(out, W, H)

render(-40, 30, 1440, 1000, 2.2, 'map_world.jpg')
render(430, 170, 480, 640, 5.5, 'map_korea.jpg')
