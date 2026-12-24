import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, diya, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hc = _load('hchars', '/home/claude/hanuman/chars.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/meenakshi/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_am = _load('amscenes', '/home/claude/amavasya/scenes.py')
_ab = _load('abscenes', '/home/claude/abhimanyu/scenes.py')
prince, RAMA, LAKSH = _hc.prince, _hc.RAMA, _hc.LAKSH
tree, rishi, petals, lake, yajna, lota = _pr.tree, _pr.rishi, _mk.petals, _br.lake, _br.yajna, _am.lota
tick, big_x = _ab.tick, _ab.big_x

S = Story('/home/claude/shabari/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# rama palette (brand.yaml); the previous video (Kamakhya) used devi
SKY = ('#3A2A1A', '#8A5A2E', '#E8B06A')
GROUND, ACCENT = '#6B8F3A', '#F2C230'
DUSK = ('#1E140C', '#4A2E18', '#8A5A2E')


# ---------------- characters and props (reusable) ----------------
def vanvasi_rama(t, **kw):
    """Rama in exile: bark cloth, matted hair, bow."""
    return prince(t, RAMA, **kw)


def vanvasi_lakshmana(t, **kw):
    return prince(t, LAKSH, seed=2, **kw)


def shabari(t, pose='stand', look=0, glow=0.0, walk=0.0, mouth='smile', divine=False):
    """Shabari: an old ascetic woman, white hair, plain undyed cloth with a bark-brown border.
    divine=True: her heavenly form, golden cloth and a glow. Feet at 0,0; ~ 850 tall."""
    if divine:
        return woman(t, '#F2D3B0', '#FFE7A0', '#E2A93B', pose=pose, look=look, glow=max(glow, 0.6), walk=walk, mouth=mouth)
    return woman(t, '#C98F62', '#E8DCC0', '#9C6A3C', pose=pose, old=True, look=look, glow=glow, walk=walk, mouth=mouth)


def berry(x, y, r=16, col='#B8202E'):
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" stroke="{O}" stroke-width="3"/>'
            f'<circle cx="{x-r*0.35:.0f}" cy="{y-r*0.35:.0f}" r="{r*0.28:.1f}" fill="#FFF" opacity=".55"/>')


def berry_basket(x, y, s, k=1.0, n=14, seed=3):
    """A leaf-lined bamboo basket. k 0..1 fills it with berries."""
    r = random.Random(seed)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<path d="M-150 -70 Q-160 40 -100 80 L100 80 Q160 40 150 -70Z" fill="#C9A060" stroke="{O}" stroke-width="6"/>'
    for i in range(5):
        g += f'<path d="M{-140+i*10} {-40+i*28} H{140-i*10}" stroke="#9A7440" stroke-width="5"/>'
    cnt = int(n * clamp(k))
    for i in range(cnt):
        bx = r.uniform(-120, 120); by = -78 - r.uniform(0, 40) * (1 - abs(bx) / 160)
        g += berry(bx, by, 20, ['#B8202E', '#8E1B4A', '#D9363E'][i % 3])
    g += f'<ellipse cx="0" cy="-70" rx="152" ry="22" fill="none" stroke="{O}" stroke-width="6"/>'
    return g + '</g>'


def leaf_plate(x, y, s, n=5):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse rx="130" ry="34" fill="#4E8F4A" stroke="{O}" stroke-width="5"/>'
    g += '<path d="M-120 0 H120" stroke="#2E6B3A" stroke-width="4"/>'
    for i in range(n):
        g += berry(-80 + i * 40, -18 - (i % 2) * 10, 18)
    return g + '</g>'


def hut(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-170 0 V-170 H170 V0Z" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-220 -150 Q0 -380 220 -150Z" fill="#9A7A3A" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<path d="M{-180+i*60} -160 Q{-120+i*40} -260 {-40+i*20} -330" fill="none" stroke="#7A5A2A" stroke-width="4"/>' for i in range(6))
            + '<rect x="-40" y="-110" width="80" height="110" fill="#4A3A2A"/></g>')


def pampa(t, gid, cols=SKY, hutx=None):
    """Pampa lake in the forest, with Shabari's hut."""
    s = [sky(*cols, gid)]
    s.append('<circle cx="820" cy="460" r="90" fill="#FFE7B0"/><circle cx="820" cy="460" r="230" fill="url(#halo)"/>')
    s.append('<path d="M-40 1060 L200 840 L380 960 L600 800 L820 980 L1120 860 V1200 H-40Z" fill="#7A6A3A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1140" width="1080" height="780" fill="{GROUND}"/>')
    s.append(lake(300, 1260, 1.0, t))
    for i in range(4):
        s.append(f'<g transform="translate({170+i*90},{1250+(i%2)*30})">' + ''.join(
            f'<path d="M0 0 Q-10 -20 0 -40 Q10 -20 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in (-30, 0, 30)) + '</g>')
    s.append(tree(70, 1180, 0.9, t, '#4E8F4A') + tree(1010, 1190, 1.0, t, '#4E8F4A') + tree(620, 1150, 0.6, t, '#5E9A4A'))
    if hutx is not None:
        s.append(hut(hutx, 1180, 0.9))
    for i in range(4):  # ber bushes
        bx = 140 + i * 260
        s.append(f'<circle cx="{bx}" cy="1880" r="70" fill="#3E7A3A" stroke="{O}" stroke-width="4"/>' + berry(bx - 20, 1860, 12) + berry(bx + 24, 1872, 12))
    return ''.join(s)


def fire_column(x, y, s, t, k=1.0):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({s})" opacity="{k:.2f}"><circle cy="-200" r="320" fill="url(#fireglow)"/>'
    for i in range(9):
        xx = -120 + i * 30; h = 260 + 140 * abs(math.sin(t * 6 + i * 1.7))
        g += f'<path d="M{xx-30} 0 Q{xx-24} {-h*0.6:.0f} {xx} {-h:.0f} Q{xx+24} {-h*0.6:.0f} {xx+30} 0Z" fill="#FFB040" opacity=".9"/>'
        g += f'<path d="M{xx-14} 0 Q{xx-10} {-h*0.4:.0f} {xx} {-h*0.6:.0f} Q{xx+10} {-h*0.4:.0f} {xx+14} 0Z" fill="#FFF3C4"/>'
    return g + '</g>'


def heart(x, y, s, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s*k:.2f})" opacity="{min(1,k):.2f}"><path d="M0 30 C-60 -10 -40 -60 0 -30 C40 -60 60 -10 0 30Z" fill="#E8402A" stroke="{O}" stroke-width="5"/></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tj, tv = when('जूठे बेर'), when('वाल्मीकि', 'hook')
    s = [pampa(t, 'g_hk', DUSK)]
    s.append('<circle cx="540" cy="1150" r="520" fill="url(#halo)" opacity=".85"/>')
    s.append(put(300, 1780, 0.72, shabari(t, 'serve', look=6)))
    s.append(put(780, 1780, 0.74, vanvasi_rama(t, pose='talk', look=-6)))
    # one berry hops from her hand toward Rama
    u = clamp((t - tj - 0.3) / 1.4)
    bx = 300 + 0.72 * 200 + (640 - 444) * ease(u); by = 1780 - 0.72 * 500 - 160 * math.sin(math.pi * u)
    s.append(berry(bx, by, 26))
    s.append(sparkles(t, seed=2, n=12, area=(380, 760, 900, 1300)))
    over = tag('जूठे बेर?', 540, 380, popscale(t, tj) * (1 - clamp((t - tv) / 0.3)), 72, '#FFD54A')
    over += tag('वाल्मीकि रामायण क्या कहती है?', 540, 380, popscale(t, tv), 50)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tk, tp = when('कबंध'), when('पंपा सरोवर')
    s = [pampa(t, 'g_in')]
    u = clamp((t - a) / (b - a - 0.4))
    x0 = 1000 - 360 * ease(u)
    walk = 1.0 if u < 1 else 0.0
    s.append(put(x0, 1790, 0.62, vanvasi_rama(t, walk=walk, look=-5)))
    s.append(put(x0 + 190, 1800, 0.58, vanvasi_lakshmana(t, walk=walk, look=-5)))
    over = source_card('वाल्मीकि रामायण, अरण्यकांड', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tk + 0.3) / 0.4)), 330)
    over += tag('कबंध का बताया रास्ता', 540, 380, popscale(t, tk) * (1 - clamp((t - tp) / 0.3)), 54)
    over += tag('पंपा सरोवर', 540, 380, popscale(t, tp), 66, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_ashram(t):
    a, b = SC['ashram']['start'], SC['ashram']['end']
    ts, tm = when('शबरी', 'ashram'), when('मतंग ऋषि')
    s = [pampa(t, 'g_as', hutx=780)]
    # she sweeps the path with a stick, moving slowly
    sx = 560 + 60 * math.sin(t * 0.9)
    s.append(put(sx, 1790, 0.74, shabari(t, 'stick', look=4, walk=0.4)))
    k = clamp((t - tm + 0.2) / 0.6)
    if k > 0:
        for i, x in enumerate((180, 360)):
            s.append(f'<g opacity="{0.85*k:.2f}">' + put(x, 1720, 0.5, rishi(t, 'pray', look=4, glow=0.3)) + '</g>')
    over = tag('शबरी', 540, 370, popscale(t, ts) * (1 - clamp((t - tm + 0.2) / 0.3)), 84, '#FFD54A')
    over += tag('मतंग ऋषि के शिष्यों की सेवा', 540, 370, popscale(t, tm), 50)
    return S.frame('ashram', t, ''.join(s), over)


def scene_gurus(t):
    a, b = SC['gurus']['start'], SC['gurus']['end']
    ts, tr, tw = when('स्वर्ग'), when('राम', 'gurus'), when('राम की राह')
    s = []
    if t < tw - 0.3:
        s.append(pampa(t, 'g_gu', DUSK, hutx=820))
        rise = ease(clamp((t - ts + 0.4) / 3.0))
        for i, x in enumerate((240, 470, 700)):
            s.append(f'<g opacity="{1-0.5*rise:.2f}">' + put(x, 1720 - 900 * rise - i * 40 * rise, 0.46, rishi(t, 'raise' if t > tr else 'pray', look=0, glow=0.5)) + '</g>')
        s.append(sparkles(t, seed=5, n=16, area=(120, 960, 300, 1400)))
        s.append(put(900, 1820, 0.58, shabari(t, 'namaste', look=-6)))
        over = tag('चित्रकूट के समय', 540, 360, popscale(t, a + 0.4) * (1 - clamp((t - tr + 0.3) / 0.3)), 54)
        over += tag('राम आएँगे', 540, 360, popscale(t, tr), 68, '#FFD54A')
    else:
        # days pass: the sun sweeps over while she watches the path
        u = (t - tw) * 0.9
        cols = DUSK if (u % 2) > 1 else SKY
        s.append(pampa(t, 'g_gw', cols, hutx=820))
        ang = math.pi * (u % 1)
        s.append(f'<circle cx="{540-460*math.cos(ang):.0f}" cy="{720-360*math.sin(ang):.0f}" r="60" fill="#FFE7B0" stroke="#F2C230" stroke-width="6"/>')
        s.append(f'<path d="M640 1920 Q500 1500 200 1180" fill="none" stroke="#C9A060" stroke-width="60" opacity=".6"/>')
        s.append(put(760, 1800, 0.74, shabari(t, 'stick', look=-7)))
        over = tag('राम की राह', 540, 360, popscale(t, tw), 66, '#FFD54A')
    return S.frame('gurus', t, ''.join(s), over)


def scene_arrive(t):
    a, b = SC['arrive']['start'], SC['arrive']['end']
    tc, tj = when('चरण छुए'), when('जल', 'arrive')
    s = [pampa(t, 'g_ar', hutx=880)]
    s.append('<circle cx="380" cy="1250" r="420" fill="url(#halo)" opacity=".7"/>')
    u = clamp((t - a) / 1.6)
    s.append(put(-100 + 420 * ease(u), 1790, 0.7, vanvasi_rama(t, walk=1.0 if u < 1 else 0.0, look=4)))
    s.append(put(-260 + 420 * ease(u), 1800, 0.62, vanvasi_lakshmana(t, walk=1.0 if u < 1 else 0.0, look=4)))
    bow = ease(clamp((t - tc) / 0.6)) * (1 - ease(clamp((t - tj + 0.2) / 0.5)))
    s.append(f'<g transform="rotate({-28*bow:.1f} 660 1790)">' + put(660, 1790, 0.72, shabari(t, 'namaste', look=-6, mouth='smile')) + '</g>')
    if t > tj - 0.2:
        s.append(lota(560, 1660, 1.3, -30 * ease(clamp((t - tj) / 0.6))))
        k = clamp((t - tj - 0.3) / 0.4)
        for i in range(6):
            yy = 1690 + ((t * 300 + i * 30) % 120)
            s.append(f'<circle cx="{520-i*3}" cy="{yy:.0f}" r="7" fill="#9AD8F0" opacity="{k:.2f}"/>')
    over = tag('चरण छुए', 540, 370, popscale(t, tc) * (1 - clamp((t - tj) / 0.3)), 62, '#FFD54A')
    over += tag('जल से सत्कार', 540, 370, popscale(t, tj), 60)
    return S.frame('arrive', t, ''.join(s), over)


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    tt, td = when('तप', 'tapas'), when('आपके दर्शन')
    s = [pampa(t, 'g_tp', hutx=900)]
    g = 0.15 + 0.6 * ease(clamp((t - td) / 1.5))
    s.append(put(330, 1790, 0.74, vanvasi_rama(t, pose='talk', look=5)))
    s.append(put(720, 1790, 0.74, shabari(t, 'namaste', look=-5, glow=g)))
    if t > td:
        s.append(sparkles(t, seed=8, n=14, area=(560, 900, 900, 1500)))
    over = tag('तप सफल हुआ?', 540, 370, popscale(t, tt) * (1 - clamp((t - td) / 0.3)), 64)
    over += tag('दर्शन से तप सफल', 540, 370, popscale(t, td + 0.3), 62, '#FFD54A')
    return S.frame('tapas', t, ''.join(s), over)


def scene_fruits(t):
    a, b = SC['fruits']['start'], SC['fruits']['end']
    tp, tf = when('पंपा के किनारे'), when('तरह तरह')
    s = [pampa(t, 'g_fr')]
    s.append(put(260, 1790, 0.7, shabari(t, 'give', look=6)))
    s.append(put(860, 1790, 0.7, vanvasi_rama(t, pose='namaste', look=-5)))
    fill = clamp((t - tf + 0.6) / 2.4)
    s.append(berry_basket(560, 1560, 1.0, k=fill, n=18))
    # other forest fruits drop into view
    for i, (col, x) in enumerate((('#F2A030', 440), ('#6E9A4A', 680), ('#E8C060', 560))):
        kk = clamp((t - tf - 0.8 - i * 0.4) / 0.5)
        if kk > 0:
            s.append(f'<circle cx="{x}" cy="{1380+80*ease(kk):.0f}" r="34" fill="{col}" stroke="{O}" stroke-width="4"/>')
    over = tag('पंपा के किनारे से', 540, 370, popscale(t, tp) * (1 - clamp((t - tf) / 0.3)), 56)
    over += tag('वन के फल', 540, 370, popscale(t, tf), 70, '#FFD54A')
    return S.frame('fruits', t, ''.join(s), over)


def scene_taste(t):
    a, b = SC['taste']['start'], SC['taste']['end']
    tc, tm = when('चखकर'), when('मीठे बेर')
    s = [pampa(t, 'g_ts', hutx=900)]
    s.append('<circle cx="440" cy="1200" r="440" fill="url(#halo)" opacity=".6"/>')
    s.append(put(440, 1800, 0.86, shabari(t, 'serve', look=0, mouth='open' if (t - a) % 1.6 < 0.5 else 'smile')))
    s.append(berry_basket(820, 1720, 0.8, k=1.0))
    s.append(leaf_plate(300, 1520, 1.0, n=int(1 + 4 * clamp((t - tm) / 2.0))))
    # each cycle: a berry rises to her mouth, then a tick (sweet, to the plate) or a cross (sour, set aside)
    cyc = (t - a) % 1.6; ci = int((t - a) // 1.6)
    up = ease(clamp(cyc / 0.5))
    s.append(berry(440 + 140 * (1 - up), 1800 - 0.86 * 712 + 40 + 160 * (1 - up), 18))
    sweet = ci % 3 != 1
    k = popscale(t, a + ci * 1.6 + 0.55)
    s.append(tick(620, 1040, k, 0.7) if sweet else big_x(620, 1040, k, 0.7))
    over = tag('कथा है', 540, 340, popscale(t, a + 0.3), 52)
    over += tag('मीठे बेर, राम के लिए', 540, 480, popscale(t, tm), 54, '#FFD54A')
    return S.frame('taste', t, ''.join(s), over)


def scene_eat(t):
    a, b = SC['eat']['start'], SC['eat']['end']
    tr, tpr, tmn = when('रामचरितमानस'), when('प्रेम सहित'), when('मान्यता')
    s = [pampa(t, 'g_et', hutx=900)]
    s.append('<circle cx="540" cy="1200" r="520" fill="url(#halo)" opacity=".8"/>')
    s.append(put(320, 1790, 0.74, shabari(t, 'give', look=6, glow=0.2)))
    s.append(put(790, 1790, 0.76, vanvasi_rama(t, pose='talk' if (t - a) % 2.0 < 1.0 else 'stand', look=-5)))
    s.append(leaf_plate(560, 1400, 0.9, n=max(1, 5 - int((t - tpr) / 1.6)) if t > tpr else 5))
    for i in range(5):
        s.append(heart(560 + 220 * math.sin(i * 1.3 + t), 900 - ((t * 120 + i * 160) % 500), 1.0, clamp((t - tmn + 0.2) / 0.5) * 0.9))
    s.append(petals(t, seed=4, n=14) if t > tpr else '')
    over = source_card('रामचरितमानस, अरण्यकांड', clamp((t - tr + 0.2) / 0.4) * (1 - clamp((t - tpr - 1.2) / 0.4)), 330)
    over += tag('प्रेम सहित खाए', 540, 370, popscale(t, tpr + 1.4) * (1 - clamp((t - tmn) / 0.3)), 62, '#FFD54A')
    over += tag('मान्यता: बेरों में प्रेम', 540, 370, popscale(t, tmn), 56)
    return S.frame('eat', t, ''.join(s), over)


def scene_vana(t):
    a, b = SC['vana']['start'], SC['vana']['end']
    tm, tv, tf = when('मतंग वन'), when('वेदी'), when('मुरझाए')
    s = [sky(*DUSK, 'g_vn'), stars(t, 6, 40, 700)]
    s.append(f'<rect x="0" y="1140" width="1080" height="780" fill="#3E5A2A"/>')
    for x, sc in ((60, 1.1), (300, 0.8), (780, 0.85), (1020, 1.1)):
        s.append(tree(x, 1180, sc, t, '#3E7A3A'))
    k = clamp((t - tv + 0.3) / 0.8)
    s.append(f'<circle cx="540" cy="1360" r="{200+260*k:.0f}" fill="url(#halo)" opacity="{0.4+0.5*k:.2f}"/>')
    s.append(yajna(540, 1480, t, 1.2))
    kf = clamp((t - tf + 0.6) / 0.6)
    if kf > 0:
        s.append(_mk.garland(150, 930, 1180, t))
        for i, x in enumerate((240, 840)):
            s.append(f'<g opacity="{kf:.2f}">' + ''.join(f'<circle cx="{x+dx}" cy="{1500+dy}" r="18" fill="{c}" stroke="{O}" stroke-width="3"/>' for dx, dy, c in ((0, 0, '#F7A01E'), (30, 10, '#F7A8C8'), (-28, 14, '#FFD54A'))) + '</g>')
    s.append(put(220, 1800, 0.58, shabari(t, 'ask', look=6)))
    s.append(put(860, 1810, 0.6, vanvasi_rama(t, look=-5)) + put(990, 1820, 0.54, vanvasi_lakshmana(t, look=-5)))
    s.append(sparkles(t, seed=9, n=16, area=(300, 780, 1000, 1500)))
    over = tag('मतंग वन', 540, 360, popscale(t, tm) * (1 - clamp((t - tv) / 0.3)), 70, '#FFD54A')
    over += tag('चमकती वेदी', 540, 360, popscale(t, tv) * (1 - clamp((t - tf + 0.3) / 0.3)), 60)
    over += tag('फूल नहीं मुरझाए', 540, 360, popscale(t, tf), 58)
    return S.frame('vana', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tag_, ta, td, tl = when('आज्ञा'), when('अग्नि'), when('दिव्य रूप'), when('रामायण कथा')
    s = [sky('#2A140C', '#6A2E18', '#E8803A', 'g_en'), stars(t, 4, 40, 700)]
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="#4A3A1A"/>')
    s.append(tree(80, 1340, 0.9, t, '#3E6A3A') + tree(1000, 1340, 0.9, t, '#3E6A3A'))
    fk = clamp((t - ta + 0.3) / 0.6)
    s.append(fire_column(540, 1500, 1.0, t, fk))
    rise = ease(clamp((t - td) / 2.5))
    if t < ta:
        s.append(put(540, 1780, 0.72, shabari(t, 'namaste', look=-4)))
        s.append(put(880, 1790, 0.66, vanvasi_rama(t, pose='talk', look=-6)))
    else:
        s.append(put(880, 1790, 0.66, vanvasi_rama(t, pose='namaste', look=-6)))
        if t > td - 0.4:
            o = clamp((t - td + 0.4) / 0.6)
            s.append(f'<g opacity="{o:.2f}">' + put(540, 1500 - 420 * rise, 0.66, shabari(t, 'namaste', divine=True, glow=0.8)) + '</g>')
        s.append(sparkles(t, seed=11, n=22, area=(200, 880, 300, 1500)))
    over = tag('राम की आज्ञा', 540, 330, popscale(t, tag_) * (1 - clamp((t - td) / 0.3)), 58)
    over += tag('दिव्य रूप', 540, 330, popscale(t, td) * (1 - clamp((t - tl + 0.3) / 0.3)), 70, '#FFD54A')
    kc = clamp((t - tl + 0.2) / 0.5)
    over += source_card('वाल्मीकि रामायण, अरण्यकांड 74', kc, 330) if kc > 0 else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'ashram': scene_ashram, 'gurus': scene_gurus, 'arrive': scene_arrive, 'tapas': scene_tapas,
          'fruits': scene_fruits, 'taste': scene_taste, 'eat': scene_eat, 'vana': scene_vana, 'end': scene_end}
