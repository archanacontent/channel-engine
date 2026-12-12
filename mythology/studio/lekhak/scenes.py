import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_gs = _load('gscenes', '/home/claude/ganesha/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
ganesha, brahma, rishi, tree = _gs.ganesha, _br.brahma, _pr.rishi, _pr.tree

S = Story('/home/claude/lekhak/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml); ganesha was used for the morning video
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
NIGHT = ('#0E1414', '#1E2A2A', '#3E5A5A')
LEAF, LEAF_D = '#E8D29A', '#B89A5A'


# ---------------- characters ----------------
def vyasa(t, pose='stand', look=0, glow=0.0):
    """Maharshi Vyasa (Krishna Dvaipayana): dark skin, white beard, matted hair in a top knot, white cloth. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    g += asura(t, '#8A5A3A', '#F4F1EA', pose, beard=True, headwear='turban', seed=11, look=look)
    hy = -700
    g += (f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#4A3A30" stroke="{O}" stroke-width="5"/>'
          f'<ellipse cx="0" cy="{hy-140}" rx="46" ry="40" fill="#4A3A30" stroke="{O}" stroke-width="5"/>'
          f'<path d="M-30 {hy-150} q30 -20 60 0" fill="none" stroke="#2E211B" stroke-width="5"/>'
          f'<path d="M-58 {hy-50} Q0 {hy-74} 58 {hy-50}" fill="none" stroke="#F2EEE6" stroke-width="8" stroke-linecap="round"/>')
    return g


def sauti(t, pose='stand', look=0):
    """Ugrashravas Sauti, the narrator: young storyteller, saffron cloth, no beard."""
    return asura(t, '#E0B088', '#E8913A', pose, beard=False, headwear='turban', seed=13, look=look)


def leaf_stack(x, y, n, s=1.0):
    """Pile of written palm leaves."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    for i in range(n):
        g += (f'<rect x="{-150+(i%2)*6}" y="{-i*14}" width="300" height="40" rx="18" fill="{LEAF}" stroke="{O}" stroke-width="4"/>'
              f'<path d="M-120 {-i*14+14} H120 M-120 {-i*14+26} H100" stroke="#7A5232" stroke-width="3" opacity=".6"/>')
    return g + '</g>'


def ganesha_writes(t, writing=1.0, pause=0.0, progress=1.0, look=0, glow=0.0):
    """Ganesha seated, a palm leaf on the lap, stylus in the right hand.
    writing: 0..1 stylus motion, pause: 0..1 stylus lifted with a question mark, progress: 0..1 lines on the leaf."""
    g = ganesha(t, 'meditate', look=look, glow=glow)
    lx, ly = 0, -150
    g += f'<rect x="{lx-230}" y="{ly-26}" width="460" height="56" rx="26" fill="{LEAF}" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="{lx-180}" cy="{ly+2}" r="8" fill="{LEAF_D}"/><circle cx="{lx+180}" cy="{ly+2}" r="8" fill="{LEAF_D}"/>'
    L = 300 * progress
    if L > 0:
        g += f'<path d="M{lx-150} {ly-6} h{min(L,300):.0f}" stroke="#4A2A12" stroke-width="5" stroke-dasharray="18 8"/>'
        if L > 150:
            g += f'<path d="M{lx-150} {ly+12} h{min(L-150,260):.0f}" stroke="#4A2A12" stroke-width="5" stroke-dasharray="14 10"/>'
    jig = 10 * math.sin(t * 28) * writing * (1 - pause)
    sx, sy = 150 + jig, -176 - 70 * pause
    g += f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{sx-60:.0f}" y2="{sy+60:.0f}" stroke="{O}" stroke-width="14" stroke-linecap="round"/>'
    g += f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{sx-60:.0f}" y2="{sy+60:.0f}" stroke="#E2A93B" stroke-width="7" stroke-linecap="round"/>'
    if pause > 0:
        g += f'<text x="230" y="-900" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(150*pause)}" fill="#FFD54A" stroke="{O}" stroke-width="8" paint-order="stroke">?</text>'
    return g


def ashram(t, gid, cols=SKY, stars_k=0.0):
    s = [sky(*cols, gid)]
    if stars_k: s.append(f'<g opacity="{stars_k:.2f}">{stars(t, 3, 60, 800)}</g>')
    s.append('<path d="M-40 1060 L200 820 L380 960 L560 760 L780 980 L1120 860 V1200 H-40Z" fill="#5E7A6A" opacity=".8"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="{GROUND}"/>')
    s.append('<path d="M0 1160 Q540 1110 1080 1160 V1230 Q540 1180 0 1230Z" fill="#6A7A4A"/>')
    s.append(tree(110, 1200, 1.0, t) + tree(990, 1220, 0.9, t))
    # hut behind
    s.append(f'<g transform="translate(830,1180)"><path d="M-170 0 V-170 H170 V0Z" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-210 -160 L0 -330 L210 -160Z" fill="#8A6A3A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#4A3A2A"/></g>')
    return ''.join(s)


def verse_leaf(x, y, rot, k=1.0, txt=''):
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({k:.2f})"><rect x="-120" y="-24" width="240" height="48" rx="22" fill="{LEAF}" stroke="{O}" stroke-width="4"/>'
            + (f'<text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="30" fill="#5A2A10">{txt}</text>' if txt else
               '<path d="M-90 -6 H90 M-90 8 H70" stroke="#7A5232" stroke-width="3" opacity=".6"/>') + '</g>')


def knot(x, y, s, t):
    rot = (t * 60) % 360
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
            f'<path d="M-60 0 C-60 -70 60 -70 60 0 C60 70 -60 70 -60 0 M-30 -50 C40 -10 -40 10 30 50" fill="none" stroke="{O}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M-60 0 C-60 -70 60 -70 60 0 C60 70 -60 70 -60 0 M-30 -50 C40 -10 -40 10 30 50" fill="none" stroke="#E8913A" stroke-width="9" stroke-linecap="round"/></g>')


