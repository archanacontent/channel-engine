import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, place, shiva_stand, shiva_meditate


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_g1 = _load('g1scenes', '/home/claude/ganga1/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_nk = _load('nkscenes', '/home/claude/nachiketa/scenes.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_nl = _load('nlscenes', '/home/claude/neelkanth/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
bhagiratha, ganga_fall, gen_row, underworld, sagara_son = _g1.bhagiratha, _g1.ganga_fall, _g1.gen_row, _g1.underworld, _g1.sagara_son
brahma, yajna, ash_bed, counter_big, five_fires = _g1.brahma, _g1.yajna, _g1.ash_bed, _g1.counter_big, _g1.five_fires
rishi, gandharva = _pr.rishi, _pr.gandharva
chariot, ocean, deva = _sv.chariot, _nl.ocean, _mk.deva

S = Story('/home/claude/ganga2/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# shiva palette (brand.yaml); the previous video (Ganga's descent, Part 1) used sages
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
DAWN = ('#1E2250', '#4A4A8A', '#9A8AB8')
HIMA = ('#2E2260', '#5A5A9A', '#B8C8E8')


# ---------------- characters and props (reusable) ----------------
def ganga_devi(t, **kw):
    """Goddess Ganga: white saree with a river-blue border, crown. Feet at 0,0."""
    return woman(t, '#F2D3B0', '#EEF6FA', '#3A9AD0', crown=True, **kw)


def jahnu(t, pose='stand', look=0, glow=0.0):
    """Sage Jahnu: bearded, white cloth, orange turban (same build as rishi). Feet at 0,0."""
    return rishi(t, pose, look, glow)


def jata_swirl(t, k=1.0, spin=1.0):
    """Ganga caught in Shiva's matted hair: water rings around the jata, in shiva_stand model space."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}">'
    cx, cy = 270, 840
    for i in range(4):
        rx, ry = 120 + 40 * i, 46 + 14 * i
        off = (t * 220 * spin + i * 90) % 360
        g += (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*k:.0f}" ry="{ry*k:.0f}" fill="none" stroke="#8FD0EA" stroke-width="{16-3*i}" '
              f'stroke-dasharray="60 40" stroke-dashoffset="{off:.0f}" opacity=".9"/>')
    for i in range(10):
        a = t * 3 * spin + i * 0.63
        g += f'<circle cx="{cx+190*k*math.cos(a):.0f}" cy="{cy+70*k*math.sin(a):.0f}" r="9" fill="#E8F8FF"/>'
    return g + '</g>'


def shiva_jata(x, y, s, t, k=0.0, spin=1.0, eyes='open'):
    """Shiva standing with Ganga whirling in his hair (k 0..1)."""
    return place(x, y, s, shiva_stand(t, eyes=eyes) + jata_swirl(t, k, spin))


def lake(x, y, s, t, k=1.0):
    """Bindusaras: an oval Himalayan lake with ripples."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse rx="260" ry="90" fill="url(#river)" stroke="{O}" stroke-width="6"/>'
    for i in range(3):
        u = (t * 0.6 + i / 3) % 1
        g += f'<ellipse rx="{60+180*u:.0f}" ry="{20+60*u:.0f}" fill="none" stroke="#E8F8FF" stroke-width="4" opacity="{1-u:.2f}"/>'
    return g + '</g>'


def stream(x0, y0, x1, y1, t, k=1.0, w=40, bend=0):
    """A river band drawn from (x0,y0) toward (x1,y1); k 0..1 is how far it has run."""
    if k <= 0: return ''
    ex, ey = x0 + (x1 - x0) * ease(k), y0 + (y1 - y0) * ease(k)
    mx, my = (x0 + ex) / 2 + bend, (y0 + ey) / 2
    d = f'M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}'
    return (f'<path d="{d}" fill="none" stroke="#2F7598" stroke-width="{w+10}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#8FD0EA" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="30 50" stroke-dashoffset="{-t*160:.0f}" opacity=".8"/>')


def fish(x, y, s, ang=0, col='#F2A65A'):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})"><path d="M-40 0 Q0 -26 40 0 Q0 26 -40 0Z" fill="{col}" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-40 0 L-62 -18 L-62 18Z" fill="{col}" stroke="{O}" stroke-width="4"/><circle cx="22" cy="-4" r="4" fill="{O}"/></g>')


def turtle(x, y, s, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})">'
            + ''.join(f'<ellipse cx="{dx}" cy="{dy}" rx="14" ry="9" fill="#7AAA5A" stroke="{O}" stroke-width="3"/>' for dx, dy in ((-34, -24), (34, -24), (-34, 24), (34, 24)))
            + f'<circle cx="54" cy="0" r="14" fill="#7AAA5A" stroke="{O}" stroke-width="3"/><ellipse rx="48" ry="34" fill="#4E7A3A" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-24 -10 L0 -22 L24 -10 L24 10 L0 22 L-24 10Z" fill="none" stroke="#2E4A22" stroke-width="3"/></g>')


