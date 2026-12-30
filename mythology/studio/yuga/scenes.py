import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f, stars


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_vr = _load('vrscenes', '/home/claude/vishwaroop/scenes.py')
brahma, lotus, krishna, bull, rishi, sun_disc = _br.brahma, _br.lotus, _dr.krishna, _kd.bull, _pr.rishi, _vr.sun_disc

S = Story('/home/claude/yuga/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): Vishnu Purana cosmology; the previous video (Shakuntala) used sages
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
NIGHT = ('#060E22', '#0B2447', '#19376D')
DAY = ('#19376D', '#576CBC', '#A8C0E8')

# One colour per yuga, bright to dim, used on every chart so viewers can follow each age.
YUGAS = [('सतयुग', '#F7D060'), ('त्रेता', '#F2A65A'), ('द्वापर', '#7FB8E8'), ('कलियुग', '#8A7AA8')]


# ---------------- props (reusable) ----------------
def cosmos(t, gid, cols=NIGHT, n=110):
    return sky(*cols, gid) + stars(t, seed=5, n=n, ymax=1500)


def yuga_wheel(x, y, r, t, spin=0.0, k=1.0, lit=None, labels=True):
    """The wheel of four yugas: four arcs sized 4:3:2:1. lit = index to brighten (others dim)."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.3f}) rotate({spin:.1f})">'
    g += f'<circle r="{r+26}" fill="#0E1438" stroke="{O}" stroke-width="8"/>'
    a0 = -90
    for i, (name, col) in enumerate(YUGAS):
        span = 360 * (4 - i) / 10
        a1 = a0 + span
        la = 1 if span > 180 else 0
        p0 = (r * math.cos(math.radians(a0)), r * math.sin(math.radians(a0)))
        p1 = (r * math.cos(math.radians(a1)), r * math.sin(math.radians(a1)))
        op = 1.0 if lit is None or lit == i else 0.35
        g += (f'<path d="M0 0 L{p0[0]:.1f} {p0[1]:.1f} A{r} {r} 0 {la} 1 {p1[0]:.1f} {p1[1]:.1f}Z" fill="{col}" opacity="{op:.2f}" '
              f'stroke="{O}" stroke-width="6"/>')
        if labels:
            am = math.radians((a0 + a1) / 2)
            tx, ty = 0.62 * r * math.cos(am), 0.62 * r * math.sin(am)
            g += (f'<g transform="translate({tx:.0f} {ty:.0f}) rotate({-spin:.1f})"><text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" '
                  f'font-size="{r*0.17:.0f}" fill="#1A1030">{name}</text></g>')
        a0 = a1
    g += f'<circle r="{r*0.16:.0f}" fill="#FFE7B0" stroke="{O}" stroke-width="6"/>'
    return g + '</g>'


def scripture_book(x, y, s, title, open_k=0.0, glow=0.0, t=0.0, col='#7A3A1A'):
    """A bound text with its name on the cover; open_k 0..1 opens it."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    if glow > 0: g += f'<circle r="{330+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    if open_k < 0.05:
        size = 80
        while _f(size).getlength(title) > 320: size -= 4
        g += (f'<rect x="-200" y="-260" width="400" height="520" rx="18" fill="{col}" stroke="{O}" stroke-width="7"/>'
              f'<rect x="-170" y="-230" width="340" height="460" rx="10" fill="none" stroke="#FFD54A" stroke-width="6"/>'
              f'<text x="0" y="20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#FFE7B0">{title}</text>')
    else:
        w = 380 * open_k
        for sx in (-1, 1):
            g += f'<path d="M0 -240 Q{sx*w*0.5:.0f} -280 {sx*w:.0f} -250 L{sx*w:.0f} 250 Q{sx*w*0.5:.0f} 220 0 260Z" fill="#FFF6E0" stroke="{O}" stroke-width="6"/>'
            for j in range(7):
                g += f'<line x1="{sx*40}" y1="{-170+j*56}" x2="{sx*(w-40):.0f}" y2="{-170+j*56}" stroke="#B89A72" stroke-width="8" stroke-linecap="round" opacity="{open_k:.2f}"/>'
        g += f'<line x1="0" y1="-250" x2="0" y2="260" stroke="{O}" stroke-width="6"/>'
    return g + '</g>'


def bar_chart(t, k_list, x0=150, base=1260, w=170, gap=50, unit=170, sandhya=0.0, num_k=None, nums=None):
    """Four yuga bars, heights 4:3:2:1 times unit. k_list grows each bar 0..1.
    sandhya 0..1 adds the dawn and dusk caps (one tenth of the bar on each side) in a lighter shade."""
    g = ''
    for i, (name, col) in enumerate(YUGAS):
        k = k_list[i]
        x = x0 + i * (w + gap)
        h = unit * (4 - i) * ease(k)
        if k > 0:
            g += f'<rect x="{x}" y="{base-h:.0f}" width="{w}" height="{h:.0f}" rx="14" fill="{col}" stroke="{O}" stroke-width="6"/>'
            if sandhya > 0:
                c = unit * (4 - i) * 0.1 * ease(sandhya)
                g += (f'<rect x="{x}" y="{base-h-c:.0f}" width="{w}" height="{c:.0f}" rx="8" fill="#FFF4C2" stroke="{O}" stroke-width="4" opacity=".95"/>'
                      f'<rect x="{x}" y="{base:.0f}" width="{w}" height="{c:.0f}" rx="8" fill="#FFF4C2" stroke="{O}" stroke-width="4" opacity=".95"/>')
        g += f'<text x="{x+w/2}" y="{base+ (unit*0.4+70 if sandhya else 70):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#FFFFFF" stroke="#1A1030" stroke-width="8" paint-order="stroke">{name}</text>'
        if nums and num_k and num_k[i] > 0:
            g += (f'<g transform="translate({x+w/2} {base-h-40:.0f}) scale({num_k[i]:.2f})"><text text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" '
                  f'fill="{col}" stroke="#1A1030" stroke-width="10" paint-order="stroke">{nums[i]}</text></g>')
    return g


def big_number(text, y, k, col='#FFD54A', size=150):
    if k <= 0: return ''
    while _f(size).getlength(text) > 900: size -= 6
    return (f'<g transform="translate(540 {y}) scale({k:.2f})"><text text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" '
            f'fill="{col}" stroke="#1A1030" stroke-width="14" stroke-linejoin="round" paint-order="stroke">{text}</text></g>')


def chip(x, y, k, txt, size=54, col='#FFE7B0', fill='#3C2668'):
    if k <= 0: return ''
    w = _f(size).getlength(txt) + 70
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="{-size*1.05:.0f}" width="{w:.0f}" height="{size*1.95:.0f}" rx="30" fill="{fill}" stroke="#FFD54A" stroke-width="5"/>'
            f'<text y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{txt}</text></g>')


def hoof(x, y, s, lit=1.0):
    """A dharma 'foot' marker: a hoof print that dims when the foot is lost."""
    col = '#F7D060' if lit > 0.5 else '#4A4A6A'
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{0.35+0.65*lit:.2f}"><path d="M-8 -50 Q-60 -40 -56 20 Q-50 60 -8 56Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
            f'<path d="M8 -50 Q60 -40 56 20 Q50 60 8 56Z" fill="{col}" stroke="{O}" stroke-width="5"/></g>')