def book(x, y, s, title, sub=''):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-220" y="-300" width="440" height="560" rx="18" fill="#8E1B2A" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-190" y="-270" width="380" height="500" rx="10" fill="none" stroke="#E2A93B" stroke-width="5"/>'
            f'<text x="0" y="-120" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="76" fill="#FFE7B0">{title}</text>'
            f'<text x="0" y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="38" fill="#FFE7B0">{sub}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a = SC['hook']['start']
    t2 = when('तोड़')
    s = [ashram(t, 'g_hk', NIGHT, 1.0)]
    s.append(diya(540, 1700, 1.3, t, seed=1))
    s.append('<circle cx="380" cy="1240" r="420" fill="url(#halo)" opacity=".8"/>')
    s.append(put(380, 1520, 0.7, ganesha_writes(t, writing=1.0, pause=clamp((t - t2) / 0.4), progress=clamp((t - a) / 4), look=6)))
    s.append(put(840, 1640, 0.62, vyasa(t, 'raise' if t > t2 else 'stand', look=-6)))
    for i in range(4):
        u = ((t * 0.5 + i * 0.25) % 1)
        s.append(verse_leaf(760 - 300 * u, 760 - 260 * u + 40 * math.sin(u * 6), -20 + 40 * u, 0.7 * math.sin(u * math.pi)))
    over = tag('शर्त?', 380, 420, popscale(t, a + 0.8), 72, '#FFD54A')
    over += tag('तोड़?', 760, 560, popscale(t, t2), 64, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a = SC['intro']['start']
    tv, tk = when('व्यास', 'intro'), when('काव्य')
    s = [ashram(t, 'g_in')]
    s.append(put(540, 1620, 0.8, vyasa(t, 'pray', look=0, glow=0.3 + 0.4 * clamp((t - tk) / 1.0))))
    if t > tk - 0.3:
        for i in range(7):
            u = ((t - tk) * 0.35 + i / 7) % 1
            ang = i * 0.9 + t * 0.4
            s.append(verse_leaf(540 + 360 * math.cos(ang) * (0.5 + 0.5 * u), 640 + 140 * math.sin(ang) - 200 * u, 30 * math.sin(ang), 0.6 * math.sin(u * math.pi)))
    over = source_card('महाभारत, आदि पर्व, अध्याय 1', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tv + 0.2) / 0.4)), 330)
    over += tag('महर्षि व्यास', 540, 380, popscale(t, tv), 56)
    return S.frame('intro', t, ''.join(s), over)


def scene_brahma(t):
    a = SC['brahma']['start']
    ts, tb, tg = when('संसार'), when('ब्रह्मा जी'), when('गणेश जी', 'brahma')
    s = [ashram(t, 'g_br')]
    kb = clamp((t - tb + 0.3) / 0.8)
    s.append(put(320, 1640, 0.68, vyasa(t, 'stand' if t < tb else 'pray', look=6)))
    if kb > 0:
        s.append(f'<g opacity="{kb:.2f}">' + put(780, 1640 - 60 * (1 - kb), 0.68, brahma(t, 'raise' if t > tg else 'stand', look=-6, glow=0.8)) + '</g>')
    if t < tb:
        g = clamp((t - ts) / 0.4)
        s.append(globe_small(760, 560, 140, t, g))
    over = tag('ब्रह्मा जी', 780, 620, popscale(t, tb + 0.2) * (1 - clamp((t - tg + 0.2) / 0.3)), 54)
    over += tag('लेखक: गणेश जी', 780, 620, popscale(t, tg), 54, '#FFD54A')
    return S.frame('brahma', t, ''.join(s), over)


