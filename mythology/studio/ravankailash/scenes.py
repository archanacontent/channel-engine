import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, place, shiva_stand, shiva_meditate


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hc = _load('hchars', '/home/claude/hanuman/chars.py')
_pa = _load('pascenes', '/home/claude/panchami/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_sr = _load('srscenes', '/home/claude/shivaratri/scenes.py')
_up = _load('upscenes', '/home/claude/utpanna/scenes.py')
monkey = _hc.monkey
ravana, parvati, vimana, sword = _pa.ravana, _mk.parvati, _sr.vimana, _up.sword

S = Story('/home/claude/ravankailash/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# shiva palette (brand.yaml); the previous video (Ekadanta) used ganesha
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
DUSK = ('#141238', '#4A3A8A', '#C88A8A')


# ---------------- characters and props (reusable) ----------------
def ravana10(t, pose='evil', look=0):
    """Ravana with his ten heads: the main head plus four smaller heads on each side. Feet at 0,0."""
    g = ''
    for side in (-1, 1):
        for i in range(4, 0, -1):
            hx, hy, r = side * (70 + i * 46), -690 + i * 6, 46 - i * 3
            g += (f'<ellipse cx="{hx}" cy="{hy}" rx="{r}" ry="{r+6}" fill="#4E3E5E" stroke="{O}" stroke-width="4"/>'
                  f'<path d="M{hx-r*0.8:.0f} {hy-r*0.55:.0f} L{hx:.0f} {hy-r*1.5:.0f} L{hx+r*0.8:.0f} {hy-r*0.55:.0f}Z" fill="#E2A93B" stroke="{O}" stroke-width="3"/>'
                  f'<circle cx="{hx-12}" cy="{hy-2}" r="5" fill="{O}"/><circle cx="{hx+12}" cy="{hy-2}" r="5" fill="{O}"/>'
                  f'<path d="M{hx-14} {hy+18} q14 -8 28 0" fill="none" stroke="{O}" stroke-width="4"/>')
    return g + ravana(t, pose, look)


def kubera(t, pose='stand', look=0):
    """Kubera, lord of wealth: golden skin, plump, yellow dhoti, crown. Feet at 0,0."""
    g = asura(t, '#E8B87A', '#E2A93B', pose, headwear='crown', expr='calm', seed=11, look=look)
    return g + '<ellipse cx="0" cy="-430" rx="96" ry="64" fill="#E8B87A" stroke="#2B1B3A" stroke-width="5"/><rect x="-92" y="-420" width="184" height="22" rx="9" fill="#E2A93B" stroke="#2B1B3A" stroke-width="5"/>'


def nandishvara(t, pose='stand', look=0, mouth='smile', shake=0.0):
    """Nandishvara as Valmiki describes him: a short gana, dark tawny, with a monkey-like face. Feet at 0,0."""
    return monkey(t, '#6A4A3A', '#C89A6A', '#E8913A', pose=pose, look=look, seed=5, mouth=mouth, shake=shake)


def shiva_on(x, y, s, t, sit=True):
    return place(x, y, s, shiva_meditate(t, eyes='open') if sit else shiva_stand(t))


def peak(x, y, s, tilt=0.0, glow=0.0):
    """Kailash as a lone snow peak (base centre at x,y), for lifting and pressing scenes."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({tilt:.1f}) scale({s:.2f})">'
    if glow: g += f'<ellipse cx="0" cy="-260" rx="520" ry="360" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += (f'<path d="M-420 0 L-180 -330 L-90 -250 L0 -560 L110 -300 L200 -380 L420 0Z" fill="#7A6A9A" stroke="{O}" stroke-width="7"/>'
          f'<path d="M-90 -410 L0 -560 L86 -360 L40 -390 L0 -340 L-40 -390Z M-230 -260 L-180 -330 L-130 -280Z M160 -320 L200 -380 L250 -310Z" fill="#F4F0FA"/>'
          f'<path d="M-420 0 Q0 40 420 0 L400 30 Q0 70 -400 30Z" fill="#5A4A6A" stroke="{O}" stroke-width="5"/>')
    return g + '</g>'


def big_toe(x, y, s, k=1.0):
    """Shiva's blue foot coming down from above, toe first."""
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{min(1,k):.2f}"><circle cx="0" cy="-40" r="200" fill="url(#halo)"/>'
            f'<path d="M-70 -420 L-60 -80 Q-90 -20 -40 10 L70 10 Q110 -10 90 -60 L70 -420Z" fill="#8DB6E3" stroke="{O}" stroke-width="7"/>'
            f'<ellipse cx="-30" cy="6" rx="30" ry="22" fill="#8DB6E3" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-60 -200 Q0 -190 70 -200" stroke="#E2A93B" stroke-width="16" fill="none"/></g>')


def shake_lines(x, y, t, k=1.0, w=300):
    if k <= 0: return ''
    r = random.Random(int(t * 15)); g = ''
    for i in range(6):
        sx = x + (i - 2.5) * w / 3
        g += f'<path d="M{sx:.0f} {y+r.uniform(-20,20):.0f} q-20 -30 0 -60 q20 -30 0 -60" fill="none" stroke="#FFE7B0" stroke-width="6" opacity="{0.8*k:.2f}" stroke-linecap="round"/>'
    return g


def note(x, y, s, o=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{o:.2f}"><ellipse cx="-14" cy="0" rx="22" ry="16" fill="#FFE7B0" stroke="{O}" stroke-width="4"/>'
            f'<path d="M6 0 V-90 Q30 -70 44 -40" fill="none" stroke="#FFE7B0" stroke-width="9" stroke-linecap="round"/></g>')


def alaka(t, gid, cols=DUSK):
    """Kubera's golden city Alaka on the hills."""
    s = [sky(*cols, gid), stars(t, 4, 40, 700)]
    for x, h in ((140, 420), (300, 560), (480, 460), (680, 600), (860, 480), (1000, 380)):
        s.append(f'<path d="M{x-60} 1200 V{1200-h} Q{x} {1120-h} {x+60} {1200-h} V1200Z" fill="#E2B04A" stroke="{O}" stroke-width="4" opacity=".9"/>'
                 f'<circle cx="{x}" cy="{1150-h}" r="12" fill="#FFF2C0"/>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="#5A4A6A"/>')
    return ''.join(s)


def mountain_bg(t, gid, cols=SKY, snow=True):
    s = [sky(*cols, gid), stars(t, 6, 70, 800)]
    s.append('<path d="M-60 1250 L260 820 L420 960 L620 640 L860 930 L1140 1250Z" fill="#4A3E6E" stroke="#2B1B3A" stroke-width="5"/>')
    if snow: s.append('<path d="M620 640 L560 760 L610 740 L650 800 L690 730Z M260 820 L210 910 L260 890 L300 920Z" fill="#E8E4F4"/>')
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="{GROUND}"/>')
    return ''.join(s)


def sky_only(t, gid, cols=SKY):
    s = [sky(*cols, gid), stars(t, 8, 90, 1900)]
    for x, y, sc in ((180, 1500, 1.4), (820, 1600, 1.6), (520, 1760, 1.2), (160, 600, 0.8), (900, 520, 0.9)):
        s.append(cloud(x + 30 * math.sin(t * 0.4 + x), y, sc, '#B8A8D8', 0.55))
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tk, tb = when('कैलाश', 'hook'), when('शिव का भक्त', 'hook')
    s = [sky_only(t, 'g_hk')]
    lift = ease(clamp((t - tk) / 1.2))
    wob = 3 * math.sin(t * 7) * lift
    s.append(peak(540, 1250 - 120 * lift, 1.15, wob))
    s.append(shake_lines(540, 1300 - 120 * lift, t, lift, 700))
    s.append(put(540, 1900 - 120 * lift, 0.82, ravana10(t, 'evil', look=0)))
    over = tag('रावण ने कैलाश उठाया', 540, 330, popscale(t, tk) * (1 - clamp((t - tb) / 0.3)), 60, '#FFD54A')
    over += tag('फिर शिव भक्त कैसे बना?', 540, 330, popscale(t, tb), 58)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    s = [mountain_bg(t, 'g_in')]
    s.append('<circle cx="620" cy="760" r="300" fill="url(#halo)" opacity=".5"/>')
    s.append(shiva_on(620, 1180, 0.42, t))
    s.append(sparkles(t, seed=2, n=14, area=(300, 960, 500, 1100)))
    over = source_card('वाल्मीकि रामायण, उत्तरकांड 16', clamp((t - a - 0.2) / 0.4), 330)
    return S.frame('intro', t, ''.join(s), over)


def scene_kubera(t):
    a, b = SC['kubera']['start'], SC['kubera']['end']
    tk, tp = when('कुबेर'), when('पुष्पक विमान', 'kubera')
    s = [alaka(t, 'g_kb')]
    fall = ease(clamp((t - tk - 0.6) / 0.8))
    s.append(f'<g transform="rotate({-12*fall:.1f} 260 1820)">' + put(260, 1820, 0.68, kubera(t, 'stand' if fall < 0.5 else 'pray', look=5)) + '</g>')
    s.append(put(780, 1820, 0.82, ravana10(t, 'evil' if t < tp else 'raise', look=-5)))
    if t > tp - 0.3:
        u = ease(clamp((t - tp + 0.3) / 1.4))
        s.append(vimana(700 - 60 * u, 1100 - 260 * u, 0.7 + 0.2 * u, t, glow=0.7))
    over = tag('कुबेर पर जीत', 540, 330, popscale(t, tk) * (1 - clamp((t - tp) / 0.3)), 64)
    over += tag('पुष्पक विमान', 540, 330, popscale(t, tp), 70, '#FFD54A')
    return S.frame('kubera', t, ''.join(s), over)


def scene_stop(t):
    a, b = SC['stop']['start'], SC['stop']['end']
    tp, tr = when('पुष्पक विमान', 'stop'), when('रुक गया')
    s = [mountain_bg(t, 'g_st')]
    u = clamp((t - a) / max(0.1, tr - a))
    x = -200 + 760 * ease(u) if t < tr else 560 + 8 * math.sin(t * 30) * (1 - clamp((t - tr) / 1.2))
    y = 760 - 60 * ease(u)
    s.append(f'<g transform="translate({x:.0f},{y:.0f}) scale(0.62)">' + vimana(0, 0, 1.0, t, glow=0.5) + put(0, -10, 0.42, ravana10(t, 'stand' if t < tr else 'evil')) + '</g>')
    if t > tr:
        s.append(f'<text x="{x+260:.0f}" y="{y-120:.0f}" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFD54A" stroke="{O}" stroke-width="6" paint-order="stroke" opacity="{popscale(t,tr):.2f}">!</text>')
    over = tag('पुष्पक रुक गया', 540, 330, popscale(t, tr), 66, '#FFD54A')
    return S.frame('stop', t, ''.join(s), over)


def scene_nandi(t):
    a, b = SC['nandi']['start'], SC['nandi']['end']
    tn, ts = when('नंदीश्वर'), when('भगवान शिव', 'nandi')
    s = [mountain_bg(t, 'g_nd')]
    if t > ts - 0.2:
        k = clamp((t - ts + 0.2) / 0.6)
        s.append(f'<g opacity="{k:.2f}"><circle cx="760" cy="840" r="220" fill="url(#halo)"/>' + shiva_on(760, 1150, 0.36, t) + '</g>')
    s.append(put(780, 1880, 0.8, ravana10(t, 'stand', look=-6)))
    if t > tn - 0.3:
        u = ease(clamp((t - tn + 0.3) / 0.8))
        gest = 'raise' if (t - tn) % 2.0 < 1.0 else 'stand'
        s.append(put(-100 + 400 * u, 1800, 0.56, nandishvara(t, gest, look=6)))
    over = tag('नंदीश्वर', 540, 330, popscale(t, tn) * (1 - clamp((t - ts) / 0.3)), 70, '#FFD54A')
    over += tag('लौट जाओ', 540, 330, popscale(t, ts), 70)
    return S.frame('nandi', t, ''.join(s), over)


def scene_mock(t):
    a, b = SC['mock']['start'], SC['mock']['end']
    tv, tm = when('वानर जैसे'), when('मज़ाक')
    s = [mountain_bg(t, 'g_mk')]
    laugh = abs(math.sin(t * 9)) if t > tm else 0
    s.append(f'<g transform="translate(0 {-16*laugh:.0f})">' + put(760, 1880, 0.8, ravana10(t, 'evil', look=-6)) + '</g>')
    s.append(put(300, 1800, 0.56, nandishvara(t, 'stand', look=6, mouth='sad')))
    if t > tm:
        for i in range(3):
            u = ((t - tm) * 0.7 + i / 3) % 1
            s.append(f'<text x="{620+90*i}" y="{1000-220*u:.0f}" font-family="{FONT}" font-weight="700" font-size="70" fill="#FFE7B0" stroke="{O}" stroke-width="5" paint-order="stroke" opacity="{1-u:.2f}">हा</text>')
    over = tag('वानर जैसा मुख?', 540, 330, popscale(t, tv) * (1 - clamp((t - tm) / 0.3)), 62)
    over += tag('रावण का मज़ाक', 540, 330, popscale(t, tm), 64, '#FFD54A')
    return S.frame('mock', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    tv, tk = when('वानर', 'curse'), when('कुल का नाश')
    s = [mountain_bg(t, 'g_cs', ('#2A0E2A', '#5A1A3A', '#8A3A4A'))]
    s.append(f'<circle cx="320" cy="1500" r="{260+30*math.sin(t*6):.0f}" fill="url(#cursglow)"/>')
    s.append(put(320, 1800, 0.62, nandishvara(t, 'raise', look=6, shake=0.4)))
    s.append(put(800, 1880, 0.78, ravana10(t, 'stand', look=-6)))
    if t > tv:
        for i in range(5):
            k = clamp((t - tv - i * 0.25) / 0.4)
            s.append(f'<g opacity="{k:.2f}">' + put(140 + i * 200, 900 + 30 * math.sin(t * 3 + i), 0.24, monkey(t, '#D9772B', '#F3C58F', '#E9B23A', 'raise', seed=i)) + '</g>')
    over = tag('नंदी का श्राप', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - tv) / 0.3)), 64)
    over += tag('वानर करेंगे कुल का नाश', 540, 330, popscale(t, tv), 54, '#FFD54A')
    return S.frame('curse', t, ''.join(s), over)


