import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, place


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_gn = _load('gnscenes', '/home/claude/ganesha/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_vn = _load('vnscenes', '/home/claude/vinayaka/scenes.py')
_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
ganesha, tusk, shiva, ocean, axe = _gn.ganesha, _sk.tusk, _nk.shiva, _nk.ocean, _sv.axe
parvati, kartikeya, krishna = _vn.parvati, _vn.kartikeya, _dr.krishna

S = Story('/home/claude/ekadanta/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ganesha palette (brand.yaml); the previous video (Kumbhakarna) used rama
SKY = ('#3A1A0A', '#B8502A', '#F2A65A')
GROUND, ACCENT = '#8A3A1A', '#FFD54A'
SNOW = ('#2A1A3A', '#7A4A5A', '#F2A65A')


# ---------------- characters and props (reusable) ----------------
def ganesha2(t, pose='stand', intact=False, **kw):
    """ganesha() with an option to draw both tusks whole (before the break). The left tusk (viewer's right) is the broken one."""
    g = ganesha(t, pose, **kw)
    if intact:
        hy = (-120 if pose == 'meditate' else -170) - 560
        d = f'M52 {hy+40} Q80 {hy+90} 66 {hy+120}'
        g += f'<path d="{d}" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#FFF8E6" stroke-width="13" stroke-linecap="round"/>'
    return g


def parashurama(t, pose='stand', expr='calm', look=0, axe_up=True, swing=0.0):
    """Parashurama: Bhargava warrior-sage, fair skin, saffron dhoti, orange jata, the parashu (axe) Shiva gave him.
    Feet at 0,0; ~ 830 tall. pose 'raise' holds the axe up in the right hand; swing 0..1 brings it forward."""
    g = asura(t, '#E0B088', '#E8913A', pose, headwear='turban', expr=expr, seed=13, look=look)
    if pose == 'raise' and axe_up:
        g += axe(210, -650, -20 + 90 * swing, 1.1)
    elif axe_up and pose == 'stand':
        g = axe(112, -330, 0, 1.0) + g
    return g


def radha(t, **kw): return woman(t, '#F2D3B0', '#E85A8A', '#E2A93B', crown=True, **kw)


def kailash_bg(t, gid, cols=SNOW, door=True):
    s = [sky(*cols, gid), stars(t, 9, 30, 600)]
    s.append('<path d="M-40 1220 L200 820 L340 940 L540 520 L740 940 L880 820 L1120 1220Z" fill="#6A4A6A"/>')
    s.append('<path d="M450 690 L540 520 L630 690 L590 670 L540 630 L490 670Z M150 900 L200 820 L250 900Z M830 900 L880 820 L930 900Z" fill="#F4F0FA"/>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="#E8DCE8"/><path d="M0 1180 Q540 1120 1080 1180" fill="none" stroke="#C8B8D0" stroke-width="10"/>')
    if door:
        s.append(f'<path d="M640 1240 V900 Q780 760 920 900 V1240Z" fill="#3A2A4A" stroke="{O}" stroke-width="8"/>'
                 f'<path d="M670 1240 V910 Q780 800 890 910 V1240Z" fill="#E2A93B" opacity=".25"/>')
    return ''.join(s)


def world_orb(x, y, r, col, k):
    if k <= 0: return ''
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*k:.0f}" fill="{col}" stroke="{O}" stroke-width="5" opacity="{min(1,k):.2f}"/><circle cx="{x-r*0.3:.0f}" cy="{y-r*0.3:.0f}" r="{r*0.25*k:.0f}" fill="#FFF" opacity=".3"/>'


def palm_leaf(x, y, s, k=1.0):
    """A palm-leaf manuscript (for the Mahabharata variant)."""
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s*k:.2f})" opacity="{min(1,k):.2f}"><rect x="-150" y="-40" width="300" height="80" rx="20" fill="#E8D49A" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<path d="M-120 {-18+i*18} H120" stroke="#7A5232" stroke-width="4"/>' for i in range(3)) + '</g>')


