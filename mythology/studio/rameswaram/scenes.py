import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hc = _load('hchars', '/home/claude/hanuman/chars.py')
_pa = _load('pascenes', '/home/claude/panchami/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
_rk = _load('rkscenes', '/home/claude/ravankailash/scenes.py')
prince, monkey, hanuman, sugriva, RAMA, LAKSH = _hc.prince, _hc.monkey, _hc.hanuman, _hc.sugriva, _hc.RAMA, _hc.LAKSH
sita_van, ravana, rishi, tree = _pa.sita_van, _pa.ravana, _pr.rishi, _pr.tree
linga, kailash_bg, ocean, bilva, lotus = _hh.linga, _hh.kailash_bg, _nk.ocean, _hh.bilva, _hh.lotus
shiva_on = _rk.shiva_on

S = Story('/home/claude/rameswaram/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# rama palette (brand.yaml); the previous video (Ravana lifts Kailash) used shiva
SKY = ('#3A2A1A', '#8A5A2E', '#E8B06A')
GROUND, ACCENT = '#6B8F3A', '#F2C230'
DUSK = ('#1E140C', '#4A2E18', '#8A5A2E')
SAND = '#E8CF98'


def rama(t, pose='stand', **kw): return prince(t, RAMA, pose, **kw)
def lakshmana(t, pose='stand', **kw): return prince(t, LAKSH, pose, seed=2, **kw)


# ---------------- props and places (reusable) ----------------
def shore(t, gid, cols=SKY, sun=True):
    """The southern sea shore: sky, sun low on the water, waves, a strip of sand."""
    s = [sky(*cols, gid)]
    if sun: s.append('<circle cx="760" cy="860" r="90" fill="#FFE7B0" opacity=".9"/><circle cx="760" cy="860" r="260" fill="url(#sunglow)"/>')
    s.append(ocean(t, 960, '#2E6A8A', '#9AD0E8'))
    s.append(f'<path d="M0 1260 Q300 1220 560 1260 T1080 1240 V1920 H0Z" fill="{SAND}"/>')
    s.append(f'<path d="M0 1260 Q300 1220 560 1260 T1080 1240" fill="none" stroke="#FFF8E6" stroke-width="8" opacity=".7"/>')
    return ''.join(s)


def rock(x, y, s, seed=0, col='#8A7A6A'):
    r = random.Random(seed)
    pts = [(math.cos(a) * (60 + r.uniform(-12, 12)), math.sin(a) * (40 + r.uniform(-8, 8))) for a in [i * math.pi / 4 for i in range(8)]]
    d = 'M' + ' L'.join(f'{px:.0f} {py:.0f}' for px, py in pts) + 'Z'
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="{d}" fill="{col}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/><path d="M-30 -14 q20 -10 40 0" stroke="#FFF" stroke-opacity=".3" stroke-width="5" fill="none"/></g>'


def setu(t, n, y=1080, x0=320):
    """The bridge of rocks going out into the sea; n rocks laid so far (can be fractional)."""
    g = ''
    for i in range(int(n) + 1):
        k = clamp(n - i)
        if k <= 0: break
        x = x0 + i * 74; yy = y - i * 14 + 30 * (1 - ease(k))
        g += rock(x, yy, 0.8 * (1 - i * 0.03), seed=i)
    return g


def sand_linga(x, y, s, t, k=1.0, glow=0.0):
    """Sita's linga shaped from sand: the shape of linga() in sand colour."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{min(1,k):.2f}">'
    if glow: g += f'<circle cy="-160" r="{240+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    h = 220 * ease(k)
    g += (f'<path d="M-170 0 L170 0 L140 -55 L-140 -55Z" fill="#D9B880" stroke="{O}" stroke-width="5"/>'
          f'<path d="M-62 -55 L-62 {-55-h:.0f} Q-62 {-115-h:.0f} 0 {-115-h:.0f} Q62 {-115-h:.0f} 62 {-55-h:.0f} L62 -55Z" fill="#E8CF98" stroke="{O}" stroke-width="5"/>')
    for i in range(14):
        rr = random.Random(i); g += f'<circle cx="{rr.uniform(-50,50):.0f}" cy="{rr.uniform(-60-h, -60):.0f}" r="3" fill="#B8945A"/>'
    if k >= 1: g += '<circle cx="0" cy="-230" r="7" fill="#D0353A"/>'
    return g + '</g>'


def temple_gopuram(x, y, s, col='#E8C060'):
    """A south Indian temple gateway tower (gopuram), tiered, with a gold kalash on top."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    for i in range(6):
        w = 420 - i * 56; yy = -i * 90
        g += f'<path d="M{-w/2:.0f} {yy} L{w/2:.0f} {yy} L{w/2-14:.0f} {yy-90} L{-w/2+14:.0f} {yy-90}Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
        for j in range(-2, 3): g += f'<rect x="{j*w/6-10:.0f}" y="{yy-66}" width="20" height="40" rx="8" fill="#8A6A4A" opacity=".6"/>'
    g += f'<path d="M-90 -540 Q0 -620 90 -540Z" fill="{col}" stroke="{O}" stroke-width="5"/><circle cx="0" cy="-630" r="20" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-60 0 V-150 Q0 -210 60 -150 V0Z" fill="#4A3A2A" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def corridor(t, gid):
    """Inside the temple: rows of pillars going back."""
    s = [sky('#3A2A1A', '#6A4A2A', '#A07A4A', gid)]
    s.append('<path d="M0 1920 L400 1000 L680 1000 L1080 1920Z" fill="#C8A878"/>')
    for i in range(6):
        k = 1 - i * 0.14; xl, xr = 540 - 520 * k, 540 + 520 * k; top = 1000 - 700 * k; bot = 1000 + 900 * k
        for x in (xl, xr):
            s.append(f'<rect x="{x-40*k:.0f}" y="{top:.0f}" width="{80*k:.0f}" height="{bot-top:.0f}" fill="#B8925A" stroke="{O}" stroke-width="{4*k+1:.1f}"/>')
    return ''.join(s)


def dot_count(x, y, n, k, col='#FFD54A'):
    if k <= 0: return ''
    return ''.join(f'<circle cx="{x + (i % 6) * 70 - 175:.0f}" cy="{y + (i // 6) * 70:.0f}" r="{22*popscale(k*12, i*0.6):.0f}" fill="{col}" stroke="{O}" stroke-width="4"/>' for i in range(n))


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tl, td = when('शिवलिंग', 'hook'), when('दो शिवलिंग')
    s = [shore(t, 'g_hk')]
    s.append(setu(t, 6 * ease(clamp((t - a) / 3.0)), 1120, 560))
    if t < td:
        s.append(linga(400, 1560, 0.9, t, glow=0.6 * clamp((t - tl) / 0.5)))
        s.append(put(760, 1880, 0.7, rama(t, 'namaste', look=-6)))
    else:
        k = clamp((t - td) / 0.5)
        s.append(linga(320, 1560, 0.8, t, glow=0.5) + sand_linga(760, 1560, 0.8, t, k, glow=0.5 * k))
        s.append(f'<text x="540" y="1250" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFD54A" stroke="{O}" stroke-width="7" paint-order="stroke" opacity="{k:.2f}">2</text>')
    over = tag('शिवलिंग क्यों?', 540, 330, popscale(t, tl) * (1 - clamp((t - td) / 0.3)), 66, '#FFD54A')
    over += tag('दो शिवलिंग?', 540, 330, popscale(t, td), 70)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    s = [shore(t, 'g_in')]
    s.append(put(300, 1860, 0.66, rama(t, 'stand', look=4)))
    s.append(put(520, 1860, 0.6, lakshmana(t, 'stand', look=4)))
    for i in range(3):
        x = 760 + i * 120
        s.append(put(x - 40, 1520 - 10 * abs(math.sin(t * 4 + i)), 0.34, monkey(t, *_hc.HAN if i == 1 else ('#B8804A', '#F0CFA0', '#6E9A4A'), 'stand', look=-5, seed=i)))
    over = source_card('रामचरितमानस, लंकाकांड', clamp((t - a - 0.2) / 0.4), 330)
    return S.frame('intro', t, ''.join(s), over)


def scene_setu(t):
    a, b = SC['setu']['start'], SC['setu']['end']
    tp, tn = when('पत्थर', 'setu'), when('नल और नील')
    s = [shore(t, 'g_su')]
    s.append(setu(t, 2 + 6 * ease(clamp((t - tn) / 3.0)), 1120, 420))
    for i in range(3):
        u = ((t - a) * 0.35 + i / 3) % 1
        x = 100 + 520 * u
        s.append(put(x, 1460, 0.32, monkey(t, '#B8804A', '#F0CFA0', '#6E9A4A', 'carry', seed=i + 3)) + rock(x, 1460 - 0.32 * 760, 0.6, seed=10 + i))
    if t > tn - 0.3:
        o = clamp((t - tn + 0.3) / 0.5)
        s.append(f'<g opacity="{o:.2f}">' + put(800, 1560, 0.4, monkey(t, '#8A6A4A', '#E8C89A', '#3F6FA8', 'point', look=-6, seed=21)) + put(960, 1560, 0.4, monkey(t, '#6A5A4A', '#E0C090', '#8E4AA6', 'carry', look=-6, seed=22)) + '</g>')
    over = tag('बड़े-बड़े पत्थर', 540, 330, popscale(t, tp) * (1 - clamp((t - tn) / 0.3)), 62)
    over += tag('नल और नील का सेतु', 540, 330, popscale(t, tn), 60, '#FFD54A')
    return S.frame('setu', t, ''.join(s), over)


def scene_wish(t):
    a, b = SC['wish']['start'], SC['wish']['end']
    ts, ti = when('भगवान शिव', 'wish'), when('गहरी इच्छा')
    s = [shore(t, 'g_ws')]
    s.append(setu(t, 8, 1120, 420))
    s.append(put(380, 1880, 0.74, rama(t, 'talk' if t < ti else 'namaste', look=5)))
    if t > ts - 0.3:
        k = clamp((t - ts + 0.3) / 0.8)
        s.append(f'<g opacity="{k:.2f}">' + cloud(780, 820, 1.4, '#FFF4E0') + shiva_on(780, 1020, 0.34, t) + '</g>')
        s.append(sparkles(t, seed=3, n=12, area=(600, 980, 500, 1000)))
    over = tag('भगवान शिव की स्थापना', 540, 330, popscale(t, ts) * (1 - clamp((t - ti) / 0.3)), 56, '#FFD54A')
    over += tag('मन की गहरी इच्छा', 540, 330, popscale(t, ti), 60)
    return S.frame('wish', t, ''.join(s), over)


def scene_munis(t):
    a, b = SC['munis']['start'], SC['munis']['end']
    tg, tm, tl, tp = when('सुग्रीव'), when('श्रेष्ठ मुनियों'), when('शिवलिंग', 'munis'), when('पूजा', 'munis')
    s = [shore(t, 'g_mn')]
    if t < tl:
        s.append(put(240, 1820, 0.56, sugriva(t, pose='point', look=6)))
        for i in range(2):
            u = ease(clamp((t - tg - 0.4 - i * 0.3) / 1.4))
            s.append(put(420 + 600 * u, 1880 - 40 * abs(math.sin(t * 7 + i)), 0.36, monkey(t, '#B8804A', '#F0CFA0', '#6E9A4A', 'stand', seed=30 + i)))
        if t > tm:
            for i in range(3):
                u = ease(clamp((t - tm - i * 0.25) / 1.2))
                s.append(put(1180 - 420 * u + i * 130, 1800, 0.46, rishi(t, 'pray', look=-5)))
    else:
        k = clamp((t - tl) / 0.8)
        s.append(linga(540, 1560, 0.9 * ease(k) + 0.01, t, glow=0.7 * k))
        s.append(put(180, 1800, 0.46, rishi(t, 'pray', look=6)) + put(900, 1800, 0.46, rishi(t, 'raise' if t > tp else 'pray', look=-6)))
        if t > tp:
            for i in range(10):
                u = ((t - tp) * 0.6 + i / 10) % 1
                s.append(bilva(380 + (i * 47) % 320, 1100 + 340 * u, 1.3, 1 - u))
    over = tag('सुग्रीव ने दूत भेजे', 540, 330, popscale(t, tg) * (1 - clamp((t - tm) / 0.3)), 60)
    over += tag('श्रेष्ठ मुनि', 540, 330, popscale(t, tm) * (1 - clamp((t - tl) / 0.3)), 66, '#FFD54A')
    over += tag('शिवलिंग की स्थापना', 540, 330, popscale(t, tl), 58, '#FFD54A')
    return S.frame('munis', t, ''.join(s), over)


def scene_dear(t):
    a, b = SC['dear']['start'], SC['dear']['end']
    tp, td = when('प्रिय', 'dear'), when('द्रोह')
    s = [shore(t, 'g_dr', DUSK, sun=False), stars(t, 4, 40, 900)]
    s.append(linga(700, 1560, 0.9, t, glow=0.6))
    s.append(put(300, 1880, 0.74, rama(t, 'namaste' if t < td else 'talk', look=5)))
    if t > tp:
        for i in range(4):
            u = ((t - tp) * 0.5 + i / 4) % 1
            s.append(f'<path transform="translate({420+300*u:.0f},{1150-200*u:.0f}) scale({1-0.4*u:.2f})" d="M0 30 C-60 -20 -30 -70 0 -36 C30 -70 60 -20 0 30Z" fill="#E85A8A" stroke="{O}" stroke-width="4" opacity="{1-u:.2f}"/>')
    over = tag('शिव के समान प्रिय कोई नहीं', 540, 330, popscale(t, tp) * (1 - clamp((t - td) / 0.3)), 50, '#FFD54A')
    over += tag('शिव द्रोही मेरा भक्त नहीं', 540, 330, popscale(t, td), 52)
    return S.frame('dear', t, ''.join(s), over)


def scene_darshan(t):
    a, b = SC['darshan']['start'], SC['darshan']['end']
    tr, tm = when('रामेश्वर', 'darshan'), when('मेरे लोक')
    s = [shore(t, 'g_ds')]
    s.append(linga(540, 1560, 1.0, t, glow=0.8))
    for i in range(4):
        x = 160 + i * 250 if i < 2 else 160 + (i + 1) * 190
        sk = ['#D9A877', '#C98F62', '#E6B88E', '#B07A50'][i]
        s.append(put([140, 300, 780, 940][i], 1480, 0.3, asura(t, sk, ['#2E7D4F', '#3F6FA8', '#E8913A', '#C8202E'][i], 'pray', headwear='turban', seed=40 + i, look=3 if i < 2 else -3)))
    if t > tm:
        k = clamp((t - tm) / 0.8)
        s.append(f'<rect x="0" y="0" width="1080" height="1920" fill="#FFF4D2" opacity="{0.25*k:.2f}"/>')
        s.append(sparkles(t, seed=5, n=20, area=(80, 1000, 500, 1300)))
    over = tag('रामेश्वर के दर्शन', 540, 330, popscale(t, tr) * (1 - clamp((t - tm) / 0.3)), 62, '#FFD54A')
    over += tag('राम के लोक में', 540, 330, popscale(t, tm), 64)
    return S.frame('darshan', t, ''.join(s), over)


def scene_temple(t):
    a, b = SC['temple']['start'], SC['temple']['end']
    tmn, tp, tb = when('मान्यता है'), when('प्रायश्चित'), when('ब्राह्मण')
    s = [shore(t, 'g_tm', sun=t < SC['temple']['start'] + 2.0)]
    if t < tmn:
        s.append(temple_gopuram(540, 1560, 1.1 + 0.05 * ease(clamp((t - a) / 2))))
    else:
        s.append(f'<rect x="0" y="0" width="1080" height="1920" fill="#1E140C" opacity=".2"/>')
        s.append(put(330, 1880, 0.74, rama(t, 'namaste', look=5, mouth='sad')))
        if t > tb - 0.3:
            k = clamp((t - tb + 0.3) / 0.6)
            s.append(f'<g opacity="{k*0.95:.2f}">' + cloud(780, 1000, 1.8, '#8A7A8A') + put(780, 1060, 0.34, ravana(t, 'stand', look=-4)) + '</g>')
    over = tag('मंदिर की परंपरा', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - tmn) / 0.3)), 62, '#FFD54A')
    over += tag('मान्यता: प्रायश्चित', 540, 330, popscale(t, tmn) * (1 - clamp((t - tb) / 0.3)), 60)
    over += tag('रावण, ब्राह्मण कुल', 540, 330, popscale(t, tb), 60)
    return S.frame('temple', t, ''.join(s), over)