def scene_lift(t):
    a, b = SC['lift']['start'], SC['lift']['end']
    tu, tb, tk = when('पर्वत को ही'), when('भुजाएँ', 'lift'), when('कैलाश', 'lift')
    s = [sky_only(t, 'g_lf')]
    lift = ease(clamp((t - tb) / 1.5))
    wob = 4 * math.sin(t * 8) * clamp((t - tk) / 0.4)
    s.append(peak(540, 1300 - 140 * lift, 1.1, wob))
    s.append(shake_lines(540, 1300 - 140 * lift, t, clamp((t - tk) / 0.4), 700))
    s.append(put(540, 1920 - 140 * lift, 0.84, ravana10(t, 'evil' if t > tb else 'raise', look=0)))
    if t > tk:
        o = clamp((t - tk) / 0.5)
        base = 1300 - 140 * lift
        s.append(f'<g opacity="{o:.2f}" transform="rotate({wob:.1f} 540 {base:.0f})">' + shiva_on(345, base - 300, 0.24, t) + put(760, base - 410, 0.18, parvati(t, look=-4)) + '</g>')
    over = tag('पर्वत उखाड़ दूँगा', 540, 330, popscale(t, tu) * (1 - clamp((t - tk) / 0.3)), 62, '#FFD54A')
    over += tag('कैलाश हिलने लगा', 540, 330, popscale(t, tk), 62)
    return S.frame('lift', t, ''.join(s), over)