def globe_small(x, y, r, t, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="{r*1.3:.0f}" fill="url(#halo)" opacity=".5"/><circle r="{r}" fill="#2E7DBA" stroke="{O}" stroke-width="6"/>'
            f'<ellipse cx="{-30+20*math.sin(t):.0f}" cy="-30" rx="{r*0.45:.0f}" ry="{r*0.3:.0f}" fill="#4E9A4A"/><ellipse cx="{40+20*math.sin(t):.0f}" cy="40" rx="{r*0.3:.0f}" ry="{r*0.4:.0f}" fill="#4E9A4A"/></g>')


def scene_arrive(t):
    a = SC['arrive']['start']
    ts, ta = when('स्मरण', 'arrive'), when('आ गए')
    s = [ashram(t, 'g_ar')]
    s.append(put(280, 1640, 0.66, vyasa(t, 'pray', look=6)))
    k = clamp((t - ta + 0.4) / 0.6)
    if k > 0:
        s.append(f'<circle cx="730" cy="1250" r="{500*k:.0f}" fill="url(#halo)"/>')
        s.append(f'<g opacity="{k:.2f}">' + put(730, 1640, 0.7 * (0.7 + 0.3 * k), ganesha(t, 'bless', look=-6, glow=0.5)) + '</g>')
        s.append(sparkles(t, seed=3, n=14, area=(500, 1000, 500, 1400)))
    return S.frame('arrive', t, ''.join(s))


def scene_cond1(t):
    a, b = SC['cond1']['start'], SC['cond1']['end']
    tl, tn = when('लेखनी'), when('नहीं रुकनी')
    s = [ashram(t, 'g_c1')]
    s.append('<circle cx="380" cy="1240" r="420" fill="url(#halo)" opacity=".8"/>')
    s.append(put(380, 1520, 0.72, ganesha_writes(t, writing=1.0, progress=clamp((t - a) / (b - a)), look=6)))
    s.append(put(860, 1640, 0.56, vyasa(t, 'stand', look=-6)))
    over = tag('शर्त 1', 540, 300, popscale(t, a + 0.3), 58, '#FFD54A')
    over += tag('लेखनी रुकनी नहीं चाहिए', 540, 450, popscale(t, tn), 52)
    return S.frame('cond1', t, ''.join(s), over)


def scene_cond2(t):
    a, b = SC['cond2']['start'], SC['cond2']['end']
    ta, tr, tm = when('अर्थ', 'cond2'), when('लिखना रोक'), when('मान', 'cond2')
    s = [ashram(t, 'g_c2')]
    s.append(put(700, 1640, 0.72, vyasa(t, 'raise', look=-6)))
    s.append(put(260, 1540, 0.56, ganesha_writes(t, writing=0.0 if t < tm else 1.0, progress=0.2, look=6)))
    over = tag('शर्त 2', 540, 300, popscale(t, a + 0.3), 58, '#FFD54A')
    over += tag('अर्थ समझकर ही लिखें', 540, 450, popscale(t, ta), 52)
    if t > tm:
        over += tag('स्वीकार', 260, 760, popscale(t, tm + 0.2), 54, '#9AE89A')
    return S.frame('cond2', t, ''.join(s), over)


def scene_knots(t):
    a, b = SC['knots']['start'], SC['knots']['end']
    tk, tp, th = when('कठिन श्लोक'), when('एक पल'), when('ढेरों')
    s = [ashram(t, 'g_kn')]
    # alternate: Ganesha writes, hits a knot and pauses, while Vyasa composes
    cyc = ((t - tk) % 3.0) / 3.0 if t > tk else 0
    pause = clamp((cyc - 0.55) / 0.1) * (1 - clamp((cyc - 0.9) / 0.1)) if t > tp - 0.5 else 0
    s.append('<circle cx="330" cy="1240" r="420" fill="url(#halo)" opacity=".7"/>')
    s.append(put(330, 1520, 0.68, ganesha_writes(t, writing=1.0, pause=pause, progress=(t - a) / 3 % 1, look=6)))
    if pause > 0:
        s.append(knot(330, 700, 0.9 * pause, t))
    s.append(put(820, 1640, 0.62, vyasa(t, 'raise' if pause > 0.3 else 'stand', look=-6)))
    n = 2 + int(clamp((t - th + 1.5) / 4) * 8)
    s.append(leaf_stack(820, 1760, n, 0.8))
    if pause > 0.2 or t > th:
        for i in range(3):
            u = ((t * 0.8 + i / 3) % 1)
            s.append(verse_leaf(960 - 140 * u, 1180 + 560 * u, 10 * math.sin(t * 3 + i), 0.5 * math.sin(u * math.pi)))
    over = tag('कठिन श्लोक', 540, 320, popscale(t, tk), 56)
    return S.frame('knots', t, ''.join(s), over)