def scene_hanuman(t):
    a, b = SC['hanuman']['start'], SC['hanuman']['end']
    th, td = when('हनुमान जी', 'hanuman'), when('देर')
    s = [shore(t, 'g_hn')]
    s.append(put(300, 1880, 0.72, rama(t, 'talk', look=5)))
    u = ease(clamp((t - th - 1.2) / 1.6))
    s.append(put(720 + 200 * u, 1880 - 900 * u, 0.6 * (1 - 0.7 * u) + 0.01, hanuman(t, pose='namaste' if u < 0.05 else 'point', look=-5)))
    if t > td:
        k = clamp((t - td) / 0.4)
        ang = (t - td) * 240
        s.append(f'<g opacity="{k:.2f}" transform="translate(760 900)"><circle r="110" fill="#FFF8E6" stroke="{O}" stroke-width="7"/>'
                 f'<path d="M0 0 V-80 M0 0 L{60*math.cos(math.radians(ang)):.0f} {60*math.sin(math.radians(ang)):.0f}" stroke="{O}" stroke-width="9" stroke-linecap="round"/></g>')
    over = tag('शिवलिंग लाने भेजा', 540, 330, popscale(t, th) * (1 - clamp((t - td) / 0.3)), 60)
    over += tag('लौटने में देर', 540, 330, popscale(t, td), 64, '#FFD54A')
    return S.frame('hanuman', t, ''.join(s), over)