def scene_toe(t):
    a, b = SC['toe']['start'], SC['toe']['end']
    ta, tdb = when('अँगूठे'), when('दब गईं')
    s = [sky_only(t, 'g_te')]
    press = ease(clamp((t - ta - 0.6) / 0.6))
    base = 1200 + 140 * press
    s.append(put(860, base + 480, 0.62, ravana10(t, 'evil', look=-6)))
    s.append(peak(360, base, 1.1, 0, glow=0.3 * press))
    s.append(big_toe(380, base - 610 - 300 * (1 - clamp((t - ta) / 0.6)), 1.0, clamp((t - ta) / 0.4)))
    if press > 0.95:
        s.append(f'<circle cx="780" cy="1340" r="{160+40*math.sin(t*20):.0f}" fill="url(#cursglow)"/>')
    over = tag('पैर का अँगूठा', 540, 330, popscale(t, ta) * (1 - clamp((t - tdb) / 0.3)), 64, '#FFD54A')
    over += tag('भुजाएँ दब गईं', 540, 330, popscale(t, tdb), 64)
    return S.frame('toe', t, ''.join(s), over)


def scene_cry(t):
    a, b = SC['cry']['start'], SC['cry']['end']
    tc, tl = when('भयानक चीख'), when('तीनों लोक', 'cry')
    s = [sky_only(t, 'g_cr', ('#1A0A1A', '#4A1A3A', '#8A3A5A'))]
    s.append(put(860, 1820 + 6 * math.sin(t * 30), 0.62, ravana10(t, 'evil', look=-6)))
    s.append(peak(360, 1340, 1.1, 2 * math.sin(t * 30) * clamp((t - tc) / 0.3)))
    if t > tc:
        for i in range(5):
            u = ((t - tc) * 0.7 + i / 5) % 1
            s.append(f'<circle cx="860" cy="1390" r="{120+800*u:.0f}" fill="none" stroke="#FFE7B0" stroke-width="8" opacity="{0.7*(1-u):.2f}"/>')
    if t > tl:
        for i, (x, col) in enumerate(((220, '#9AD8F0'), (540, '#6FAF6A'), (860, '#E8913A'))):
            k = popscale(t, tl + i * 0.25)
            sh = 8 * math.sin(t * 25 + i)
            s.append(f'<circle cx="{x+sh:.0f}" cy="700" r="{90*k:.0f}" fill="{col}" stroke="{O}" stroke-width="6"/>')
    over = tag('भयानक चीख', 540, 330, popscale(t, tc) * (1 - clamp((t - tl) / 0.3)), 66, '#FFD54A')
    over += tag('तीनों लोक काँपे', 540, 330, popscale(t, tl), 64)
    return S.frame('cry', t, ''.join(s), over)