def river_dolphin(x, y, s, ang=0):
    """Ganges river dolphin (सूँस): grey, long beak."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})"><path d="M-70 0 Q-10 -34 50 -6 L100 -4 L100 4 L50 8 Q-10 30 -70 0Z" fill="#9AA8B8" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-70 0 L-96 -20 L-90 0 L-96 20Z" fill="#9AA8B8" stroke="{O}" stroke-width="4"/><path d="M-6 -22 L10 -42 L18 -18Z" fill="#9AA8B8" stroke="{O}" stroke-width="3"/>'
            f'<circle cx="40" cy="-6" r="3.5" fill="{O}"/></g>')


def realms(t, k=1.0):
    """Three bands for Tripathaga: heaven, earth, underworld, with one river running through all three."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}">'
    for i, (col, txt) in enumerate((('#4A4A8A', 'स्वर्ग'), ('#3E6A4A', 'पृथ्वी'), ('#4A3220', 'पाताल'))):
        y = 560 + i * 300
        g += f'<rect x="90" y="{y}" width="900" height="280" rx="30" fill="{col}" stroke="#FFD54A" stroke-width="5"/>'
        g += f'<text x="150" y="{y+70}" font-family="{FONT}" font-weight="700" font-size="52" fill="#FFE7B0">{txt}</text>'
    g += stream(760, 560, 700, 1420, t, clamp(k * 1.2), 48, 120)
    return g + '</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tj, tn = when('जटाओं', 'hook'), when('जाह्नवी', 'hook')
    s = [sky(*SKY, 'g_hk'), stars(t, 3, 60, 900), f'<path d="M0 1500 Q540 1440 1080 1500 V1920 H0Z" fill="{GROUND}"/>']
    s.append(cloud(540, 300, 2.4, '#D8E8FF'))
    s.append(ganga_fall(540, 350, 1000, t, clamp((t - a - 0.2) / 1.2), 200))
    s.append(shiva_jata(540, 1820, 0.95, t, clamp((t - tj) / 0.8)))
    if t > tn:
        k = clamp((t - tn) / 0.6)
        s.append(f'<rect width="1080" height="1920" fill="#0E0820" opacity="{0.35*k:.2f}"/>')
    over = tag('गंगा, शिव की जटाओं में?', 540, 520, popscale(t, tj) * (1 - clamp((t - tn) / 0.3)), 54, '#FFD54A')
    over += tag('नाम: जाह्नवी?', 540, 520, popscale(t, tn), 66, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tp = when('पिछले भाग')
    s = [_g1._rk.mountain_bg(t, 'g_in', SKY)]
    if t < tp:
        s.append(put(540, 1860, 0.66, bhagiratha(t, 'tapas', glow=0.4)))
    else:
        s.append(f'<g opacity="{clamp((t-tp)/0.5):.2f}">' + cloud(700, 1150, 2.0, '#FFF4E0') + put(700, 1210, 0.56, brahma(t, 'raise', glow=0.4)) + '</g>')
        s.append(put(260, 1860, 0.62, bhagiratha(t, 'pray', look=5)))
    over = tag('गंगा अवतरण, भाग 2', 540, 330, popscale(t, a + 0.3), 64, '#FFD54A')
    over += source_card('वाल्मीकि रामायण, बालकांड 43 और 44', clamp((t - a - 0.8) / 0.4) * (1 - clamp((t - tp) / 0.4)), 560)
    over += tag('केवल शिव संभाल सकते हैं', 540, 520, popscale(t, when('केवल', 'intro')), 52)
    return S.frame('intro', t, ''.join(s), over)


def scene_toe(t):
    a, b = SC['toe']['start'], SC['toe']['end']
    ty, ts = when('एक वर्ष'), when('शिव जी', 'toe')
    s = [_g1._rk.mountain_bg(t, 'g_to', HIMA)]
    wob = 2.5 * math.sin(t * 2.2)
    x = 330 if t > ts else 540
    s.append(f'<g transform="rotate({wob:.2f} {x} 1800)">' + put(x, 1800, 0.66, bhagiratha(t, 'tapas', glow=0.25)) + '</g>')
    s.append(f'<circle cx="{x}" cy="1800" r="{26+6*math.sin(t*5):.0f}" fill="none" stroke="#FFD54A" stroke-width="6"/>')
    if t < ts:
        k = clamp((t - ty) / 2.5)
        if k > 0:
            s.append(f'<g transform="translate(860 900)"><circle r="96" fill="none" stroke="#3C2668" stroke-width="18"/>'
                     f'<circle r="96" fill="none" stroke="#FFD54A" stroke-width="14" stroke-dasharray="{603*k:.0f} 603" transform="rotate(-90)"/>'
                     f'<text y="18" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#FFE7B0">1 वर्ष</text></g>')
    else:
        k = clamp((t - ts) / 0.7)
        s.append(f'<g opacity="{k:.2f}"><circle cx="800" cy="1300" r="{360+20*math.sin(t*3):.0f}" fill="url(#halo)"/>' + place(800, 1820, 0.72, shiva_stand(t, look=-4)) + '</g>')
    over = tag('अंगूठे पर तप', 540, 330, popscale(t, ty) * (1 - clamp((t - ts) / 0.3)), 66, '#FFD54A')
    over += tag('शिव जी प्रसन्न', 540, 330, popscale(t, ts), 66, '#FFD54A')
    return S.frame('toe', t, ''.join(s), over)


def scene_pride(t):
    a, b = SC['pride']['start'], SC['pride']['end']
    tp = when('पाताल', 'pride')
    s = [sky(*DAWN, 'g_pd'), stars(t, 5, 40, 700)]
    for i, x in enumerate((180, 540, 900)):
        s.append(cloud(x + 20 * math.sin(t + i), 1250, 1.8, '#B8C8E8', 0.8))
    rise = ease(clamp((t - a) / 1.0))
    s.append(f'<g opacity="{rise:.2f}">' + put(540, 1250 - 60 * rise, 0.7, ganga_devi(t, pose='point', mouth='smile', glow=0.3)) + '</g>')
    for i in range(5):
        u = (t * 0.9 + i / 5) % 1
        s.append(f'<path d="M{80+i*200} {1340+40*u:.0f} q50 -60 100 0 t100 0" fill="none" stroke="#8FD0EA" stroke-width="12" opacity="{1-u:.2f}" stroke-linecap="round"/>')
    if t > tp:
        k = clamp((t - tp) / 0.8)
        s.append(f'<rect x="0" y="1420" width="1080" height="500" fill="#120C0A" opacity="{0.8*k:.2f}"/>')
        s.append(f'<g transform="translate(540 {1520+80*k:.0f})" opacity="{k:.2f}"><path d="M-60 0 L60 0 L60 120 L120 120 L0 260 L-120 120 L-60 120Z" fill="#8FD0EA" stroke="{O}" stroke-width="6"/></g>')
    over = tag('गंगा का अभिमान', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 66, '#FFD54A')
    over += tag('शिव को भी पाताल तक?', 540, 330, popscale(t, tp), 58)
    return S.frame('pride', t, ''.join(s), over)


def scene_locks(t):
    a, b = SC['locks']['start'], SC['locks']['end']
    tk, tj, ty, tr = when('क्रोध', 'locks'), when('जटाओं', 'locks'), when('कई वर्षों'), when('रास्ता')
    s = [sky(*SKY, 'g_lk'), stars(t, 7, 60, 900)]
    s.append(cloud(540, 240, 2.4, '#D8E8FF'))
    fall_k = clamp((t - a) / 1.0) * (1 - clamp((t - tj - 0.6) / 0.6))
    s.append(ganga_fall(540, 290, 930, t, fall_k, 220))
    if t > tk:
        s.append(f'<circle cx="540" cy="1050" r="{420+30*math.sin(t*6):.0f}" fill="url(#redglow)" opacity="{0.6*clamp((t-tk)/0.4)*(1-clamp((t-ty)/0.6)):.2f}"/>')
    sw = clamp((t - tj) / 0.8)
    s.append(shiva_jata(540, 2140, 1.35, t, sw, spin=1.6 if t > ty else 1.0, eyes='open'))
    if t > tr:
        for i, ang in enumerate((-40, 0, 40)):
            s.append(f'<g transform="translate(540 980) rotate({ang})"><path d="M0 -280 L0 -340" stroke="#FFD54A" stroke-width="10" stroke-linecap="round" opacity="{clamp((t-tr)/0.3):.2f}"/>'
                     f'<path d="M-24 -364 L24 -316 M24 -364 L-24 -316" stroke="#D0353A" stroke-width="10" stroke-linecap="round" opacity="{clamp((t-tr-0.2*i)/0.3):.2f}"/></g>')
    over = tag('शिव का क्रोध', 540, 330, popscale(t, tk) * (1 - clamp((t - tj) / 0.3)), 66, '#FF8A6A')
    over += tag('गंगा जटाओं में बंद', 540, 330, popscale(t, tj) * (1 - clamp((t - ty) / 0.3)), 60, '#FFD54A')
    over += tag('कई वर्ष', 540, 330, popscale(t, ty), 76, '#FFD54A')
    return S.frame('locks', t, ''.join(s), over)


def scene_release(t):
    a, b = SC['release']['start'], SC['release']['end']
    tb = when('बिंदु सरोवर')
    s = [_g1._rk.mountain_bg(t, 'g_rl', HIMA)]
    if t < tb - 0.2:
        s.append(put(540, 1800, 0.66, bhagiratha(t, 'tapas', glow=0.3 + 0.15 * math.sin(t * 3))))
        s.append(five_fires(540, 1720, t, clamp((t - a - 0.4) / 0.6)))
    else:
        k = clamp((t - tb) / 1.2)
        s.append(shiva_jata(320, 1500, 0.8, t, 1.0 - 0.6 * k))
        s.append(stream(400, 760, 760, 1560, t, k, 34, 140))
        s.append(lake(760, 1640, 1.0, t, clamp((t - tb - 0.6) / 0.6)))
        s.append(put(180, 1880, 0.4, bhagiratha(t, 'pray', look=6)))
    over = tag('फिर से तप', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 70, '#FFD54A')
    over += tag('बिंदु सरोवर', 540, 330, popscale(t, tb), 70)
    return S.frame('release', t, ''.join(s), over)


def scene_seven(t):
    a, b = SC['seven']['start'], SC['seven']['end']
    tsv = when('सात धाराओं')
    east = [when(n) for n in ('ह्लादिनी', 'पावनी', 'नलिनी')]
    west = [when(n) for n in ('सुचक्षु', 'सीता', 'सिंधु')]
    t7 = when('सातवीं धारा')
    s = [sky(*HIMA, 'g_sv'), f'<path d="M0 760 L240 520 L380 620 L540 440 L700 620 L860 500 L1080 760Z" fill="#4A4A7A" stroke="{O}" stroke-width="5"/>',
         '<path d="M500 500 L540 440 L580 500 L560 494 L540 476 L520 494Z" fill="#E8E4F4"/>', f'<rect x="0" y="760" width="1080" height="1160" fill="{GROUND}"/>']
    s.append(lake(540, 860, 0.9, t, 1.0))
    names_e, names_w = ('ह्लादिनी', 'पावनी', 'नलिनी'), ('सुचक्षु', 'सीता', 'सिंधु')
    for i in range(3):
        ke = clamp((t - east[i]) / 0.8) if t > tsv else 0
        s.append(stream(620, 880, 1040, 1040 + i * 190, t, ke, 26, 60))
        kw_ = clamp((t - west[i]) / 0.8) if t > tsv else 0
        s.append(stream(460, 880, 40, 1040 + i * 190, t, kw_, 26, -60))
        for x, y, nm, kk, anchor in ((750, 1200 + i * 140, names_e[i], ke, "middle"), (330, 1200 + i * 140, names_w[i], kw_, "middle")):
            if kk > 0:
                s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-weight="700" font-size="46" opacity="{min(1,kk*2):.2f}" fill="#FFE7B0" stroke="{O}" stroke-width="6" paint-order="stroke">{nm}</text>')
    k7 = clamp((t - t7) / 1.4)
    s.append(stream(540, 920, 540, 1500, t, k7, 34, 0))
    if t > t7:
        s.append(chariot(500 + 40 * math.sin(t), 1560 + 200 * ease(clamp((t - t7) / 1.4)), 0.55, t))
    over = tag('सात धाराएँ', 540, 330, popscale(t, tsv) * (1 - clamp((t - east[0]) / 0.3)), 70, '#FFD54A')
    over += tag('पूर्व की ओर तीन', 540, 330, popscale(t, east[0]) * (1 - clamp((t - west[0]) / 0.3)), 60)
    over += tag('पश्चिम की ओर तीन', 540, 330, popscale(t, west[0]) * (1 - clamp((t - t7) / 0.3)), 60)
    over += tag('सातवीं: भगीरथ के पीछे', 540, 330, popscale(t, t7), 56, '#FFD54A')
    return S.frame('seven', t, ''.join(s), over)


def scene_fall(t):
    a, b = SC['fall']['start'], SC['fall']['end']
    td = when('देवता', 'fall')
    s = [sky(*DAWN, 'g_fl'), stars(t, 9, 40, 600)]
    s.append(cloud(540, 300, 2.6, '#D8E8FF'))
    s.append(ganga_fall(540, 360, 1920, t, 1.0, 360))
    r = random.Random(4)
    for i in range(12):
        u = (t * 0.45 + i / 12) % 1
        x = 400 + r.uniform(0, 280)
        y = 380 + 1500 * u
        kind = i % 3
        ang = 90 + 30 * math.sin(t * 3 + i)
        s.append([fish(x, y, 0.9, ang, ['#F2A65A', '#E8D07A', '#F27A5A'][i % 3]), turtle(x, y, 0.7, ang), river_dolphin(x, y, 0.7, ang)][kind])
    if t > td:
        k = clamp((t - td) / 0.8)
        for i, (x, y) in enumerate(((150, 900), (930, 900), (150, 1400), (930, 1400))):
            fig = deva(t, i, 'pray') if i < 2 else (gandharva(t, i, 'pray') if i == 2 else rishi(t, 'pray', look=-5))
            s.append(f'<g opacity="{k:.2f}">' + cloud(x, y + 10, 1.0, '#F4EEFF') + put(x, y, 0.3, fig) + '</g>')
    over = tag('मछलियाँ, कछुए, सूँस', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - td) / 0.3)), 56)
    over += tag('देवता देखते रहे', 540, 330, popscale(t, td), 62, '#FFD54A')
    return S.frame('fall', t, ''.join(s), over)


