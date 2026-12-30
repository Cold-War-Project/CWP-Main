"""Pictures of the window "The National Question" (gui/cwp_nations_board.gui): the wall of flags, the union's flag as it
peels off a nation's own in five steps, the sign of the window.

    python3 tools/ui_art/nations.py [output folder, default gfx/interface/cwp_ui/nations]
    python3 tools/ui_art/nations.py --flags <unpacked npm package flag-icons> <raw folder>

The first form needs numpy and Pillow only. The second renders the flags of nations_flags.tsv into one sheet with node and
Playwright, and writes the script that knows their places (common/scripted_effects/cwp_nq_flags.txt)."""
import csv
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image

import bc7
import poles
from dds import write as write_dds
from figures import Figure
from flat import bar
from poles import BLACK, BLUE, GREEN, RED, WHITE, YELLOW, Cloth, cloth_of_noise, sample, smooth

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parents[1]
WALL = (1436, 600)
PATCH = (450, 300)   # a flag on the wall, 300 x 200 on the screen at most
# How far the union's flag has come off at each stage, as a part of the way from the lower right corner to the upper left
PEEL = (0.17, 0.34, 0.51, 0.68, 0.84)
FLAG, COLUMNS, ROWS = (240, 160), 8, 8


# --- the wall

def wall():
    """Stone slabs between pilasters, lit from straight above, darker toward the floor and the sides."""
    w, h = WALL
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    tile = cloth_of_noise(1024, 23)
    grain = sample(tile, x / 610, y / 610 * 1.7)
    fine = sample(tile, x / 95 + 0.4, y / 95)
    light = 0.205 + 0.085 * (grain - 0.5) + 0.040 * (fine - 0.5)
    # Slabs
    slab = (179.5, 120.0)
    row = np.floor(y / slab[1])
    along = (x + slab[0] * 0.5 * (row % 2)) % slab[0]
    joint = np.minimum(np.minimum(along, slab[0] - along), np.minimum(y % slab[1], slab[1] - y % slab[1]))
    light *= 1 - 0.34 * np.exp(-(joint / 1.3) ** 2)
    tone = np.random.default_rng(5).normal(0, 1, (8, 12))
    light *= 1 + 0.045 * tone[row.astype(int) % 8, ((x + slab[0] * 0.5 * (row % 2)) // slab[0]).astype(int) % 12]
    # Pools of light under the lamps of the cornice
    pool = np.zeros_like(light)
    for at in np.linspace(w * 0.10, w * 0.90, 5):
        spread = 78 + y * 0.30
        pool += np.exp(-((x - at) / spread) ** 2) * np.exp(-y / 520)
    light *= 0.42 + 1.30 * pool
    # The cornice, and the shadow below it
    light = np.where(y < 16, 0.30 - 0.010 * y, light)
    light *= 1 - 0.55 * np.exp(-((y - 16).clip(0) / 9)) * (y >= 16)
    # A plinth of darker stone
    light = np.where(y > h - 34, light * 0.55 + 0.05 * np.exp(-((y - (h - 34)) / 2.2) ** 2), light)
    light += np.random.default_rng(1).normal(0, 0.005, light.shape)
    rgb = np.clip(light, 0, 1)[..., None] * np.array([1.0, 0.975, 0.93], np.float32)
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    rgb *= (0.55 + 0.45 * smooth(0, 26, edge))[..., None]
    return np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), np.float32)], -1).astype(np.float32)


# --- the union's flag, peeled off from the lower right corner

def field(part):
    """The distance to the fold in pixels, positive where the cloth is still on, and the point it was folded from."""
    w, h = PATCH
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    turn = math.radians(38)
    dx, dy = math.cos(turn), math.sin(turn)
    far = w * dx + h * dy                      # the lower right corner
    way = part * far
    along = (-x * dy + y * dx) / h             # along the fold: it is not quite straight
    fold = far - way + 7.0 * np.sin(along * 2.6 + part * 9)
    on = fold - (x * dx + y * dy)
    return on, x + 2 * on * dx, y + 2 * on * dy, way


def cover(part):
    """A mask: what is left of the union's flag."""
    on = field(part)[0]
    img = np.ones(PATCH[::-1] + (4,), np.float32)
    img[..., 3] = smooth(-0.9, 0.9, on)
    return img