def deva(t, pose='stand', look=0):
    """A deva: blue skin, yellow cloth, gold crown. Feet at 0,0."""
    return asura(t, '#6F9BD8', '#F2C230', pose, headwear='crown', seed=4, look=look)


def ground(col=GROUND):
    return f'<path d="M0 1500 Q300 1450 600 1480 T1080 1470 V1920 H0Z" fill="{col}"/>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tq = when('लंबा', 'hook')
    s = [cosmos(t, 'g_hk')]
    s.append(f'<circle cx="540" cy="1050" r="{470+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".55"/>')
    s.append(yuga_wheel(540, 1050, 380, t, spin=t * 24, k=popscale(t, a + 0.2), lit=int(t * 1.5) % 4))
    if t > tq:
        k = popscale(t, tq)
        s.append(f'<text x="880" y="{760-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>')
    over = tag('सतयुग से कलियुग', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tq) / 0.3)), 66, '#FFD54A')
    over += tag('कौन सा युग कितना लंबा?', 540, 330, popscale(t, tq), 58, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_four(t):
    a, b = SC['four']['start'], SC['four']['end']
    tk = when('कृत', 'four')
    s = [cosmos(t, 'g_fr', SKY, 60)]
    if t < tk:
        ok = clamp((t - a - 1.0) / 0.8)
        s.append(scripture_book(320, 1150, 0.8, 'विष्णु पुराण', ok, glow=0.6, t=t, col='#1E3A8A'))
        s.append(scripture_book(760, 1150, 0.8, 'मनुस्मृति', ok, glow=0.6, t=t, col='#7A3A1A'))
    else:
        names = ['कृत', 'त्रेता', 'द्वापर', 'कलियुग']
        for i, (nm, col) in enumerate(YUGAS):
            ti = when(names[i], 'four') if i else tk
            k = popscale(t, ti)
            y = 820 + i * 210 + 8 * math.sin(t * 3 + i)
            s.append(chip(540, y, k, nm if i else 'कृत युग = सतयुग', 66, '#1A1030', col))
    over = source_card('विष्णु पुराण  |  मनुस्मृति', clamp((t - a - 0.3) / 0.4) * (1 - clamp((t - tk) / 0.3)), 560)
    over += tag('चार युग', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
    return S.frame('four', t, ''.join(s), over)


def scene_divine(t):
    a, b = SC['divine']['start'], SC['divine']['end']
    tu, td, ty, t3 = when('उत्तरायण'), when('दक्षिणायन'), when('एक साल'), when('तीन सौ साठ')
    if t < ty:
        night = t > td
        s = [cosmos(t, 'g_dv', NIGHT if night else DAY, 80 if night else 0), ground()]
        u = clamp((t - a) / (ty - a))
        ang = math.pi * (1 - u)
        sx, sy = 540 + 400 * math.cos(ang), 1450 - 520 * math.sin(ang)
        if not night:
            s.append(sun_disc(sx, sy, 90, t))
        else:
            s.append(f'<circle cx="760" cy="620" r="70" fill="#FFF6D8" stroke="{O}" stroke-width="5"/><circle cx="790" cy="600" r="64" fill="#0B2447"/>')
        s.append(put(540, 1780, 0.7, deva(t, 'pray' if night else 'raise')))
        s.append(chip(540, 760, popscale(t, tu) * (1 - clamp((t - td) / 0.3)), 'उत्तरायण = देवताओं का दिन', 50))
        s.append(chip(540, 760, popscale(t, td), 'दक्षिणायन = देवताओं की रात', 50))
    else:
        s = [cosmos(t, 'g_dv2', SKY, 60)]
        k = popscale(t, ty)
        s.append(chip(540, 820, k, '1 मानव वर्ष', 70, '#1A1030', '#A8C0E8'))
        s.append(f'<text x="540" y="1010" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{110*k:.0f}" fill="#FFFFFF">=</text>')
        s.append(chip(540, 1140, k, '1 दिव्य दिन-रात', 70, '#1A1030', '#F7D060'))
        if t > t3:
            k3 = popscale(t, t3)
            s.append(chip(540, 1380, k3, '1 दिव्य वर्ष = 360 मानव वर्ष', 56, '#FFE7B0'))
            for i in range(12):
                uu = ((t - t3) * 0.5 + i / 12) % 1
                s.append(f'<circle cx="{120+i*76}" cy="{1560-200*uu:.0f}" r="8" fill="#FFF4C2" opacity="{(1-uu)*k3:.2f}"/>')
    over = tag('देवताओं के वर्ष', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    return S.frame('divine', t, ''.join(s), over)


def scene_lengths(t):
    a, b = SC['lengths']['start'], SC['lengths']['end']
    ts = [when('चार हज़ार', 'lengths'), when('तीन हज़ार', 'lengths'), when('दो हज़ार', 'lengths'), when('एक हज़ार', 'lengths')]
    s = [cosmos(t, 'g_ln', SKY, 50)]
    ks = [clamp((t - x) / 0.8) for x in ts]
    s.append(bar_chart(t, ks, num_k=[popscale(t, x + 0.6) for x in ts], nums=['4000', '3000', '2000', '1000']))
    over = tag('दिव्य वर्षों में', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    return S.frame('lengths', t, ''.join(s), over)


def scene_sandhya(t):
    a, b = SC['sandhya']['start'], SC['sandhya']['end']
    tsa, tj, te = when('संध्या', 'sandhya'), when('जितने'), when('दोनों ओर', 'sandhya')
    dawn = ('#1E2A5A', '#5A6AA8', '#E8B07A')
    s = [cosmos(t, 'g_sd', dawn, 30)]
    sk = clamp((t - tsa) / 0.8)
    s.append(bar_chart(t, [1, 1, 1, 1], base=1240, unit=150, sandhya=sk))
    if t > te:
        k = popscale(t, te)
        s.append(chip(270, 560, k, '+400 +400', 52, '#1A1030', '#F7D060'))
        s.append(chip(810, 560, popscale(t, when('सौ-सौ')), '+100 +100', 52, '#1A1030', '#8A7AA8'))
    over = tag('संध्या और संध्यांश', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tj) / 0.3)), 62, '#FFD54A')
    over += tag('हज़ार का युग = सौ की संध्या', 540, 330, popscale(t, tj), 54)
    return S.frame('sandhya', t, ''.join(s), over)


def scene_total(t):
    a, b = SC['total']['start'], SC['total']['end']
    tm, th, tk = when('महायुग', 'total'), when('तैंतालीस'), when('अकेला')
    s = [cosmos(t, 'g_tt', NIGHT, 120)]
    u = ease(clamp((t - a) / 2.0))
    s.append(f'<circle cx="540" cy="1150" r="{420+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity="{0.5*u:.2f}"/>')
    s.append(yuga_wheel(540, 1150, 300, t, spin=t * 18, k=u, lit=3 if t > tk else None))
    s.append(big_number('12,000 दिव्य वर्ष', 720, popscale(t, a + 1.0) * (1 - clamp((t - th) / 0.3))))
    s.append(big_number('43,20,000 वर्ष', 720, popscale(t, th) * (1 - clamp((t - tk) / 0.3)), '#FFFFFF'))
    s.append(big_number('कलियुग: 4,32,000 वर्ष', 720, popscale(t, tk), '#C8B8F0', 120))
    over = tag('महायुग', 540, 330, popscale(t, tm), 84, '#FFD54A')
    return S.frame('total', t, ''.join(s), over)


def scene_dharma(t):
    a, b = SC['dharma']['start'], SC['dharma']['end']
    tf, te = when('चारों पैरों'), when('एक पैर')
    s = [cosmos(t, 'g_dh', DAY, 0), ground()]
    s.append(f'<circle cx="540" cy="1280" r="{330+14*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".6"/>')
    s.append(bull(t, 600, 1520, 0.9, graze=0.0, glow=0.4))
    lost = 0
    if t > te:
        lost = min(3, int((t - te) / 1.1) + 1)
    for i in range(4):
        lit = 0.0 if i >= 4 - lost else 1.0
        s.append(hoof(210 + i * 220, 900, 1.0 + 0.06 * math.sin(t * 4 + i), lit))
        s.append(f'<text x="{210+i*220}" y="1020" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="46" fill="#FFFFFF" stroke="#1A1030" stroke-width="8" paint-order="stroke">{YUGAS[i][0] if t > te else ""}</text>')
    over = source_card('मनुस्मृति 1.81 से 1.82', clamp((t - a - 0.3) / 0.4) * (1 - clamp((t - tf) / 0.3)), 560)
    over += tag('धर्म के चार पैर', 540, 330, popscale(t, tf) * (1 - clamp((t - te) / 0.3)), 70, '#FFD54A')
    over += tag('हर युग में एक पैर कम', 540, 330, popscale(t, te), 58)
    return S.frame('dharma', t, ''.join(s), over)


def scene_life(t):
    a, b = SC['life']['start'], SC['life']['end']
    tq = when('चौथाई')
    s = [cosmos(t, 'g_lf', SKY, 30), ground()]
    s.append(_pr.tree(130, 1520, 1.0, t) + _pr.tree(960, 1520, 0.9, t))
    s.append(put(540, 1720, 0.82, rishi(t, 'raise' if t < tq else 'stand', glow=0.3)))
    s.append(big_number('400 वर्ष', 760, popscale(t, a + 0.8)))
    if t > tq:
        for i in range(4):
            k = clamp((t - tq - i * 0.5) / 0.4)
            h = 260 * (4 - i) / 4 * ease(k)
            s.append(f'<rect x="{90+i*60}" y="{1500-h:.0f}" width="44" height="{h:.0f}" rx="8" fill="{YUGAS[i][1]}" stroke="{O}" stroke-width="4"/>')
    over = tag('सतयुग की आयु', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tq) / 0.3)), 70, '#FFD54A')
    over += tag('हर युग में एक चौथाई कम', 540, 330, popscale(t, tq), 56)
    return S.frame('life', t, ''.join(s), over)