def scene_name(t):
    a, b = SC['name']['start'], SC['name']['end']
    tp = when('पराक्रम'); tc = when('छोड़ दीं'); tr = [c['start'] for c in SC['name']['caps'] if 'रावण' in c['text']][0]
    s = [mountain_bg(t, 'g_nm')]
    s.append('<circle cx="540" cy="900" r="420" fill="url(#halo)" opacity=".7"/>')
    s.append(shiva_on(540, 1240, 0.5, t, sit=False) if t > tc else shiva_on(540, 1200, 0.46, t))
    up = ease(clamp((t - tc) / 0.8))
    s.append(put(840, 1800 + 160 * (1 - up), 0.62, ravana10(t, 'pray' if t > tc + 0.8 else 'evil', look=-6)))
    if t > tr:
        k = popscale(t, tr)
        s.append(f'<g transform="translate(540 760) scale({k:.2f})"><rect x="-240" y="-90" width="480" height="170" rx="40" fill="#FFD54A" stroke="{O}" stroke-width="7"/>'
                 f'<text y="44" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="120" fill="#2B1055">रावण</text></g>')
        s.append(sparkles(t, seed=7, n=16, area=(200, 880, 500, 1000)))
    over = tag('पराक्रम से प्रसन्न', 540, 330, popscale(t, tp) * (1 - clamp((t - tr + 2.2) / 0.3)), 60)
    over += tag('तीनों लोकों को रुलाया', 540, 330, popscale(t, tr - 2.2) if t > tr - 2.2 else 0, 56, '#FFD54A')
    return S.frame('name', t, ''.join(s), over)