def scene_jahnu(t):
    a, b = SC['jahnu']['start'], SC['jahnu']['end']
    tf, td = when('यज्ञ स्थल'), when('पी', 'jahnu')
    s = [sky(*DAWN, 'g_jh'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="#3E5A4A"/>']
    s.append(yajna(700, 1500, t, 1.0))
    flood = clamp((t - tf) / 1.2) * (1 - clamp((t - td - 0.3) / 1.6))
    s.append(put(320, 1820, 0.66, jahnu(t, 'raise' if t > td else 'pray', look=4, glow=0.3 if t > td else 0)))
    if flood > 0:
        s.append(f'<path d="M1080 {1900-500*flood:.0f} Q700 {1860-560*flood:.0f} {1080-1080*min(1,flood*1.3):.0f} {1900-420*flood:.0f} V1920 H1080Z" fill="#8FD0EA" opacity=".85"/>')
    if t > td and flood > 0.05:
        for i in range(8):
            u = ((t - td) * 1.2 + i / 8) % 1
            x0, y0 = 700 + 200 * (i % 4), 1700
            s.append(f'<circle cx="{x0+(320-x0)*u:.0f}" cy="{y0+(1360-y0)*u:.0f}" r="{12*(1-u)+4:.0f}" fill="#E8F8FF" opacity="{flood:.2f}"/>')
    over = tag('जह्नु ऋषि का यज्ञ', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - td) / 0.3)), 60, '#FFD54A')
    over += tag('सारी गंगा पी ली!', 540, 330, popscale(t, td), 66)
    return S.frame('jahnu', t, ''.join(s), over)