def peel(part):
    """The part that has come off, folded back over the rest: the plain back of the cloth, its shadow on both flags."""
    w, h = PATCH
    on, fx, fy, way = field(part)
    inside = np.minimum(np.minimum(fx, w - fx), np.minimum(fy, h - fy))
    cloth = smooth(-0.9, 0.9, inside) * smooth(-0.9, 0.9, on)
    tile = cloth_of_noise(1024, 61)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = 0.5 + 0.5 * np.sin(x * 1.9) * np.sin(y * 1.9)
    round_ = np.clip(on / (way * 0.5 + 1), 0, 1)
    # The cloth rolls over the fold: dark at the fold, a ridge of light behind it, then flat
    lit = 0.40 + 0.46 * np.exp(-((round_ - 0.30) / 0.20) ** 2) - 0.20 * np.exp(-round_ / 0.07) + 0.10 * (round_ > 0.3) * (1 - round_)
    lit = lit * (0.93 + 0.10 * weave) + 0.07 * (sample(tile, x / 380, y / 380) - 0.5)
    edge = np.exp(-(inside.clip(0) / 5.0))
    lit += 0.10 * edge                         # the hem
    back = np.clip(lit, 0, 1)[..., None] * np.array([0.90, 0.86, 0.78], np.float32)
    # Shadows: of the roll on the nation's flag below it, and of the folded part on the union's
    below = smooth(0.5, -0.5, on) * 0.62 * np.exp(-(-on).clip(0) / (10 + way * 0.10))
    soft = Image.fromarray((cloth * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BOX)
    soft = np.asarray(soft).astype(np.float32) / 255
    pad = np.pad(soft, 8)
    k = np.exp(-(np.arange(-6, 7) / 2.6) ** 2)
    k /= k.sum()
    pad = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), 0, pad)
    pad = np.apply_along_axis(lambda r: np.convolve(r, k, 'same'), 1, pad)[8:-8, 8:-8]
    soft = np.asarray(Image.fromarray(pad.astype(np.float32)).resize((w, h), Image.BICUBIC))
    above = 0.55 * np.clip(soft, 0, 1) * smooth(-0.9, 0.9, on)
    dark = np.maximum(below, above) * (1 - cloth)
    alpha = cloth + dark
    rgb = back * (cloth / np.maximum(alpha, 1e-4))[..., None]
    return np.concatenate([rgb, alpha[..., None]], -1).astype(np.float32)


def rod():
    """What a flag hangs on, and its shadow on the wall: drawn behind the flag, 12 pixels larger on every side."""
    w, h = PATCH[0] + 36, PATCH[1] + 36
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    gap = lambda x0, y0, x1, y1: np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1))
    shade = 0.60 * np.exp(-(gap(20, 24, w - 14, h - 14).clip(0) / 9.0))
    bar = smooth(0.8, -0.8, gap(8, 11, w - 8, 17))
    knob = np.maximum(*(smooth(0.8, -0.8, np.hypot(x - at, y - 14) - 7) for at in (8, w - 8)))
    brass = np.maximum(bar, knob)
    lit = np.clip(0.95 - np.abs(y - 12.5) / 7.5, 0.25, 1)
    alpha = np.maximum(shade * (1 - brass), brass)
    rgb = lit[..., None] * np.array([0.86, 0.70, 0.40], np.float32) * (brass / np.maximum(alpha, 1e-4))[..., None]
    return np.concatenate([rgb, alpha[..., None]], -1).astype(np.float32)


def light():
    """Behind the chosen flag."""
    w, h = 384, 288
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    out = np.hypot((np.abs(x - w / 2) - 118).clip(0), (np.abs(y - h / 2) - 76).clip(0))
    img = np.ones((h, w, 4), np.float32)
    img[..., :3] = (1.0, 0.93, 0.74)
    img[..., 3] = 0.95 * np.exp(-(out / 25) ** 1.35) * smooth(68, 40, out)
    return img


# --- the sign of the window: one flag peels off another

def window(s):
    """A flag on a pole comes off at the lower corner; the flag of another nation, with its star, is under it."""
    s.disc(13, 9, 6)
    s.box(9.5, 12, 16.5, 92, 2)
    s.box(20, 14, 90, 66)
    s.poly([(91, 26), (91, 67), (45, 67)], on=0)
    s.poly([(86, 28), (50, 62), (54, 31)])                 # the corner, folded back
    s.poly([(91, 36), (91, 67), (58, 67)])                 # the flag below
    x, y, r = 80.5, 57, 8.0
    s.poly([(x + (r if i % 2 == 0 else r * 0.42) * math.sin(i * math.pi / 5),
             y - (r if i % 2 == 0 else r * 0.42) * math.cos(i * math.pi / 5)) for i in range(10)], on=0)


def assembly(s):
    """A house with columns: institutions of its own."""
    s.poly([(48, 12), (86, 34), (86, 38), (10, 38), (10, 34)])
    s.box(48 - 4, 24, 48 + 4, 32, 4, on=0)
    for x in (18, 36, 54, 72):
        s.box(x - 1, 43, x + 7, 70)
    s.box(14, 73, 82, 78)
    s.box(8, 80, 88, 86)


SIGNS = (window, assembly)