def scene_versions(t):
    a, b = SC['versions']['start'], SC['versions']['end']
    th, tc = when('हज़ार वर्ष'), when('चंद्रहास')
    s = [mountain_bg(t, 'g_vs', DUSK)]
    s.append(shiva_on(700, 1260, 0.44, t))
    s.append(put(300, 1810, 0.66, ravana10(t, 'pray', look=5)))
    if th < t:
        for i in range(4):
            u = ((t - th) * 0.5 + i / 4) % 1
            s.append(note(330 + 160 * u + 40 * i, 1100 - 360 * u, 1.0, 1 - u))
        n = int(clamp((t - th) / 2.0) * 1000)
        s.append(f'<text x="300" y="860" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="80" fill="#FFE7B0" stroke="{O}" stroke-width="6" paint-order="stroke" opacity="{1-clamp((t-tc)/0.4):.2f}">{n} वर्ष</text>')
    if t > tc:
        u = ease(clamp((t - tc) / 1.0))
        s.append(f'<circle cx="{620-240*u:.0f}" cy="{1060+120*u:.0f}" r="160" fill="url(#halo)"/>' + sword(620 - 240 * u, 1160 + 120 * u, -40 + 40 * u, 1.3, '#E8F4FF'))
        s.append(sparkles(t, seed=9, n=10, area=(260, 760, 880, 1300)))
    over = tag('कई संस्करणों में', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - th) / 0.3)), 60)
    over += tag('हज़ार वर्ष स्तुति', 540, 330, popscale(t, th) * (1 - clamp((t - tc) / 0.3)), 62, '#FFD54A')
    over += tag('चंद्रहास तलवार', 540, 330, popscale(t, tc), 64, '#FFD54A')
    return S.frame('versions', t, ''.join(s), over)