def scene_sand(t):
    a, b = SC['sand']['start'], SC['sand']['end']
    ts, tp, tr = when('सीता जी'), when('पूजा', 'sand'), when('रामलिंगम')
    s = [shore(t, 'g_sd')]
    grow = clamp((t - ts - 0.8) / 2.0)
    s.append(sand_linga(560, 1640, 0.9, t, grow if grow > 0 else 0.01, glow=0.6 * clamp((t - tp) / 0.5)))
    s.append(put(260, 1900, 0.66, sita_van(t, pose='namaste' if t > tp else 'stand', look=5)))
    s.append(put(860, 1900, 0.7, rama(t, 'namaste' if t > tp else 'stand', look=-5)))
    if ts < t < tp:
        for i in range(6):
            u = ((t - ts) * 1.2 + i / 6) % 1
            s.append(f'<circle cx="{380+160*u:.0f}" cy="{1560-60*math.sin(u*math.pi):.0f}" r="6" fill="#D9B880" opacity="{1-u:.2f}"/>')
    over = tag('रेत का शिवलिंग', 540, 330, popscale(t, ts) * (1 - clamp((t - tr) / 0.3)), 64, '#FFD54A')
    over += tag('रामलिंगम', 540, 330, popscale(t, tr), 76, '#FFD54A')
    return S.frame('sand', t, ''.join(s), over)