def scene_jahnavi(t):
    a, b = SC['jahnavi']['start'], SC['jahnavi']['end']
    te, tn = when('कानों'), when('जाह्नवी', 'jahnavi')
    s = [sky(*DAWN, 'g_jv'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="#3E5A4A"/>']
    s.append(put(540, 1820, 0.8, jahnu(t, 'raise' if t > te else 'stand', glow=0.4)))
    if t < te:
        for i, x in enumerate((140, 940)):
            s.append(cloud(x, 1000, 1.1, '#F4EEFF') + put(x, 990, 0.32, deva(t, i, 'pray')))
    else:
        k = clamp((t - te) / 1.0)
        hy = 1820 - 700 * 0.8
        s.append(stream(540 - 56, hy, 80, 1700, t, k, 30, -80) + stream(540 + 56, hy, 1000, 1700, t, k, 30, 80))
    if t > tn:
        s.append(f'<g opacity="{clamp((t-tn)/0.5):.2f}">' + cloud(830, 1300, 1.2, '#F4EEFF') + put(830, 1290, 0.4, ganga_devi(t, pose='namaste', look=-5, glow=0.4)) + '</g>')
    over = tag('स्तुति', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - te) / 0.3)), 70, '#FFD54A')
    over += tag('कानों से बाहर', 540, 330, popscale(t, te) * (1 - clamp((t - tn) / 0.3)), 66)
    over += tag('जाह्नवी = जह्नु की पुत्री', 540, 330, popscale(t, tn), 54, '#FFD54A')
    return S.frame('jahnavi', t, ''.join(s), over)


