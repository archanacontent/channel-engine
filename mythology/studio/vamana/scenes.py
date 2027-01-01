import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f, stars, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_pd = _load('pdscenes', '/home/claude/pradosh/scenes.py')
_pr = _load('prscenes', '/home/claude/prahlad/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_vn = _load('vnscenes', '/home/claude/vinayaka/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_dh = _load('dhscenes', '/home/claude/dhruva/scenes.py')
_mk = _load('mkscenes', '/home/claude/mokshada/scenes.py')
indra, vishnu, rishi, throne = _pd.indra, _pd.vishnu, _pd.rishi, _pd.throne
rays, qmark, shake = _pr.rays, _pr.qmark, _pr.shake
fire_pit, globe, throne_clouds, brahma, garuda, old_king = _hh.fire_pit, _vn.globe, _mh.throne_clouds, _br.brahma, _dh.garuda, _mk.old_king

S = Story('/home/claude/vamana/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): a Vishnu avatar story; the previous video (Ayyappa Part 2) used ekadashi
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
DAY = ('#1E3A6A', '#4A72B8', '#A8C4E8')
COSMOS = ('#050818', '#0E1438', '#1E2A5A')


# ---------------- characters (reusable) ----------------
def vamana(t, pose='stand', walk=0.0, look=0, umbrella=True, pot=True):
    """Lord Vamana: a small blue brahmachari boy in bark cloth with a sacred thread, umbrella and kamandalu.
    Feet at 0,0; draw at about 0.55 of an adult."""
    g = prince(t, '#5F8FD6', pose=pose, walk=walk, look=look, bow=False, seed=7)
    g += '<path d="M-60 -596 L64 -412" stroke="#F4F1EA" stroke-width="7" stroke-linecap="round"/>'
    if pose == 'stand':
        sw = math.sin(t * 6) * 30 * walk
        ux, uy = 102 + sw, -398
        if umbrella:
            g += (f'<path d="M{ux:.0f} {uy} L{ux:.0f} {uy-440}" stroke="#6E4625" stroke-width="9" stroke-linecap="round"/>'
                  f'<path d="M{ux-200:.0f} {uy-420} Q{ux:.0f} {uy-600} {ux+200:.0f} {uy-420} Q{ux+100:.0f} {uy-450} {ux:.0f} {uy-420} Q{ux-100:.0f} {uy-450} {ux-200:.0f} {uy-420}Z" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
                  f'<path d="M{ux:.0f} {uy-560} L{ux:.0f} {uy-420} M{ux-100:.0f} {uy-530} L{ux-100:.0f} {uy-440} M{ux+100:.0f} {uy-530} L{ux+100:.0f} {uy-440}" stroke="{O}" stroke-width="3" opacity=".5"/>')
        if pot:
            px = -102 - sw
            g += (f'<path d="M{px-34:.0f} -380 Q{px-46:.0f} -320 {px:.0f} -310 Q{px+46:.0f} -320 {px+34:.0f} -380Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>'
                  f'<path d="M{px-20:.0f} -384 Q{px:.0f} -430 {px+20:.0f} -384" fill="none" stroke="{O}" stroke-width="5"/>')
    return g


def bali(t, pose='stand', look=0, expr='calm'):
    """Daitya king Bali: warm skin, purple dhoti, gold crown, no beard. Feet at 0,0."""
    return asura(t, '#D9A06A', '#6A2A8A', pose, headwear='crown', expr=expr, seed=40, look=look)


def shukra(t, pose='stand', look=0, expr='calm'):
    """Shukracharya, guru of the daityas: white beard, saffron robe and turban. Feet at 0,0."""
    return asura(t, '#E0B088', '#E8913A', pose, beard=True, headwear='turban', expr=expr, seed=41, look=look)


def aditi(t, pose='namaste', **kw): return woman(t, '#F2C79A', '#C8202E', '#E2A93B', pose=pose, crown=True, **kw)
def kashyapa(t, pose='stand', look=0): return rishi(t, pose, look)


def giant_foot(x, y, s, k=1.0, glow=0.5):
    """The Lord's huge blue foot seen from below, with a lotus mark on the sole."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f} {y:.0f}) scale({s*ease(k):.3f})">'
    g += f'<ellipse cx="0" cy="-40" rx="330" ry="380" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-130 180 Q-180 -120 -120 -240 Q-60 -320 20 -300 Q130 -270 140 -120 Q150 40 110 180 Q0 240 -130 180Z" fill="#5F8FD6" stroke="{O}" stroke-width="8"/>'
    for i, (tx, ty, r) in enumerate(((-100, -270, 38), (-40, -320, 34), (20, -325, 30), (76, -300, 27), (120, -262, 24))):
        g += f'<circle cx="{tx}" cy="{ty}" r="{r}" fill="#5F8FD6" stroke="{O}" stroke-width="6"/>'
    g += ''.join(f'<ellipse cx="0" cy="-20" rx="22" ry="60" fill="#F2A0B0" stroke="{O}" stroke-width="3" transform="rotate({a} 0 20)"/>' for a in (-50, -25, 0, 25, 50))
    return g + '</g>'


def pasha(x, y, k, t):
    """Varuna's noose: a glowing blue rope coil."""
    if k <= 0: return ''
    c = ease(k)
    return (f'<g opacity="{c:.2f}"><ellipse cx="{x}" cy="{y}" rx="{150*c:.0f}" ry="{50*c:.0f}" fill="none" stroke="#6FD0F0" stroke-width="16"/>'
            f'<ellipse cx="{x}" cy="{y+70}" rx="{140*c:.0f}" ry="{46*c:.0f}" fill="none" stroke="#6FD0F0" stroke-width="16"/>'
            f'<ellipse cx="{x}" cy="{y+35}" rx="{190+10*math.sin(t*6):.0f}" ry="110" fill="url(#blueaura)"/></g>')


def yagna_ground(t, gid, cols=SKY, fires=True):
    """Bali's ashvamedha arena at Bhrigukaccha on the Narmada: river, canopy posts, fire pits."""
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1180 Q540 1130 1080 1180 V1300 Q540 1250 0 1300Z" fill="url(#river)"/>')
    for i in range(6):
        xx = (i * 190 + t * 40) % 1200 - 60
        s.append(f'<path d="M{xx:.0f} {1215+i%2*30} q30 -10 60 0" stroke="#DFF4FF" stroke-width="5" fill="none" opacity=".6"/>')
    s.append(f'<rect x="0" y="1290" width="1080" height="630" fill="#8A6A4A"/>')
    s.append(f'<path d="M60 1300 L540 1150 L1020 1300" fill="#C8362E" stroke="{O}" stroke-width="6" opacity=".9"/>')
    for x in (100, 980):
        s.append(f'<rect x="{x-14}" y="1290" width="28" height="330" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    if fires:
        s.append(fire_pit(540, 1560, t))
        s.append(f'<circle cx="540" cy="1490" r="{130+10*math.sin(t*7):.0f}" fill="url(#fireglow)" opacity=".6"/>')
    return ''.join(s)


def heaven(t, gid, cols=DAY):
    s = [sky(*cols, gid)]
    s.append(throne_clouds(t))
    for i, (cx, cy) in enumerate(((160, 700), (900, 820), (520, 560))):
        s.append(cloud(cx + 20 * math.sin(t * 0.8 + i), cy, 1.4, '#F4EEFF', 0.85))
    return ''.join(s)


def cosmos(t, gid):
    return sky(*COSMOS, gid) + stars(t, 4, 140, 1900)


def ashram(t, gid):
    s = [sky(*DAY, gid), f'<rect x="0" y="1300" width="1080" height="620" fill="#4E7A3A"/>']
    s.append(f'<path d="M640 1300 L640 1080 L900 1080 L900 1300Z" fill="#C8A070" stroke="{O}" stroke-width="6"/>'
             f'<path d="M600 1100 L770 960 L940 1100Z" fill="#8A6A3A" stroke="{O}" stroke-width="6"/>')
    return ''.join(s)


def gift(x, y, k, label, inner):
    """A small floating gift with a label (thread, waterpot, begging bowl)."""
    if k <= 0: return ''
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><circle r="100" fill="#FFF3C4" stroke="#7A5232" stroke-width="6"/>{inner}'
            f'<text y="160" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="48" fill="#FFE7B0" stroke="#1A1030" stroke-width="8" paint-order="stroke">{label}</text></g>')


THREAD = '<path d="M-50 -50 Q60 0 -20 60" fill="none" stroke="#F4F1EA" stroke-width="10"/><path d="M-50 -50 Q60 0 -20 60" fill="none" stroke="#C8A060" stroke-width="3"/>'
POT = f'<path d="M-46 -20 Q-62 56 0 66 Q62 56 46 -20Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/><path d="M-26 -24 Q0 -80 26 -24" fill="none" stroke="{O}" stroke-width="6"/>'
BOWL = f'<path d="M-66 -10 Q0 80 66 -10Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/><ellipse cy="-10" rx="66" ry="14" fill="#C88A3A" stroke="{O}" stroke-width="4"/>'


def steps_badge(x, y, k, n, done):
    """Three footprints; the first `done` are filled."""
    if k <= 0: return ''
    g = f'<g transform="translate({x} {y}) scale({k:.2f})">'
    for i in range(n):
        fill = '#FFD54A' if i < done else '#3C4A70'
        g += f'<g transform="translate({(i-1)*150} 0)"><ellipse rx="42" ry="62" fill="{fill}" stroke="#1A1030" stroke-width="6"/>'
        g += ''.join(f'<circle cx="{dx}" cy="-76" r="12" fill="{fill}" stroke="#1A1030" stroke-width="4"/>' for dx in (-28, -8, 12, 30)) + '</g>'
    return g + '</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    ts, tb = when('सब कुछ', 'hook'), when('भागवत', 'hook')
    s = [yagna_ground(t, 'g_hk')]
    s.append(put(300, 1820, 0.9, bali(t, 'raise', look=4)))
    s.append(put(760, 1820, 0.55, vamana(t)))
    s.append(steps_badge(540, 760, popscale(t, a + 0.8), 3, int(clamp((t - a - 1.2) / 0.9) * 3)))
    if t > ts:
        k = popscale(t, ts)
        s.append(f'<g transform="translate(540 1000) scale({k:.2f})">' + globe(0, 0, 110, t) + '</g>')
    s.append(qmark(t, tb - 0.6, 980) if t < tb else '')
    over = tag('तीन कदम', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 80, '#FFD54A')
    over += source_card('भागवत पुराण, स्कंध 8', clamp((t - tb) / 0.4), 470)
    return S.frame('hook', t, ''.join(s), over)


def scene_bali(t):
    a, b = SC['bali']['start'], SC['bali']['end']
    tsv, ta, tv = when('स्वर्ग', 'bali'), when('अदिति', 'bali'), when('पुत्र', 'bali')
    if t < tsv:
        s = [yagna_ground(t, 'g_b1', fires=False)]
        s.append(put(380, 1840, 0.95, bali(t, 'stand', look=4)))
        s.append(put(760, 1840, 0.8, old_king(t, 'stand', look=-4)))
        s.append(f'<path d="M560 1180 Q580 1140 620 1150" stroke="#FFD54A" stroke-width="6" fill="none"/>')
        over = tag('राजा बलि', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A') + tag('दादा: प्रह्लाद', 760, 470, popscale(t, a + 1.6), 52)
    elif t < ta:
        u = clamp((t - tsv - 0.5) / 3.5)
        s = [heaven(t, 'g_b2')]
        s.append(put(540, 1500, 0.8, bali(t, 'raise', look=0)))
        s.append(put(150 - 350 * ease(u), 1840, 0.75, indra(t, 'stand', look=-4)))
        s.append(put(920 + 300 * ease(u), 1840, 0.7, asura(t, '#F2D3B0', '#3E8E5A', 'stand', headwear='crown', seed=3, look=4)))
        over = tag('स्वर्ग पर बलि', 540, 330, popscale(t, tsv), 80, '#FFD54A')
    else:
        s = [ashram(t, 'g_b3')]
        s.append(put(360, 1840, 0.85, aditi(t, 'namaste')))
        g = clamp((t - ta - 1.5) / 1.2)
        s.append(rays(760, 1100, t, 12, 80, 520, 0.35 * g))
        s.append(f'<ellipse cx="760" cy="1350" rx="{260+20*math.sin(t*3):.0f}" ry="480" fill="url(#halo)" opacity="{0.8*g:.2f}"/>')
        s.append(f'<g opacity="{g:.2f}">' + put(760, 1860, 0.8, vishnu(t, pose='stand')) + '</g>')
        over = tag('माता अदिति', 540, 330, popscale(t, ta) * (1 - clamp((t - tv) / 0.3)), 80, '#FFD54A')
        over += tag('पुत्र बनने का वचन', 540, 330, popscale(t, tv), 70, '#FFD54A')
    return S.frame('bali', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    tj, tbr, tk = when('जनेऊ', 'birth'), when('ब्रह्मा', 'birth'), when('कुबेर', 'birth')
    s = [ashram(t, 'g_bi')]
    if t < tj:
        g = ease(clamp((t - a - 1.0) / 1.5))
        s.append(rays(540, 1520, t, 16, 60, 700, 0.35 * g))
        s.append(put(230, 1860, 0.78, aditi(t, 'namaste', look=4)))
        s.append(put(870, 1860, 0.78, kashyapa(t, 'pray', look=-4)))
        s.append(f'<g opacity="{g:.2f}">' + put(540, 1860, 0.55 * (0.6 + 0.4 * g), vamana(t, 'namaste')) + '</g>')
        over = tag('भगवान वामन', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
        over += tag('भाद्रपद शुक्ल द्वादशी', 540, 470, popscale(t, a + 1.2), 52)
    else:
        s.append(put(540, 1860, 0.62, vamana(t)))
        s.append(gift(230, 900 + 10 * math.sin(t * 2), popscale(t, tj + 0.8), 'बृहस्पति', THREAD))
        s.append(gift(540, 760 + 10 * math.sin(t * 2 + 1), popscale(t, tbr), 'ब्रह्मा', POT))
        s.append(gift(850, 900 + 10 * math.sin(t * 2 + 2), popscale(t, tk), 'कुबेर', BOWL))
        over = tag('जनेऊ संस्कार', 540, 330, popscale(t, tj), 80, '#FFD54A')
        over += source_card('भागवत पुराण 8.18', clamp((t - tk - 1.0) / 0.4), 1180)
    return S.frame('birth', t, ''.join(s), over)


def scene_yagna(t):
    a, b = SC['yagna']['start'], SC['yagna']['end']
    tc = when('छोटे से', 'yagna')
    s = [yagna_ground(t, 'g_yg')]
    s.append(put(250, 1840, 0.9, bali(t, 'pray' if t < tc else 'raise', look=4)))
    s.append(put(840, 1840, 0.8, shukra(t, 'stand', look=-4)))
    if t >= tc:
        u = ease(clamp((t - tc) / 3.0))
        s.append(put(1150 - 460 * u, 1860, 0.55, vamana(t, walk=1.0 if u < 1 else 0.0, look=-4)))
    over = tag('नर्मदा तट, भृगुकच्छ', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tc) / 0.3)), 66, '#FFD54A')
    over += tag('अश्वमेध यज्ञ', 540, 470, popscale(t, a + 2.5) * (1 - clamp((t - tc) / 0.3)), 56)
    over += tag('माँगो, जो चाहो', 540, 330, popscale(t, tc + 1.5), 74, '#FFD54A')
    return S.frame('yagna', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tz, ts = when('ज़्यादा', 'ask'), when('संतोष', 'ask')
    s = [yagna_ground(t, 'g_as')]
    s.append(put(300, 1840, 0.9, bali(t, 'raise' if tz <= t < ts else 'stand', look=4)))
    s.append(put(720, 1860, 0.58, vamana(t, 'talk' if t < tz else 'stand', look=-4)))
    if t < tz:
        s.append(steps_badge(540, 800, popscale(t, a + 0.8), 3, 0))
        for i in range(3):
            k = clamp((t - a - 2.0 - i * 0.6) / 0.4)
            if k > 0:
                s.append(f'<g transform="translate({560+i*150} 1880) scale({0.4*k:.2f})"><ellipse rx="42" ry="62" fill="#FFD54A" opacity=".8"/></g>')
        over = tag('केवल तीन कदम', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
    elif t < ts:
        for i in range(4):
            k = popscale(t, tz + 0.4 * i)
            s.append(f'<g transform="translate({180+i*240} {820+30*(i%2)}) scale({k:.2f})"><path d="M-80 30 Q-40 -60 0 -20 Q40 -70 80 30Z" fill="#6FAF6A" stroke="{O}" stroke-width="5"/></g>')
        over = tag('और ज़मीन लो', 540, 330, popscale(t, tz), 80, '#FFD54A')
    else:
        s.append(f'<circle cx="720" cy="{1860-0.58*720:.0f}" r="{120+14*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".6"/>')
        over = tag('संतोष', 540, 330, popscale(t, ts), 90, '#FFD54A')
        over += source_card('भागवत पुराण 8.19.16, 8.19.24', clamp((t - ts - 0.8) / 0.4), 520)
    return S.frame('ask', t, ''.join(s), over)


def scene_shukra(t):
    a, b = SC['shukra']['start'], SC['shukra']['end']
    tv, tbl, tsh = when('विष्णु', 'shukra'), when('बलि बोले', 'shukra'), when('श्राप', 'shukra')
    s = [yagna_ground(t, 'g_sh')]
    if t < tbl:
        s.append(put(330, 1840, 0.9, bali(t, 'stand', look=4)))
        s.append(put(760, 1840, 0.9, shukra(t, 'raise', look=-4)))
        if t > tv:
            g = clamp((t - tv) / 1.0)
            s.append(f'<g opacity="{0.6*g:.2f}">' + put(540, 1300, 0.6, vishnu(t, pose='stand')) + '</g>')
        over = tag('गुरु शुक्राचार्य', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tv) / 0.3)), 76, '#FFD54A')
        over += tag('ये विष्णु हैं!', 540, 330, popscale(t, tv), 80, '#FFD54A')
    elif t < tsh:
        s.append(put(330, 1840, 0.95, bali(t, 'pray', look=4)))
        s.append(put(760, 1840, 0.9, shukra(t, 'stand', look=-4)))
        s.append(f'<circle cx="330" cy="{1840-0.95*620:.0f}" r="{130+12*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".5"/>')
        over = tag('वचन नहीं टूटेगा', 540, 330, popscale(t, tbl), 76, '#FFD54A')
        over += source_card('भागवत पुराण 8.20.3', clamp((t - tbl - 1.5) / 0.4), 520)
    else:
        s.append(f'<g transform="{shake(t, 0.6)}">')
        s.append(put(330, 1840, 0.9, bali(t, 'pray', look=4)))
        s.append('</g>')
        s.append(put(760, 1840, 0.9, shukra(t, 'evil', look=-4, expr='evil')))
        s.append(f'<circle cx="760" cy="1060" r="{170+20*math.sin(t*8):.0f}" fill="url(#cursglow)" opacity=".8"/>')
        over = tag('शुक्राचार्य का श्राप', 540, 330, popscale(t, tsh), 74, '#FFD54A')
    return S.frame('shukra', t, ''.join(s), over)


def scene_steps(t):
    a, b = SC['steps']['start'], SC['steps']['end']
    tg, t1, t2, t3 = when('बढ़ने', 'steps'), when('पहले कदम', 'steps'), when('दूसरे कदम', 'steps'), when('तीसरे कदम', 'steps')
    if t < tg:
        s = [yagna_ground(t, 'g_s1')]
        s.append(put(330, 1840, 0.9, bali(t, 'pray', look=4)))
        s.append(put(720, 1860, 0.58, vamana(t, look=-4)))
        u = clamp((t - a - 1.0) / 1.5)
        for i in range(6):
            ph = (t * 1.6 + i / 6) % 1
            s.append(f'<circle cx="{690+i*12}" cy="{1700+ph*140:.0f}" r="{9*(1-ph):.1f}" fill="#BFE6FF" opacity="{(1-ph)*u:.2f}"/>')
        over = tag('दान का संकल्प', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
        return S.frame('steps', t, ''.join(s), over)
    if t < t1:
        u = ease(clamp((t - tg) / (t1 - tg)))
        s = [cosmos(t, 'g_s2') if u > 0.5 else yagna_ground(t, 'g_s2')]
        sc = 0.58 + 2.6 * u
        s.append(f'<g transform="{shake(t, 0.4*(1-u))}">' + put(540, 1860 + 500 * u, sc, vishnu(t, pose='stand')) + '</g>')
        s.append(rays(540, 900, t, 18, 100, 1000, 0.3 * u))
        over = tag('विराट रूप', 540, 330, popscale(t, tg), 90, '#FFD54A')
        return S.frame('steps', t, ''.join(s), over)
    s = [cosmos(t, 'g_s3')]
    s.append(globe(540, 1450, 240, t))
    if t >= t2:
        s.append(''.join(cloud(cx, cy, 1.6, '#F4EEFF', 0.9) for cx, cy in ((220, 820), (540, 760), (860, 820))))
    s.append(giant_foot(540, 1350, 1.0, clamp((t - t1) / 0.8) * (1 - clamp((t - t2) / 0.4)) if t < t2 + 0.4 else 0))
    if t >= t2:
        s.append(giant_foot(540, 760 - 40 * math.sin(t * 2), 0.9, clamp((t - t2) / 0.8) * (1 - clamp((t - t3) / 0.4)) if t < t3 + 0.4 else 0))
    if t >= t3:
        s.append(qmark(t, t3 + 0.3, 760))
    done = 1 if t < t2 else (2 if t < t3 else 2)
    s.append(steps_badge(540, 560, 1.0, 3, done))
    over = tag('पहला कदम: धरती', 540, 330, popscale(t, t1) * (1 - clamp((t - t2) / 0.3)), 74, '#FFD54A')
    over += tag('दूसरा कदम: स्वर्ग और लोक', 540, 330, popscale(t, t2) * (1 - clamp((t - t3) / 0.3)), 64, '#FFD54A')
    over += tag('तीसरा कदम?', 540, 330, popscale(t, t3), 84, '#FFD54A')
    over += source_card('भागवत पुराण 8.20.33-34', clamp((t - t3 - 1.0) / 0.4), 1150)
    return S.frame('steps', t, ''.join(s), over)


def scene_head(t):
    a, b = SC['head']['start'], SC['head']['end']
    tq, tm = when('भगवान ने पूछा', 'head'), when('मेरे सिर', 'head')
    s = [yagna_ground(t, 'g_hd')]
    if t < tq:
        u = ease(clamp((t - a) / 2.5))
        s.append(put(540, 1840, 0.95, bali(t, 'stand', look=0)))
        s.append(garuda(1100 - 560 * u, 800 + 200 * u, 0.7, t))
        s.append(pasha(540, 1380, clamp((t - a - 2.0) / 0.8), t))
        over = tag('गरुड़ और वरुण पाश', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    else:
        bow = clamp((t - tm) / 1.0)
        s.append(put(540, 1840 + 60 * bow, 0.95, bali(t, 'pray', look=0)))
        s.append(giant_foot(540, 680 + 280 * ease(clamp((t - tm - 0.8) / 1.5)), 0.7, popscale(t, tq), glow=0.7))
        s.append(steps_badge(540, 1000, 0.6 * (1 - clamp((t - tm) / 0.3)), 3, 2))
        over = tag('तीसरा कदम कहाँ?', 540, 330, popscale(t, tq) * (1 - clamp((t - tm) / 0.3)), 76, '#FFD54A')
        over += tag('मेरे सिर पर', 540, 330, popscale(t, tm), 84, '#FFD54A')
        over += source_card('भागवत पुराण 8.22.2', clamp((t - tm - 1.2) / 0.4), 1180)
    return S.frame('head', t, ''.join(s), over)


def scene_reward(t):
    a, b = SC['reward']['start'], SC['reward']['end']
    ts, tv = when('सुतल', 'reward'), when('सदा', 'reward')
    if t < ts:
        s = [yagna_ground(t, 'g_r1')]
        s.append(put(230, 1840, 0.85, old_king(t, 'pray', look=4)))
        s.append(put(840, 1840, 0.85, brahma(t, 'stand', look=-4)))
        s.append(put(540, 1860, 0.62, vamana(t, 'stand')))
        over = tag('प्रह्लाद और ब्रह्मा जी', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    elif t < tv:
        s = [sky('#1A1030', '#3A2A6A', '#8A6AC8', 'g_r2'), f'<rect x="0" y="1300" width="1080" height="620" fill="#4A3A7A"/>']
        s.append(put(540, 1500, 0.8, throne(0, 0, 1.0)))
        s.append(put(540, 1860, 0.9, bali(t, 'raise', look=0)))
        s.append(f'<g transform="translate(540 700) scale({popscale(t, when("इंद्र", "reward")):.2f})"><circle r="90" fill="#FFD54A" stroke="#1A1030" stroke-width="8"/>'
                 f'<text y="26" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#2B1055">इंद्र</text></g>')
        over = tag('सुतल लोक', 540, 330, popscale(t, ts), 84, '#FFD54A')
        over += tag('सावर्णि मन्वंतर में इंद्र', 540, 470, popscale(t, when('सावर्णि', 'reward')), 52)
    else:
        s = [sky('#1A1030', '#3A2A6A', '#8A6AC8', 'g_r3'), f'<rect x="0" y="1300" width="1080" height="620" fill="#4A3A7A"/>']
        s.append(put(350, 1840, 0.9, bali(t, 'pray', look=4)))
        s.append(put(760, 1840, 0.9, vishnu(t, pose='stand')))
        s.append(f'<ellipse cx="560" cy="1400" rx="{420+20*math.sin(t*3):.0f}" ry="520" fill="url(#halo)" opacity=".45"/>')
        over = tag('सदा रक्षा का वचन', 540, 330, popscale(t, tv), 74, '#FFD54A')
        over += source_card('भागवत पुराण 8.22.31-35', clamp((t - tv - 1.2) / 0.4), 520)
    return S.frame('reward', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tr = when('रक्षक', 'end')
    s = [cosmos(t, 'g_en')]
    s.append(globe(540, 1000, 180, t))
    s.append(put(330, 1860, 0.85, bali(t, 'pray', look=4)))
    s.append(put(760, 1860, 0.6, vamana(t, look=-4)))
    s.append(steps_badge(540, 620, 1.0, 3, 3))
    over = tag('वचन का मान', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tr) / 0.3)), 80, '#FFD54A')
    over += tag('भगवान बने रक्षक', 540, 330, popscale(t, tr), 76, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'bali': scene_bali, 'birth': scene_birth, 'yagna': scene_yagna, 'ask': scene_ask,
          'shukra': scene_shukra, 'steps': scene_steps, 'head': scene_head, 'reward': scene_reward, 'end': scene_end}