def scene_vishwa(t):
    a, b = SC['vishwa']['start'], SC['vishwa']['end']
    tk, tf, ta = when('कैलाश', 'vishwa'), [c['start'] for c in SC['vishwa']['caps'] if 'पहले' in c['text']][0], when('आज भी')
    s = [shore(t, 'g_vw')]
    if t < ta:
        u = ease(clamp((t - a) / 1.6))
        s.append(sand_linga(760, 1640, 0.8, t, 1.0, glow=0.4))
        if t < tf:
            s.append(put(300, 1060 + 820 * u, 0.6, hanuman(t, pose='carry', look=4)) + linga(300, 1060 + 820 * u - 0.6 * 720, 0.45, t, glow=0.5))
        else:
            s.append(linga(300, 1640, 0.8, t, glow=0.8))
            s.append(put(540, 1900, 0.5, hanuman(t, pose='namaste')))
            s.append(dot_count(300, 1040, 1, clamp((t - tf) / 0.3)))
            s.append(f'<text x="300" y="1062" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="40" fill="#2B1055" opacity="{clamp((t-tf)/0.3):.2f}">1</text>')
    else:
        s = [corridor(t, 'g_cd')]
        s.append(linga(540, 1500, 0.8, t, glow=0.7))
        for i in range(3):
            s.append(put([200, 880, 330][i], 1500, 0.3, asura(t, ['#D9A877', '#C98F62', '#E6B88E'][i], '#F4F1EA', 'pray', headwear='turban', seed=50 + i)))
        for i in range(3):
            fl = 1 + 0.2 * math.sin(t * 9 + i)
            s.append(f'<ellipse cx="{420+i*120}" cy="{1060}" rx="{12*fl:.0f}" ry="{24*fl:.0f}" fill="#FFB040"/>')
    over = tag('विश्वलिंगम', 540, 330, popscale(t, tk) * (1 - clamp((t - tf) / 0.3)), 76, '#FFD54A')
    over += tag('पहले विश्वलिंगम की पूजा', 540, 330, popscale(t, tf) * (1 - clamp((t - ta) / 0.3)), 52)
    over += tag('आज भी', 540, 330, popscale(t, ta), 70, '#FFD54A')
    return S.frame('vishwa', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tj, tm = when('बारह'), when('मंदिर कथा')
    s = [shore(t, 'g_en', DUSK, sun=False), stars(t, 8, 60, 900)]
    s.append(temple_gopuram(540, 1600, 1.15))
    for i in range(12):
        k = popscale(t, tj + 0.6 + i * 0.12)
        ang = math.pi + i * math.pi / 11
        s.append(f'<circle cx="{540+420*math.cos(ang):.0f}" cy="{1000+300*math.sin(ang):.0f}" r="{24*k:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="4"/>')
    over = tag('12 ज्योतिर्लिंगों में एक', 540, 330, popscale(t, tj) * (1 - clamp((t - tm) / 0.3)), 56, '#FFD54A')
    over += source_card('रामचरितमानस और मंदिर परंपरा', clamp((t - tm) / 0.4), 330)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'setu': scene_setu, 'wish': scene_wish, 'munis': scene_munis,
          'dear': scene_dear, 'darshan': scene_darshan, 'temple': scene_temple, 'hanuman': scene_hanuman,
          'sand': scene_sand, 'vishwa': scene_vishwa, 'end': scene_end}
