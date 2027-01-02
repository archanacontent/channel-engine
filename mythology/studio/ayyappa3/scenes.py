import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_ay = _load('ay1scenes', '/home/claude/ayyappa1/scenes.py')
_a2 = _load('ay2scenes', '/home/claude/ayyappa2/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
ayyappa, guruswami, forest_hills = _ay.ayyappa, _ay.guruswami, _ay.forest_hills
qmark, series_dots, lamp, icon_card, big_number, temple = _ay.qmark, _ay.series_dots, _ay.lamp, _ay.icon_card, _ay.big_number, _ay.temple
devotee, big_mala, cloth, bubble, irumudi = _a2.devotee, _a2.big_mala, _a2.cloth, _a2.bubble, _a2.irumudi
fire_pit = _hh.fire_pit

S = Story('/home/claude/ayyappa3/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ekadashi palette (brand.yaml): same Sabarimala forest as Parts 1 and 2; the previous video (Vamana) used vishnu


# ---------------- props (reusable) ----------------
def coconut(x, y, s, t, ghee=0.0, water=0.0, crack=0.0):
    """A husked coconut seen in cross-section: ghee (gold) or water (blue) level 0..1; crack 0..1 splits it in two."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    gap = 70 * ease(crack)
    fill = ''
    if water > 0:
        h = 180 * water
        fill = f'<clipPath id="cn{int(x)}{int(y)}"><ellipse rx="96" ry="106"/></clipPath><rect x="-100" y="{100-h:.0f}" width="200" height="{h:.0f}" fill="#8FD0F0" clip-path="url(#cn{int(x)}{int(y)})"/>'
    if ghee > 0:
        h = 180 * ghee
        fill = f'<clipPath id="cg{int(x)}{int(y)}"><ellipse rx="96" ry="106"/></clipPath><rect x="-100" y="{100-h:.0f}" width="200" height="{h:.0f}" fill="#F7C84A" clip-path="url(#cg{int(x)}{int(y)})"/>'
    for side in ((-1, 'M0 -120 Q-130 -110 -128 0 Q-120 116 0 122Z'), (1, 'M0 -120 Q130 -110 128 0 Q120 116 0 122Z')):
        sd, d = side
        g += f'<g transform="translate({sd*gap:.0f} 0) rotate({sd*14*ease(crack):.1f})"><path d="{d}" fill="#7A4A2A" stroke="{O}" stroke-width="6"/></g>'
    if crack < 0.2:
        g += '<ellipse rx="96" ry="106" fill="#F4EEDD" stroke="#5A3418" stroke-width="4"/>' + fill
        g += '<circle cx="-24" cy="-82" r="10" fill="#3A2210"/><circle cx="24" cy="-82" r="10" fill="#3A2210"/><circle cy="-60" r="10" fill="#3A2210"/>'
    return g + '</g>'


def drops(x, y, t, col, k=1.0, n=6, fall=260):
    """A thin falling stream of drops below x,y."""
    if k <= 0: return ''
    g = ''
    for i in range(n):
        u = (t * 1.6 + i / n) % 1
        g += f'<ellipse cx="{x}" cy="{y + fall*u:.0f}" rx="12" ry="18" fill="{col}" stroke="{O}" stroke-width="3" opacity="{k*(1-u*0.6):.2f}"/>'
    return g


def pour(x0, y0, x1, y1, k, col='#F7C84A'):
    """A poured stream from (x0,y0) to (x1,y1)."""
    if k <= 0: return ''
    return f'<path d="M{x0} {y0} Q{(x0+x1)/2+40:.0f} {y0} {x1} {y1}" fill="none" stroke="{col}" stroke-width="{22*k:.0f}" stroke-linecap="round" opacity=".95"/>'


def big_irumudi(x, y, s, t, glow=0.0, open_front=0.0):
    """Large Irumudi kettu: black front pouch (munmudi) and back pouch (pinmudi) tied at the centre with red cloth."""
    sw = 3 * math.sin(t * 2)
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({sw:.1f}) scale({s:.2f})">'
    if glow: g += f'<ellipse rx="420" ry="260" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-40 -40 Q-200 -170 -330 -40 Q-380 90 -200 110 Q-80 110 -40 40Z" fill="#1A1A1E" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M40 -40 Q200 -170 330 -40 Q380 90 200 110 Q80 110 40 40Z" fill="#26262C" stroke="{O}" stroke-width="7"/>'
    if open_front > 0:
        g += f'<ellipse cx="-190" cy="-96" rx="{110*ease(open_front):.0f}" ry="{34*ease(open_front):.0f}" fill="#3A2A20" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-50" y="-90" width="100" height="190" rx="22" fill="#C8202E" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-50 -20 Q0 -50 50 -20 M-50 30 Q0 0 50 30" fill="none" stroke="#8A1218" stroke-width="6"/>'
    return g + '</g>'


def item(x, y, k, kind, label):
    """One offering that pops out and floats, with a small label."""
    if k <= 0: return ''
    art = {
        'coconut': coconut(0, 0, 0.55, 0, ghee=0.8),
        'rice': f'<path d="M-70 30 Q0 -70 70 30Z" fill="#F4F1EA" stroke="{O}" stroke-width="5"/><path d="M-80 30 H80 L60 60 H-60Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>',
        'jaggery': f'<rect x="-52" y="-40" width="104" height="80" rx="16" fill="#A8641E" stroke="{O}" stroke-width="5"/>',
        'camphor': f'<rect x="-44" y="-30" width="88" height="60" rx="10" fill="#F8F8FF" stroke="{O}" stroke-width="5"/><path d="M0 -40 Q24 -80 0 -110 Q-24 -80 0 -40Z" fill="#FFB040"/>',
        'haldi': f'<path d="M-60 30 Q0 -50 60 30Z" fill="#F2C230" stroke="{O}" stroke-width="5"/><path d="M-72 30 H72 L56 56 H-56Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>',
        'kumkum': f'<path d="M-60 30 Q0 -50 60 30Z" fill="#D9202E" stroke="{O}" stroke-width="5"/><path d="M-72 30 H72 L56 56 H-56Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>',
        'food': f'<circle r="62" fill="#F4E4C1" stroke="{O}" stroke-width="5"/><circle cx="-16" cy="-6" r="18" fill="#E2A93B"/><circle cx="20" cy="10" r="16" fill="#C8602A"/>',
        'bag': f'<path d="M-60 -30 H60 L70 60 H-70Z" fill="#8A6A4A" stroke="{O}" stroke-width="5"/><path d="M-30 -30 Q0 -80 30 -30" fill="none" stroke="{O}" stroke-width="6"/>',
    }[kind]
    bob = 8 * math.sin(k * 6)
    return (f'<g transform="translate({x:.0f} {y + bob:.0f}) scale({ease(k):.2f})"><circle r="100" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>{art}'
            f'<text y="160" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="46" fill="#FFE7B0" stroke="#1A1030" stroke-width="8" paint-order="stroke">{label}</text></g>')


def holy_steps(x, y, s, n=18, lit=0):
    """The Pathinettam Padi: n gold steps rising to the right. Base left corner at x,y."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    for i in range(n):
        col = '#F7D060' if i < lit else '#E2A93B'
        g += f'<rect x="{i*38}" y="{-i*38-38}" width="{700-i*38}" height="38" fill="{col}" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tg = when('घी', 'hook')
    s = [forest_hills(t, 'g_hk')]
    u = ease(clamp((t - a) / 3.5))
    bob = 8 * abs(math.sin(t * 5))
    x = 1180 - 640 * u
    s.append(put(x, 1860 - bob, 0.8, devotee(t, 1, 'stand', look=-4)))
    s.append(irumudi(x, 1860 - bob - 0.8 * 830, 0.72, t))
    if t > tg:
        s.append(coconut(840, 980, popscale(t, tg) * 1.2, t, ghee=clamp((t - tg) / 1.2)))
        s.append(drops(840, 760, t, '#F7C84A', clamp((t - tg) / 0.4), fall=120))
    s.append(qmark(t, b - 1.6, 760) if t < tg else '')
    over = tag('इरुमुडी', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_series(t):
    a, b = SC['series']['start'], SC['series']['end']
    tk, tg, tr = when('कल हमने', 'series'), when('गठरी', 'series'), when('केरल', 'series')
    s = [forest_hills(t, 'g_se')]
    s.append(series_dots(clamp((t - a) / 1.0), [i < 3 for i in range(14)], 560))
    pulse = 1 + 0.15 * math.sin(t * 6)
    s.append(f'<circle cx="{540+(2-6.5)*58:.0f}" cy="560" r="{34*pulse:.0f}" fill="none" stroke="#FFF3C4" stroke-width="6"/>')
    if tk <= t < tg:
        s.append(cloth(300, 900, 0.8 * popscale(t, tk), '#1A1A1E', 'वस्त्र', t, 0))
        s.append(icon_card(540, 900, 0.7 * popscale(t, tk + 1.2), 'माला', big_mala(0, 0, 70, 1.0, t, n=18)))
        s.append(icon_card(810, 900, 0.7 * popscale(t, tk + 2.4), 'स्वामी', f'<text y="30" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="84" fill="#C8202E">ॐ</text>'))
        s.append(put(540, 1860, 0.6, devotee(t, 0, 'pray')))
    elif t >= tg:
        u = ease(clamp((t - tg) / 2.5))
        s.append(put(200 + 340 * u, 1860, 0.78, devotee(t, 2, 'stand', look=4)))
        s.append(irumudi(200 + 340 * u, 1860 - 0.78 * 830, 0.7, t))
        s.append(temple(880, 1250, 0.32))
    over = tag('अय्यप्पा कथा, भाग 3', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    over += source_card('केरल मंदिर परंपरा, मान्यता', clamp((t - tr) / 0.4), 760)
    return S.frame('series', t, ''.join(s), over)


def scene_name(t):
    a, b = SC['name']['start'], SC['name']['end']
    td, tb, tm, tp = when('दो गाँठें', 'name'), when('थैली', 'name'), when('मुन्मुडी', 'name'), when('पिन्मुडी', 'name')
    s = [forest_hills(t, 'g_nm')]
    k = popscale(t, a + 0.3, 0.6)
    s.append(big_irumudi(540, 1120, 1.05 * k, t, glow=0.5))
    if td <= t < tb + 1.0:
        for i, x in enumerate((-190, 190)):
            kk = popscale(t, td + 0.3 + 0.5 * i)
            s.append(f'<circle cx="{540 + x*1.05:.0f}" cy="1100" r="{150*kk:.0f}" fill="none" stroke="#FFD54A" stroke-width="10" stroke-dasharray="26 18"/>')
        s.append(big_number(540, 760, popscale(t, td + 0.2), '2', 180))
    over = tag('दो गाँठें', 540, 330, popscale(t, td), 80, '#FFD54A')
    if t > tm:
        over = tag('मुन्मुडी: आगे', 300, 1430, popscale(t, tm), 54, '#FFD54A') + tag('पिन्मुडी: पीछे', 790, 1430, popscale(t, tp), 54, '#FFD54A')
        over += tag('दो हिस्से', 540, 330, 1.0, 80, '#FFD54A')
        arrow = lambda xx, kk: f'<path d="M{xx} 1350 V1260" stroke="#FFD54A" stroke-width="12" stroke-linecap="round" opacity="{kk:.2f}"/>'
        s.append(arrow(300, clamp((t - tm) / 0.4)) + arrow(790, clamp((t - tp) / 0.4)))
    return S.frame('name', t, ''.join(s), over)


def scene_front(t):
    a, b = SC['front']['start'], SC['front']['end']
    tc, tr, tj, tk, th, tku, tp = (when('घी से भरा', 'front'), when('चावल', 'front'), when('गुड़', 'front'), when('कपूर', 'front'),
                                  when('हल्दी', 'front'), when('कुमकुम', 'front'), when('पिन्मुडी', 'front'))
    s = [forest_hills(t, 'g_fr')]
    if t < tp:
        s.append(big_irumudi(540, 1400, 0.85, t, open_front=clamp((t - a) / 0.8)))
        spots = [(tc, 200, 760, 'coconut', 'घी नारियल'), (tr, 540, 700, 'rice', 'चावल'), (tj, 880, 760, 'jaggery', 'गुड़'),
                 (tk, 200, 1100, 'camphor', 'कपूर'), (th, 540, 1060, 'haldi', 'हल्दी'), (tku, 880, 1100, 'kumkum', 'कुमकुम')]
        for t0, x, y, kind, lab in spots:
            if t > t0:
                u = ease(clamp((t - t0) / 0.6))
                xx, yy = 380 + (x - 380) * u, 1320 + (y - 1320) * u
                s.append(item(xx, yy, clamp((t - t0) / 0.5), kind, lab))
        over = tag('मुन्मुडी: भगवान के लिए', 540, 330, popscale(t, a + 0.3), 64, '#FFD54A')
    else:
        s.append(big_irumudi(540, 1400, 0.85, t))
        s.append(item(330, 900, clamp((t - tp - 0.8) / 0.5), 'bag', 'सामान'))
        s.append(item(750, 900, clamp((t - tp - 1.8) / 0.5), 'food', 'भोजन'))
        over = tag('पिन्मुडी: भक्त के लिए', 540, 330, popscale(t, tp), 64, '#FFD54A')
        over += source_card('sabarimala.com; केरल पर्यटन', clamp((t - tp - 2.5) / 0.4), 560)
    return S.frame('front', t, ''.join(s), over)


def scene_kettu(t):
    a, b = SC['kettu']['start'], SC['kettu']['end']
    tg, tn, tgh, tk = when('गुरुस्वामी', 'kettu'), when('पानी', 'kettu'), when('उसमें', 'kettu'), when('केरल पर्यटन', 'kettu')
    s = [forest_hills(t, 'g_kt')]
    s.append(temple(540, 1180, 0.42))
    if t < tn:
        s.append(put(320, 1860, 0.85, guruswami(t, 'raise' if t > tg else 'stand', look=4)))
        s.append(put(760, 1860, 0.85, devotee(t, 1, 'pray', look=-4)))
        s.append(big_irumudi(540, 1500, 0.5, t, glow=0.5 * popscale(t, tg)))
        over = tag('केट्टुनिरा', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
        over += tag('गुरुस्वामी', 320, 1000, popscale(t, tg), 52)
    elif t < tk:
        w = 1 - clamp((t - tn - 0.4) / 2.2)
        gh = clamp((t - tgh - 0.2) / 3.0)
        s.append(put(200, 1880, 0.72, guruswami(t, 'raise', look=4)))
        s.append(coconut(560, 1080, 2.0, t, water=w if gh <= 0 else 0, ghee=gh))
        if w > 0 and gh <= 0:
            s.append(drops(560, 1310, t, '#8FD0F0', 1.0, fall=300))
        if gh > 0 and gh < 1:
            s.append(f'<g transform="translate(820 700) rotate(-30)"><path d="M-60 -40 H60 L40 60 H-40Z" fill="#C98A3A" stroke="{O}" stroke-width="6"/></g>')
            s.append(pour(780, 680, 560, 860, 1.0))
        over = tag('पानी बाहर', 540, 330, popscale(t, tn), 76, '#9AD8F0') if t < tgh else tag('घी अंदर', 540, 330, popscale(t, tgh), 76, '#FFD54A')
    else:
        s.append(coconut(540, 1080, 1.6, t, ghee=1.0))
        s.append(f'<circle cx="540" cy="1080" r="{280+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".5"/>')
        u = clamp((t - tk - 1.5) / 4)
        for i in range(8):
            ang = i * math.pi / 4 + t * 0.6
            r = 260 + 160 * u
            s.append(f'<circle cx="{540+r*math.cos(ang):.0f}" cy="{1080+r*math.sin(ang):.0f}" r="{12+6*math.sin(t*4+i):.0f}" fill="#FFF3C4" opacity="{0.8*u:.2f}"/>')
        over = tag('सांसारिक सुख बाहर', 540, 330, popscale(t, tk), 64, '#9AD8F0')
        over += tag('आध्यात्मिक विचार अंदर', 540, 470, popscale(t, tk + 2.5), 58, '#FFD54A')
        over += source_card('केरल पर्यटन, सबरीमला अनुष्ठान', clamp((t - tk - 4.0) / 0.4), 1440)
    return S.frame('kettu', t, ''.join(s), over)


def scene_ghee(t):
    a, b = SC['ghee']['start'], SC['ghee']['end']
    tn, ta, tsh = when('नेय्याभिषेकम्', 'ghee'), when('आत्मा', 'ghee'), when('शरीर', 'ghee')
    s = [forest_hills(t, 'g_gh')]
    if t < ta:
        s.append(put(760, 1560, 0.72, ayyappa(t, glow=0.3 + 0.3 * clamp((t - tn) / 1.0))))
        cr = clamp((t - a - 1.0) / 0.5)
        s.append(coconut(330, 1450, 1.0, t, ghee=1.0, crack=cr))
        if cr >= 1:
            s.append(pour(350, 1360, 720, 900, clamp((t - a - 1.6) / 0.6)))
            s.append(drops(740, 900, t, '#F7C84A', clamp((t - a - 2.0) / 0.4), fall=110))
        over = tag('नारियल टूटा', 540, 330, popscale(t, a + 1.0), 74, '#FFD54A') if t < tn else tag('नेय्याभिषेकम्', 540, 330, popscale(t, tn), 80, '#FFD54A')
    elif t < tsh:
        s.append(put(540, 1560, 0.82, ayyappa(t, glow=0.6)))
        u = ease(clamp((t - ta - 0.5) / 2.5))
        s.append(f'<g transform="translate({540} {1500 - 380*u:.0f}) scale({1-0.5*u:.2f})" opacity="{1-0.8*u:.2f}"><path d="M0 -70 Q60 0 0 60 Q-60 0 0 -70Z" fill="#F7C84A" stroke="{O}" stroke-width="5"/></g>')
        s.append(f'<circle cx="540" cy="1100" r="{200+240*u:.0f}" fill="url(#halo)" opacity="{0.7*u:.2f}"/>')
        over = tag('घी: आत्मा', 540, 330, popscale(t, ta), 80, '#FFD54A')
    else:
        s.append(fire_pit(540, 1700, t).replace('<g transform="translate(540,1700)">', '<g transform="translate(540,1700) scale(3.2)">'))
        s.append(f'<circle cx="540" cy="1500" r="{300+20*math.sin(t*6):.0f}" fill="url(#fireglow)" opacity=".8"/>')
        u = ease(clamp((t - tsh - 0.8) / 2.0))
        s.append(coconut(260 + 280 * u, 900 + 560 * u - 300 * math.sin(u * math.pi), 0.9 - 0.4 * u, t, crack=1.0))
        over = tag('नारियल: शरीर', 540, 330, popscale(t, tsh), 80, '#FFD54A')
        over += source_card('केरल पर्यटन, विशेष पूजा', clamp((t - tsh - 3.5) / 0.4), 560)
    return S.frame('ghee', t, ''.join(s), over)


def scene_steps(t):
    a, b = SC['steps']['start'], SC['steps']['end']
    s = [forest_hills(t, 'g_st')]
    s.append(temple(900, 860, 0.34))
    s.append(holy_steps(80, 1700, 1.15, 18, lit=int(18 * clamp((t - a) / 3.0))))
    u = 0.75 * ease(clamp((t - a - 0.8) / 4.5))
    x, y = 330 + 480 * u, 1700 - 18 * 38 * 1.15 * u
    s.append(put(x, y, 0.55, devotee(t, 1, 'stand', look=4)))
    s.append(irumudi(x, y - 0.55 * 830, 0.5, t))
    s.append(put(150, 1560, 0.5, devotee(t, 2, 'stand', look=4, mala=False)))
    xk = clamp((t - a - 2.0) / 0.4)
    if xk > 0:
        s.append(f'<g transform="translate(150 1090)" opacity="{xk:.2f}"><circle r="70" fill="#FFF3E0" stroke="#C8202E" stroke-width="10"/><path d="M-40 -40 L40 40 M40 -40 L-40 40" stroke="#C8202E" stroke-width="14" stroke-linecap="round"/></g>')
    s.append(big_number(860, 1320, popscale(t, a + 0.5), '18', 170))
    over = tag('इरुमुडी के बिना नहीं', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    over += source_card('केरल पर्यटन, सबरीमला अनुष्ठान', clamp((t - a - 3.0) / 0.4), 520)
    return S.frame('steps', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb = when('भाग 4', 'end')
    s = [forest_hills(t, 'g_en')]
    s.append(series_dots(1.0, [i < 4 for i in range(14)], 560))
    cols = ['#E8323C', '#F2C230', '#2E9BD8', '#3FAF5A', '#C040B0']
    for i, x in enumerate((200, 540, 880)):
        j = 30 * abs(math.sin(t * 5 + i))
        s.append(put(x, 1880 - j, 0.62, devotee(t, i, 'stand' if i != 1 else 'pray', look=4 if x < 540 else -4)))
        for k in range(4):
            ang = t * 2 + k * 1.6 + i
            s.append(f'<circle cx="{x+110*math.cos(ang):.0f}" cy="{1520+80*math.sin(ang):.0f}" r="16" fill="{cols[(i+k)%5]}" opacity=".85"/>')
    if t > tb:
        k = popscale(t, tb)
        s.append(f'<g transform="translate(540 860) scale({k:.2f})"><rect x="-300" y="-90" width="600" height="170" rx="36" fill="#FFD54A" stroke="#1A1030" stroke-width="8"/>'
                 f'<text y="26" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="72" fill="#2B1055">भाग 4, कल सुबह</text></g>')
    over = tag('अगले भाग में', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 72, '#FFD54A')
    over += tag('एरुमेली', 540, 330, popscale(t, tb), 80, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'series': scene_series, 'name': scene_name, 'front': scene_front, 'kettu': scene_kettu,
          'ghee': scene_ghee, 'steps': scene_steps, 'end': scene_end}
