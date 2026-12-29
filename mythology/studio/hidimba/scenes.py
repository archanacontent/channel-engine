import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, moon


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_kv = _load('kvscenes', '/home/claude/kavach/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_s2 = _load('s2scenes', '/home/claude/savitri2/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_vd = _load('vdscenes', '/home/claude/vishada/scenes.py')
_bh = _load('bhscenes', '/home/claude/bhishma/scenes.py')
_vw = _load('vwscenes', '/home/claude/vishwaroop/scenes.py')
pandava, bhima, PAN_SKIN = _kd.pandava, _kd.bhima, _kd.PAN_SKIN
kunti, ghatotkacha = _kv.kunti, _kv.ghatotkacha
tree, gada, banyan, flames, flag, battlefield, sun_disc = _pr.tree, _mk.gada, _s2.banyan, _vr.flames, _vd.flag, _bh.battlefield, _vw.sun_disc

S = Story('/home/claude/hidimba/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# krishna palette (brand.yaml): Mahabharata topic; the previous video (Kubera's feast) used ganesha
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
NIGHT = ('#070A22', '#0E1438', '#1E3A8A')
DAWN = ('#0E1438', '#4A3A7A', '#E8A07A')
RK_SKIN, RK_CLOTH = '#4A3A5A', '#3A1A1A'
HD_SKIN = '#5A4A6A'


# ---------------- characters and props (reusable) ----------------
def rakshasa(t, pose='evil', expr='evil', look=0, skin=RK_SKIN, cloth=RK_CLOTH, seed=31):
    """A forest rakshasa (Hidimba): dark skin, wild red hair, two horns and tusks. Feet at 0,0; ~ 880 tall."""
    hy = -700
    g = asura(t, skin, cloth, pose, headwear='none', expr=expr, seed=seed, look=look)
    # wild hair over the head band
    hair = ''.join(f'<path d="M{x} {hy-40} L{x+dx} {hy-150-14*math.sin(t*5+x):.0f} L{x+24} {hy-50}Z" fill="#8E1B2A" stroke="{O}" stroke-width="4"/>'
                   for x, dx in ((-80, -30), (-50, -10), (-20, 8), (10, 20), (40, 36), (60, 60)))
    g += hair + f'<path d="M-70 {hy-20} Q-80 {hy-100} 0 {hy-104} Q80 {hy-100} 70 {hy-20} Q0 {hy-56} -70 {hy-20}Z" fill="#8E1B2A" stroke="{O}" stroke-width="5"/>'
    for sx in (-1, 1):
        g += f'<path d="M{44*sx} {hy-70} Q{90*sx} {hy-140} {70*sx} {hy-200} Q{60*sx} {hy-130} {26*sx} {hy-84}Z" fill="#F2EEE6" stroke="{O}" stroke-width="5"/>'
        g += f'<path d="M{18*sx} {hy+40} L{24*sx} {hy+66} L{30*sx} {hy+40}Z" fill="#FFF" stroke="{O}" stroke-width="3"/>'
    return g


def rakshasi(t, pose='stand', look=0, walk=0.0):
    """Hidimba (Hidimbi) in her own rakshasi form: dark skin, wild red hair, small tusks. Feet at 0,0."""
    hy = -712
    g = woman(t, HD_SKIN, '#3A1A2A', '#8E1B2A', pose=pose, look=look, walk=walk, hair='#8E1B2A', seed=5, mouth='open')
    g += ''.join(f'<path d="M{x} {hy-40} L{x+dx} {hy-140-12*math.sin(t*5+x):.0f} L{x+22} {hy-44}Z" fill="#8E1B2A" stroke="{O}" stroke-width="4"/>'
                 for x, dx in ((-70, -30), (-40, -8), (-10, 6), (20, 24), (44, 50)))
    for sx in (-1, 1):
        g += f'<path d="M{10*sx} {hy+44} L{14*sx} {hy+62} L{18*sx} {hy+44}Z" fill="#FFF" stroke="{O}" stroke-width="2"/>'
    return g


def hidimbi_fair(t, pose='stand', look=0, walk=0.0, glow=0.0):
    """Hidimba in the beautiful human form she takes to meet Bhima: green saree, gold border. Feet at 0,0."""
    return woman(t, '#C98F62', '#2E8B57', '#E2A93B', pose=pose, look=look, walk=walk, glow=glow, seed=6)


def sleeper(x, y, s, t, inner, skin, head_y=-700, eye_dx=24):
    """Lays a standing figure on its back (head to the left) and closes its eyes."""
    br = 1 + 0.02 * math.sin(t * 2.2 + x)
    shut = ''.join(f'<ellipse cx="{ex}" cy="{head_y}" rx="14" ry="13" fill="{skin}"/><path d="M{ex-12} {head_y} q12 8 24 0" fill="none" stroke="{O}" stroke-width="5" stroke-linecap="round"/>'
                   for ex in (-eye_dx, eye_dx))
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate(-90) scale({br:.3f} 1)">{inner}{shut}</g>'


def sleeping_family(t, y=1500, s=0.36, o=1.0):
    """Kunti and four Pandavas asleep in a row under the tree."""
    g = f'<g opacity="{o:.2f}">'
    g += sleeper(90, y, s, t, kunti(t), '#E6B88E', -712, 21)
    for j, i in enumerate((0, 2, 3, 4)):
        g += sleeper(90 + (j + 1) * 190, y + 6, s, t, pandava(t, i), PAN_SKIN[i])
    return g + '</g>'


def bhima_gada(t, pose='stand', look=0, gada_ang=-20):
    """Bhima with his mace in the left hand. Feet at 0,0."""
    return gada(-100, -380, 1.0, gada_ang) + bhima(t, pose, look=look)


def night_forest(t, gid, cols=NIGHT, moon_on=True):
    s = [sky(*cols, gid), stars(t, 4, 90, 1000)]
    if moon_on: s.append(moon(820, 420, 70))
    s.append(f'<path d="M0 1150 Q300 1080 600 1130 T1080 1100 V1920 H0Z" fill="#1E4A3A"/>')
    for x, sc in ((60, 1.1), (1010, 1.2), (250, 0.75), (840, 0.8)):
        s.append(tree(x, 1180, sc, t, '#2E5A3A'))
    s.append('<rect x="0" y="1380" width="1080" height="540" fill="#173A2E"/>')
    return ''.join(s)


def lac_house(x, y, s, t, burn=1.0):
    """The house of lac (lakshagriha) on fire."""
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-160" y="-200" width="320" height="200" fill="#B8603A" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-200 -190 L0 -340 L200 -190Z" fill="#8A3A1A" stroke="{O}" stroke-width="6"/><rect x="-40" y="-120" width="80" height="120" fill="#2A1010" stroke="{O}" stroke-width="5"/>'
    if burn > 0: g += f'<g opacity="{burn:.2f}">' + flames(0, -150, 380, t, 7, 300) + '</g>'
    return g + '</g>'


def dust(x, y, t, k=1.0, seed=1):
    if k <= 0: return ''
    r = random.Random(seed); g = ''
    for i in range(10):
        u = (t * 1.3 + i / 10) % 1
        g += f'<circle cx="{x + r.uniform(-260, 260) * u:.0f}" cy="{y - 120 * u:.0f}" r="{20+50*u:.0f}" fill="#C8B8A0" opacity="{0.45*(1-u)*k:.2f}"/>'
    return g


def pot(x, y, s, glow=0.0):
    """Clay water pot (ghata)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if glow: g += f'<circle cy="-60" r="160" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + (f'<path d="M-40 -150 L40 -150 L50 -120 Q130 -80 110 0 Q80 60 0 64 Q-80 60 -110 0 Q-130 -80 -50 -120Z" fill="#B8603A" stroke="{O}" stroke-width="6"/>'
                f'<ellipse cx="0" cy="-150" rx="46" ry="12" fill="#8A3A1A" stroke="{O}" stroke-width="5"/><path d="M-100 -30 Q0 -6 100 -30" fill="none" stroke="#F2C230" stroke-width="8"/></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tg = when('घटोत्कच', 'hook')
    s = [night_forest(t, 'g_hk')]
    s.append(banyan(540, 1400, 0.9, t))
    if t < tg:
        s.append(put(330, 1780, 0.74, bhima_gada(t, 'stand', look=5)))
        u = ease(clamp((t - a - 0.6) / 1.2))
        s.append(put(1100 - 330 * u, 1780, 0.69, rakshasi(t, 'stand', look=-5, walk=1 - u)))
    else:
        k = popscale(t, tg)
        s.append(f'<circle cx="540" cy="1180" r="{420*k:.0f}" fill="url(#halo)" opacity=".6"/>')
        s.append(put(540, 1860, 0.78 * (0.6 + 0.4 * k), ghatotkacha(t, 'raise')))
    over = tag('राक्षसी से विवाह?', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tg) / 0.3)), 70, '#FFD54A')
    over += tag('घटोत्कच नाम क्यों?', 540, 330, popscale(t, tg), 66, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    s = [night_forest(t, 'g_in', SKY)]
    for i in range(5):
        u = clamp((t - a - 0.3 - i * 0.25) / 0.5)
        s.append(f'<g opacity="{u:.2f}">' + put(140 + i * 200, 1840 - 30 * (1 - ease(u)), 0.42, pandava(t, i, look=0)) + '</g>')
    over = source_card('महाभारत, आदि पर्व', clamp((t - a - 0.3) / 0.4), 560)
    over += tag('हिडिम्ब वध पर्व', 540, 330, popscale(t, when('हिडिम्ब वध')), 60)
    return S.frame('intro', t, ''.join(s), over)


def scene_forest(t):
    a, b = SC['forest']['start'], SC['forest']['end']
    tv, ts = when('वन', 'forest'), when('सो', 'forest')
    if t < ts:
        s = [night_forest(t, 'g_fr', DAWN, moon_on=False)]
        s.append(lac_house(860, 1240, 0.8, t, 1 - clamp((t - tv) / 1.0) * 0.6))
        u = clamp((t - a) / (ts - a))
        s.append(put(-80 + 520 * u, 1780, 0.42, kunti(t)))
        for i in range(5):
            s.append(put(-260 + 520 * u - i * 120, 1860 - 10 * abs(math.sin(t * 6 + i)), 0.42, pandava(t, i)))
    else:
        s = [night_forest(t, 'g_fr2')]
        s.append(banyan(540, 1440, 0.95, t))
        s.append(sleeping_family(t, 1420, 0.34))
        s.append(put(930, 1800, 0.67, bhima_gada(t, 'stand', look=-4)))
        r = random.Random(3)
        for i in range(8):
            uu = ((t - ts) * 0.3 + i / 8) % 1
            s.append(f'<text x="{150+i*90}" y="{1400-180*uu:.0f}" font-family="{FONT}" font-size="40" fill="#CFE0FF" opacity="{0.6*(1-uu):.2f}">z</text>')
    over = tag('लाक्षागृह से बचकर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ts) / 0.3)), 62)
    over += tag('भीम का पहरा', 540, 330, popscale(t, when('पहरा')), 70, '#FFD54A')
    return S.frame('forest', t, ''.join(s), over)


def scene_hidimba(t):
    a, b = SC['hidimba']['start'], SC['hidimba']['end']
    tg, tb = when('गंध'), when('हिडिम्बा', 'hidimba')
    s = [night_forest(t, 'g_hd')]
    s.append(banyan(300, 1440, 0.85, t))
    sn = 4 * math.sin(t * 7) if t > tg else 0
    s.append(f'<g transform="rotate({sn:.1f} 360 1780)">' + put(360, 1780, 0.83, rakshasa(t, 'evil' if t > tg else 'stand', look=5)) + '</g>')
    if t > tg:
        for i in range(3):
            u = ((t - tg) * 0.8 + i / 3) % 1
            s.append(f'<path d="M{1000-500*u:.0f} {1100+30*math.sin(u*9)} q-40 -30 -80 0 q-40 30 -80 0" fill="none" stroke="#CFE0D0" stroke-width="8" stroke-linecap="round" opacity="{(1-u)*0.8:.2f}"/>')
    if t > tb:
        u = ease(clamp((t - tb) / 1.2))
        s.append(put(700 + 260 * u, 1790, 0.67, rakshasi(t, 'stand', look=4, walk=1.0)))
    over = tag('राक्षस हिडिम्ब', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 70)
    over += tag('बहन हिडिम्बा को भेजा', 540, 330, popscale(t, tb), 58, '#FFD54A')
    return S.frame('hidimba', t, ''.join(s), over)


def scene_love(t):
    a, b = SC['love']['start'], SC['love']['end']
    tp, tf = when('पति', 'love'), when('सुंदर स्त्री')
    s = [night_forest(t, 'g_lv')]
    s.append(put(320, 1780, 0.78, bhima_gada(t, 'stand', look=5)))
    if t < tf:
        s.append(put(780, 1790, 0.74, rakshasi(t, 'stand', look=-5)))
        if t > tp:
            for i in range(5):
                u = ((t - tp) * 0.7 + i / 5) % 1
                x, y = 780 + 60 * math.sin(i * 2 + t), 1300 - 300 * u
                s.append(f'<path d="M{x} {y} c-20 -30 -60 0 0 40 c60 -40 20 -70 0 -40z" fill="#E84A6A" opacity="{1-u:.2f}"/>')
    else:
        k = clamp((t - tf) / 0.8)
        s.append(f'<g opacity="{1-k:.2f}">' + put(780, 1790, 0.74, rakshasi(t, 'stand', look=-5)) + '</g>')
        s.append(f'<g opacity="{k:.2f}">' + put(780, 1790, 0.74, hidimbi_fair(t, 'namaste', look=-5, glow=0.4 * k)) + '</g>')
        r = random.Random(2)
        for i in range(14):
            uu = ((t - tf) * 0.6 + i / 14) % 1
            s.append(f'<circle cx="{r.uniform(620,940):.0f}" cy="{1700-800*uu:.0f}" r="7" fill="#FFF4C2" opacity="{(1-uu)*k:.2f}"/>')
    over = tag('मन ही मन पति माना', 540, 330, popscale(t, tp) * (1 - clamp((t - tf) / 0.3)), 58, '#FFD54A')
    over += tag('सुंदर स्त्री का रूप', 540, 330, popscale(t, tf), 60)
    return S.frame('love', t, ''.join(s), over)


def scene_warn(t):
    a, b = SC['warn']['start'], SC['warn']['end']
    tk = when('आकाश मार्ग')
    s = [night_forest(t, 'g_wn')]
    s.append(sleeping_family(t, 1420, 0.3, 0.9))
    s.append(put(300, 1800, 0.74, bhima_gada(t, 'stand', look=5)))
    s.append(put(760, 1800, 0.72, hidimbi_fair(t, 'ask' if t < tk else 'surrender', look=-5)))
    if t < tk:
        s.append(f'<g opacity="{0.8*popscale(t, a+0.4):.2f}">' + put(860, 1000, 0.3, rakshasa(t, 'evil')) + '</g>')
    else:
        u = ease(clamp((t - tk) / 2.0))
        for i in range(3):
            s.append(f'<path d="M{200+i*260} 900 q130 {-200-40*i} 260 0" fill="none" stroke="#FFE7B0" stroke-width="6" stroke-dasharray="18 14" stroke-dashoffset="{-60*t:.0f}" opacity="{u:.2f}"/>')
    over = tag('भाई का सच', 540, 330, popscale(t, when('सच', 'warn')) * (1 - clamp((t - tk) / 0.3)), 70)
    over += tag('आकाश मार्ग से दूर', 540, 330, popscale(t, tk), 60, '#FFD54A')
    return S.frame('warn', t, ''.join(s), over)


def scene_refuse(t):
    a, b = SC['refuse']['start'], SC['refuse']['end']
    tr = when('कोई राक्षस')
    s = [night_forest(t, 'g_rf')]
    s.append(banyan(540, 1440, 0.9, t))
    s.append(sleeping_family(t, 1420, 0.32))
    sh = 10 * math.sin(t * 8) * (1 - clamp((t - a - 1.0) / 0.4))
    s.append(f'<g transform="translate({sh:.0f} 0)">' + put(300, 1800, 0.78, bhima_gada(t, 'raise' if t > tr else 'stand', look=5, gada_ang=-20)) + '</g>')
    s.append(put(820, 1800, 0.67, hidimbi_fair(t, 'namaste', look=-5)))
    if t > tr:
        k = popscale(t, tr)
        s.append(f'<circle cx="300" cy="1300" r="{320*k:.0f}" fill="url(#halo)" opacity=".5"/>')
    over = tag('भीम ने मना किया', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tr) / 0.3)), 64)
    over += tag('कोई राक्षस कुछ नहीं बिगाड़ सकता', 540, 330, popscale(t, tr), 48, '#FFD54A')
    return S.frame('refuse', t, ''.join(s), over)


def scene_fight(t):
    a, b = SC['fight']['start'], SC['fight']['end']
    td = when('दूर', 'fight')
    s = [night_forest(t, 'g_fg')]
    if t < td:
        u = ease(clamp((t - a) / 1.2))
        s.append(put(1150 - 380 * u, 1800, 0.9, rakshasa(t, 'evil', look=-5)))
        s.append(put(300, 1800, 0.78, bhima_gada(t, 'stand', look=5)))
        s.append(dust(800, 1840, t, u))
    else:
        ph = (t - td) * 2.4
        dx = 120 * math.sin(ph)
        rot = 10 * math.sin(ph * 1.7)
        s.append(f'<g transform="rotate({rot:.1f} 540 1800)">' + put(380 + dx, 1800, 0.83, bhima_gada(t, 'raise', look=5, gada_ang=-60 + 50 * math.sin(t * 6))) +
                 put(700 + dx, 1800, 0.9, rakshasa(t, 'evil', look=-5)) + '</g>')
        s.append(dust(540, 1860, t, 1.0, 5))
        for i in range(2):
            fall = clamp((t - td - 1.0 - i * 1.5) / 0.8)
            if fall > 0: s.append(f'<g transform="rotate({-70*ease(fall)*(1 if i else -1):.0f} {150+780*i} 1380)">' + tree(150 + 780 * i, 1380, 0.6, t, '#2E5A3A') + '</g>')
    over = tag('क्रोधित हिडिम्ब', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - td) / 0.3)), 68)
    over += tag('भयंकर युद्ध', 540, 330, popscale(t, when('युद्ध', 'fight')), 72, '#FFD54A')
    return S.frame('fight', t, ''.join(s), over)


def scene_kill(t):
    a, b = SC['kill']['start'], SC['kill']['end']
    tv = when('वध', 'kill')
    s = [night_forest(t, 'g_kl', DAWN, moon_on=False)]
    if t < tv:
        for j, i in enumerate((0, 2, 3, 4)):
            u = ease(clamp((t - a - j * 0.2) / 0.6))
            s.append(put(110 + j * 150, 1800, 0.42, pandava(t, i, 'raise' if i == 2 and t > when('अर्जुन') else 'stand', look=5)) if u > 0 else '')
        s.append(put(110 + 4 * 150, 1800, 0.42, kunti(t)))
        ph = t * 3
        s.append(put(840 + 30 * math.sin(ph), 1800, 0.63, bhima_gada(t, 'raise', look=-5, gada_ang=-60 + 40 * math.sin(t * 6))))
        s.append(dust(860, 1860, t, 0.8, 7))
    else:
        u = ease(clamp((t - tv) / 0.7))
        s.append(f'<g transform="rotate({85*u:.0f} 760 1800)">' + put(760, 1800, 0.9, rakshasa(t, 'stand', expr='calm')) + '</g>')
        s.append(put(330, 1800, 0.81, bhima_gada(t, 'raise' if t < tv + 0.6 else 'stand', look=5, gada_ang=-100 + 80 * u)))
        if t < tv + 0.5:
            s.append(f'<circle cx="720" cy="1200" r="{260*clamp((t-tv)/0.3):.0f}" fill="#FFF4C2" opacity="{0.6*(1-clamp((t-tv)/0.5)):.2f}"/>')
    over = tag('अर्जुन: देर मत करो', 540, 330, popscale(t, when('अर्जुन')) * (1 - clamp((t - tv) / 0.3)), 58)
    over += tag('हिडिम्ब का वध', 540, 330, popscale(t, tv), 70, '#FFD54A')
    return S.frame('kill', t, ''.join(s), over)


def scene_plea(t):
    a, b = SC['plea']['start'], SC['plea']['end']
    ty, tv = when('युधिष्ठिर', 'plea'), when('विनती')
    s = [night_forest(t, 'g_pl', SKY, moon_on=False), sun_disc(900, 520, 70, t, 0.8)]
    s.append(put(200, 1800, 0.63, kunti(t)))
    s.append(put(380, 1800, 0.67, pandava(t, 0, 'raise' if ty < t < tv else 'stand', look=5)))
    s.append(put(560, 1800, 0.72, bhima_gada(t, 'raise' if t < ty else 'stand', look=5)))
    u = ease(clamp((t - a) / 1.4))
    bow = clamp((t - tv) / 0.6)
    s.append(f'<g transform="rotate({-10*bow:.1f} 860 1800)">' + put(1080 - 220 * u, 1800, 0.67, hidimbi_fair(t, 'namaste' if t > tv else 'stand', look=-5, walk=1 - u)) + '</g>')
    over = tag('जाओ!', 540, 330, popscale(t, a + 0.8) * (1 - clamp((t - ty) / 0.3)), 76)
    over += tag('स्त्री का वध नहीं', 540, 330, popscale(t, ty) * (1 - clamp((t - tv) / 0.3)), 64, '#FFD54A')
    over += tag('हाथ जोड़कर विनती', 540, 330, popscale(t, tv), 60)
    return S.frame('plea', t, ''.join(s), over)


def scene_condition(t):
    a, b = SC['condition']['start'], SC['condition']['end']
    td, tr, tp = when('दिन', 'condition'), when('रात', 'condition'), when('पुत्र', 'condition')
    night = clamp((t - tr) / 1.0) * (1 - clamp((t - tp) / 0.6))
    s = [sky(*SKY, 'g_cd')]
    s.append(f'<rect width="1080" height="1920" fill="#070A22" opacity="{0.75*night:.2f}"/>')
    s.append(sun_disc(840, 520, 80, t, 1 - night) + f'<g opacity="{night:.2f}">' + moon(240, 480, 70) + stars(t, 6, 60, 900) + '</g>')
    s.append(f'<path d="M0 1150 Q300 1080 600 1130 T1080 1100 V1920 H0Z" fill="{GROUND}"/>')
    s.append(tree(80, 1180, 1.0, t) + tree(1000, 1180, 1.1, t))
    if t < td:
        s.append(put(540, 1800, 0.72, pandava(t, 0, 'raise', look=0)))
    else:
        u = clamp((t - td) / max(0.1, tr - td))
        back = clamp((t - tr) / 1.2)
        bx = 300 + 300 * ease(u) - 300 * ease(back)
        s.append(put(170, 1800, 0.56, pandava(t, 0, 'stand', look=5)))
        s.append(put(bx + 220, 1800, 0.63, bhima_gada(t, 'stand', look=-4)))
        s.append(put(bx + 440, 1800, 0.63, hidimbi_fair(t, 'stand', look=-4)))
    over = tag('एक शर्त', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - td) / 0.3)), 76, '#FFD54A')
    over += tag('दिन में साथ', 540, 330, popscale(t, td) * (1 - clamp((t - tr) / 0.3)), 70)
    over += tag('हर रात वापस', 540, 330, popscale(t, tr) * (1 - clamp((t - tp) / 0.3)), 70)
    over += tag('पुत्र होने तक', 540, 330, popscale(t, tp), 70, '#FFD54A')
    return S.frame('condition', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    ty, ts, tn = when('युवा', 'birth'), when('सिर', 'birth'), when('घटोत्कच', 'birth')
    s = [night_forest(t, 'g_br', SKY, moon_on=False)]
    s.append(put(220, 1800, 0.67, hidimbi_fair(t, 'hold', look=5)))
    s.append(put(900, 1800, 0.67, bhima_gada(t, 'stand', look=-5)))
    g = ease(clamp((t - ty) / 1.0))
    sc = 0.34 + 0.46 * g
    s.append(f'<circle cx="560" cy="{1800-420*sc:.0f}" r="{240+200*g:.0f}" fill="url(#halo)" opacity=".5"/>')
    s.append(put(560, 1860, sc, ghatotkacha(t, 'raise' if t > tn else 'stand')))
    if t > ts:
        k = popscale(t, ts)
        s.append(pot(800, 900, 0.9 * k, glow=0.5))
        s.append(f'<path d="M700 880 Q640 860 {560+60} {1800-700*sc+20:.0f}" fill="none" stroke="#FFE7B0" stroke-width="6" stroke-dasharray="14 10" opacity="{k:.2f}"/>')
    over = tag('उसी घड़ी युवा', 540, 330, popscale(t, ty) * (1 - clamp((t - ts) / 0.3)), 66)
    over += tag('घट = घड़ा', 540, 330, popscale(t, ts) * (1 - clamp((t - tn) / 0.3)), 72, '#FFD54A')
    over += tag('घटोत्कच', 540, 330, popscale(t, tn), 84, '#FFD54A')
    return S.frame('birth', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tk, tl = when('कुरुक्षेत्र', 'end'), when('प्रेम', 'end')
    if t < tk:
        s = [night_forest(t, 'g_en', SKY, moon_on=False)]
        s.append(put(330, 1800, 0.72, bhima_gada(t, 'stand', look=5)))
        s.append(put(760, 1800, 0.83, ghatotkacha(t, 'pray', look=-5)))
    elif t < tl:
        s = [battlefield(t, 'g_en2')]
        for i, x in enumerate((140, 940)): s.append(flag(x, 1360, 300, t, '#C8362E'))
        s.append(put(540, 1800, 0.96, ghatotkacha(t, 'raise')))
        s.append(dust(540, 1860, t, 0.8, 9))
    else:
        s = [night_forest(t, 'g_en3', SKY, moon_on=False), sun_disc(540, 560, 80, t, 1.0)]
        s.append(put(220, 1800, 0.63, pandava(t, 0, 'raise', look=5)))
        s.append(put(540, 1800, 0.69, bhima_gada(t, 'stand')))
        s.append(put(860, 1800, 0.65, hidimbi_fair(t, 'namaste', look=-5)))
        for i, (w, x) in enumerate((('प्रेम', 220), ('विनती', 540), ('अनुमति', 860))):
            k = popscale(t, when(w, 'end'))
            if k > 0:
                s.append(f'<g transform="translate({x} 820) scale({k:.2f})"><rect x="-140" y="-56" width="280" height="104" rx="32" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
                         f'<text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#FFE7B0">{w}</text></g>')
    over = tag('मैं आऊँगा', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tk) / 0.3)), 72, '#FFD54A')
    over += tag('कुरुक्षेत्र में पांडवों की ओर', 540, 330, popscale(t, tk) * (1 - clamp((t - tl) / 0.3)), 52)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'forest': scene_forest, 'hidimba': scene_hidimba, 'love': scene_love,
          'warn': scene_warn, 'refuse': scene_refuse, 'fight': scene_fight, 'kill': scene_kill, 'plea': scene_plea,
          'condition': scene_condition, 'birth': scene_birth, 'end': scene_end}
