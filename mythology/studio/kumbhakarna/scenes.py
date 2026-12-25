import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hc = _load('hchars', '/home/claude/hanuman/chars.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_pa = _load('pascenes', '/home/claude/panchami/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
prince, RAMA = _hc.prince, _hc.RAMA
tree, indra, rishi = _pr.tree, _pr.indra, _pr.rishi
brahma, lotus = _br.brahma, _br.lotus
ravana, elephant = _pa.ravana, _mh.elephant

S = Story('/home/claude/kumbhakarna/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# rama palette (brand.yaml); the previous video (Ahalya) used sages
SKY = ('#3A2A1A', '#8A5A2E', '#E8B06A')
GROUND, ACCENT = '#6B8F3A', '#F2C230'
NIGHT = ('#140C18', '#3A1A2A', '#6A3A2A')
KSKIN, KDHOTI = '#7A5A4A', '#8E1B2A'


# ---------------- characters and props (reusable) ----------------
def kumbhakarna(t, pose='stand', expr='evil', asleep=False, look=0):
    """Kumbhakarna: Ravana's giant brother, brown skin, maroon dhoti, gold crown. Feet at 0,0; ~ 830 tall at scale 1.
    Draw him big (scale 1.2 or more) next to others. asleep=True closes his eyes."""
    g = asura(t, KSKIN, KDHOTI, pose, headwear='crown', expr=expr, seed=8, look=look)
    if asleep:
        for ex in (-24, 24):
            g += (f'<ellipse cx="{ex}" cy="-700" rx="15" ry="14" fill="{KSKIN}"/>'
                  f'<path d="M{ex-13} -700 q13 9 26 0" fill="none" stroke="{O}" stroke-width="5" stroke-linecap="round"/>')
        g += f'<ellipse cx="0" cy="-650" rx="30" ry="14" fill="{KSKIN}"/><ellipse cx="0" cy="-652" rx="14" ry="{8+4*math.sin(t*2.4):.1f}" fill="#3A1020" stroke="{O}" stroke-width="3"/>'
    return g


def kumbhakarna_lying(x, y, s, t, asleep=True):
    """Kumbhakarna asleep on his back, head to the left; the chest rises with each breath."""
    br = 1 + 0.025 * math.sin(t * 2.4)
    return (f'<g transform="translate({x+400*s:.0f},{y:.0f}) scale({s:.2f}) rotate(-90) scale({br:.3f} 1)">'
            + kumbhakarna(t, expr='calm', asleep=asleep) + '</g>')


def snore(x, y, t, k=1.0):
    if k <= 0: return ''
    g = ''
    for i in range(3):
        u = ((t * 0.6 + i / 3) % 1)
        g += (f'<text x="{x+60*u+i*10:.0f}" y="{y-160*u:.0f}" font-family="{FONT}" font-weight="700" font-size="{40+30*u:.0f}" '
              f'fill="#FFE7B0" stroke="{O}" stroke-width="4" paint-order="stroke" opacity="{k*(1-u):.2f}">Z</text>')
    return g


def vibhishana(t, pose='stand', look=0):
    """Vibhishana: Ravana's gentle brother, dusky skin, green dhoti, calm face."""
    return asura(t, '#6A5A7A', '#2E7D4F', pose, headwear='crown', expr='calm', seed=3, look=look)


def vajra(x, y, s, rot=0, glow=1.0):
    """Indra's thunderbolt: a double-ended golden weapon."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
            f'<circle r="120" fill="url(#sunglow)" opacity="{glow:.2f}"/>'
            f'<rect x="-14" y="-30" width="28" height="60" rx="8" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<path d="M0 {k*30} L{-40} {k*80} L0 {k*130} L40 {k*80}Z M-30 {k*40} Q-60 {k*90} -14 {k*120} M30 {k*40} Q60 {k*90} 14 {k*120}" fill="#FFD54A" stroke="{O}" stroke-width="5"/>' for k in (-1, 1))
            + '</g>')


def bolt(x1, y1, x2, y2, t, k=1.0):
    if k <= 0: return ''
    r = random.Random(int(t * 12))
    pts = [(x1, y1)]
    for i in range(1, 6):
        u = i / 6
        pts.append((x1 + (x2 - x1) * u + r.uniform(-40, 40), y1 + (y2 - y1) * u + r.uniform(-30, 30)))
    pts.append((x2, y2))
    d = 'M' + ' L'.join(f'{a:.0f} {b:.0f}' for a, b in pts)
    return f'<path d="{d}" fill="none" stroke="#FFF3C4" stroke-width="12" opacity="{k:.2f}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#FFD54A" stroke-width="5" opacity="{k:.2f}"/>'


def tusk_piece(x, y, s, rot):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})"><path d="M-80 0 Q0 -36 90 -8 Q0 16 -80 14Z" fill="#FFF8E6" stroke="{O}" stroke-width="5"/></g>')


def conch(x, y, s, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})"><path d="M-60 0 Q-40 -50 20 -40 Q70 -30 70 0 Q60 30 0 34 Q-40 30 -60 0Z" fill="#FFF8E6" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-20 -30 Q10 -10 -10 20 M10 -36 Q40 -10 20 26" fill="none" stroke="#D9B880" stroke-width="4"/></g>')


def nagada(x, y, s, t, beat=0.0):
    hit = abs(math.sin(t * 8)) * beat
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-80 -40 Q-90 50 -40 80 L40 80 Q90 50 80 -40Z" fill="#A0522D" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-40" rx="80" ry="22" fill="#F4E4C1" stroke="{O}" stroke-width="5"/>'
            f'<path d="M30 {-120+40*hit:.0f} L10 -44" stroke="#5A3A2A" stroke-width="10" stroke-linecap="round"/>'
            + (f'<circle cx="0" cy="-40" r="{60+40*hit:.0f}" fill="none" stroke="#FFE7B0" stroke-width="4" opacity="{hit:.2f}"/>' if hit > 0.1 else '') + '</g>')


def food_heap(x, y, s):
    """A mound of food in big pots and leaves (no blood or gore)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-220 0 Q0 -220 220 0Z" fill="#C98A3A" stroke="{O}" stroke-width="5"/>'
    for i, (px, py) in enumerate(((-150, -10), (150, -10), (-60, -120), (70, -110))):
        g += f'<path d="M{px-40} {py} Q{px-50} {py-60} {px-20} {py-70} L{px+20} {py-70} Q{px+50} {py-60} {px+40} {py}Z" fill="{["#8E4A2A", "#B8502A"][i%2]}" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def lanka(t, gid, cols=SKY):
    """Lanka: golden palace towers on a hill."""
    s = [sky(*cols, gid)]
    s.append('<circle cx="840" cy="420" r="80" fill="#FFE7B0" opacity=".9"/><circle cx="840" cy="420" r="220" fill="url(#halo)"/>')
    for x, h in ((120, 380), (260, 520), (420, 440), (640, 560), (820, 420), (960, 500)):
        s.append(f'<path d="M{x-60} 1180 V{1180-h} L{x} {1100-h} L{x+60} {1180-h} V1180Z" fill="#B8862E" stroke="{O}" stroke-width="4" opacity=".85"/>'
                 f'<rect x="{x-14}" y="{1220-h}" width="28" height="40" rx="10" fill="#5A3A1A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="#7A5A3A"/>')
    s.append('<path d="M0 1160 H1080" stroke="#5A3A1A" stroke-width="8"/>')
    return ''.join(s)


def forest(t, gid, cols=SKY):
    s = [sky(*cols, gid)]
    s.append('<path d="M-40 1060 L200 840 L380 960 L600 800 L820 980 L1120 860 V1200 H-40Z" fill="#7A6A3A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1140" width="1080" height="780" fill="{GROUND}"/>')
    s.append(tree(70, 1180, 0.9, t, '#4E8F4A') + tree(1010, 1190, 1.0, t, '#4E8F4A'))
    return ''.join(s)


def heaven(t, gid):
    s = [sky('#1E2A5A', '#4A6AB8', '#B8D0F0', gid)]
    for x, y, sc in ((160, 1240, 1.6), (540, 1300, 2.0), (920, 1240, 1.6), (300, 700, 0.9), (820, 620, 0.8)):
        s.append(cloud(x, y, sc))
    s.append('<rect x="0" y="1340" width="1080" height="580" fill="#E8EEF8"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    t6, tv = when('छह महीने', 'hook'), when('वाल्मीकि', 'hook')
    s = [lanka(t, 'g_hk', NIGHT), stars(t, 3, 60, 800)]
    s.append('<circle cx="540" cy="1460" r="560" fill="url(#halo)" opacity=".6"/>')
    s.append(kumbhakarna_lying(560, 1360, 1.0, t))
    s.append(snore(330, 1040, t))
    # moon phases tick by: six months passing
    u = clamp((t - t6) / 2.5)
    for i in range(6):
        k = clamp(u * 6 - i)
        s.append(f'<circle cx="{190+i*140}" cy="560" r="34" fill="#FFE7B0" stroke="{O}" stroke-width="4" opacity="{0.25+0.75*k:.2f}"/>')
    over = tag('छह महीने की नींद?', 540, 380, popscale(t, t6) * (1 - clamp((t - tv) / 0.3)), 70, '#FFD54A')
    over += tag('वाल्मीकि रामायण क्या कहती है?', 540, 380, popscale(t, tv), 50)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tv = when('विभीषण', 'intro')
    s = [forest(t, 'g_in')]
    s.append(put(330, 1790, 0.74, prince(t, RAMA, pose='stand', look=5)))
    gest = 'raise' if (t - a) % 2.4 < 1.2 else 'stand'
    s.append(put(760, 1790, 0.74, vibhishana(t, gest, look=-5)))
    over = source_card('वाल्मीकि रामायण, युद्धकांड 61', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tv - 0.6) / 0.4)), 330)
    over += tag('विभीषण, श्रीराम से', 540, 360, popscale(t, tv + 1.0), 60, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_born(t):
    a, b = SC['born']['start'], SC['born']['end']
    tb, th = when('भूख'), when('हज़ारों')
    s = [lanka(t, 'g_bn', NIGHT)]
    gr = 0.5 + 0.55 * ease(clamp((t - a) / (b - a)))
    s.append(put(540, 1820, gr, kumbhakarna(t, 'evil' if t > th else 'stand', expr='evil')))
    # creatures flee in all directions
    if t > th - 0.3:
        for i in range(10):
            u = ((t - th) * 0.5 + i * 0.1) % 1
            side = -1 if i % 2 else 1
            x = 540 + side * (120 + 520 * u); y = 1840 - 40 * (i % 3)
            s.append(f'<g transform="translate({x:.0f},{y:.0f}) scale({side} 1)" opacity="{1-u:.2f}"><ellipse cx="0" cy="-30" rx="40" ry="26" fill="#C9A060" stroke="{O}" stroke-width="4"/>'
                     f'<circle cx="36" cy="-50" r="16" fill="#C9A060" stroke="{O}" stroke-width="4"/><path d="M-20 -6 v20 M20 -6 v20" stroke="{O}" stroke-width="6"/></g>')
    over = tag('जन्म लेते ही भूख', 540, 370, popscale(t, tb) * (1 - clamp((t - th) / 0.3)), 60)
    over += tag('हज़ारों प्राणी', 540, 370, popscale(t, th), 70, '#FFD54A')
    return S.frame('born', t, ''.join(s), over)


def scene_indra(t):
    a, b = SC['indra']['start'], SC['indra']['end']
    ti, tv = when('इंद्र', 'indra'), when('वज्र')
    s = [lanka(t, 'g_id', NIGHT)]
    s.append(put(780, 1840, 1.05, kumbhakarna(t, 'stand', expr='evil', look=-6)))
    if t < tv:
        for i in range(3):
            s.append(put(140 + i * 150, 1830, 0.42, asura(t, ['#E6B88E', '#C98F62', '#D9A877'][i], '#4A6AB8', 'pray', headwear='turban', seed=20 + i, look=-5)))
    ix = 240; iy = 1560 - 60 * ease(clamp((t - ti) / 1.0))
    s.append(elephant(t, ix - 40, iy + 240, 0.5, 1, 'up', rider=indra(t, 'raise' if t > tv - 0.3 else 'stand')) if t > ti - 0.2 else '')
    u = clamp((t - tv) / 0.6)
    if t > tv:
        s.append(vajra(300 + 380 * ease(u), 900 + 100 * ease(u), 0.9, 720 * u))
        s.append(bolt(300, 880, 300 + 380 * ease(u), 900 + 100 * ease(u), t, 1 - clamp((t - tv - 0.8) / 0.4)))
        if u >= 1:
            s.append(f'<circle cx="720" cy="1100" r="{120+40*math.sin(t*20):.0f}" fill="url(#sunglow)"/>')
    over = tag('इंद्र की शरण', 540, 370, popscale(t, ti) * (1 - clamp((t - tv) / 0.3)), 62)
    over += tag('वज्र', 540, 370, popscale(t, tv), 80, '#FFD54A')
    return S.frame('indra', t, ''.join(s), over)


def scene_airavata(t):
    a, b = SC['airavata']['start'], SC['airavata']['end']
    te, td, tc = when('ऐरावत'), when('दाँत', 'airavata'), when('छाती')
    s = [lanka(t, 'g_ai', NIGHT)]
    s.append(elephant(t, 300, 1840, 0.75, 1, 'up' if t > td else 'down'))
    pull = ease(clamp((t - td) / 0.8))
    s.append(put(780, 1840, 1.05, kumbhakarna(t, 'raise' if t > td else 'stand', expr='evil', look=-6)))
    if t > td:
        hx, hy = 780 + 1.05 * 210, 1840 - 1.05 * 770
        if t < tc:
            s.append(tusk_piece(560 + (hx - 560) * pull, 1500 + (hy - 1500) * pull, 1.1, -30 + 60 * pull))
        else:
            u = ease(clamp((t - tc) / 0.5))
            s.append(tusk_piece(hx - 520 * u, hy + 120 * u, 1.1, 30 - 80 * u))
            if u >= 1:
                s.append(f'<circle cx="{hx-540:.0f}" cy="{hy+130:.0f}" r="{90+30*math.sin(t*20):.0f}" fill="url(#sunglow)"/>')
                s.append(put(hx - 540, 1840, 0.5, indra(t, 'stand')))
    over = tag('ऐरावत का दाँत', 540, 370, popscale(t, te) * (1 - clamp((t - tc) / 0.3)), 64, '#FFD54A')
    over += tag('इंद्र पर वार', 540, 370, popscale(t, tc), 64)
    return S.frame('airavata', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    tb, tm = when('ब्रह्मा जी', 'curse'), when('मरे हुए')
    s = [heaven(t, 'g_cu')]
    s.append(lotus(540, 1500, 1.4))
    s.append(put(540, 1460, 0.72, brahma(t, 'raise' if t > tm - 0.4 else 'stand', expr='calm', glow=0.5)))
    for i, x in enumerate((140, 940)):
        s.append(put(x, 1800, 0.48, indra(t, 'pray', look=4 if x < 540 else -4) if i == 0 else rishi(t, 'pray', look=-4)))
    if t > tm:
        s.append(f'<circle cx="540" cy="900" r="{200+60*math.sin(t*6):.0f}" fill="url(#cursglow)"/>')
    over = tag('ब्रह्मा जी के पास', 540, 330, popscale(t, tb) * (1 - clamp((t - tm) / 0.3)), 60)
    over += tag('श्राप: मृत जैसी नींद', 540, 330, popscale(t, tm), 58, '#FFD54A')
    return S.frame('curse', t, ''.join(s), over)


def scene_plea(t):
    a, b = SC['plea']['start'], SC['plea']['end']
    tr, tj = when('रावण', 'plea'), when('जागने')
    s = [heaven(t, 'g_pl')]
    s.append(lotus(760, 1500, 1.2))
    s.append(put(760, 1460, 0.64, brahma(t, 'stand', glow=0.4, look=-5)))
    bow = 10 * math.sin(t * 2.0)
    s.append(f'<g transform="rotate({bow:.1f} 300 1820)">' + put(300, 1820, 0.7, ravana(t, 'pray', look=5)) + '</g>')
    s.append(kumbhakarna_lying(400, 1890, 0.42, t))
    if t > tj:
        k = clamp((t - tj) / 0.5)
        s.append(f'<g opacity="{k:.2f}"><circle cx="540" cy="820" r="110" fill="#FFF8E6" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M540 820 L540 740 M540 820 L{540+70*math.cos(t*3):.0f} {820+70*math.sin(t*3):.0f}" stroke="{O}" stroke-width="8" stroke-linecap="round"/></g>')
    over = tag('रावण की विनती', 540, 330, popscale(t, tr) * (1 - clamp((t - tj) / 0.3)), 62)
    over += tag('सोने और जागने का समय', 540, 330, popscale(t, tj), 54, '#FFD54A')
    return S.frame('plea', t, ''.join(s), over)


def scene_six(t):
    a, b = SC['six']['start'], SC['six']['end']
    t6, t1 = when('छह महीने', 'six'), when('एक दिन')
    s = [lanka(t, 'g_sx', NIGHT if t < t1 else SKY)]
    s.append(stars(t, 5, 40, 700) if t < t1 else '')
    u = clamp((t - t6) / 2.2)
    for i in range(6):
        k = clamp(u * 6 - i)
        s.append(f'<g opacity="{0.2+0.8*k:.2f}"><circle cx="{190+i*140}" cy="520" r="40" fill="#FFE7B0" stroke="{O}" stroke-width="4"/>'
                 f'<text x="{190+i*140}" y="536" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#3C2668">{i+1}</text></g>')
    if t < t1:
        s.append(kumbhakarna_lying(560, 1360, 1.0, t))
        s.append(snore(330, 1040, t))
    else:
        s.append('<circle cx="540" cy="720" r="90" fill="#FFE7B0" stroke="#F2C230" stroke-width="8"/><circle cx="540" cy="720" r="240" fill="url(#sunglow)"/>')
        s.append(put(540, 1840, 1.05, kumbhakarna(t, 'raise', expr='evil')))
    over = tag('छह महीने नींद', 540, 330, popscale(t, t6) * (1 - clamp((t - t1) / 0.3)), 66, '#FFD54A')
    over += tag('एक दिन जागना', 540, 330, popscale(t, t1), 66)
    return S.frame('six', t, ''.join(s), over)


def scene_uttara(t):
    a, b = SC['uttara']['start'], SC['uttara']['end']
    tu, tv, tr = when('उत्तरकांड'), when('वर', 'uttara'), when('ऋषियों')
    s = [forest(t, 'g_ut')]
    s.append('<circle cx="540" cy="1300" r="460" fill="url(#halo)" opacity=".5"/>')
    for i, (x, who) in enumerate(((300, 'r'), (540, 'k'), (780, 'v'))):
        if who == 'k':
            s.append(put(x, 1840, 0.9, kumbhakarna(t, 'pray', expr='calm')))
        elif who == 'r':
            s.append(put(x, 1820, 0.66, ravana(t, 'pray')))
        else:
            s.append(put(x, 1820, 0.62, vibhishana(t, 'pray')))
    if t > tv - 0.3:
        o = clamp((t - tv + 0.3) / 0.6)
        s.append(f'<g opacity="{o:.2f}">' + cloud(860, 700, 1.4) + put(860, 860, 0.42, brahma(t, 'raise', glow=0.5, look=-5)) + '</g>')
    if t > tr - 0.3:
        o = clamp((t - tr + 0.3) / 0.6)
        s.append(f'<g opacity="{o:.2f}">' + cloud(220, 700, 1.3) + put(220, 860, 0.4, indra(t, 'raise', look=5)) + '</g>')
    over = source_card('वाल्मीकि रामायण, उत्तरकांड 10', clamp((t - tu + 0.2) / 0.4) * (1 - clamp((t - tv) / 0.4)), 330)
    over += tag('तप के बाद वर', 540, 330, popscale(t, tv + 0.6) * (1 - clamp((t - tr) / 0.3)), 60)
    over += tag('इसे वर न दें', 540, 330, popscale(t, tr), 66, '#FFD54A')
    return S.frame('uttara', t, ''.join(s), over)


def scene_saraswati(t):
    a, b = SC['saraswati']['start'], SC['saraswati']['end']
    ts, tvn, ta, te = when('देवी सरस्वती'), when('वाणी'), when('अनेक वर्षों'), when('ऐसा ही हो')
    s = [forest(t, 'g_sr')]
    s.append(put(380, 1840, 1.0, kumbhakarna(t, 'pray', expr='calm', look=5)))
    s.append(cloud(820, 760, 1.4) + put(820, 900, 0.46, brahma(t, 'raise' if t > te else 'stand', glow=0.4, look=-5)))
    if ts - 0.3 < t < tvn + 1.6:
        u = ease(clamp((t - tvn) / 1.4))
        o = clamp((t - ts + 0.3) / 0.5) * (1 - clamp((t - tvn - 1.2) / 0.4))
        s.append(f'<g opacity="{o:.2f}">' + put(760 - 380 * u, 1500 - 420 * u, 0.55 * (1 - 0.8 * u), saraswati(t, pose='bless', glow=0.7)) + '</g>')
        s.append(sparkles(t, seed=4, n=14, area=(300, 900, 700, 1500)))
    if t > ta:
        k = clamp((t - ta) / 0.4)
        s.append(f'<g opacity="{k:.2f}"><path d="M480 1040 Q560 960 700 1000 Q780 1040 740 1100 Q700 1150 600 1120 L500 1150 L530 1100 Q460 1080 480 1040Z" fill="#FFF8E6" stroke="{O}" stroke-width="5"/></g>')
        s.append(snore(620, 1110, t, k))
    over = tag('देवी सरस्वती', 540, 330, popscale(t, ts) * (1 - clamp((t - ta) / 0.3)), 66, '#FFD54A')
    over += tag('अनेक वर्षों की नींद', 540, 330, popscale(t, ta) * (1 - clamp((t - te) / 0.3)), 58)
    over += tag('ऐसा ही हो', 540, 330, popscale(t, te), 66, '#FFD54A')
    return S.frame('saraswati', t, ''.join(s), over)


def scene_regret(t):
    a, b = SC['regret']['start'], SC['regret']['end']
    td, tk = when('दुखी'), when('कैसी बात')
    s = [forest(t, 'g_rg', NIGHT), stars(t, 7, 40, 800)]
    sway = 4 * math.sin(t * 1.6)
    s.append(f'<g transform="rotate({sway:.1f} 540 1840)">' + put(540, 1840, 1.1, kumbhakarna(t, 'stand', expr='calm', look=0)) + '</g>')
    if t > tk - 0.2:
        for i in range(3):
            u = ((t - tk) * 0.6 + i / 3) % 1
            s.append(f'<text x="{640+80*i}" y="{860-200*u:.0f}" font-family="{FONT}" font-weight="700" font-size="90" fill="#FFE7B0" stroke="{O}" stroke-width="5" paint-order="stroke" opacity="{1-u:.2f}">?</text>')
    over = tag('दुखी कुंभकर्ण', 540, 330, popscale(t, td) * (1 - clamp((t - tk) / 0.3)), 64)
    over += tag('यह कैसी बात निकल गई?', 540, 330, popscale(t, tk), 54, '#FFD54A')
    return S.frame('regret', t, ''.join(s), over)


def _seat(x, y, s, label_, col, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({s*k:.2f})" opacity="{min(1,k):.2f}"><rect x="-150" y="-60" width="300" height="200" rx="30" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-170 -60 Q0 -260 170 -60Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<text x="0" y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#2B1055">{label_}</text></g>')


def scene_folk(t):
    a, b = SC['folk']['start'], SC['folk']['end']
    ti, tn, tl = when('इंद्रासन'), when('निद्रासन'), when('लोक कथा')
    s = [forest(t, 'g_fk')]
    s.append(put(260, 1840, 0.9, kumbhakarna(t, 'raise' if t < tn else 'stand', expr='calm', look=6, asleep=t > tn + 1.2)))
    ki = popscale(t, ti) * (1 - clamp((t - tn) / 0.4))
    s.append(_seat(740, 1000, 1.0, 'इंद्रासन', '#FFD54A', ki))
    kn = popscale(t, tn)
    s.append(_seat(740, 1000, 1.0, 'निद्रासन', '#9AB8E8', kn))
    if t > tn + 1.2:
        s.append(snore(320, 1080, t))
    over = tag('कथा है', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - tl) / 0.3)), 56)
    over += tag('लोक कथा, वाल्मीकि में नहीं', 540, 330, popscale(t, tl), 52, '#FFD54A')
    return S.frame('folk', t, ''.join(s), over)