def scene_ocean(t):
    a, b = SC['ocean']['start'], SC['ocean']['end']
    tp, tr, ts = when('पाताल', 'ocean'), when('राख', 'ocean'), when('स्वर्ग', 'ocean')
    if t < tp:
        s = [sky(*DAWN, 'g_oc'), f'<rect x="0" y="1100" width="1080" height="820" fill="#3E5A4A"/>']
        s.append(ocean(t, 1100))
        u = ease(clamp((t - a) / 2.5))
        s.append(chariot(200 + 500 * u, 1500, 0.6, t))
        s.append(stream(-40, 1700, 100 + 500 * u, 1600, t, 1.0, 60, 0))
    else:
        s = [underworld(t, 'g_oc2')]
        k = clamp((t - tr) / 0.8)
        s.append(ganga_fall(540, 0, 1700, t, clamp((t - tp) / 0.8), 220))
        s.append(ash_bed(540, 1820, 1.3, t, 1.0 - k))
        if t > ts:
            r = random.Random(3)
            for i in range(26):
                u = ((t - ts) * 0.5 + i / 26) % 1
                s.append(f'<circle cx="{r.uniform(160,920):.0f}" cy="{1800-1500*u:.0f}" r="{r.uniform(6,14):.0f}" fill="#FFF4C2" opacity="{(1-u)*clamp((t-ts)/0.4):.2f}"/>')
    over = tag('सागर तक', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 70)
    over += tag('राख को छुआ गंगा जल', 540, 330, popscale(t, tr) * (1 - clamp((t - ts) / 0.3)), 56, '#FFD54A')
    over += tag('60,000 को स्वर्ग', 540, 330, popscale(t, ts), 64, '#FFD54A')
    return S.frame('ocean', t, ''.join(s), over)


