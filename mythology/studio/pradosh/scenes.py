import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, shiva_meditate, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_ut = _load('utscenes', '/home/claude/utpanna/scenes.py')
kailash_bg, linga, bilva = _hh.kailash_bg, _hh.linga, _hh.bilva
brahma, prince, sword, palace = _br.brahma, _hn.prince, _ut.sword, _ut.palace

S = Story('/home/claude/pradosh/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# shiva palette (brand.yaml)
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
DUSK = ('#1A1440', '#4A3A8A', '#E0907A')


# ---------------- characters ----------------
def gauri(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def indra(t, pose='stand', **kw): return asura(t, '#E8B88A', '#3E6FB5', pose, headwear='crown', seed=2, **kw)
def vishnu(t, **kw): return deity(t, 'vis', **kw)
def queen(t, **kw): return woman(t, '#F2D3B0', '#C8202E', '#E2A93B', crown=True, **kw)
def widow(t, **kw): return woman(t, '#D9A877', '#F4F1EA', '#C8A060', **kw)
def king(t, pose='stand', **kw): return asura(t, '#E6B88E', '#C8362E', pose, headwear='crown', seed=1, **kw)
def soldier(t, i, pose='raise'): return asura(t, ['#B07A50', '#C98F62', '#A06A48'][i % 3], ['#5A2A2A', '#3A2A4A', '#4A3A1A'][i % 3], pose, headwear='turban', expr='evil', seed=i + 7)


def rishi(t, pose='stand', look=0, glow=0.0):
    """Bearded sage in white with an orange turban (Shandilya). Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    return g + asura(t, '#E0B088', '#F4F1EA', pose, beard=True, headwear='turban', seed=9, look=look)


def boy(t, i, pose='namaste', **kw):
    """Young Dharmagupta (i=0) and Suchivrata (i=1): bark cloth, no bow."""
    return prince(t, ['#E6B88E', '#C9976A'][i], pose=pose, bow=False, seed=i, **kw)


def gandharva(t, i, pose='stand'):
    """Gandharva warrior: pale gold skin, sky blue cloth, small wings."""
    flap = 10 * math.sin(t * 7 + i)
    w = ''.join(f'<path d="M{k*70} -560 Q{k*(200+flap):.0f} -720 {k*230} -520 Q{k*160} -540 {k*80} -470Z" fill="#E8F2FF" stroke="{O}" stroke-width="5"/>' for k in (-1, 1))
    return w + asura(t, '#F2D8B0', ['#6FB8E8', '#8E7AD8'][i % 2], pose, headwear='crown', seed=i + 11)


def baby(x, y, s=1.0, cry=0.0, t=0):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    g += f'<ellipse cx="0" cy="0" rx="70" ry="40" fill="#F4E4C1" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="-48" cy="-10" r="30" fill="#E6B88E" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-60 -14 q6 -4 10 0 M-44 -14 q6 -4 10 0" stroke="{O}" stroke-width="3" fill="none"/>'
    if cry > 0:
        m = 4 + 4 * abs(math.sin(t * 10))
        g += f'<ellipse cx="-48" cy="4" rx="7" ry="{m:.1f}" fill="#9A2A3A"/>'
        for k in range(3):
            r = 50 + ((t * 60 + k * 25) % 75)
            g += f'<path d="M{-48-r*0.7:.0f} {-10-r*0.7:.0f} q-10 10 0 20" fill="none" stroke="#FFF" stroke-width="4" opacity="{cry*(1-(r-50)/75):.2f}"/>'
    return g + '</g>'


def crocodile(x, y, s, t, snap=0.0, flip=1):
    """Crocodile rising from water, facing left. snap 0..1 opens the jaw."""
    jaw = 26 * snap * (0.6 + 0.4 * abs(math.sin(t * 8)))
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*flip:.3f} {s:.3f})">'
    g += f'<path d="M-40 0 Q-20 -70 120 -70 Q260 -60 360 -10 Q260 10 120 10Z" fill="#4E7A3A" stroke="{O}" stroke-width="6"/>'
    for k in range(5): g += f'<path d="M{20+k*55} -66 l18 -26 l18 26" fill="#3E6A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<g transform="rotate({-jaw:.1f} -30 -30)"><path d="M-30 -30 L-230 -40 Q-250 -60 -220 -70 L-40 -66Z" fill="#5E8A4A" stroke="{O}" stroke-width="6"/>'
    g += ''.join(f'<path d="M{-200+k*30} -42 l8 14 l8 -14" fill="#FFF" stroke="{O}" stroke-width="2"/>' for k in range(6)) + '</g>'
    g += f'<path d="M-30 -20 L-230 -24 Q-240 -6 -220 0 L-30 0Z" fill="#5E8A4A" stroke="{O}" stroke-width="6"/>'
    g += f'<circle cx="-60" cy="-74" r="16" fill="#FFE04A" stroke="{O}" stroke-width="4"/><rect x="-63" y="-86" width="6" height="24" fill="{O}"/>'
    return g + '</g>'


def water(t, y, cols=('#2E5A9A', '#7FB8E8'), x0=0, x1=1080, depth=None):
    h = (1920 - y) if depth is None else depth
    s = [f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{h}" fill="{cols[0]}"/>']
    for r in range(4):
        yy = y + 24 + r * 60
        if yy > y + h: break
        ph = t * (1.6 + r * 0.3) + r
        d = f'M{x0-40} {yy} ' + ' '.join(f'Q{x+35} {yy-14*math.sin(ph+x*0.02):.0f} {x+70} {yy}' for x in range(x0 - 40, x1 + 40, 70))
        s.append(f'<path d="{d}" fill="none" stroke="{cols[1]}" stroke-width="5" opacity="{0.6-0.1*r:.2f}" stroke-linecap="round"/>')
    return ''.join(s)


def tree(x, y, s, t, col='#3E7A4A'):
    sw = 3 * math.sin(t * 1.3 + x)
    return (f'<g transform="translate({x},{y}) scale({s}) rotate({sw:.1f})"><rect x="-20" y="-260" width="40" height="260" fill="#6A4A2E" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="0" cy="-320" r="120" fill="{col}" stroke="{O}" stroke-width="5"/><circle cx="-90" cy="-260" r="80" fill="{col}" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="90" cy="-260" r="80" fill="{col}" stroke="{O}" stroke-width="5"/></g>')


def forest(t, gid, cols=DUSK, ground='#3E5A3A'):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1150 Q300 1080 600 1130 T1080 1100 V1920 H0Z" fill="{ground}"/>')
    for x, sc in ((80, 1.0), (980, 1.1), (260, 0.7), (820, 0.75)):
        s.append(tree(x, 1180, sc, t))
    return ''.join(s)


def throne(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-150" y="-520" width="300" height="420" rx="40" fill="#C8362E" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-190" y="-120" width="380" height="120" rx="16" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
            + ''.join(f'<circle cx="{-120+i*60}" cy="-60" r="14" fill="{c}" stroke="{O}" stroke-width="3"/>' for i, c in enumerate(['#3EC8E8', '#E83E8A', '#3EE87A', '#E8D83E', '#8A3EE8']))
            + f'<circle cx="0" cy="-470" r="22" fill="#3EC8E8" stroke="{O}" stroke-width="4"/></g>')


def silver_hall(t, gid):
    """Kailash at dusk with a silver pavilion (Skanda Purana: Shiva dances in a silver abode)."""
    s = [kailash_bg(t, gid, 'dusk')]
    s.append('<rect x="60" y="560" width="960" height="700" rx="30" fill="#C9D3E0" opacity=".25"/>')
    for x in (100, 980):
        s.append(f'<rect x="{x-30}" y="600" width="60" height="680" fill="#DDE4EE" stroke="{O}" stroke-width="5"/><rect x="{x-46}" y="580" width="92" height="30" fill="#EEF2F7" stroke="{O}" stroke-width="4"/>')
    s.append('<path d="M70 600 Q540 420 1010 600" fill="none" stroke="#EEF2F7" stroke-width="22"/><path d="M70 600 Q540 420 1010 600" fill="none" stroke="#2B1B3A" stroke-width="4" opacity=".4"/>')
    return ''.join(s)


def dancing_shiva(t, x, y, s, k=1.0):
    """shiva_stand with a dance sway and a step bounce. k scales the motion."""
    sway = 7 * k * math.sin(t * 4.2)
    hop = -18 * k * abs(math.sin(t * 4.2))
    return f'<g transform="translate(0 {hop:.1f}) rotate({sway:.1f} {x} {y})">{place(x, y, s, shiva_stand(t))}</g>'


def flute(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) rotate(-20) scale({s})"><rect x="-120" y="-8" width="240" height="16" rx="8" fill="#C98A3A" stroke="{O}" stroke-width="4"/>' + ''.join(f'<circle cx="{-60+i*30}" cy="0" r="4" fill="{O}"/>' for i in range(5)) + '</g>'


def mridang(x, y, s, t):
    beat = 1 + 0.05 * abs(math.sin(t * 8))
    return (f'<g transform="translate({x},{y}) scale({s*beat:.3f} {s:.3f})"><path d="M-110 -50 Q0 -80 110 -50 L110 50 Q0 80 -110 50Z" fill="#8A4A2A" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="-110" cy="0" rx="22" ry="52" fill="#F4E4C1" stroke="{O}" stroke-width="5"/><ellipse cx="110" cy="0" rx="26" ry="58" fill="#F4E4C1" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<line x1="{-90+i*30}" y1="-58" x2="{-90+i*30}" y2="58" stroke="#E2A93B" stroke-width="3"/>' for i in range(7)) + '</g>')


def cymbals(x, y, s, t):
    gap = 14 + 14 * abs(math.sin(t * 6))
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="{-gap:.0f}" cy="0" rx="12" ry="34" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
            f'<ellipse cx="{gap:.0f}" cy="0" rx="12" ry="34" fill="#E2A93B" stroke="{O}" stroke-width="4"/></g>')


def notes(t, x, y, seed=0, col='#FFE7B0'):
    out = ''
    for i in range(3):
        u = ((t * 0.6 + i / 3 + seed * 0.17) % 1)
        xx = x + 40 * math.sin(u * 6 + seed) + i * 10
        yy = y - 220 * u
        out += f'<g opacity="{(1-u):.2f}" transform="translate({xx:.0f},{yy:.0f})"><ellipse cx="0" cy="0" rx="14" ry="10" fill="{col}" stroke="{O}" stroke-width="3"/><path d="M12 0 V-44 q14 6 18 18" fill="none" stroke="{O}" stroke-width="5"/></g>'
    return out


def kalash(x, y, s, t, glow=0.0):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    if glow: g += f'<circle cx="0" cy="-120" r="{200+15*math.sin(t*4):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-90 -10 Q-140 -110 -70 -170 L-50 -200 L50 -200 L70 -170 Q140 -110 90 -10Z" fill="#C98A3A" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-64" y="-224" width="128" height="30" rx="10" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    for i in range(7):
        g += f'<circle cx="{-50+i*17}" cy="{-236 - 10*abs(math.sin(i*1.7)):.0f}" r="16" fill="#FFD54A" stroke="{O}" stroke-width="3"/>'
    for i in range(3):
        g += f'<circle cx="{-30+i*30}" cy="-262" r="13" fill="#FFE98A" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def boat(x, y, s, t):
    rock = 3 * math.sin(t * 2)
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rock:.1f}) scale({s})"><path d="M-220 -40 L220 -40 Q180 40 0 50 Q-180 40 -220 -40Z" fill="#8A5A2E" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-6" y="-320" width="12" height="280" fill="#6A4A2E" stroke="{O}" stroke-width="3"/>'
            f'<path d="M6 -310 Q140 -200 6 -70Z" fill="#F4E4C1" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-200 -40 L200 -40" stroke="#E2A93B" stroke-width="8"/></g>')


def worship(t, gid, lit=1.0):
    """Riverside linga at dusk with diyas, for the vrat scenes."""
    s = [sky(*DUSK, gid), stars(t, 3, 50, 600)]
    s.append(f'<circle cx="820" cy="1040" r="110" fill="#FFB060" opacity=".85"/>')
    s.append(f'<path d="M0 1080 Q540 1040 1080 1080 V1920 H0Z" fill="{GROUND}"/>')
    s.append(linga(540, 1460, 0.95, t, glow=0.5 * lit))
    for i, x in enumerate((330, 420, 660, 750)):
        if lit > 0: s.append(diya(x, 1480, 1.2, t, seed=i))
    for i, x in enumerate((470, 600)):
        s.append(bilva(x, 1240, 1.0))
    return ''.join(s)


# ---------------- scenes ----------------

def scene_hook(t):
    tp, tsk = when('शिव पूजा'), when('स्कंद पुराण')
    s = [silver_hall(t, 'g_hk')]
    k = ease(clamp((t - 0.3) / 1.2))
    s.append(f'<circle cx="540" cy="1200" r="{420+120*k:.0f}" fill="url(#halo)" opacity="{0.35+0.35*k:.2f}"/>')
    s.append(dancing_shiva(t, 540, 1820, 0.8, k))
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1700, 1.6, t, seed=i))
    over = tag('प्रदोष काल', 540, 330, popscale(t, tp), 72)
    over += source_card('स्कंद पुराण', popscale(t, tsk), 560)
    return S.frame('hook', t, ''.join(s), over)


def scene_time(t):
    a, b = SC['time']['start'], SC['time']['end']
    ttr, tsan, travi = when('त्रयोदशी'), when('संध्या'), when('रवि प्रदोष')
    u = ease(clamp((t - a) / (b - a)))
    # the sun goes down across the scene
    s = [sky('#1A1440', '#6A3A8A', '#F0A070', 'g_tm')]
    sy = 760 + 520 * ease(clamp((t - tsan + 0.5) / 2.5))
    s.append(f'<circle cx="540" cy="{sy:.0f}" r="130" fill="#FFB060" stroke="#FFD27A" stroke-width="10"/><circle cx="540" cy="{sy:.0f}" r="260" fill="url(#sunglow)" opacity=".7"/>')
    s.append(f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>')
    s.append(linga(540, 1640, 0.85, t, glow=0.3 + 0.4 * u))
    for i, x in enumerate((300, 780)):
        if t > tsan: s.append(diya(x, 1660, 1.3, t, seed=i))
    # moon phase badge: day 13
    k = popscale(t, ttr)
    if k > 0:
        s.append(f'<g transform="translate(860 520) scale({k:.2f})"><circle r="70" fill="#F4F1EA" stroke="{O}" stroke-width="5"/><path d="M0 -70 A70 70 0 0 0 0 70 A40 70 0 0 1 0 -70Z" fill="#2E2260"/></g>')
    over = source_card('स्कंद पुराण, ब्रह्मोत्तर खंड, अ. 6', popscale(t, a + 0.3) * (1 - clamp((t - ttr + 0.3) / 0.3)), 420)
    over += tag('त्रयोदशी की संध्या', 540, 330, popscale(t, ttr) * (1 - clamp((t - travi + 0.3) / 0.3)), 60)
    over += tag('रवि प्रदोष', 540, 330, popscale(t, travi), 72)
    return S.frame('time', t, ''.join(s), over)


def scene_dance(t):
    tn, tg = when('नृत्य'), when('देवी गौरी')
    s = [silver_hall(t, 'g_dn')]
    kd = ease(clamp((t - tn + 0.3) / 0.6))
    s.append(f'<circle cx="380" cy="1250" r="420" fill="url(#halo)" opacity="{0.3+0.4*kd:.2f}"/>')
    kg = ease(clamp((t - tg + 0.3) / 0.8))
    if kg > 0:
        s.append(f'<g opacity="{kg:.2f}">{throne(800, 1780, 0.9)}{put(800, 1700, 0.55, gauri(t, pose="bless"))}</g>')
    s.append(dancing_shiva(t, 380 + 60 * (1 - kg), 1830, 0.78, 0.3 + 0.7 * kd))
    if kd > 0: s.append(sparkles(t, seed=4, n=12, area=(120, 700, 600, 1300)))
    over = source_card('स्कंद पुराण, ब्रह्मोत्तर खंड 6.7', popscale(t, SC['dance']['start'] + 0.3) * (1 - clamp((t - tn) / 0.3)), 420)
    over += tag('शिव नृत्य', 540, 330, popscale(t, tn), 66)
    return S.frame('dance', t, ''.join(s), over)


def scene_music(t):
    a = SC['music']['start']
    ts, ti, tb, tl, tv, tm = when('देवी सरस्वती'), when('इंद्र'), when('ब्रह्मा जी'), when('देवी लक्ष्मी'), when('भगवान विष्णु'), when('महादेव', 'music')
    s = [silver_hall(t, 'g_ms')]
    s.append('<circle cx="540" cy="1150" r="360" fill="url(#halo)" opacity=".45"/>')
    s.append(dancing_shiva(t, 540, 1500, 0.55, 0.8))
    # musicians arrive one by one around Shiva
    cast = [(ts, 170, 1300, lambda: saraswati(t, pose='hold', prop='veena')),
            (ti, 910, 1300, lambda: indra(t, 'pray')),
            (tb, 130, 1580, lambda: brahma(t, 'pray')),
            (tl, 340, 1580, lambda: lakshmi(t, pose='bless', mouth='open')),
            (tv, 930, 1580, lambda: vishnu(t))]
    for i, (tt, x, y, f) in enumerate(cast):
        k = ease(clamp((t - tt + 0.3) / 0.6))
        if k <= 0: continue
        sc = 0.34 if y < 1500 else 0.36
        s.append(f'<g opacity="{k:.2f}">{put(x, y + 60 * (1 - k), sc, f())}</g>')
        s.append(notes(t, x + 60, y - 380 * sc, seed=i))
    if t > ti: s.append(flute(910 + 30, 1300 - 500 * 0.34, 0.5))
    if t > tb: s.append(cymbals(130, 1580 - 520 * 0.36, 0.6, t))
    if t > tv: s.append(mridang(930, 1580 - 400 * 0.36, 0.5, t))
    if t > tm: s.append(sparkles(t, seed=9, n=18, area=(80, 1000, 300, 1500)))
    over = source_card('स्कंद पुराण, ब्रह्मोत्तर खंड 6.76-78', popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 420)
    over += tag('महादेव की पूजा', 540, 330, popscale(t, tm), 60)
    return S.frame('music', t, ''.join(s), over)


def scene_war(t):
    a = SC['war']['start']
    tk, tq, tc = when('सत्यरथ'), when('गर्भवती रानी'), when('मगरमच्छ')
    if t < tq - 0.2:
        s = [sky('#2A0A1C', '#6E1A2A', '#A8402E', 'g_wr')]
        s.append(palace(540, 1150, 1.2))
        s.append(f'<rect x="0" y="1150" width="1080" height="770" fill="#5A3A2A"/>')
        fall = ease(clamp((t - tk - 1.2) / 0.8))
        s.append(f'<g transform="rotate({-80*fall:.0f} 380 1760)">{put(380, 1760, 0.5, king(t, "raise"))}</g>')
        s.append(sword(380 + 100 * 0.5, 1760 - 760 * 0.5, -20 - 60 * fall, 0.6))
        for i, x in enumerate((700, 860, 1000)):
            adv = 80 * ease(clamp((t - a) / 2.5))
            s.append(put(x - adv, 1800, 0.45, soldier(t, i)))
            s.append(sword(x - adv + 210 * 0.45, 1800 - 770 * 0.45, 20 + 25 * math.sin(t * 6 + i), 0.55))
        over = tag('विदर्भ', 540, 330, popscale(t, when('विदर्भ')), 64)
    else:
        s = [forest(t, 'g_wf')]
        s.append(water(t, 1450))
        run = ease(clamp((t - tq) / 2.0))
        s.append(put(1000 - 520 * run, 1440, 0.5, queen(t, walk=1.0 - run, mouth='sad')))
        if t > when('पुत्र', 'war'):
            s.append(baby(310, 1420, 0.8, cry=0.0, t=t))
        k = ease(clamp((t - tc + 0.4) / 0.8))
        if k > 0:
            s.append(crocodile(620, 1560 - 140 * k, 0.9, t, snap=k))
            s.append(f'<rect width="1080" height="1920" fill="#3A0A10" opacity="{0.25*k:.2f}"/>')
        over = tag('मगरमच्छ', 540, 330, popscale(t, tc), 64)
    return S.frame('war', t, ''.join(s), over)


def scene_uma(t):
    a = SC['uma']['start']
    tu, tr = when('उमा'), when('रोते शिशु')
    s = [forest(t, 'g_um', cols=('#2A3A5A', '#6A7A9A', '#E8B880'))]
    s.append(water(t, 1450))
    walk = ease(clamp((t - a) / 2.5))
    picked = ease(clamp((t - tr - 0.6) / 0.8))
    s.append(put(-100 + 480 * walk, 1440, 0.55, widow(t, pose='hold' if picked > 0 else 'stand', walk=1 - walk)))
    s.append(put(-260 + 480 * walk, 1440, 0.32, boy(t, 1, 'stand')))
    bx, by = 380 + 160 * (1 - picked), 1420 - (1440 - (1440 - 420 * 0.55) - 20) * picked
    bx = 380 * picked + 560 * (1 - picked)
    by = (1440 - 430 * 0.55) * picked + 1420 * (1 - picked)
    s.append(baby(bx, by, 0.8 - 0.25 * picked, cry=1 - picked, t=t))
    if picked > 0.9: s.append(sparkles(t, seed=6, n=10, area=(200, 600, 900, 1300)))
    over = tag('ब्राह्मण विधवा उमा', 540, 330, popscale(t, tu), 58)
    return S.frame('uma', t, ''.join(s), over)


def scene_sage(t):
    a = SC['sage']['start']
    tr, tp = when('राजकुमार'), when('प्रदोष की पूजा', 'sage')
    s = [forest(t, 'g_sg', cols=('#3A2E2A', '#7A6250', '#D9B07A'), ground='#6A5A3A')]
    s.append(put(260, 1580, 0.62, rishi(t, 'raise' if t > tr else 'stand', look=6, glow=0.4)))
    s.append(put(720, 1580, 0.55, widow(t, pose='namaste', look=-6)))
    s.append(put(880, 1580, 0.36, boy(t, 1)))
    s.append(put(600, 1580, 0.36, boy(t, 0)))
    if t > tr:
        k = popscale(t, tr)
        s.append(f'<g transform="translate(600 {1580-920*0.36-40:.0f}) scale({k:.2f})"><path d="M-44 0 L-50 -60 L-22 -36 L0 -76 L22 -36 L50 -60 L44 0Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/></g>')
    if t > tp - 0.3:
        k = ease(clamp((t - tp + 0.3) / 0.6))
        s.append(f'<g opacity="{k:.2f}" transform="translate(540 760)"><rect x="-260" y="-200" width="520" height="360" rx="40" fill="#1E1A3A" stroke="#FFD54A" stroke-width="6"/>'
                 f'{linga(0, 120, 0.6, t)}{diya(-180, 120, 1.0, t, glow=False)}'
                 f'<path d="M-200 -160 L200 140 M200 -160 L-200 140" stroke="#D9363E" stroke-width="16" stroke-linecap="round" opacity="{min(1, k*1.5):.2f}"/></g>')
    over = tag('ऋषि शांडिल्य', 540, 330, popscale(t, when('ऋषि शांडिल्य')), 60)
    return S.frame('sage', t, ''.join(s), over)


def scene_vrat(t):
    tv, tdh = when('धर्मगुप्त'), when('धन से भरा कलश')
    if t < tdh - 2.6:
        s = [worship(t, 'g_vr')]
        bow = 0.5 + 0.5 * math.sin(t * 2)
        s.append(f'<g transform="rotate({-6*bow:.1f} 250 1820)">{put(250, 1820, 0.5, boy(t, 0))}</g>')
        s.append(f'<g transform="rotate({6*bow:.1f} 830 1820)">{put(830, 1820, 0.5, boy(t, 1))}</g>')
        s.append(put(1000, 1880, 0.42, rishi(t, 'stand', look=-6)))
        for i in range(5):
            u = ((t * 0.5 + i * 0.2) % 1)
            s.append(bilva(540 + 120 * math.sin(i * 2.1), 900 + 420 * u, 1.0, 1 - u))
        over = tag('धर्मगुप्त और शुचिव्रत', 540, 330, popscale(t, tv), 56)
        over += tag('प्रदोष व्रत', 540, 470, popscale(t, when('शिव पूजा', 'vrat')), 54)
    else:
        s = [sky('#2A3A5A', '#6A9AC8', '#F2D8A0', 'g_rv')]
        s.append(f'<path d="M0 1100 Q540 1060 1080 1100 V1920 H0Z" fill="#6B8F3A"/>')
        s.append(water(t, 1250, depth=320))
        s.append(f'<rect x="0" y="1570" width="1080" height="350" fill="#8A7A4A"/>')
        k = ease(clamp((t - tdh + 0.4) / 1.0))
        s.append(kalash(620, 1700 - 80 * k, 0.9, t, glow=0.8 * k))
        s.append(put(300, 1760, 0.42, boy(t, 1, 'namaste' if k > 0.5 else 'stand', look=6)))
        if k > 0: s.append(sparkles(t, seed=7, n=16, area=(420, 820, 1200, 1700)))
        over = tag('चार महीने बाद', 540, 330, popscale(t, when('चार महीने')), 56)
        over += tag('धन से भरा कलश', 540, 470, popscale(t, tdh), 56)
    return S.frame('vrat', t, ''.join(s), over)


def scene_king(t):
    a, b = SC['king']['start'], SC['king']['end']
    tg, tr = when('गंधर्वों'), when('राज्य')
    s = [sky('#3A1A10', '#8A4A1E', '#E0A050', 'g_kg')]
    s.append(palace(540, 1180, 1.25))
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="#7A5A3A"/>')
    kg = ease(clamp((t - tg + 0.3) / 0.8))
    for i, x in enumerate((160, 920)):
        fly = 300 * (1 - kg)
        s.append(f'<g opacity="{kg:.2f}">{put(x, 1820 - fly, 0.44, gandharva(t, i, "raise"))}</g>')
    run = ease(clamp((t - tg - 1.0) / 1.5))
    for i, x in enumerate((640, 820)):
        if run < 1: s.append(f'<g opacity="{1-run:.2f}">{put(x + 500 * run, 1860, 0.38, soldier(t, i, "evil"))}</g>')
    kr = ease(clamp((t - tr + 0.3) / 0.8))
    s.append(put(540, 1860, 0.55 + 0.05 * kr, asura(t, '#E6B88E', '#E2A93B', 'raise' if kr > 0 else 'stand', headwear='crown', seed=3)))
    if kr > 0:
        s.append(f'<circle cx="540" cy="1400" r="{380*kr:.0f}" fill="url(#halo)" opacity="{0.6*kr:.2f}"/>')
        s.append(sparkles(t, seed=8, n=16, area=(200, 880, 700, 1500)))
    over = tag('राज्य वापस', 540, 330, popscale(t, tr), 66)
    return S.frame('king', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tn, th = when('नाव'), when('हर हर महादेव')
    s = [sky(*DUSK, 'g_en'), stars(t, 5, 60, 700)]
    s.append('<circle cx="540" cy="760" r="300" fill="url(#halo)" opacity=".7"/>')
    s.append(place(540, 1080, 0.42, shiva_meditate(t, eyes='closed')))
    s.append(water(t, 1300, cols=('#2A2A6A', '#7F9AE8')))
    k = ease(clamp((t - tn + 0.5) / 2.0))
    s.append(boat(180 + 700 * k, 1420, 0.8, t))
    s.append(diya(180 + 700 * k, 1340, 1.0, t))
    if t > th: s.append(sparkles(t, seed=12, n=18, area=(100, 980, 300, 1200)))
    over = source_card('स्कंद पुराण, ब्रह्मोत्तर खंड 6.9', popscale(t, a + 0.3), 420)
    over += tag('हर हर महादेव', 540, 620, popscale(t, th), 66)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'time': scene_time, 'dance': scene_dance, 'music': scene_music, 'war': scene_war,
          'uma': scene_uma, 'sage': scene_sage, 'vrat': scene_vrat, 'king': scene_king, 'end': scene_end}