def scene_wake(t):
    a, b = SC['wake']['start'], SC['wake']['end']
    tj, ts, th, tl = when('जगवाया'), when('शंख'), when('हज़ार हाथी'), when('रामायण कथा')
    s = [lanka(t, 'g_wk')]
    woke = t > th + 2.6
    if not woke:
        s.append(food_heap(860, 1880, 0.8))
        s.append(kumbhakarna_lying(540, 1360, 1.0, t))
        s.append(snore(320, 1040, t, 1 - clamp((t - th - 2.0) / 0.5)))
        if t > ts - 0.2:
            for i, x in enumerate((140, 940)):
                s.append(put(x, 1880, 0.42, asura(t, ['#6A4A7A', '#5A4A3A'][i], '#2A1A2A', 'raise', headwear='turban', expr='evil', seed=30 + i)))
            s.append(conch(220, 1560, 1.0, -20) + nagada(900, 1600, 0.9, t, 1.0))
            for i in range(4):
                u = ((t - ts) * 0.8 + i / 4) % 1
                s.append(f'<circle cx="540" cy="1300" r="{100+500*u:.0f}" fill="none" stroke="#FFE7B0" stroke-width="6" opacity="{0.6*(1-u):.2f}"/>')
        if t > th - 0.2:
            for i in range(3):
                u = ((t - th) * 0.35 + i / 3) % 1
                s.append(elephant(t, 1180 - 1400 * u, 1440 - 40 * math.sin(u * math.pi * 6), 0.3, -1, 'down'))
    else:
        u = ease(clamp((t - th - 2.6) / 1.0))
        s.append(food_heap(860, 1880, 0.8))
        s.append(put(480, 1860, 0.7 + 0.45 * u, kumbhakarna(t, 'raise', expr='evil')))
        s.append(sparkles(t, seed=6, n=12, area=(200, 900, 500, 1300)))
    over = tag('रावण ने जगवाया', 540, 330, popscale(t, tj) * (1 - clamp((t - ts) / 0.3)), 60)
    over += tag('शंख और नगाड़े', 540, 330, popscale(t, ts) * (1 - clamp((t - th) / 0.3)), 62, '#FFD54A')
    over += tag('हज़ार हाथी', 540, 330, popscale(t, th) * (1 - clamp((t - tl + 0.3) / 0.3)), 66)
    kc = clamp((t - tl + 0.2) / 0.5)
    over += source_card('वाल्मीकि रामायण, युद्धकांड 60', kc, 330) if kc > 0 else ''
    return S.frame('wake', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'born': scene_born, 'indra': scene_indra, 'airavata': scene_airavata,
          'curse': scene_curse, 'plea': scene_plea, 'six': scene_six, 'uttara': scene_uttara, 'saraswati': scene_saraswati,
          'regret': scene_regret, 'folk': scene_folk, 'wake': scene_wake}
