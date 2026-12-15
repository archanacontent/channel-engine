import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_tu = _load('tuscenes', '/home/claude/tulsi/scenes.py')
_me = _load('mescenes', '/home/claude/meenakshi/scenes.py')
rishi, baby, gopuram, tulsi_plant, rangoli, parrot = _pr.rishi, _pr.baby, _mk.gopuram, _vr.tulsi_plant, _tu.rangoli, _me.parrot

S = Story('/home/claude/andal/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): Andal's Lord is Vishnu as Ranganatha
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
DAWN = ('#1A2450', '#6A5A9A', '#F2A07A')
NIGHT = ('#060A1E', '#0E1A3A', '#1E2E5A')
GARDEN = '#3E6B3A'
FLOWERS = ['#F7A01E', '#FFFFFF', '#E8302E', '#F2C230']


# ---------------- characters (reusable) ----------------
def namam(hy=-700):
    """Sri Vaishnava urdhva pundra on the forehead: white U with a red centre line."""
    return (f'<path d="M-16 {hy-62} L-12 {hy-26} Q0 {hy-16} 12 {hy-26} L16 {hy-62}" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round"/>'
            f'<line x1="0" y1="{hy-58} " x2="0" y2="{hy-28}" stroke="#D0202E" stroke-width="6" stroke-linecap="round"/>')


def periyalvar(t, pose='stand', look=0, glow=0.0):
    """Periyalvar (Vishnuchittar): white-bearded Vaishnava devotee, bare head with a tuft, namam on the forehead. Feet at 0,0."""
    hy = -700
    g = rishi(t, pose, look, glow)
    g += (f'<path d="M-66 {hy-16} Q-74 {hy-118} 0 {hy-120} Q74 {hy-118} 66 {hy-16} Q0 {hy-40} -66 {hy-16}Z" fill="#E0B088" stroke="{O}" stroke-width="5"/>'
          f'<circle cx="30" cy="{hy-124}" r="22" fill="#EDEDE6" stroke="{O}" stroke-width="4"/>')
    g += f'<path d="M-38 {hy-18} q14 -8 28 0 M10 {hy-18} q14 -8 28 0" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>'
    return g + namam(hy - 8)


def flower_garland(k=1.0, hy=-700, n=13):
    """Flower garland hanging from the neck down to the chest."""
    if k <= 0: return ''
    g = ''
    for i in range(n):
        u = i / (n - 1)
        x = -66 + 132 * u; y = hy + 110 + 190 * math.sin(u * math.pi)
        g += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{14*k:.1f}" fill="{FLOWERS[i%4]}" stroke="{O}" stroke-width="3"/>'
    return g


def kodai(t, pose='stand', look=0, walk=0.0, garland=0.0, glow=0.0, parrot_on=False, crown=False):
    """Kodai (Andal): green silk saree, side knot (kondai) with flowers, optional parrot on the left hand and garland. Feet at 0,0."""
    g = woman(t, '#D9A877', '#2E8B57', '#E2A93B', pose=pose, crown=crown, look=look, walk=walk, glow=glow, seed=5)
    if not crown:
        g += (f'<circle cx="-62" cy="-800" r="40" fill="#2E211B" stroke="{O}" stroke-width="5"/>'
              + ''.join(f'<circle cx="{-62+40*math.cos(a):.0f}" cy="{-800+40*math.sin(a):.0f}" r="9" fill="#FFFFFF" stroke="{O}" stroke-width="2"/>' for a in [i * 0.7 - 2.4 for i in range(6)]))
    g += flower_garland(garland)
    if parrot_on:
        g += parrot(-112, -440, 0.7, t)
    return g


def gopi(t, i, pose='namaste', look=0, walk=0.0):
    return woman(t, ['#D9A877', '#C98F62', '#E6B88E'][i % 3], ['#C8202E', '#8E4AA6', '#E8913A', '#3E6FB5'][i % 4], '#E2A93B', pose=pose, look=look, walk=walk, seed=i + 2)


def ranganatha(t, s=1.0, glow=0.0):
    """Lord Ranganatha reclining on Adishesha. Origin is the centre of the serpent bed's base; head to the left."""
    g = f'<g transform="scale({s})">'
    if glow: g += f'<ellipse cx="0" cy="-200" rx="{560*glow:.0f}" ry="{320*glow:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    for i in range(4):
        g += f'<ellipse cx="{30-i*10}" cy="{-30-i*44}" rx="{420-i*30}" ry="44" fill="#3E8E5A" stroke="{O}" stroke-width="5"/>'
        g += f'<path d="M{-360+i*30} {-30-i*44} L{360-i*30} {-30-i*44}" stroke="#7FC08A" stroke-width="6" stroke-dasharray="18 22"/>'
    # five-hooded canopy behind the head
    for k in range(-2, 3):
        a = math.radians(-90 + k * 26)
        x, y = -200 + 150 * math.cos(a), -280 + 150 * math.sin(a)
        g += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="54" ry="74" fill="#3E8E5A" stroke="{O}" stroke-width="5" transform="rotate({k*26} {x:.0f} {y:.0f})"/>'
        g += f'<circle cx="{x-14:.0f}" cy="{y-10:.0f}" r="6" fill="#FFD54A"/><circle cx="{x+14:.0f}" cy="{y-10:.0f}" r="6" fill="#FFD54A"/>'
    g += f'<path d="M-200 -300 L-200 -190" stroke="#3E8E5A" stroke-width="80"/>'
    breathe = 1 + 0.012 * math.sin(t * 2.2)
    g += f'<g transform="translate(300 -235) rotate(-90) scale(0.62 {0.62*breathe:.3f})">{deity(t, "vis", eyes="open")}</g>'
    return g + '</g>'


def palanquin(x, y, t, rider, bounce=1.0):
    """Wedding palanquin with a rider inside and four bearers. Feet of the bearers at x,y."""
    b = 6 * math.sin(t * 8) * bounce
    g = f'<g transform="translate({x:.0f},{y:.0f})">'
    for i, bx in enumerate((-300, -170, 170, 300)):
        g += put(bx, 0, 0.5, asura(t + i, ['#B07A50', '#C98F62'][i % 2], '#F4F1EA', 'raise', headwear='turban', seed=40 + i, look=4))
    g += f'<g transform="translate(0 {-430+b:.0f})">'
    g += f'<rect x="-380" y="-14" width="760" height="24" rx="10" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-150" y="-280" width="300" height="270" rx="18" fill="#E8302E" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-180 -280 Q0 -410 180 -280Z" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-110" y="-250" width="220" height="210" rx="14" fill="#FFF3C4"/>'
    g += f'<clipPath id="pk"><rect x="-110" y="-250" width="220" height="210"/></clipPath><g clip-path="url(#pk)">{put(0, 160, 0.4, rider)}</g>'
    g += ''.join(f'<circle cx="{-140+i*35}" cy="-14" r="10" fill="#F2A33A"/>' for i in range(9))
    return g + '</g></g>'


def garden(t, gid, cols=SKY, temple=True):
    s = [sky(*cols, gid)]
    if temple: s.append(gopuram(780, 1180, 0.9))
    s.append(f'<path d="M0 1160 Q540 1110 1080 1160 V1920 H0Z" fill="{GARDEN}"/>')
    r = random.Random(4)
    for i in range(16):
        x, y = r.uniform(30, 1050), r.uniform(1200, 1360)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="12" fill="{FLOWERS[i%4]}" stroke="{O}" stroke-width="2"/>')
    return ''.join(s)


def basket(x, y, s, k=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-90 -50 L90 -50 L70 30 L-70 30Z" fill="#C8963A" stroke="{O}" stroke-width="5"/>'
    for i in range(int(10 * k)):
        g += f'<circle cx="{-70+i*16}" cy="{-56-8*(i%2)}" r="13" fill="{FLOWERS[i%4]}" stroke="{O}" stroke-width="2"/>'
    return g + '</g>'


def sanctum(t, gid, light=0.0):
    s = [f'<rect width="1080" height="1920" fill="#2A1A10"/>']
    s.append(f'<path d="M140 1920 L140 640 Q540 380 940 640 L940 1920Z" fill="#5A3A1A" stroke="#C8963A" stroke-width="10"/>')
    for x in (200, 880):
        s.append(f'<rect x="{x-30}" y="640" width="60" height="1280" fill="#7A5232" stroke="{O}" stroke-width="5"/>')
        s.append(diya(x, 1300, 1.4, t))
    if light > 0:
        s.append(f'<rect width="1080" height="1920" fill="#FFF3C4" opacity="{0.5*light:.2f}"/>')
    return ''.join(s)


def alvar_row(k, hl=None):
    """Twelve small medallions; hl index is lit."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    for i in range(12):
        x = 120 + (i % 6) * 168; y = 560 + (i // 6) * 150
        on = i == hl
        g += f'<circle cx="{x}" cy="{y}" r="58" fill="{"#FFD54A" if on else "#3C2668"}" stroke="#FFE7B0" stroke-width="5"/>'
        g += f'<circle cx="{x}" cy="{y-14}" r="18" fill="#{"2E8B57" if on else "E0B088"}"/><path d="M{x-28} {y+34} Q{x} {y} {x+28} {y+34}Z" fill="#{"2E8B57" if on else "F4F1EA"}"/>'
    return g + '</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tv = when('व्रत', 'hook')
    s = [sky(*SKY, 'g_hk'), stars(t, 3, 60, 900), f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>']
    s.append(f'<g opacity=".85">{put(540, 1060, 0.9, ranganatha(t, 1.0, glow=0.5 + 0.2 * math.sin(t * 2)))}</g>')
    s.append(put(540, 1880, 0.68, kodai(t, 'namaste', look=0, garland=1.0)))
    over = tag('भगवान से ही विवाह?', 540, 300, popscale(t, a + 0.3), 64, '#FFD54A')
    over += tag('एक बालिका का व्रत', 540, 450, popscale(t, tv), 54)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tm, tdh, ta, tt = when('मार्गळि', 'today'), when('धनुर्मास'), when('आंडाल', 'today'), when('तीस पद')
    s = [sky(*DAWN, 'g_td'), stars(t, 5, 40, 600), f'<rect x="0" y="1300" width="1080" height="620" fill="#8A6A5A"/>']
    s.append(gopuram(540, 1300, 0.8))
    s.append(rangoli(540, 1560, clamp((t - a) / 2.0)))
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1500, 1.4, t, seed=i))
    over = tag('मार्गळि', 540, 300, popscale(t, tm) * (1 - clamp((t - ta + 0.3) / 0.3)), 72, '#FFD54A')
    over += tag('धनुर्मास', 540, 450, popscale(t, tdh) * (1 - clamp((t - ta + 0.3) / 0.3)), 58)
    over += tag('आंडाल का तिरुप्पावै', 540, 300, popscale(t, ta), 60, '#FFD54A')
    if t > tt - 0.2:
        n = 1 + int(clamp((t - tt) / 2.0) * 29)
        over += tag(f'{n} / 30 पद', 540, 450, popscale(t, tt), 58)
    return S.frame('today', t, ''.join(s), over)


def scene_found(t):
    a, b = SC['found']['start'], SC['found']['end']
    ts, tp, tb, tk = when('श्रीविल्लिपुत्तूर'), when('पेरियाळ्वार', 'found'), when('बच्ची'), when('कोदै', 'found')
    s = [garden(t, 'g_fd')]
    s.append(tulsi_plant(300, 1500, 1.6, grow=1.0, t=t))
    if t > tb - 0.4:
        k = clamp((t - tb + 0.4) / 0.6)
        s.append(f'<circle cx="300" cy="1500" r="{180*k:.0f}" fill="url(#halo)"/>')
        s.append(baby(300, 1500, 1.4, t=t))
    u = ease(clamp((t - tp) / 2.0))
    s.append(put(900 - 260 * u, 1860, 0.78, periyalvar(t, 'pray' if t > tk else 'stand', look=-6)))
    over = source_card('कथा: श्री वैष्णव परंपरा', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - ts + 0.2) / 0.3)), 330)
    over += tag('श्रीविल्लिपुत्तूर, तमिलनाडु', 540, 330, popscale(t, ts) * (1 - clamp((t - tp + 0.3) / 0.3)), 54)
    over += tag('पेरियाळ्वार', 540, 330, popscale(t, tp) * (1 - clamp((t - tb + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('तुलसी के नीचे बच्ची', 540, 330, popscale(t, tb) * (1 - clamp((t - tk + 0.3) / 0.3)), 56)
    over += tag('कोदै', 540, 330, popscale(t, tk), 78, '#FFD54A')
    return S.frame('found', t, ''.join(s), over)


def scene_garland(t):
    a, b = SC['garland']['start'], SC['garland']['end']
    tm, tw = when('फूलों की माला'), when('खुद पहनकर')
    s = [garden(t, 'g_gl')]
    if t < tw - 0.3:
        k = clamp((t - a) / 4.0)
        s.append(put(420, 1860, 0.8, periyalvar(t, 'pray', look=6)))
        s.append(basket(700, 1560, 1.4, k))
        s.append(f'<g transform="translate(700 1360)">{flower_garland(1.0, hy=-300, n=max(2, int(13*k)))}</g>')
    else:
        u = clamp((t - tw) / 1.2)
        s.append(put(540, 1860, 0.85, kodai(t, 'namaste', look=4 * math.sin(t * 2), garland=u)))
        for i in range(6):
            r = 260 + 20 * math.sin(t * 3 + i)
            s.append(spark(540 + r * math.cos(t + i), 1250 + 0.5 * r * math.sin(t + i), 18, 0.8))
    over = tag('भगवान के लिए माला', 540, 300, popscale(t, tm) * (1 - clamp((t - tw + 0.3) / 0.3)), 58, '#FFD54A')
    over += tag('पहले खुद पहनकर', 540, 300, popscale(t, tw), 60, '#FFD54A')
    return S.frame('garland', t, ''.join(s), over)


def scene_caught(t):
    a, b = SC['caught']['start'], SC['caught']['end']
    td, tn = when('देख'), when('नहीं चढ़ाई')
    s = [garden(t, 'g_ct')]
    s.append(put(330, 1860, 0.8, kodai(t, 'stand', look=6, garland=1.0 - clamp((t - tn) / 0.8))))
    s.append(put(780, 1860, 0.82, periyalvar(t, 'raise' if t > td else 'stand', look=-6)))
    if t > tn:
        u = ease(clamp((t - tn) / 0.8))
        s.append(f'<g transform="translate({540+120*u:.0f} {1260+260*u:.0f})">{flower_garland(1.0, hy=-300)}</g>')
    over = tag('पिता ने देख लिया', 540, 300, popscale(t, td) * (1 - clamp((t - tn + 0.3) / 0.3)), 58)
    over += tag('माला नहीं चढ़ी', 540, 300, popscale(t, tn), 62, '#FF8A6A')
    return S.frame('caught', t, ''.join(s), over)


def scene_dream(t):
    a, b = SC['dream']['start'], SC['dream']['end']
    ts, tg, tn = when('सपने'), when('पहनी हुई माला'), when('सूडिकोडुत्त')
    if t < tn - 0.3:
        s = [sky(*NIGHT, 'g_dr'), stars(t, 7, 120, 1300), f'<rect x="0" y="1480" width="1080" height="440" fill="#1A1430"/>']
        s.append(f'<g transform="translate(800 1420) rotate(-90)">{put(0, 0, 0.6, periyalvar(t, "stand"))}</g>')
        for i in range(3):
            z = (t * 0.8 + i / 3) % 1
            s.append(f'<text x="{620+60*z:.0f}" y="{1000-160*z:.0f}" font-family="{FONT}" font-weight="700" font-size="{40+30*z:.0f}" fill="#BFD0FF" opacity="{1-z:.2f}">z</text>')
        k = clamp((t - ts) / 0.8)
        if k > 0:
            s.append(f'<circle cx="540" cy="760" r="{330*k:.0f}" fill="#2B3A7A" stroke="#F7D060" stroke-width="8" opacity=".95"/>')
            s.append(f'<g opacity="{k:.2f}"><clipPath id="drc"><circle cx="540" cy="760" r="322"/></clipPath><g clip-path="url(#drc)">'
                     f'<circle cx="540" cy="760" r="300" fill="url(#halo)"/>{put(540, 1180, 0.62, deity(t, "vis", pose="stand"))}</g></g>')
            if t > tg:
                s.append(f'<g transform="translate(540 1040)">{flower_garland(1.0, hy=-300)}</g>')
        over = tag('भगवान का सपना', 540, 300, popscale(t, ts) * (1 - clamp((t - tg + 0.3) / 0.3)), 58, '#FFD54A')
        over += tag('पहनी हुई माला लाओ', 540, 300, popscale(t, tg), 56, '#FFD54A')
    else:
        s = [garden(t, 'g_d2', SKY)]
        s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".9"/>')
        s.append(put(540, 1860, 0.86, kodai(t, 'give', look=4, garland=1.0, glow=0.5)))
        over = tag('सूडिकोडुत्त नाच्चियार', 540, 300, popscale(t, tn), 60, '#FFD54A')
        over += tag('पहनकर माला देने वाली', 540, 450, popscale(t, tn + 1.4), 50)
    return S.frame('dream', t, ''.join(s), over)


def scene_vow(t):
    a, b = SC['vow']['start'], SC['vow']['end']
    tv, ts, tr = when('व्रत', 'vow'), when('श्रीरंगम', 'vow'), when('भगवान रंगनाथ')
    s = [sky(*SKY, 'g_vw'), stars(t, 9, 50, 800), f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>']
    k = clamp((t - tr + 0.2) / 0.8)
    s.append(f'<g opacity="{k:.2f}">{put(560, 1060, 0.85, ranganatha(t, 1.0, glow=0.8))}</g>')
    s.append(put(540 - 240 * ease(k), 1880, 0.72, kodai(t, 'namaste', look=4, garland=1.0, parrot_on=True)))
    over = tag('कोदै का व्रत', 540, 300, popscale(t, tv) * (1 - clamp((t - ts + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('श्रीरंगम के भगवान रंगनाथ', 540, 300, popscale(t, ts), 54, '#FFD54A')
    return S.frame('vow', t, ''.join(s), over)


def scene_pavai(t):
    a, b = SC['pavai']['start'], SC['pavai']['end']
    tg, tb, tp, tbh, tk = when('गोपी'), when('भोर'), when('पावै व्रत'), when('भागवत पुराण'), when('कात्यायनी व्रत')
    if t < tbh - 0.3:
        dawn = clamp((t - tb) / 3.0)
        s = [sky(*(DAWN if dawn > 0.5 else NIGHT), 'g_pv'), stars(t, 11, int(90 * (1 - dawn)) + 10, 900),
             f'<rect x="0" y="1300" width="1080" height="620" fill="#5A4A6A"/>']
        u = clamp((t - tg) / 6.0)
        s.append(put(300 + 40 * math.sin(t), 1860, 0.72, kodai(t, 'curse' if t > tb else 'namaste', look=6)))
        for i, x in enumerate((640, 800, 960)):
            appear = clamp((t - tb - 0.6 * i) / 0.5)
            if appear > 0:
                s.append(f'<g opacity="{appear:.2f}">' + put(x - 30 * u, 1880, 0.55, gopi(t, i, 'namaste', look=-6, walk=0.4)) + '</g>')
        s.append(diya(140, 1760, 1.4, t))
        over = source_card('तिरुप्पावै (आंडाल)', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tg + 0.2) / 0.3)), 330)
        over += tag('गोकुल की गोपी बनकर', 540, 330, popscale(t, tg) * (1 - clamp((t - tb + 0.3) / 0.3)), 54, '#FFD54A')
        over += tag('भोर में सहेलियों को जगाना', 540, 330, popscale(t, tb) * (1 - clamp((t - tp + 0.3) / 0.3)), 50)
        over += tag('पावै व्रत', 540, 330, popscale(t, tp), 70, '#FFD54A')
    else:
        s = [sky(*DAWN, 'g_p2'), f'<rect x="0" y="1260" width="1080" height="660" fill="url(#river)"/>']
        for r in range(4):
            yy = 1300 + r * 90 + 10 * math.sin(t * 2 + r)
            s.append(f'<path d="M0 {yy:.0f} Q270 {yy-16:.0f} 540 {yy:.0f} T1080 {yy:.0f}" fill="none" stroke="#BFE0F0" stroke-width="5" opacity=".6"/>')
        s.append(put(540, 1300, 0.42, woman(t, '#E6C08A', '#E8302E', '#F2C230', crown=True, glow=0.6)))
        for i, x in enumerate((200, 380, 700, 880)):
            dip = 20 * math.sin(t * 2 + i)
            s.append(put(x, 1640 + dip, 0.5, gopi(t, i, 'namaste', look=6 if x < 540 else -6)))
        over = source_card('भागवत पुराण 10.22', clamp((t - tbh) / 0.4), 330)
        over += tag('कात्यायनी व्रत', 540, 480, popscale(t, tk), 60, '#FFD54A')
    return S.frame('pavai', t, ''.join(s), over)


def scene_wedding(t):
    a, b = SC['wedding']['start'], SC['wedding']['end']
    tp, ts, tg, tl = when('पालकी'), when('श्रीरंगम', 'wedding'), when('गर्भगृह'), when('लीन')
    if t < tg - 0.3:
        s = [sky(*SKY, 'g_wd'), f'<rect x="0" y="1300" width="1080" height="620" fill="#8A6A4A"/>']
        s.append(gopuram(900, 1320, 0.75, glow=0.4))
        u = clamp((t - a) / (tg - a))
        s.append(put(120 + 420 * u, 1860, 1.0, palanquin(0, 0, t, kodai(t, 'namaste', garland=1.0))))
        for i in range(10):
            z = ((t * 0.5 + i / 10) % 1)
            s.append(f'<circle cx="{80+i*100:.0f}" cy="{400+900*z:.0f}" r="11" fill="{FLOWERS[i%4]}" opacity="{1-z:.2f}"/>')
        over = tag('कथा है', 540, 300, popscale(t, a + 0.2) * (1 - clamp((t - tp + 0.3) / 0.3)), 56)
        over += tag('पालकी में श्रीरंगम', 540, 300, popscale(t, tp), 58, '#FFD54A')
    else:
        lt = clamp((t - tl) / 1.5)
        s = [sanctum(t, 'g_sn', lt)]
        s.append(put(560, 1080, 0.85, ranganatha(t, 1.0, glow=0.6 + 0.4 * lt)))
        w = ease(clamp((t - tg) / 1.6))
        s.append(f'<g opacity="{1-lt:.2f}">' + put(880 - 160 * w, 1880, 0.62, kodai(t, 'namaste', look=-6, walk=0.5 if w < 1 else 0.0, garland=1.0, glow=lt)) + '</g>')
        over = tag('गर्भगृह', 540, 300, popscale(t, tg) * (1 - clamp((t - tl + 0.3) / 0.3)), 62, '#FFD54A')
        over += tag('भगवान में लीन', 540, 300, popscale(t, tl), 62, '#FFD54A')
    return S.frame('wedding', t, ''.join(s), over)


def scene_name(t):
    a, b = SC['name']['start'], SC['name']['end']
    ta, tr, tw = when('आंडाल', 'name'), when('राज'), when('अकेली स्त्री')
    tz = when('आळ्वार', 'name')
    s = [sky(*SKY, 'g_nm'), stars(t, 13, 50, 800), f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>']
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1860, 0.86, kodai(t, 'stand', garland=1.0, parrot_on=True, glow=0.4)))
    over = tag('आंडाल', 540, 300, popscale(t, ta), 80, '#FFD54A') if t < tz - 0.3 else ''
    over += tag('जिसने भगवान पर राज किया', 540, 450, popscale(t, tr), 50) if t < tz - 0.3 else ''
    over += tag('12 आळ्वार संत', 540, 300, popscale(t, tz), 58, '#FFD54A')
    n = 1 + int(clamp((t - tz) / 1.2) * 11) if t > tz else 0
    over += alvar_row(clamp((t - tz) / 0.4), hl=4 if t > tw else None) if t > tz else ''
    over += tag('अकेली स्त्री संत', 540, 900, popscale(t, tw), 56, '#FFD54A')
    return S.frame('name', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky(*DAWN, 'g_en'), f'<rect x="0" y="1300" width="1080" height="620" fill="#8A6A5A"/>']
    s.append(gopuram(540, 1320, 0.85, glow=0.6))
    s.append(rangoli(540, 1600, 1.0))
    s.append(put(250, 1880, 0.62, kodai(t, 'namaste', look=6, garland=1.0, parrot_on=True)))
    for i in range(10):
        z = ((t * 0.4 + i / 10) % 1)
        s.append(f'<circle cx="{60+i*105:.0f}" cy="{300+1000*z:.0f}" r="11" fill="{FLOWERS[i%4]}" opacity="{1-z:.2f}"/>')
    over = tag('धनुर्मास', 540, 300, popscale(t, a + 0.2), 72, '#FFD54A')
    over += source_card('तिरुप्पावै, भागवत पुराण 10.22, परंपरा', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'found': scene_found, 'garland': scene_garland, 'caught': scene_caught,
          'dream': scene_dream, 'vow': scene_vow, 'pavai': scene_pavai, 'wedding': scene_wedding, 'name': scene_name,
          'end': scene_end}