def scene_brahma(t):
    a, b = SC['brahma']['start'], SC['brahma']['end']
    tm = when('इकहत्तर')
    s = [cosmos(t, 'g_bm', SKY, 70)]
    s.append(f'<circle cx="540" cy="1300" r="{430+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".6"/>')
    s.append(lotus(540, 1760, 5.0))
    s.append(put(540, 1730, 0.78, brahma(t, 'stand', glow=0.4)))
    # little wheels ticking past: each one a great age
    n = int(clamp((t - a) / (tm - a)) * 40) if t < tm else 40
    for i in range(n):
        x = 90 + (i % 10) * 100
        y = 560 + (i // 10) * 90
        s.append(yuga_wheel(x, y, 30, t, spin=t * 60 + i * 9, k=1.0, labels=False))
    over = tag('1000 महायुग = ब्रह्मा का एक दिन', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tm) / 0.3)), 50, '#FFD54A')
    over += tag('71 से कुछ अधिक महायुग = मन्वंतर', 540, 330, popscale(t, tm), 46)
    return S.frame('brahma', t, ''.join(s), over)


def scene_kali(t):
    a, b = SC['kali']['start'], SC['kali']['end']
    tk, tm = when('कलियुग', 'kali'), when('मान्यता')
    dark = ('#0A0818', '#1E1838', '#3A2E5A')
    s = [cosmos(t, 'g_kl', SKY if t < tk else dark, 60), ground('#1E3A5A' if t < tk else '#2A2440')]
    u = ease(clamp((t - (tk - 1.6)) / 1.6))
    if u < 1:
        s.append(f'<g opacity="{1-u:.2f}"><circle cx="540" cy="1200" r="{360+20*math.sin(t*3):.0f}" fill="url(#halo)"/>'
                 + put(540, 1700 - 500 * u, 0.82, krishna(t, pose='namaste')) + '</g>')
    if t > tk:
        k = popscale(t, tk)
        s.append(yuga_wheel(540, 1180, 300 * k, t, spin=t * 12, k=1.0, lit=3))
    over = source_card('विष्णु पुराण, भाग 5, अध्याय 38', clamp((t - a - 0.3) / 0.4) * (1 - clamp((t - tk) / 0.3)), 560)
    over += tag('कलियुग का आरंभ', 540, 330, popscale(t, tk) * (1 - clamp((t - tm) / 0.3)), 66, '#FFD54A')
    over += tag('मान्यता: अभी कलियुग', 540, 330, popscale(t, tm), 60)
    return S.frame('kali', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tg = when('युगों की गिनती', 'end')
    s = [cosmos(t, 'g_en', NIGHT, 120)]
    if t < tg:
        ks = [clamp((t - a - i * 0.4) / 0.6) for i in range(4)]
        s.append(bar_chart(t, ks, num_k=[1] * 4, nums=['4000', '3000', '2000', '1000']))
    else:
        s.append(f'<circle cx="540" cy="1150" r="{460+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".6"/>')
        s.append(yuga_wheel(540, 1150, 380, t, spin=t * 30, k=popscale(t, tg), lit=int(t * 2) % 4))
    over = tag('छोटा, और धर्म में कमज़ोर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tg) / 0.3)), 58)
    over += tag('युगों की गिनती', 540, 330, popscale(t, tg), 76, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'four': scene_four, 'divine': scene_divine, 'lengths': scene_lengths, 'sandhya': scene_sandhya,
          'total': scene_total, 'dharma': scene_dharma, 'life': scene_life, 'brahma': scene_brahma, 'kali': scene_kali, 'end': scene_end}