def moon_disc(x, y, r, k=1.0):
    if k <= 0: return ''
    return (f'<g opacity="{min(1,k):.2f}"><circle cx="{x}" cy="{y}" r="{r*2:.0f}" fill="url(#halo)"/><circle cx="{x}" cy="{y}" r="{r}" fill="#F4F0E0" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="{x-r*0.3:.0f}" cy="{y-r*0.2:.0f}" r="{r*0.15:.0f}" fill="#D8D0C0"/><circle cx="{x+r*0.3:.0f}" cy="{y+r*0.3:.0f}" r="{r*0.2:.0f}" fill="#D8D0C0"/></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    td, te = when('एक दाँत'), when('एकदंत')
    s = [kailash_bg(t, 'g_hk', door=False)]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".8"/>')
    brk = t > td + 0.8
    s.append(put(540, 1860, 1.0, ganesha2(t, 'stand', intact=not brk, look=0)))
    if t > td + 0.4:
        s.append(axe(800 - 120 * ease(clamp((t - td - 0.4) / 0.4)), 1080, -60 + 200 * clamp((t - td - 0.4) / 0.4), 0.9) if t < td + 1.0 else '')
    if brk:
        u = clamp((t - td - 0.8) / 1.2)
        s.append(tusk(600 + 120 * u, 1170 + 560 * ease(u), 0.9, 60 + 300 * u))
    s.append(sparkles(t, seed=2, n=12, area=(200, 900, 500, 1300)))
    over = tag('एक दाँत किसने तोड़ा?', 540, 380, popscale(t, td) * (1 - clamp((t - te) / 0.3)), 64, '#FFD54A')
    over += tag('एकदंत', 540, 380, popscale(t, te), 86)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tk, tp = when('कार्तवीर्य'), when('परशुराम', 'intro')
    s = [kailash_bg(t, 'g_in')]
    u = clamp((t - tp) / (b - tp - 0.4))
    x = 160 + 320 * ease(u)
    s.append(put(x, 1830, 0.72, parashurama(t, 'stand', look=5)))
    over = source_card('ब्रह्मांड पुराण', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tk + 0.2) / 0.4)), 330)
    over += tag('कार्तवीर्य अर्जुन पर विजय', 540, 360, popscale(t, tk) * (1 - clamp((t - tp) / 0.3)), 52)
    over += tag('परशुराम कैलाश पर', 540, 360, popscale(t, tp), 62, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_door(t):
    a, b = SC['door']['start'], SC['door']['end']
    tv, tg, tr = when('विश्राम'), when('गणेश जी', 'door'), when('रुकिए')
    s = [kailash_bg(t, 'g_dr')]
    if t < tg - 0.2:
        s.append(f'<circle cx="780" cy="1040" r="160" fill="url(#halo)" opacity=".8"/>')
        s.append(f'<g opacity=".85">' + place(745, 1235, 0.24, shiva(t, 'stand', eyes='closed')) + put(830, 1235, 0.2, parvati(t, pose='stand')) + '</g>')
    s.append(put(780, 1860, 0.82, ganesha2(t, 'bless' if t > tr - 0.3 else 'stand', intact=True, look=-6)))
    s.append(put(240, 1830, 0.72, parashurama(t, 'stand', look=5)))
    over = tag('शिव पार्वती विश्राम में', 540, 360, popscale(t, tv) * (1 - clamp((t - tg) / 0.3)), 54)
    over += tag('द्वार पर गणेश जी', 540, 360, popscale(t, tg) * (1 - clamp((t - tr) / 0.3)), 60, '#FFD54A')
    over += tag('थोड़ी देर रुकिए', 540, 360, popscale(t, tr), 62)
    return S.frame('door', t, ''.join(s), over)


def scene_fight(t):
    a, b = SC['fight']['start'], SC['fight']['end']
    tb, th, tk = when('बहस'), when('हाथापाई'), when('कार्तिकेय')
    s = [kailash_bg(t, 'g_ft')]
    push = 0.0 if t < th else 18 * math.sin(t * 9)
    gap = 0 if t < tk else 220 * ease(clamp((t - tk) / 0.8))
    px = 330 + 60 * ease(clamp((t - a) / 1.5)) - gap
    s.append(put(px + push, 1830, 0.74, parashurama(t, 'raise' if t > tb else 'stand', expr='evil' if t > tb else 'calm', look=5, axe_up=t < th)))
    s.append(put(700 - push + gap * 0.6, 1860, 0.8, ganesha2(t, 'curse' if t > th else 'bless', intact=True, mood='angry' if t > th else 'smile', look=-6)))
    if t > tk - 0.2:
        o = clamp((t - tk + 0.2) / 0.5)
        s.append(f'<g opacity="{o:.2f}">' + put(530, 1870 - 60 * (1 - o), 0.7, kartikeya(t, 'raise')) + '</g>')
    if th < t < tk:
        for i in range(5):
            r = random.Random(int(t * 8) + i)
            s.append(f'<path d="M{520+r.uniform(-60,60):.0f} {1250+r.uniform(-120,120):.0f} l30 -50 l10 40 l40 -30" fill="none" stroke="#FFF3C4" stroke-width="8" stroke-linecap="round"/>')
    over = tag('बहस', 540, 360, popscale(t, tb) * (1 - clamp((t - th) / 0.3)), 74)
    over += tag('हाथापाई', 540, 360, popscale(t, th) * (1 - clamp((t - tk) / 0.3)), 74, '#FFD54A')
    over += tag('कार्तिकेय ने रोका', 540, 360, popscale(t, tk), 60)
    return S.frame('fight', t, ''.join(s), over)


def scene_whirl(t):
    a, b = SC['whirl']['start'], SC['whirl']['end']
    tbv, ts, tl, to = when('ब्रह्मवैवर्त'), when('सूँड़'), when('लोक', 'whirl'), when('समुद्र')
    if t < to - 0.3:
        s = [sky('#0E0820', '#2A1A4A', '#5A3A7A', 'g_wh'), stars(t, 11, 150, 1900)]
        for i, (x, y, r, c) in enumerate(((200, 600, 90, '#6FAF6A'), (860, 760, 120, '#9AD8F0'), (300, 1300, 80, '#F2A65A'), (820, 1420, 100, '#D9363E'))):
            s.append(world_orb(x, y, r, c, clamp((t - tl - i * 0.3) / 0.4)))
        ang = (t - ts) * 2.2 if t > ts else 0
        gx, gy = 540, 1180
        s.append(put(gx, 1560, 0.66, ganesha2(t, 'stand', intact=True, look=0)))
        if t > ts:
            px, py = gx + 230 * math.cos(ang), 700 + 160 * math.sin(ang)
            s.append(f'<g transform="translate({px:.0f},{py:.0f}) rotate({math.degrees(ang)*0.5:.0f}) scale(0.36)">' + parashurama(t, 'raise', expr='evil', axe_up=False) + '</g>')
            s.append(f'<path d="M{gx+30} {gy-100} Q{(gx+px)/2:.0f} {(gy+py)/2-200:.0f} {px:.0f} {py:.0f}" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round" opacity=".9"/>'
                     f'<path d="M{gx+30} {gy-100} Q{(gx+px)/2:.0f} {(gy+py)/2-200:.0f} {px:.0f} {py:.0f}" fill="none" stroke="#F2B88A" stroke-width="24" stroke-linecap="round"/>')
    else:
        s = [sky(*SKY, 'g_wo'), ocean(t, 1200)]
        u = clamp((t - to + 0.3) / 1.0)
        s.append(f'<g transform="translate(540,{400+900*ease(u):.0f}) rotate({200*u:.0f}) scale(0.45)">' + parashurama(t, 'raise', expr='evil', axe_up=False) + '</g>')
        if u >= 1:
            for i in range(10):
                ang = i * 0.63; k = clamp((t - to - 0.7) / 0.8)
                s.append(f'<circle cx="{540+180*k*math.cos(ang):.0f}" cy="{1300-140*k*abs(math.sin(ang)):.0f}" r="18" fill="#9AD8F0" opacity="{1-k:.2f}"/>')
    over = source_card('ब्रह्मवैवर्त पुराण', clamp((t - tbv + 0.2) / 0.4) * (1 - clamp((t - ts - 0.4) / 0.4)), 330)
    over += tag('सूँड़ में उठाया', 540, 360, popscale(t, ts + 0.6) * (1 - clamp((t - tl) / 0.3)), 60, '#FFD54A')
    over += tag('कई लोक घुमाए', 540, 360, popscale(t, tl) * (1 - clamp((t - to) / 0.3)), 60)
    over += tag('समुद्र में', 540, 360, popscale(t, to), 70, '#FFD54A')
    return S.frame('whirl', t, ''.join(s), over)


def scene_axe(t):
    a, b = SC['axe']['start'], SC['axe']['end']
    tp, ts = when('परशु', 'axe'), when('शिव जी', 'axe')
    s = [kailash_bg(t, 'g_ax')]
    sw = ease(clamp((t - tp) / 0.6))
    s.append(put(300, 1830, 0.78, parashurama(t, 'raise', expr='evil', look=5, swing=sw if t < tp + 0.6 else 0, axe_up=t < tp + 0.6)))
    if t > tp + 0.6:
        u = clamp((t - tp - 0.6) / (b - tp - 0.8))
        s.append(f'<circle cx="{500+200*u:.0f}" cy="{1180-60*u:.0f}" r="130" fill="url(#sunglow)"/>')
        s.append(axe(500 + 200 * u, 1180 - 60 * u, (t - tp) * 720, 0.9))
    if t > ts:
        s.append(f'<g opacity="{clamp((t-ts)/0.5):.2f}">' + cloud(860, 720, 1.2) + place(860, 860, 0.2, shiva(t, 'stand')) + '</g>')
    s.append(put(860, 1860, 0.78, ganesha2(t, 'stand', intact=True, look=-6)))
    over = tag('परशु', 540, 360, popscale(t, tp) * (1 - clamp((t - ts) / 0.3)), 80, '#FFD54A')
    over += tag('शिव जी का दिया परशु', 540, 360, popscale(t, ts), 56)
    return S.frame('axe', t, ''.join(s), over)


def scene_tusk(t):
    a, b = SC['tusk']['start'], SC['tusk']['end']
    tf, tv, tl = when('पिता का दिया'), when('व्यर्थ'), when('बाएँ दाँत')
    s = [kailash_bg(t, 'g_tk', door=False)]
    s.append('<circle cx="560" cy="1200" r="480" fill="url(#halo)" opacity=".7"/>')
    s.append(put(560, 1880, 1.05, ganesha2(t, 'stand', intact=True, glow=0.25 if t > tf else 0, look=4)))
    # the axe hangs in slow motion, then closes in on the left tusk
    u = ease(clamp((t - tl) / (b - tl - 0.3)))
    ax, ay = 940 - 230 * u, 1020 + 20 * u
    s.append(f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="140" fill="url(#sunglow)"/>' + axe(ax, ay, -70 + 10 * math.sin(t * 2), 1.0))
    if t > tf:
        s.append(cloud(200, 700, 1.0) + place(200, 830, 0.16, shiva(t, 'stand')))
    over = tag('पिता का दिया अस्त्र', 540, 360, popscale(t, tf) * (1 - clamp((t - tl) / 0.3)), 60, '#FFD54A')
    over += tag('बायाँ दाँत', 540, 360, popscale(t, tl), 72)
    return S.frame('tusk', t, ''.join(s), over)


def scene_fall(t):
    a, b = SC['fall']['start'], SC['fall']['end']
    tz, tk = when('ज़मीन'), when('धरती काँप')
    sh = 14 * math.sin(t * 40) * clamp((t - tk) / 0.2) * (1 - clamp((t - tk - 1.6) / 0.5))
    s = [f'<g transform="translate({sh:.1f},{sh*0.5:.1f})">', kailash_bg(t, 'g_fl', door=False)]
    s.append(put(540, 1880, 1.05, ganesha2(t, 'stand', intact=False, look=4)))
    u = ease(clamp((t - a) / 1.2))
    s.append(tusk(620 + 160 * u, 1120 + 680 * u, 1.0, 60 + 240 * u))
    if t > tk:
        for i in range(4):
            v = ((t - tk) * 0.9 + i / 4) % 1
            s.append(f'<ellipse cx="780" cy="1820" rx="{60+400*v:.0f}" ry="{14+70*v:.0f}" fill="none" stroke="#7A4A5A" stroke-width="6" opacity="{0.7*(1-v):.2f}"/>')
    s.append('</g>')
    over = tag('दाँत गिरा', 540, 360, popscale(t, tz) * (1 - clamp((t - tk) / 0.3)), 70, '#FFD54A')
    over += tag('धरती काँप उठी', 540, 360, popscale(t, tk), 62)
    return S.frame('fall', t, ''.join(s), over)


def scene_parvati(t):
    a, b = SC['parvati']['start'], SC['parvati']['end']
    tp, tk = when('देवी पार्वती'), when('कैलाश छोड़ने')
    s = [kailash_bg(t, 'g_pv')]
    s.append(f'<circle cx="420" cy="1260" r="{260+40*math.sin(t*5):.0f}" fill="url(#cursglow)"/>')
    s.append(put(420, 1830, 0.82, parvati(t, pose='curse', mouth='open' if (t - a) % 1.0 < 0.5 else 'smile')))
    s.append(place(160, 1830, 0.5, shiva(t, 'stand')))
    s.append(put(800, 1860, 0.7, ganesha2(t, 'stand', look=-5)))
    s.append(tusk(900, 1840, 0.7, 10))
    over = tag('देवी पार्वती का क्रोध', 540, 360, popscale(t, tp) * (1 - clamp((t - tk) / 0.3)), 56, '#FFD54A')
    over += tag('कैलाश छोड़ दूँगी', 540, 360, popscale(t, tk), 60)
    return S.frame('parvati', t, ''.join(s), over)


def scene_krishna(t):
    a, b = SC['krishna']['start'], SC['krishna']['end']
    tk, ta = when('श्रीकृष्ण'), when('आशीर्वाद')
    s = [kailash_bg(t, 'g_kr')]
    o = clamp((t - tk) / 0.8)
    s.append(f'<circle cx="540" cy="1200" r="{300+200*o:.0f}" fill="url(#halo)" opacity="{0.4+0.5*o:.2f}"/>')
    s.append(f'<g opacity="{o:.2f}">' + put(530, 1830 - 80 * (1 - o), 0.72, krishna(t)) + put(700, 1830 - 80 * (1 - o), 0.7, radha(t, pose='bless')) + '</g>')
    s.append(put(110, 1830, 0.58, parvati(t, pose='bless' if t > tk + 1.5 else 'stand')))
    s.append(put(930, 1860, 0.58, ganesha2(t, 'bless', look=-5)))
    if t < ta:
        s.append(put(320, 1840, 0.56, parashurama(t, 'pray', look=4)))
    else:
        u = ease(clamp((t - ta - 0.8) / 2.5))
        s.append(put(320 - 520 * u, 1840, 0.56, parashurama(t, 'stand', look=-5)))
    s.append(sparkles(t, seed=7, n=16, area=(300, 800, 700, 1500)))
    over = tag('श्रीकृष्ण और राधा जी', 540, 330, popscale(t, tk) * (1 - clamp((t - ta) / 0.3)), 58, '#FFD54A')
    over += tag('आशीर्वाद', 540, 330, popscale(t, ta), 70)
    return S.frame('krishna', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    te, tm, tc, tl = when('एकदंत', 'end'), when('महाभारत'), when('चंद्रमा'), when('पुराण कथा')
    s = [sky(*SKY, 'g_en'), stars(t, 4, 30, 700)]
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>')
    s.append('<circle cx="540" cy="1200" r="560" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1880, 1.05, ganesha2(t, 'bless', glow=0.5, look=0)))
    s.append(palm_leaf(220, 900, 1.0, popscale(t, tm)))
    s.append(moon_disc(860, 820, 90, popscale(t, tc)))
    s.append(sparkles(t, seed=12, n=18, area=(200, 900, 400, 1400)))
    over = tag('एकदंत', 540, 330, popscale(t, te) * (1 - clamp((t - tm + 1.6) / 0.3)), 90, '#FFD54A')
    over += tag('दूसरी कथाएँ', 540, 330, popscale(t, tm - 1.4) * (1 - clamp((t - tl + 0.3) / 0.3)), 60)
    kc = clamp((t - tl + 0.2) / 0.5)
    over += source_card('ब्रह्मांड पुराण, ब्रह्मवैवर्त पुराण', kc, 330) if kc > 0 else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'door': scene_door, 'fight': scene_fight, 'whirl': scene_whirl,
          'axe': scene_axe, 'tusk': scene_tusk, 'fall': scene_fall, 'parvati': scene_parvati, 'krishna': scene_krishna,
          'end': scene_end}