def scene_names(t):
    a, b = SC['names']['start'], SC['names']['end']
    tb, tt = when('भागीरथी'), when('तीनों लोकों')
    s = [sky(*SKY, 'g_nm'), stars(t, 11, 80, 1900)]
    if t < tt:
        s.append(cloud(720, 1220, 2.0, '#FFF4E0') + put(720, 1280, 0.6, brahma(t, 'raise', glow=0.5)))
        s.append(put(260, 1860, 0.64, bhagiratha(t, 'pray', look=5)))
        s.append(counter_big(540, 640, 'भागीरथी', popscale(t, tb), 120))
    else:
        s.append(realms(t, clamp((t - tt) / 0.6)))
    over = tag('ब्रह्मा जी का आशीर्वाद', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tt) / 0.3)), 56)
    over += tag('त्रिपथगा: तीनों लोकों में', 540, 330, popscale(t, tt), 54, '#FFD54A')
    return S.frame('names', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb, tp = when('भगीरथ', 'end'), when('पूर्ण')
    s = [_g1._rk.mountain_bg(t, 'g_en', HIMA)]
    s.append(stream(540, 700, 540, 1920, t, 1.0, 120, 160))
    ks = [clamp((t - a - 0.3 - i * 0.6) / 0.4) for i in range(3)] + [clamp((t - tb) / 0.4)]
    s.append('<g transform="translate(540 1000) scale(0.86) translate(-540 -1000)">' + gen_row(t, ks, hl=3 if t > tb else None, y=1000) + '</g>')
    if t > tp:
        s.append(f'<circle cx="540" cy="1200" r="{460+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{0.6*clamp((t-tp)/0.6):.2f}"/>')
    over = tag('भगीरथ ने कर दिखाया', 540, 330, popscale(t, tb) * (1 - clamp((t - tp) / 0.3)), 60, '#FFD54A')
    over += tag('गंगा अवतरण कथा पूर्ण', 540, 330, popscale(t, tp), 60, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'toe': scene_toe, 'pride': scene_pride, 'locks': scene_locks,
          'release': scene_release, 'seven': scene_seven, 'fall': scene_fall, 'jahnu': scene_jahnu, 'jahnavi': scene_jahnavi,
          'ocean': scene_ocean, 'names': scene_names, 'end': scene_end}
