import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, diya, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dh = _load('dhscenes', '/home/claude/dhanush/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/meenakshi/scenes.py')

rama, lakshmana, vishvamitra, thunderbolt = _dh.rama, _dh.lakshmana, _dh.vishvamitra, _dh.thunderbolt
tree, indra, petals = _pr.tree, _pr.indra, _mk.petals

S = Story('/home/claude/ahalya/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml): Gautama's ashram; the previous video (Shabari) used rama
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
DAWN = ('#2A2A3A', '#6A6A7A', '#E8C8A0')
GREY = ('#1A1E22', '#2E363C', '#5A666A')


# ---------------- characters and props (reusable) ----------------
def gautama(t, pose='stand', look=0, glow=0.0, angry=False):
    """Maharshi Gautama: white dhoti, long white beard, matted hair. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    g += asura(t, '#D9A877', '#F4F1EA', pose, beard=True, headwear='turban', expr='evil' if angry else 'calm', seed=11, look=look)
    hy = -700
    g += (f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#DCD6CC" stroke="{O}" stroke-width="5"/>'
          f'<ellipse cx="0" cy="{hy-146}" rx="42" ry="44" fill="#DCD6CC" stroke="{O}" stroke-width="5"/>'
          f'<rect x="-40" y="{hy-118}" width="80" height="12" rx="6" fill="#7A5232" stroke="{O}" stroke-width="3"/>')
    return g


def ahalya(t, pose='stand', look=0, glow=0.0, mouth='smile', **kw):
    """Ahalya: rishi-patni in a pale saffron saree with a green border, hair in a bun."""
    return woman(t, '#F2C79A', '#F2C890', '#3E8E5A', pose=pose, look=look, glow=glow, mouth=mouth, **kw)


def stone_woman(x, y, s, k=1.0):
    """A grey rock in the shape of a kneeling woman, the stone Ahalya of later retellings. k fades it."""
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{k:.2f}">'
            f'<path d="M-200 0 Q-220 -160 -120 -260 Q-90 -420 -20 -470 Q-60 -560 0 -600 Q70 -620 90 -540 Q110 -470 60 -430 Q150 -330 170 -200 Q230 -120 210 0Z" fill="#8A8E92" stroke="{O}" stroke-width="7"/>'
            f'<path d="M-120 -260 Q-40 -200 40 -250 M-160 -80 Q-40 -40 120 -90 M40 -430 Q20 -350 70 -300" fill="none" stroke="#6A6E72" stroke-width="7"/>'
            f'<circle cx="-110" cy="-40" r="22" fill="#9EA2A6"/><circle cx="120" cy="-150" r="16" fill="#9EA2A6"/></g>')


def ash_bed(x, y, s, t, k=1.0):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({s})" opacity="{k:.2f}"><ellipse rx="300" ry="60" fill="#8A8480" stroke="{O}" stroke-width="5"/>'
    r = random.Random(4)
    for i in range(16):
        px = r.uniform(-260, 260); ph = r.uniform(0, 1)
        u = (t * 0.4 + ph) % 1
        g += f'<circle cx="{px+40*u:.0f}" cy="{-20-220*u:.0f}" r="{5+r.uniform(0,6):.0f}" fill="#C8C2BC" opacity="{(1-u)*0.8:.2f}"/>'
    return g + '</g>'


def wind(t, k=1.0, y0=900):
    if k <= 0: return ''
    g = ''
    for i in range(5):
        u = (t * 0.5 + i / 5) % 1
        x = -200 + 1480 * u; y = y0 + i * 110
        g += f'<path d="M{x:.0f} {y} q60 -30 120 0 t120 0" fill="none" stroke="#E6F4FF" stroke-width="6" stroke-linecap="round" opacity="{0.6*k*math.sin(math.pi*u):.2f}"/>'
    return g


def smoke(cx, cy, t, k=1.0):
    if k <= 0: return ''
    g = ''
    for i in range(7):
        a = i * 0.9 + t * 0.3
        g += f'<circle cx="{cx+170*math.cos(a):.0f}" cy="{cy+120*math.sin(a)-40*i*0:.0f}" r="{150+20*math.sin(t+i):.0f}" fill="#B8B4B0" opacity="{0.45*k:.2f}"/>'
    return g


def firewood(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})">' + ''.join(
        f'<rect x="-80" y="{-14+i*16}" width="160" height="14" rx="7" fill="#7A5232" stroke="{O}" stroke-width="3" transform="rotate({(i-1)*6})"/>' for i in range(3))
        + '<path d="M60 -20 q10 -50 0 -90 M70 -20 q24 -40 20 -80" stroke="#8AAA4A" stroke-width="5" fill="none"/></g>')


def gautama_ashram(t, gid, cols=SKY, wild=0.0, mithila=False):
    """Gautama's ashram near Mithila. wild 0..1: deserted, overgrown."""
    s = [sky(*cols, gid)]
    s.append('<path d="M-40 1060 L200 820 L380 960 L560 760 L780 980 L1120 860 V1200 H-40Z" fill="#5E7A6A" opacity=".8"/>')
    if mithila:
        for x, h in ((640, 260), (720, 340), (800, 260)):
            s.append(f'<rect x="{x-30}" y="{1080-h}" width="60" height="{h}" fill="#C8B49A" opacity=".8"/><path d="M{x-38} {1080-h} Q{x} {1020-h} {x+38} {1080-h}Z" fill="#B84A3A" opacity=".8"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="{GROUND}"/>')
    # river at the back
    s.append('<path d="M0 1180 Q300 1150 540 1190 T1080 1170 V1240 Q760 1220 540 1250 T0 1240Z" fill="url(#river)"/>')
    s.append(tree(110, 1220, 1.0, t, '#4E7A4A') + tree(990, 1230, 0.9, t, '#4E7A4A'))
    s.append(f'<g transform="translate(800,1260)"><path d="M-170 0 V-170 H170 V0Z" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-210 -160 L0 -330 L210 -160Z" fill="#8A6A3A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#4A3A2A"/></g>')
    if wild > 0:
        r = random.Random(7)
        for i in range(22):
            x = r.uniform(0, 1080); y = r.uniform(1240, 1900); h = r.uniform(40, 110) * wild
            s.append(f'<path d="M{x:.0f} {y:.0f} q-10 {-h*0.6:.0f} -20 {-h:.0f} M{x:.0f} {y:.0f} q10 {-h*0.6:.0f} 22 {-h*0.9:.0f}" stroke="#7A8A4A" stroke-width="6" fill="none"/>')
        s.append(f'<path d="M640 1100 L960 1260" stroke="#5A4A3A" stroke-width="5" opacity="{0.6*wild:.2f}"/>')
    return ''.join(s)


def himalaya(t, gid):
    s = [sky('#1A2A3A', '#3A5A7A', '#B8D0E0', gid)]
    s.append('<path d="M-60 1300 L220 620 L420 900 L640 480 L900 860 L1140 640 V1400 H-60Z" fill="#6A7A8A" stroke="#1E2A3A" stroke-width="5"/>')
    s.append('<path d="M220 620 L170 740 L230 710 L280 760 L320 700Z M640 480 L580 620 L640 590 L700 660 L740 580Z M1140 640 L1080 760 L1120 740Z" fill="#F4F8FA"/>')
    s.append(f'<rect x="0" y="1360" width="1080" height="560" fill="#5A6A5A"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    ts, tv = when('स्त्री', 'hook'), when('वाल्मीकि', 'hook')
    s = [gautama_ashram(t, 'g_hk', GREY, wild=0.6)]
    s.append(f'<circle cx="540" cy="1300" r="{300+200*clamp((t-ts)/1.0):.0f}" fill="url(#halo)" opacity=".85"/>')
    m = ease(clamp((t - ts) / 1.4))
    s.append(f'<g opacity="{m:.2f}">' + put(540, 1790, 0.78, ahalya(t, 'namaste', glow=0.6 * m)) + '</g>')
    s.append(stone_woman(540, 1790, 0.9, 1 - m))
    if 0 < m < 1:
        s.append(sparkles(t, seed=3, n=18, area=(250, 830, 900, 1700)))
    over = tag('पत्थर?', 540, 380, popscale(t, a + 0.5) * (1 - clamp((t - tv) / 0.3)), 84, '#FFD54A')
    over += tag('वाल्मीकि क्या कहते हैं?', 540, 380, popscale(t, tv), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tm, ts = when('मिथिला', 'intro'), when('सूना आश्रम')
    s = [gautama_ashram(t, 'g_in', wild=1.0, mithila=True)]
    u = clamp((t - a) / (ts - a))
    x0 = -180 + 520 * ease(u)
    walk = 1.0 if u < 1 else 0.0
    s.append(put(x0 + 170, 1780, 0.66, vishvamitra(t, 'raise' if t > ts + 0.8 else 'stand', look=5)))
    s.append(put(x0, 1790, 0.6, rama(t, walk=walk, pose='talk' if t > ts + 0.4 else 'stand', look=5)))
    s.append(put(x0 - 150, 1800, 0.56, lakshmana(t, walk=walk, look=5)))
    over = source_card('वाल्मीकि रामायण, बालकांड', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tm + 0.3) / 0.4)), 330)
    over += tag('मिथिला के पास', 540, 380, popscale(t, tm) * (1 - clamp((t - ts) / 0.3)), 60)
    over += tag('सूना आश्रम', 540, 380, popscale(t, ts), 66, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_gautama(t):
    a, b = SC['gautama']['start'], SC['gautama']['end']
    tg, ta = when('गौतम ऋषि'), when('अहल्या', 'gautama')
    s = [gautama_ashram(t, 'g_gt', DAWN)]
    s.append(put(330, 1790, 0.76, gautama(t, 'pray', look=5, glow=0.2)))
    k = clamp((t - ta + 0.3) / 0.6)
    s.append(f'<g opacity="{k:.2f}">' + put(740, 1790, 0.74, ahalya(t, 'namaste', look=-5)) + '</g>')
    s.append(sparkles(t, seed=5, n=10, area=(150, 930, 700, 1300)))
    over = tag('गौतम ऋषि', 540, 370, popscale(t, tg) * (1 - clamp((t - ta) / 0.3)), 70, '#FFD54A')
    over += tag('अहल्या', 540, 370, popscale(t, ta), 80, '#FFD54A')
    return S.frame('gautama', t, ''.join(s), over)


def scene_indra(t):
    a, b = SC['indra']['start'], SC['indra']['end']
    ti, tr, tp = when('इंद्र', 'indra'), when('रूप', 'indra'), when('पहचान')
    s = [gautama_ashram(t, 'g_id', DAWN)]
    # Indra walks in, then a shimmer turns him into Gautama's likeness
    u = clamp((t - ti + 0.4) / 1.4)
    x = 1200 - 520 * ease(u)
    m = ease(clamp((t - tr) / 0.8))
    s.append(f'<g opacity="{1-m:.2f}">' + put(x, 1790, 0.74, indra(t, 'stand', look=-5)) + '</g>')
    s.append(f'<g opacity="{m:.2f}">' + put(x, 1790, 0.76, gautama(t, 'stand', look=-5)) + '</g>')
    if 0 < m < 1:
        s.append(sparkles(t, seed=6, n=16, area=(x - 200, x + 200, 1000, 1700)))
    s.append(put(300, 1790, 0.74, ahalya(t, 'stand' if t < tp else 'ask', look=6, mouth='open' if tp < t < tp + 1.5 else 'smile')))
    over = tag('इंद्र', 540, 370, popscale(t, ti) * (1 - clamp((t - tr) / 0.3)), 80, '#FFD54A')
    over += tag('गौतम का रूप', 540, 370, popscale(t, tr) * (1 - clamp((t - tp) / 0.3)), 62)
    over += tag('अहल्या ने पहचान लिया', 540, 370, popscale(t, tp), 54)
    return S.frame('indra', t, ''.join(s), over)


def scene_return(t):
    a, b = SC['return']['start'], SC['return']['end']
    tg, tc = when('गौतम ऋषि', 'return'), when('श्राप', 'return')
    s = [gautama_ashram(t, 'g_rt', DAWN)]
    u = clamp((t - a) / (tg - a + 0.8))
    gx = -160 + 420 * ease(u)
    s.append(put(gx, 1790, 0.76, gautama(t, 'raise' if t > tc - 0.4 else 'stand', look=6, angry=t > tc - 0.8)))
    if t < tc - 0.4:
        s.append(firewood(gx + 70, 1420, 0.9))
    # Indra, back in his own form, tries to slip away
    ix = 760 + 180 * ease(clamp((t - tg) / 3.0))
    s.append(put(ix, 1790, 0.7, indra(t, 'pray' if t > tc else 'stand', look=-6)))
    if t > tc:
        k = 1 - clamp((t - tc - 1.2) / 0.8)
        s.append(f'<circle cx="{ix:.0f}" cy="1500" r="260" fill="url(#cursglow)" opacity="{k:.2f}"/>')
        s.append(thunderbolt(ix - 60, 900, 0.8, abs(math.sin(t * 9)) * k))
    over = tag('गौतम लौटे', 540, 370, popscale(t, tg) * (1 - clamp((t - tc) / 0.3)), 66, '#FFD54A')
    over += tag('इंद्र को श्राप', 540, 370, popscale(t, tc), 66)
    return S.frame('return', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    th, tw, ta, to = when('हज़ारों साल'), when('हवा', 'curse'), when('राख', 'curse'), when('ओझल')
    s = [gautama_ashram(t, 'g_cs', GREY)]
    s.append(put(250, 1790, 0.76, gautama(t, 'raise', look=6, angry=True)))
    s.append(f'<circle cx="720" cy="1450" r="300" fill="url(#cursglow)" opacity="{0.5*(1-clamp((t-to)/1.0)):.2f}"/>')
    fade = 1 - 0.85 * ease(clamp((t - to) / 1.2))
    s.append(f'<g opacity="{fade:.2f}">' + put(720, 1790, 0.74, ahalya(t, 'namaste', look=-6, mouth='sad')) + '</g>')
    s.append(wind(t, clamp((t - tw) / 0.5), 900))
    s.append(ash_bed(720, 1800, 0.8, t, clamp((t - ta) / 0.5)))
    over = tag('हज़ारों साल', 540, 330, popscale(t, th), 60, '#FFD54A')
    over += tag('सिर्फ हवा', 300, 480, popscale(t, tw), 48)
    over += tag('राख में', 780, 480, popscale(t, ta), 48)
    over += tag('सबसे ओझल', 540, 610, popscale(t, to), 52)
    return S.frame('curse', t, ''.join(s), over)


def scene_promise(t):
    a, b = SC['promise']['start'], SC['promise']['end']
    tr, tp, th = when('दशरथ पुत्र राम'), when('पवित्र'), when('हिमालय')
    s = []
    if t < th - 0.4:
        s.append(gautama_ashram(t, 'g_pm', DAWN))
        s.append(put(330, 1790, 0.76, gautama(t, 'raise', look=6)))
        k = clamp((t - tr + 0.2) / 0.6)
        s.append(f'<circle cx="740" cy="1100" r="{260*k:.0f}" fill="url(#halo)" opacity="{k:.2f}"/>')
        s.append(f'<g opacity="{0.55*k:.2f}">' + put(740, 1500, 0.5, rama(t, look=-4)) + '</g>')
        over = tag('दशरथ पुत्र राम', 540, 370, popscale(t, tr) * (1 - clamp((t - tp) / 0.3)), 62, '#FFD54A')
        over += tag('तब पवित्र होगी', 540, 370, popscale(t, tp), 60)
    else:
        s.append(himalaya(t, 'g_hm'))
        u = ease(clamp((t - th + 0.4) / 2.6))
        s.append(put(260 + 400 * u, 1800 - 160 * u, 0.6 - 0.15 * u, gautama(t, 'stand', look=5)))
        over = tag('हिमालय पर तप', 540, 370, popscale(t, th), 64, '#FFD54A')
    return S.frame('promise', t, ''.join(s), over)


def scene_enter(t):
    a, b = SC['enter']['start'], SC['enter']['end']
    tp, tc, td = when('प्रवेश'), when('चमक'), when('धुएँ')
    s = [gautama_ashram(t, 'g_en', wild=1.0)]
    u = clamp((t - a) / (tp - a + 1.0))
    s.append(put(-60 + 260 * ease(u), 1790, 0.6, vishvamitra(t, 'raise', look=5)))
    s.append(put(60 + 260 * ease(u), 1790, 0.62, rama(t, walk=1.0 if u < 1 else 0.0, look=5)))
    s.append(put(-80 + 260 * ease(u), 1810, 0.56, lakshmana(t, walk=1.0 if u < 1 else 0.0, look=5)))
    k = clamp((t - tc + 0.4) / 0.8)
    s.append(smoke(760, 1300, t, k))
    s.append(f'<circle cx="760" cy="1300" r="{180+120*k:.0f}" fill="url(#fireglow)" opacity="{0.9*k:.2f}"/>')
    s.append(f'<g opacity="{0.8*k:.2f}">' + put(760, 1700, 0.62, ahalya(t, 'namaste', look=-4, glow=0.9)) + '</g>')
    over = tag('आश्रम में प्रवेश', 540, 370, popscale(t, tp) * (1 - clamp((t - tc) / 0.3)), 58)
    over += tag('धुएँ में घिरी आग', 540, 370, popscale(t, td), 60, '#FFD54A')
    return S.frame('enter', t, ''.join(s), over)


def scene_free(t):
    a, b = SC['free']['start'], SC['free']['end']
    tc, ts, tf, tg = when('चरण छुए'), when('अतिथि सत्कार'), when('फूल', 'free'), when('गौतम ऋषि', 'free')
    s = [gautama_ashram(t, 'g_fr', SKY)]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".8"/>')
    bow = ease(clamp((t - tc) / 0.6)) * (1 - ease(clamp((t - ts) / 0.6)))
    s.append(f'<g transform="rotate({22*bow:.1f} 300 1790)">' + put(300, 1790, 0.66, rama(t, pose='namaste', look=5)) + '</g>')
    s.append(f'<g transform="rotate({22*bow:.1f} 140 1800)">' + put(140, 1800, 0.6, lakshmana(t, pose='namaste', look=5)) + '</g>')
    s.append(put(620, 1790, 0.72, ahalya(t, 'give' if ts < t < tg else 'namaste', look=-5, glow=0.4)))
    if t > tg - 0.3:
        u = clamp((t - tg + 0.3) / 1.2)
        s.append(put(1200 - 280 * ease(u), 1790, 0.72, gautama(t, 'stand', look=-5, glow=0.3)))
    if t > tf - 0.2:
        s.append(petals(t, seed=6, n=26))
    over = tag('चरण छुए', 540, 370, popscale(t, tc) * (1 - clamp((t - ts) / 0.3)), 62, '#FFD54A')
    over += tag('अतिथि सत्कार', 540, 370, popscale(t, ts) * (1 - clamp((t - tg) / 0.3)), 62)
    over += tag('गौतम और अहल्या फिर मिले', 540, 370, popscale(t, tg), 50, '#FFD54A')
    return S.frame('free', t, ''.join(s), over)


def scene_stone(t):
    a, b = SC['stone']['start'], SC['stone']['end']
    tr, tsh, tsp, tl = when('रामचरितमानस'), when('शिला'), when('चरणों के स्पर्श'), when('रामायण कथा')
    s = [gautama_ashram(t, 'g_st', GREY if t < tsp else SKY, wild=0.6)]
    m = ease(clamp((t - tsp - 0.4) / 1.2))
    s.append(f'<circle cx="680" cy="1350" r="{240+240*m:.0f}" fill="url(#halo)" opacity="{0.3+0.6*m:.2f}"/>')
    s.append(stone_woman(680, 1790, 0.85, 1 - m))
    s.append(f'<g opacity="{m:.2f}">' + put(680, 1790, 0.74, ahalya(t, 'namaste', look=-5, glow=0.5)) + '</g>')
    if t > tsp - 0.6:
        s.append(put(260, 1790, 0.7, rama(t, pose='talk' if t < tsp + 0.5 else 'namaste', look=6)))
    if 0 < m < 1:
        s.append(sparkles(t, seed=7, n=18, area=(420, 940, 1000, 1700)))
    over = tag('?', 540, 370, popscale(t, a + 0.3) * (1 - clamp((t - tr + 0.2) / 0.3)), 90, '#FFD54A')
    over += tag('रामचरितमानस', 300, 340, popscale(t, tr) * (1 - clamp((t - tl + 0.3) / 0.3)), 50)
    over += tag('अध्यात्म रामायण', 780, 340, popscale(t, tr + 1.2) * (1 - clamp((t - tl + 0.3) / 0.3)), 50)
    over += tag('बाद के ग्रंथों में शिला', 540, 490, popscale(t, tsh) * (1 - clamp((t - tl + 0.3) / 0.3)), 52, '#FFD54A')
    kc = clamp((t - tl + 0.2) / 0.5)
    over += source_card('वाल्मीकि रामायण, बालकांड 48 से 49', kc, 330) if kc > 0 else ''
    return S.frame('stone', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'gautama': scene_gautama, 'indra': scene_indra, 'return': scene_return, 'curse': scene_curse,
          'promise': scene_promise, 'enter': scene_enter, 'free': scene_free, 'stone': scene_stone}