def scene_count(t):
    a, b = SC['count']['start'], SC['count']['end']
    tn, ts, tj = when('आठ हज़ार आठ सौ'), when('शुक'), when('संजय')
    s = [ashram(t, 'g_co', ('#16201E', '#2E4A44', '#7A9A88'))]
    s.append(diya(220, 1720, 1.2, t, seed=2) + diya(860, 1720, 1.2, t, seed=3))
    s.append(put(540, 1640, 0.76, sauti(t, 'raise', look=0)))
    u = clamp((t - tn) / 1.6)
    num = int(8800 * ease(u))
    if u > 0:
        s.append(f'<text x="540" y="560" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(170*popscale(t, tn))}" fill="#FFD54A" stroke="{O}" stroke-width="12" paint-order="stroke">{num}</text>')
    over = tag('सौति', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tn) / 0.3)), 56)
    over += tag('श्लोक', 540, 690, popscale(t, tn + 0.6), 50)
    over += tag('शुक', 260, 860, popscale(t, ts), 50) + tag('संजय', 820, 860, popscale(t, tj), 50)
    return S.frame('count', t, ''.join(s), over)


def scene_edition(t):
    a, b = SC['edition']['start'], SC['edition']['end']
    tb, tc, tm = when('भंडारकर संस्थान'), when('समीक्षित संस्करण'), when('मुख्य पाठ')
    s = [sky('#1E2A2A', '#3E4A4A', '#6A7A6A', 'g_ed')]
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="#5A4A3A"/>')
    # shelves of manuscripts
    for r in range(3):
        y = 420 + r * 300
        s.append(f'<rect x="60" y="{y}" width="960" height="20" fill="#7A5A3A" stroke="{O}" stroke-width="4"/>')
        for i in range(6):
            s.append(leaf_stack(150 + i * 156, y - 10, 3 + (i + r) % 3, 0.42))
    kb = popscale(t, tc - 0.2)
    s.append(f'<g opacity="{min(1,kb):.2f}">' + book(540, 1100 + 30 * (1 - kb), 0.9 * max(kb, 0.01), 'महाभारत', 'समीक्षित संस्करण') + '</g>')
    # the Ganesha leaf slides out of the main text
    u = ease(clamp((t - tm) / 1.2))
    if t > tc:
        x = 540 + 360 * u; y = 1000 + 380 * u
        o = 1 - 0.55 * u
        s.append(f'<g opacity="{o:.2f}">' + verse_leaf(x, y, 25 * u, 1.3, 'गणेश प्रसंग') + '</g>')
    over = source_card('भंडारकर संस्थान, पुणे', popscale(t, tb), 300)
    over += tag('मुख्य पाठ में नहीं', 760, 1500, popscale(t, tm + 0.8), 46, '#FFD54A')
    return S.frame('edition', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [ashram(t, 'g_en', ('#1A1414', '#3E2E2A', '#9A7A5A'))]
    s.append('<circle cx="540" cy="1200" r="520" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1520, 0.78, ganesha_writes(t, writing=1.0, progress=clamp((t - a) / 4), glow=0.4)))
    s.append(leaf_stack(880, 1700, 9, 0.7) + leaf_stack(200, 1700, 6, 0.7))
    s.append(diya(120, 1800, 1.0, t, seed=4) + diya(960, 1800, 1.0, t, seed=5))
    s.append(sparkles(t, seed=12, n=12, area=(100, 980, 300, 900)))
    over = tag('महाभारत कथा', 540, 300, popscale(t, when('महाभारत कथा', 'end')), 60, '#FFD54A')
    kc = clamp((t - (b - 4.2)) / 0.5)
    over += source_card('महाभारत, आदि पर्व 1 (प्रचलित पाठ)', kc, 460) if kc > 0 else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'brahma': scene_brahma, 'arrive': scene_arrive, 'cond1': scene_cond1,
          'cond2': scene_cond2, 'knots': scene_knots, 'count': scene_count, 'edition': scene_edition, 'end': scene_end}
