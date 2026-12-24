"""Contact sheets and a mock-up of the window, read back from the .dds files, for checking by eye: python3 sheets.py [folder]"""
import os, sys
from PIL import Image, ImageDraw
from draw_all import OUT, MISSIONS
TO = sys.argv[1] if len(sys.argv) > 1 else '/tmp/space_art'; BLACK, SLATE = (14, 17, 18), (43, 48, 51)
def pic(n): return Image.open(os.path.join(OUT, n+'.dds')).convert('RGBA')
def half(a): return a.resize((a.width//2, a.height//2), Image.BOX)
def put(D, n, x, y, full=False, black=False):
    a = pic(n) if isinstance(n, str) else n; a = a if full else half(a)
    D.paste((0, 0, 0) if black else a.convert('RGB'), (int(x), int(y), int(x)+a.width, int(y)+a.height), a.getchannel('A'))
X = dict(low=235, medium=335, geo=455, lagrange=640, moon=800, mars=1010, belt=1200, outer=1390); ROCKETS = 'satellite crew heavy arms nuclear industry'.split()


def window(bg, late, cards, name):
    D = Image.new('RGB', (1480, 836), bg); d = ImageDraw.Draw(D); put(D, 'sky', 0, 0)
    for k, x in X.items(): put(D, 'place_'+k, x-55, 95)
    if late:
        for n, x, y in (('haze_2', 180, 95), ('century_mooncity', 745, 95), ('century_marsbase', 955, 95), ('century_wheel', 587, 97), ('century_yard', 642, 153), ('century_panels', 456, 97), ('century_tugs', 1147, 150)): put(D, n, x, y)
    put(D, 'pick_ring', 740, 20)
    for i in range(12): put(D, 'bead' if i < 5 else 'bead_empty', 414+i*7+(0 if i % 2 else 0), 214+(i % 2)*13)
    for i, k in enumerate(('lprobe', 'moon', 'base')): put(D, 'i_'+k, 754+i*32, 214)
    for i, k in enumerate(('orbit', 'recon', 'weather', 'crew', 'docking', 'station')): put(D, 'i_'+k, 189+i % 3*31, 214+i//3*31)
    for i in range(6): put(D, 'drum', 757+i*15, 352)
    put(D, 'ring_gold', 780, 20); put(D, 'ship', 520, 372); put(D, 'pad', 6, 420); put(D, 'rocket_satellite_full', 6+44, 420+408-90-260); put(D, 'tower_empty', 10, 480); t = half(pic('tower_full')); D.paste(t.crop((0, 90, 20, 240)), (10, 570), t.crop((0, 90, 20, 240)).getchannel('A'))
    put(D, 'button_lit', 33, 748)
    for i, (h, r, f) in enumerate((('hall_lit', 'heavy', .55), ('hall_amber', 'nuclear', .35), ('hall_cold', None, 0))):
        x = 136+116*i; put(D, h, x, 420)
        if r: y = 420+408-34-260; put(D, f'rocket_{r}_line', x+16, y); a = half(pic(f'rocket_{r}_full')); c = int(260*(1-f)); put(D, a.crop((0, c, 80, 260)), x+16, y+c, True)
        else: put(D, 'plus', x+40, 600)
    for i, (k, st) in enumerate(cards):
        x, y = 490+i % 4*242, 420+i//4*138; d.rectangle((x, y, x+235, y+131), fill=tuple(int(c*.72) for c in bg), outline=tuple(int(c*1.7) for c in bg)); put(D, 'm_'+k, x+4, y+4, black=st == 'x')
        if st != 'x': put(D, 'hammer', x+8, y+104); put(D, 'load', x+60, y+104)
        if st == '+': put(D, 'crosshair', x+95, y+24)
    D.save(os.path.join(TO, name))


def main():
    os.makedirs(TO, exist_ok=True)
    window(BLACK, False, list(zip('lprobe moon base farside ice lunarmine lunarcity station crew recon solar yard'.split(), '.......xxx..')), 'mockup_lacquer.png'); window(SLATE, True, list(zip('mprobe mars marsbase marscity orbit asat netsat shield grandtour star habitat pulse'.split(), '.....+.xx...')), 'mockup_slate.png')
    for n, ks in (('cards_1.png', MISSIONS[:22]), ('cards_2.png', MISSIONS[22:])):
        D = Image.new('RGB', (4*464, 6*176), BLACK); D.paste(SLATE, (2*464, 0, 4*464, 6*176)); [put(D, 'm_'+k, i % 4*464+4, i//4*176+4, True) for i, k in enumerate(ks)]; D.save(os.path.join(TO, n))
    D = Image.new('RGB', (8*236, 12*92), BLACK); D.paste(SLATE, (4*236, 0, 8*236, 12*92))
    for i, k in enumerate(MISSIONS): put(D, 'm_'+k, i % 4*236+4, i//4*92+4); put(D, 'm_'+k, i % 4*236+4+944, i//4*92+4, black=True)
    D.save(os.path.join(TO, 'cards_real_size_and_silhouette.png'))
    D = Image.new('RGB', (11*64, 4*64+4*34), BLACK); D.paste(SLATE, (6*64, 0, 704, 400)); [(put(D, 'i_'+k, i % 11*64+4, i//11*64+4, True), put(D, 'i_'+k, i % 11*64+18, 258+i//11*34)) for i, k in enumerate(MISSIONS)]; D.save(os.path.join(TO, 'icons.png'))
    D = Image.new('RGB', (12*168, 530), BLACK); D.paste(SLATE, (6*168, 0, 12*168, 530)); [(put(D, f'rocket_{r}_full', i*168+4, 5, True), put(D, f'rocket_{r}_line', (i+6)*168+4, 5, True)) for i, r in enumerate(ROCKETS)]; D.save(os.path.join(TO, 'rockets.png'))
    D = Image.new('RGB', (5*260, 830), BLACK); [put(D, n, i*256+4, 6, True) for i, n in enumerate(('hall_cold', 'hall_lit', 'hall_amber', 'hall_red', 'pad'))]; D.save(os.path.join(TO, 'halls.png'))
    D = Image.new('RGB', (8*224, 448), BLACK); [put(D, 'place_'+k, i*224+2, 2, True) for i, k in enumerate(X)]
    for i, (p, o, x, y) in enumerate((('moon', 'century_moonbase', 0, 0), ('moon', 'century_mooncity', 0, 0), ('mars', 'century_marsbase', 0, 0), ('low', 'haze_1', 0, 0), ('low', 'haze_2', 0, 0), ('low', 'haze_3', 0, 0), ('lagrange', 'century_wheel', 4, 4), ('geo', 'century_panels', 112, 4))): put(D, 'place_'+p, i*224+2, 226, True); put(D, o, i*224+2+x, 226+y, True)
    put(D, 'century_yard', 6*224+114, 226+116, True); D.save(os.path.join(TO, 'places.png'))
    S = 'button_dark button_lit tower_empty tower_full drum bead bead_empty ship ring_gold helmet crosshair plus arrow hammer load crane pick_ring century_tugs'.split(); D = Image.new('RGB', (1400, 610), BLACK); D.paste(SLATE, (700, 0, 1400, 610)); x = 5
    for n in S: a = pic(n); put(D, a, x, 5, True); x += a.width+12
    D.save(os.path.join(TO, 'instruments.png'))


if __name__ == '__main__': main()