def plain():
    """Over the color of a people whose flag we don't have: two white stripes and an open ring, which stand for no nation."""
    s = Figure(FLAG)
    s.box(0, 30, 240, 40)
    s.box(0, 120, 240, 130)
    s.disc(120, 80, 31)
    s.disc(120, 80, 21, on=0)
    img = np.ones(FLAG[::-1] + (4,), np.float32)
    img[..., 3] = 0.88 * np.asarray(s.img.resize(FLAG, Image.BOX)).astype(np.float32) / 255
    return img


def disc(size=72):
    """A dark ground for a white mark that hangs over the corner of a flag."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) + 0.5
    r = np.hypot(x - size / 2, y - size / 2)
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = (0.06 + 0.50 * smooth(size / 2 - 5.5, size / 2 - 3.5, r))[..., None]
    img[..., 3] = 0.90 * smooth(size / 2 - 0.4, size / 2 - 2.0, r)
    return img


# --- the flags of the nations

class Banner(Cloth):
    def disc(self, x, y, r, colour):
        w, h = self.img.size
        self.d.ellipse([x * w - r * h, (y - r) * h, x * w + r * h, (y + r) * h], fill=colour)
        return self

    def shape(self, pts, colour):
        w, h = self.img.size
        self.d.polygon([(x * w, y * h) for x, y in pts], fill=colour)
        return self

    def sun(self, x, y, r, rays, colour):
        """A disc with pointed rays. x in widths, y and r in heights."""
        w, h = self.img.size
        pts = []
        for i in range(rays * 2):
            a, far = math.pi * i / rays - math.pi / 2, r if i % 2 == 0 else r * 0.66
            pts.append((x * w + far * h * math.cos(a), y * h + far * h * math.sin(a)))
        self.d.polygon(pts, fill=colour)
        return self


def drawn():
    """Simple flags that the package does not have. Emblems are left out or simplified."""
    tibet = Banner('#1f4fa0')
    for i in range(12):
        a, b = math.radians(180 + i * 15), math.radians(195 + i * 15)
        if i % 2 == 0:
            tibet.shape([(0.5, 0.60), (0.5 + 1.4 * math.cos(a), 0.60 + 2.1 * math.sin(a)), (0.5 + 1.4 * math.cos(b), 0.60 + 2.1 * math.sin(b))], RED)
    tibet.disc(0.5, 0.44, 0.15, YELLOW).shape([(0.5, 0.52), (0.92, 1), (0.08, 1)], WHITE)
    tibet.part(0, 0, 1, 0.05, YELLOW).part(0, 0, 0.033, 1, YELLOW).part(0, 0.95, 1, 1, YELLOW)
    mountain = Banner(GREEN)
    for i in range(3):
        mountain.part(0, (i * 2 + 1) / 7, 1, (i * 2 + 2) / 7, WHITE)
    mountain.part(0, 0, 0.40, 3 / 7, BLUE)
    for x in (0.10, 0.20, 0.30):
        mountain.star(x, 0.22, 0.07, YELLOW)
    breton = Banner(WHITE)
    for i in range(5):
        breton.part(0, i * 2 / 9, 1, (i * 2 + 1) / 9, BLACK)
    breton.part(0, 0, 0.42, 0.5, WHITE)
    for i in range(11):
        x, y = 0.055 + (i % 4) * 0.10 + (0.05 if i // 4 % 2 else 0), 0.09 + i // 4 * 0.16
        breton.shape([(x, y - 0.045), (x + 0.022, y + 0.04), (x - 0.022, y + 0.04)], BLACK)
    return {
        'belarus': Banner(WHITE).bands(WHITE, RED, WHITE),
        'tatar': Banner(GREEN).bands(GREEN, RED).part(0, 0.45, 1, 0.55, WHITE),
        'mountain': mountain,
        'uyghur': Banner('#3f97dd').disc(0.40, 0.5, 0.27, WHITE).disc(0.445, 0.5, 0.215, '#3f97dd').star(0.56, 0.5, 0.125, WHITE),
        'siberia': Banner(WHITE).shape([(1, 0), (1, 1), (0, 1)], GREEN),
        'komi': Banner(BLUE).bands('#1f57b5', GREEN, WHITE),
        'kurdish': Banner(WHITE).bands(RED, WHITE, GREEN).sun(0.5, 0.5, 0.235, 21, YELLOW),
        'tibet': tibet,
        'baloch': Banner(RED).bands(RED, GREEN).wedge(0.46, '#2f62b8').star(0.15, 0.5, 0.13, WHITE),
        'shan': Banner(GREEN).bands(YELLOW, GREEN, RED).disc(0.5, 0.5, 0.24, WHITE),
        'oromo': Banner(RED).bands(BLACK, RED, WHITE).disc(0.5, 0.5, 0.20, YELLOW).disc(0.5, 0.47, 0.11, GREEN).part(0.49, 0.5, 0.51, 0.66, GREEN),
        'breton': breton,
        'moluccas': Banner(RED).part(0, 0, 0.09, 1, BLUE).part(0.09, 0, 0.18, 1, WHITE).part(0.18, 0, 0.27, 1, GREEN),
        'papua': poles.drawn()['papua'],
        'biafra': Banner(RED).bands(RED, BLACK, GREEN).sun(0.5, 0.60, 0.20, 11, YELLOW).part(0.3, 0.60, 0.7, 0.667, BLACK).part(0, 0.667, 1, 1, GREEN),
        'panafrican': Banner(RED).bands(RED, BLACK, GREEN),
    }


def table():
    with open(HERE / 'nations_flags.tsv', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def flags(package, raw):
    raw.mkdir(parents=True, exist_ok=True)
    rows, own = table(), drawn()
    assert len(rows) <= COLUMNS * ROWS
    place = lambda i: (i % COLUMNS * FLAG[0], i // COLUMNS * FLAG[1])
    ready = [dict(file=str(package / 'flags/4x3' / f"{r['flag']}.svg"), x=place(i)[0], y=place(i)[1])
             for i, r in enumerate(rows) if r['flag'] not in own]
    for f in ready:
        assert pathlib.Path(f['file']).exists(), f
    (raw / 'flags.json').write_text(json.dumps(ready))
    size = (COLUMNS * FLAG[0], ROWS * FLAG[1])
    (raw / 'flags.js').write_text(poles.RENDER % dict(w=size[0], h=size[1], fw=FLAG[0], fh=FLAG[1]))
    subprocess.run(['node', str(raw / 'flags.js'), str(raw / 'flags.json'), str(raw / 'flags.png')], check=True)
    sheet = Image.open(raw / 'flags.png').convert('RGB')
    for i, r in enumerate(rows):
        if r['flag'] in own:
            sheet.paste(own[r['flag']].img.resize(FLAG, Image.LANCZOS), place(i))
    rgb = np.asarray(sheet).astype(np.float32) / 255
    bc7.write(str(MOD / 'gfx/interface/cwp_ui/nations/flags.dds'), np.concatenate([rgb, np.ones(rgb.shape[:2] + (1,), np.float32)], -1))
    script(rows)


def script(rows):
    """The place of each flag in the sheet, by people."""
    out = ['# Cold War Project: the flags of nations inside another state, for the window "The National Question"',
           '# (docs/agents/areas/screens.md). Generated by tools/ui_art/nations.py from tools/ui_art/nations_flags.tsv. Do not edit by hand.', '',
           "# State scope: the place of the flag of $PEOPLE$ in gfx/interface/cwp_ui/nations/flags.dds. A people without one gets a plain",
           '# flag in its own color.', 'cwp_nq_find_flag = {']
    word = 'if'
    for i, r in enumerate(rows):
        for people in r['peoples'].split():
            out += [f'\t{word} = {{', f'\t\tlimit = {{ $PEOPLE$ ?= cu:{people} }}', f'\t\tset_variable = {{ name = cwp_nq_flag value = {i + 1} }}', '\t}']
            word = 'else_if'
    path = MOD / 'common/scripted_effects/cwp_nq_flags.txt'
    path.write_bytes(b'\xef\xbb\xbf' + ('\n'.join(out) + '\n}\n').encode())


def draw(out):
    write_dds(str(out / 'light.dds'), light())
    write_dds(str(out / 'plain.dds'), plain())
    write_dds(str(out / 'disc.dds'), disc())
    write_dds(str(out / 'bar_green.dds'), bar((0.28, 0.80, 0.42)))    # the green of the ring in poles.py
    for sign in SIGNS:
        s = Figure((96, 96))
        sign(s)
        write_dds(str(out / f'{sign.__name__}.dds'), s.full())
    bc7.write(str(out / 'wall.dds'), wall())
    bc7.write(str(out / 'rod.dds'), padded(rod()))
    for i, part in enumerate(PEEL):
        bc7.write(str(out / f'cover_{i}.dds'), padded(cover(part)))
        bc7.write(str(out / f'peel_{i}.dds'), padded(peel(part)))


def padded(img):
    """BC7 works in blocks of four pixels."""
    h, w = img.shape[:2]
    assert w % 4 == 0 and h % 4 == 0 or True
    H, W = (h + 3) // 4 * 4, (w + 3) // 4 * 4
    if (H, W) == (h, w):
        return img
    return np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).round().astype(np.uint8), 'RGBA').resize((W, H), Image.BICUBIC)).astype(np.float32) / 255


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--flags':
        flags(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
        return
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else MOD / 'gfx/interface/cwp_ui/nations'
    out.mkdir(parents=True, exist_ok=True)
    draw(out)


if __name__ == '__main__':
    main()