def scene_stotra(t):
    a, b = SC['stotra']['start'], SC['stotra']['end']
    ts, tb, te = when('शिव तांडव'), when('बड़ा भक्त'), when('रामायण कथा')
    s = [mountain_bg(t, 'g_sto')]
    s.append(f'<circle cx="540" cy="880" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".8"/>')
    s.append(place(540, 1250, 0.5, shiva_stand(t)))
    s.append(put(540, 1790, 0.6, ravana10(t, 'pray')))
    for i in range(5):
        u = ((t - a) * 0.4 + i / 5) % 1
        s.append(note(200 + 680 * ((i * 0.37) % 1), 1500 - 700 * u, 0.9, 1 - u))
    over = tag('मान्यता है', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - ts) / 0.3)), 60)
    over += tag('शिव तांडव स्तोत्र', 540, 330, popscale(t, ts) * (1 - clamp((t - tb) / 0.3)), 64, '#FFD54A')
    over += tag('शिव का बड़ा भक्त', 540, 330, popscale(t, tb) * (1 - clamp((t - te) / 0.3)), 64)
    over += source_card('वाल्मीकि रामायण, उत्तरकांड 16', clamp((t - te) / 0.4), 330)
    return S.frame('stotra', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'kubera': scene_kubera, 'stop': scene_stop, 'nandi': scene_nandi,
          'mock': scene_mock, 'curse': scene_curse, 'lift': scene_lift, 'toe': scene_toe, 'cry': scene_cry,
          'name': scene_name, 'versions': scene_versions, 'stotra': scene_stotra}
