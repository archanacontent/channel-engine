import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_ay = _load('ay1scenes', '/home/claude/ayyappa1/scenes.py')
ayyappa, guruswami, bead_mala, forest_hills = _ay.ayyappa, _ay.guruswami, _ay.bead_mala, _ay.forest_hills
qmark, series_dots, lamp, icon_card, big_number = _ay.qmark, _ay.series_dots, _ay.lamp, _ay.icon_card, _ay.big_number
temple = _ay.temple

S = Story('/home/claude/ayyappa2/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ekadashi palette again (brand.yaml): same Sabarimala forest as Part 1; the previous video (Prahlad) used vishnu


# ---------------- characters and props (reusable) ----------------
def devotee(t, i=0, pose='pray', look=0, dhoti='#1A1A1E', mala=True):
    """An Ayyappa devotee whose dhoti colour can change (black, blue, green, saffron). Feet at 0,0."""
    sk = ['#C98F62', '#B07A50', '#D9A877'][i % 3]
    g = asura(t, sk, dhoti, pose, beard=(i % 2 == 0), headwear='none', seed=30 + i, look=look)
    g += '<path d="M-72 -690 Q-84 -812 0 -822 Q84 -812 72 -690 Q60 -742 0 -744 Q-60 -742 -72 -690Z" fill="#2E211B" stroke="#2B1B3A" stroke-width="5"/>'
    if mala:
        g += ('<path d="M-52 -600 Q0 -520 52 -600" fill="none" stroke="#5A2A1A" stroke-width="9" stroke-dasharray="2 12" stroke-linecap="round"/>'
              '<circle cx="0" cy="-548" r="13" fill="#E2A93B" stroke="#2B1B3A" stroke-width="3"/>')
    return g


def woman_devotee(t, pose='namaste', look=0):
    """A woman devotee (Malikappurathamma) in a black saree with a red border. Feet at 0,0."""
    return woman(t, '#C98F62', '#1A1A1E', '#C8202E', pose=pose, look=look)


def locket(x, y, k, t):
    """Big mala locket with a small seated Ayyappa inside."""
    if k <= 0: return ''
    inner = f'<g transform="scale(0.22) translate(0 380)">{ayyappa(t, glow=0.0)}</g>'
    return (f'<g transform="translate({x} {y}) scale({ease(k):.2f})"><circle r="150" fill="#E2A93B" stroke="{O}" stroke-width="8"/>'
            f'<circle r="120" fill="#FFF3C4" stroke="{O}" stroke-width="5"/><clipPath id="lk"><circle r="118"/></clipPath>'
            f'<g clip-path="url(#lk)">{inner}</g></g>')


def big_mala(x, y, r, k, t, bead='#7A3A1A', n=40):
    """A large bead loop (tulsi or rudraksha) that draws itself bead by bead."""
    if k <= 0: return ''
    g = f'<g transform="translate({x} {y})">'
    m = int(n * clamp(k))
    for i in range(m):
        a = -math.pi / 2 + math.pi * 0.08 + i * (2 * math.pi - math.pi * 0.16) / (n - 1)
        rr = 17 if bead == '#7A3A1A' else 14
        g += f'<circle cx="{r*math.cos(a):.0f}" cy="{r*math.sin(a):.0f}" r="{rr}" fill="{bead}" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def bubble(x, y, k, text, size=58, tail=1):
    """Speech bubble; tail points down-left (tail=1) or down-right (tail=-1)."""
    if k <= 0: return ''
    w = _f(size).getlength(text) + 70
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="130" rx="40" fill="#FFF8E6" stroke="{O}" stroke-width="6"/>'
            f'<path d="M{-30*tail} 56 L{-70*tail} 120 L{10*tail} 58Z" fill="#FFF8E6" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="{-w/2+8:.0f}" y="40" width="{w-16:.0f}" height="16" fill="#FFF8E6"/>'
            f'<text y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#5A2A10">{text}</text></g>')


def cloth(x, y, k, col, label, t, i=0):
    """A folded dhoti swatch that drops in and sways."""
    if k <= 0: return ''
    sw = 4 * math.sin(t * 3 + i)
    return (f'<g transform="translate({x} {y - 160*(1-ease(k)):.0f}) rotate({sw:.1f}) scale({0.6+0.4*ease(k):.2f})" opacity="{clamp(k*2):.2f}">'
            f'<path d="M-110 -90 L110 -90 L130 90 Q0 120 -130 90Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-118 60 Q0 86 122 60" fill="none" stroke="#E2A93B" stroke-width="8"/>'
            f'<text y="190" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="52" fill="#FFE7B0" stroke="#1A1030" stroke-width="8" paint-order="stroke">{label}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    ts = when('स्वामी', 'hook')
    s = [forest_hills(t, 'g_hk')]
    s.append(put(540, 1500, 0.8, ayyappa(t, glow=0.35 + 0.1 * math.sin(t * 3))))
    for i, x in enumerate((180, 900)):
        walk_in = ease(clamp((t - a) / 2.0))
        xx = x + (-260 if x < 540 else 260) * (1 - walk_in)
        s.append(put(xx, 1860, 0.66, devotee(t, i, 'stand' if t < ts else 'pray', look=4 if x < 540 else -4)))
    s.append(bubble(300, 1020, popscale(t, ts + 0.3), 'स्वामी!', 64, 1))
    s.append(bubble(790, 1100, popscale(t, ts + 0.9), 'स्वामी!', 64, -1))
    s.append(qmark(t, b - 1.5, 760))
    over = tag('अय्यप्पा व्रत', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_series(t):
    a, b = SC['series']['start'], SC['series']['end']
    tk, tc, tm, tsw, tr = when('कल हमने', 'series'), when('कपड़े', 'series'), when('माला', 'series'), when('स्वामी', 'series'), when('केरल', 'series')
    s = [forest_hills(t, 'g_se')]
    s.append(put(540, 1620, 0.7, ayyappa(t, glow=0.3)))
    pulse = 1 + 0.15 * math.sin(t * 6)
    s.append(series_dots(clamp((t - a) / 1.0), [i < 2 for i in range(14)], 560))
    if t > a + 0.8 and t < tc:
        s.append(f'<circle cx="{540+(1-6.5)*58:.0f}" cy="560" r="{34*pulse:.0f}" fill="none" stroke="#FFF3C4" stroke-width="6"/>')
        s.append(big_number(540, 860, popscale(t, tk), '41', 200))
    if t >= tc:
        s.append(icon_card(255, 880, 0.82 * popscale(t, tc), 'कपड़े', '<path d="M-80 -60 L80 -60 L95 60 Q0 80 -95 60Z" fill="#1A1A1E" stroke="#2B1B3A" stroke-width="5"/>'))
        s.append(icon_card(540, 880, 0.82 * popscale(t, tm), 'माला', big_mala(0, 0, 70, 1.0, t, n=18)))
        s.append(icon_card(825, 880, 0.82 * popscale(t, tsw), 'स्वामी', f'<text y="30" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="84" fill="#C8202E">ॐ</text>'))
    over = tag('अय्यप्पा कथा, भाग 2', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    over += source_card('केरल मंदिर परंपरा, मान्यता', clamp((t - tr) / 0.4), 470)
    return S.frame('series', t, ''.join(s), over)


def scene_clothes(t):
    a, b = SC['clothes']['start'], SC['clothes']['end']
    tk, tn, th, tbh, tp = when('काली', 'clothes'), when('नीली', 'clothes'), when('हरे', 'clothes'), when('भगवा', 'clothes'), when('पर्यटन', 'clothes')
    s = [forest_hills(t, 'g_cl')]
    if t < tp:
        col = '#F4F1EA'
        for tt, c in ((tk, '#1A1A1E'), (tn, '#1E3A8A'), (th, '#2E7D4F'), (tbh, '#E07A2A')):
            if t >= tt + 0.3: col = c
        s.append(put(540, 1880, 0.86, devotee(t, 1, 'stand', dhoti=col, mala=False)))
        for tt in (tk, tn, th, tbh):
            f = 1 - clamp((t - tt - 0.3) / 0.3)
            if tt + 0.3 <= t < tt + 0.6:
                s.append(f'<circle cx="540" cy="1620" r="{260*(1-f)+60:.0f}" fill="#FFF8E0" opacity="{0.6*f:.2f}"/>')
        s.append(cloth(210, 760, popscale(t, tk), '#1A1A1E', 'काला', t, 0))
        s.append(cloth(870, 760, popscale(t, tn), '#1E3A8A', 'नीला', t, 1))
        s.append(cloth(210, 1110, popscale(t, th), '#2E7D4F', 'हरा', t, 2))
        s.append(cloth(870, 1110, popscale(t, tbh), '#E07A2A', 'भगवा', t, 3))
        over = tag('व्रत के वस्त्र', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
    else:
        # the devotee in black walks away from a pile of gold and gifts
        u = ease(clamp((t - tp) / 5))
        s.append(f'<g opacity="{1-0.6*u:.2f}"><rect x="130" y="1560" width="220" height="130" rx="16" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
                 f'<circle cx="240" cy="1520" r="46" fill="#FFD54A" stroke="{O}" stroke-width="5"/><circle cx="170" cy="1540" r="30" fill="#FFD54A" stroke="{O}" stroke-width="5"/><circle cx="310" cy="1536" r="34" fill="#FFD54A" stroke="{O}" stroke-width="5"/></g>')
        s.append(put(560 + 300 * u, 1880 - 120 * u, 0.86 - 0.2 * u, devotee(t, 1, 'pray' if u > 0.6 else 'stand', look=-4, dhoti='#1A1A1E')))
        s.append(temple(900, 1200, 0.3))
        over = tag('काला रंग: वैराग्य', 540, 330, popscale(t, tp), 74, '#FFD54A')
        over += source_card('केरल पर्यटन, सबरीमला अनुष्ठान', clamp((t - tp - 0.6) / 0.4), 520)
    return S.frame('clothes', t, ''.join(s), over)


def scene_mala(t):
    a, b = SC['mala']['start'], SC['mala']['end']
    tt_, tr, tl, tp, ts = when('तुलसी', 'mala'), when('रुद्राक्ष', 'mala'), when('लॉकेट', 'mala'), when('पहनने से पहले', 'mala'), when('तप', 'mala')
    s = [forest_hills(t, 'g_ml')]
    if t < tl:
        s.append(big_mala(330, 980, 190, clamp((t - tt_) / 1.2), t, bead='#5E8A3A', n=30))
        s.append(big_mala(760, 980, 190, clamp((t - tr) / 1.2), t, bead='#7A3A1A', n=30))
        over = tag('तुलसी', 330, 1250, popscale(t, tt_), 60, '#FFD54A') + tag('रुद्राक्ष', 760, 1250, popscale(t, tr), 60, '#FFD54A')
        over = tag('माला', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A') + over
    elif t < tp:
        s.append(big_mala(540, 900, 260, 1.0, t, n=40))
        s.append(locket(540, 1260 + 8 * math.sin(t * 2), popscale(t, tl), t))
        over = tag('अय्यप्पा का लॉकेट', 540, 330, popscale(t, tl), 72, '#FFD54A')
    elif t < ts:
        s.append(temple(540, 1100, 0.5))
        s.append(put(330, 1860, 0.85, guruswami(t, 'raise', look=4)))
        s.append(put(760, 1860, 0.85, devotee(t, 1, 'pray', look=-4, mala=False)))
        u = ease(clamp((t - tp - 0.6) / 2.0))
        s.append(f'<circle cx="540" cy="1020" r="{140+20*math.sin(t*5):.0f}" fill="url(#halo)" opacity="{0.8*(1-u):.2f}"/>')
        s.append(bead_mala(540 + 220 * u, 980 + (1860 - 0.85 * 640 - 980) * u, 60, 1.0))
        over = tag('मंदिर में पवित्र', 540, 330, popscale(t, tp), 74, '#FFD54A')
    else:
        s.append(put(540, 1880, 0.9, devotee(t, 1, 'pray')))
        s.append(f'<circle cx="540" cy="{1880-0.9*560:.0f}" r="{110+20*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".7"/>')
        over = tag('तप का संकल्प', 540, 330, popscale(t, ts), 76, '#FFD54A')
        over += source_card('केरल पर्यटन; ओनमनोरमा', clamp((t - ts - 0.6) / 0.4), 520)
    return S.frame('mala', t, ''.join(s), over)


def scene_swami(t):
    a, b = SC['swami']['start'], SC['swami']['end']
    tw, tk, tsh = when('महिला', 'swami'), when('कन्नी', 'swami'), when('बात शुरू', 'swami')
    s = [forest_hills(t, 'g_sw')]
    if t < tw:
        s.append(put(300, 1860, 0.82, devotee(t, 0, 'pray', look=4)))
        s.append(put(780, 1860, 0.82, devotee(t, 1, 'pray', look=-4)))
        s.append(bubble(300, 1040, popscale(t, a + 1.2), 'अय्यप्पा', 60, 1))
        s.append(bubble(780, 1100, popscale(t, a + 2.4), 'स्वामी', 60, -1))
        over = tag('अय्यप्पा या स्वामी', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    elif t < tk:
        s.append(put(540, 1860, 0.86, woman_devotee(t, 'namaste')))
        s.append(f'<circle cx="540" cy="1340" r="{200+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".35"/>')
        over = tag('मालिकप्पुरत्तम्मा', 540, 330, popscale(t, tw), 74, '#FFD54A')
    elif t < tsh:
        u = ease(clamp((t - tk) / 3.0))
        s.append(put(1000 - 460 * u, 1860, 0.8, devotee(t, 2, 'stand' if u < 1 else 'pray', look=-4)))
        s.append(f'<g transform="translate({1000-460*u:.0f} 1020) scale({popscale(t, tk+0.3):.2f})"><circle r="70" fill="#FFD54A" stroke="{O}" stroke-width="6"/><text y="24" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#2B1055">1</text></g>')
        over = tag('कन्नी स्वामी', 540, 330, popscale(t, tk), 80, '#FFD54A')
        over += tag('पहली यात्रा', 540, 470, popscale(t, tk + 0.6), 56)
    else:
        s.append(put(300, 1860, 0.82, devotee(t, 0, 'pray', look=4)))
        s.append(put(780, 1860, 0.82, devotee(t, 2, 'pray', look=-4)))
        s.append(bubble(540, 1000 + 10 * math.sin(t * 3), popscale(t, tsh + 1.6), 'स्वामी शरणम्', 66, 1))
        over = tag('स्वामी शरणम्', 540, 330, popscale(t, tsh), 80, '#FFD54A')
        over += source_card('हिंदुइज़्म टुडे; दिनमलर मंदिर गाइड', clamp((t - tsh - 2.5) / 0.4), 520)
    return S.frame('swami', t, ''.join(s), over)


def scene_why(t):
    a, b = SC['why']['start'], SC['why']['end']
    tm, ti = when('मान्यता', 'why'), when('इसीलिए', 'why')
    s = [forest_hills(t, 'g_wy')]
    if t < ti:
        g = clamp((t - tm - 1.0) / 3.0)
        s.append(f'<g opacity="{0.55*g:.2f}">' + put(540, 1520, 0.9, ayyappa(t, glow=0.6)) + '</g>')
        s.append(put(540, 1880, 0.86, devotee(t, 1, 'pray')))
        s.append(f'<ellipse cx="540" cy="1500" rx="{200+160*g:.0f}" ry="{380+100*g:.0f}" fill="url(#halo)" opacity="{0.6*g:.2f}"/>')
        s.append(qmark(t, a + 0.2, 880) if t < tm else '')
        over = tag('क्यों?', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tm) / 0.3)), 90, '#FFD54A')
        over += tag('मान्यता', 540, 330, popscale(t, tm), 80, '#FFD54A')
    else:
        for i, (x, k) in enumerate(((190, 0), (540, 1), (890, 2))):
            s.append(put(x, 1880, 0.7, devotee(t, k, 'pray', look=4 if x < 540 else (-4 if x > 540 else 0))))
            s.append(f'<ellipse cx="{x}" cy="{1880-0.7*420:.0f}" rx="{140+14*math.sin(t*3+i):.0f}" ry="300" fill="url(#halo)" opacity="{0.55*popscale(t, ti+0.4*i):.2f}"/>')
        s.append(put(540, 1880, 0.5, lamp(t)))
        over = tag('हर भक्त में अय्यप्पा', 540, 330, popscale(t, ti), 72, '#FFD54A')
    return S.frame('why', t, ''.join(s), over)


def irumudi(x, y, s, t):
    """The Irumudi kettu: a two-pouch cloth bundle carried on the head."""
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="-70" cy="0" rx="90" ry="60" fill="#1A1A1E" stroke="{O}" stroke-width="6"/>'
            f'<ellipse cx="70" cy="0" rx="90" ry="60" fill="#1A1A1E" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-22" y="-60" width="44" height="120" rx="12" fill="#C8202E" stroke="{O}" stroke-width="5"/></g>')


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb = when('भाग 3', 'end')
    s = [forest_hills(t, 'g_en')]
    s.append(put(540, 1560, 0.72, ayyappa(t, glow=0.35)))
    s.append(series_dots(1.0, [i < 3 for i in range(14)], 560))
    bob = 6 * math.sin(t * 5)
    s.append(put(220, 1880 + bob, 0.66, devotee(t, 0, 'stand', look=4)))
    s.append(irumudi(220, 1880 - 0.66 * 830 + bob, 0.6, t))
    s.append(put(880, 1880, 0.66, devotee(t, 1, 'pray', look=-4)))
    if t > tb:
        k = popscale(t, tb)
        s.append(f'<g transform="translate(540 740) scale({k:.2f})"><rect x="-300" y="-90" width="600" height="170" rx="36" fill="#FFD54A" stroke="#1A1030" stroke-width="8"/>'
                 f'<text y="26" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="72" fill="#2B1055">भाग 3, कल सुबह</text></g>')
    over = tag('अगले भाग में', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 72, '#FFD54A')
    over += tag('इरुमुडी', 540, 330, popscale(t, tb), 80, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'series': scene_series, 'clothes': scene_clothes, 'mala': scene_mala,
          'swami': scene_swami, 'why': scene_why, 'end': scene_end}
