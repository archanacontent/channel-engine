import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f, stars


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vd = _load('vdscenes', '/home/claude/vidura/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_bb = _load('bbscenes', '/home/claude/barbarik/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_km = _load('kmscenes', '/home/claude/kamakhya/scenes.py')
word_list, number_badge = _vd.word_list, _vd.number_badge
tree, water = _pr.tree, _pr.water
hill, temple, calendar_card = _bb.hill, _hh.temple, _km.calendar_card

S = Story('/home/claude/ayyappa1/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ekadashi palette (brand.yaml): green forest of Sabarimala; the previous video (Vidura) used temple
SKY = ('#0E2A1E', '#1E5A3A', '#6FAF6A')
GROUND, ACCENT = '#2E6B3A', '#F7E07A'
DAWN = ('#1E2A4A', '#8A5A6A', '#F2B27A')


# ---------------- characters and props (reusable) ----------------
def ayyappa(t, glow=0.0, eyes_open=True):
    """Lord Ayyappa seated in the Sabarimala posture: knees raised and held by a yoga-patta band, right hand in
    chin mudra, gold crown and ochre dhoti. Feet (seat) at 0,0, about 760 tall."""
    s=[]
    if glow: s.append(f'<ellipse cx="0" cy="-430" rx="{280+160*glow:.0f}" ry="{440+140*glow:.0f}" fill="url(#halo)" opacity="{min(1,glow):.2f}"/>')
    sk='#D9A06A'
    # seat
    s.append(f'<rect x="-210" y="-40" width="420" height="60" rx="16" fill="#E2A93B" stroke="{O}" stroke-width="6"/>')
    # shins and feet (squatting, knees up)
    for sx in (-1,1):
        s.append(f'<path d="M{sx*40} -40 L{sx*150} -40 L{sx*170} -250 L{sx*90} -270Z" fill="{sk}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>')
        s.append(f'<ellipse cx="{sx*95}" cy="-40" rx="62" ry="20" fill="{sk}" stroke="{O}" stroke-width="5"/>')
    # thighs in dhoti
    s.append(f'<path d="M-95 -330 Q-200 -310 -175 -250 Q-150 -200 -80 -230 L80 -230 Q150 -200 175 -250 Q200 -310 95 -330Z" fill="#E07A2A" stroke="{O}" stroke-width="5"/>')
    # upper body from prince, clipped at the waist
    up = prince(t, sk, pose='stand', bow=False, seed=8)
    s.append(f'<clipPath id="ayclip"><rect x="-400" y="-1200" width="800" height="830"/></clipPath><g transform="translate(0 70)"><g clip-path="url(#ayclip)">{up}</g></g>')
    # yoga patta band across the knees
    s.append(f'<path d="M-190 -270 Q0 -190 190 -270" fill="none" stroke="#C8202E" stroke-width="22" stroke-linecap="round"/><path d="M-190 -270 Q0 -190 190 -270" fill="none" stroke="#F2C230" stroke-width="6" stroke-dasharray="14 12"/>')
    # hands on knees: right one in chin mudra
    s.append(f'<circle cx="150" cy="-300" r="26" fill="{sk}" stroke="{O}" stroke-width="5"/><circle cx="168" cy="-322" r="11" fill="none" stroke="{O}" stroke-width="4"/>')
    s.append(f'<circle cx="-150" cy="-300" r="26" fill="{sk}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-100 -350 Q-130 -330 -150 -300" fill="none" stroke="{sk}" stroke-width="26" stroke-linecap="round"/><path d="M100 -350 Q130 -330 150 -300" fill="none" stroke="{sk}" stroke-width="26" stroke-linecap="round"/>')
    # crown over the topknot
    s.append(f'<path d="M-70 -672 L-80 -790 L-38 -745 L0 -830 L38 -745 L80 -790 L70 -672Z" fill="#E2A93B" stroke="{O}" stroke-width="5" stroke-linejoin="round"/><circle cy="-725" r="14" fill="#3EA86A" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)

def pilgrim(t, i=0, pose='pray', look=0):
    """An Ayyappa devotee in black dhoti with a bead mala. Feet at 0,0."""
    sk=['#C98F62','#B07A50','#D9A877'][i%3]
    g = asura(t, sk, '#1A1A1E', pose, beard=(i%2==0), headwear='none', seed=30+i, look=look)
    g += '<path d="M-72 -690 Q-84 -812 0 -822 Q84 -812 72 -690 Q60 -742 0 -744 Q-60 -742 -72 -690Z" fill="#2E211B" stroke="#2B1B3A" stroke-width="5"/>'
    g += '<path d="M-52 -600 Q0 -520 52 -600" fill="none" stroke="#5A2A1A" stroke-width="9" stroke-dasharray="2 12" stroke-linecap="round"/>'
    return g

def guruswami(t, pose='raise', look=0):
    """Guruswami: senior devotee with a white beard, in black. Feet at 0,0."""
    return pilgrim(t, 0, pose, look).replace('#C98F62','#B98A62')



def bead_mala(x, y, r, k=1.0, t=0.0):
    """A tulsi or rudraksha bead chain with a small pendant, drawn as a loop."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f} {y:.0f}) scale({ease(k):.2f})">'
    n = 26
    for i in range(n):
        a = math.pi * 0.08 + i * math.pi * 0.84 / (n - 1)
        g += f'<circle cx="{r*math.cos(a):.0f}" cy="{r*0.9*math.sin(a):.0f}" r="11" fill="#7A3A1A" stroke="{O}" stroke-width="3"/>'
    g += f'<circle cx="0" cy="{r*0.9+28:.0f}" r="24" fill="#E2A93B" stroke="{O}" stroke-width="4"/></g>'
    return g


def forest_hills(t, gid, cols=SKY, temple_k=0.0):
    s = [sky(*cols, gid)]
    s.append(hill(220, 1180, 1.3, '#24503A'))
    s.append(hill(860, 1200, 1.2, '#2A5A40'))
    s.append(hill(540, 1240, 1.6, '#1E4630'))
    if temple_k > 0:
        s.append(f'<g opacity="{temple_k:.2f}">' + temple(540, 1240 - 600 * 1.6 / 1.6 + 260, 0.42) + '</g>')
    s.append(f'<path d="M0 1300 Q300 1240 600 1290 T1080 1260 V1920 H0Z" fill="{GROUND}"/>')
    for x, sc in ((70, 0.9), (1010, 1.0), (240, 0.6), (860, 0.65)):
        s.append(tree(x, 1330, sc, t, '#3E8A4A'))
    return ''.join(s)


def qmark(t, t0, y=820):
    if t < t0: return ''
    k = popscale(t, t0)
    return f'<text x="540" y="{y-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>'


def big_number(x, y, k, txt, size=260):
    if k <= 0: return ''
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><circle r="{size*0.62:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10"/>'
            f'<text y="{size*0.34:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#2B1055">{txt}</text></g>')


def icon_card(x, y, k, label, inner, cross=0.0):
    """A cream card with a small drawing and a label; cross > 0 draws a red cross over the drawing."""
    if k <= 0: return ''
    g = (f'<g transform="translate({x} {y}) scale({k:.2f})"><rect x="-170" y="-170" width="340" height="300" rx="30" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
         f'<g transform="translate(0 -40)">{inner}</g>')
    if cross > 0:
        c = ease(cross)
        g += f'<path d="M-80 -120 L{-80+160*c:.0f} {-120+160*c:.0f} M80 -120 L{80-160*c:.0f} {-120+160*c:.0f}" stroke="#C8202E" stroke-width="16" stroke-linecap="round"/>'
    g += f'<text y="100" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#5A2A10">{label}</text></g>'
    return g


def leaf_plate():
    return (f'<ellipse rx="110" ry="50" fill="#3E8A4A" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="-30" cy="-10" r="26" fill="#F4F1EA" stroke="{O}" stroke-width="3"/><circle cx="30" cy="-6" r="20" fill="#E8B040" stroke="{O}" stroke-width="3"/><circle cx="0" cy="18" r="16" fill="#C8602A" stroke="{O}" stroke-width="3"/>')


def scissors():
    return (f'<g stroke="{O}" stroke-width="5"><path d="M-60 -60 L40 40" stroke-width="12" stroke="#8A98A6"/><path d="M60 -60 L-40 40" stroke-width="12" stroke="#8A98A6"/>'
            f'<circle cx="-56" cy="56" r="24" fill="none" stroke="#C8362E" stroke-width="10"/><circle cx="56" cy="56" r="24" fill="none" stroke="#C8362E" stroke-width="10"/></g>')


def lotus_seat():
    return ''.join(f'<ellipse cx="{i*36}" cy="0" rx="26" ry="60" fill="#F2A0B0" stroke="{O}" stroke-width="4" transform="rotate({i*18} {i*36} 40)"/>' for i in (-2, -1, 0, 1, 2))


def lamp(t):
    fl = 1 + 0.08 * math.sin(t * 9)
    return (f'<path d="M-60 30 Q0 70 60 30 L40 50 Q0 66 -40 50Z" fill="#C88A3A" stroke="{O}" stroke-width="4"/>'
            f'<g transform="scale(1 {fl:.2f})"><path d="M0 -70 Q30 -20 18 14 Q0 30 -18 14 Q-30 -20 0 -70Z" fill="url(#flame)" stroke="{O}" stroke-width="3"/></g>')


def series_dots(k, lit, y=640):
    """Fourteen dots for the 14 parts: 1 to 5 vrat, 6 to 11 katha, 12 to 14 mahima."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    cols = ['#F7E07A'] * 5 + ['#F2A65A'] * 6 + ['#9AD8F0'] * 3
    for i in range(14):
        x = 540 + (i - 6.5) * 58
        on = popscale(k * 10, i * 0.5)
        r = 30 if i == 0 else 24
        g += f'<circle cx="{x:.0f}" cy="{y}" r="{r*on:.0f}" fill="{cols[i] if lit[i] else "#3C4A40"}" stroke="#1A1030" stroke-width="4"/>'
    g += f'<text x="{540-6.5*58:.0f}" y="{y+12}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="30" fill="#2B1055">1</text></g>'
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tn = when('41', 'hook')
    s = [forest_hills(t, 'g_hk')]
    s.append(put(540, 1560, 0.95, ayyappa(t, glow=0.45 + 0.1 * math.sin(t * 3))))
    for i, x in enumerate((120, 960)):
        s.append(put(x, 1820, 0.55, pilgrim(t, i, 'pray', look=4 if x < 540 else -4)))
    s.append(big_number(540, 640 + 10 * math.sin(t * 2), popscale(t, tn), '41'))
    s.append(qmark(t, b - 1.4, 930))
    over = tag('अय्यप्पा व्रत', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_series(t):
    a, b = SC['series']['start'], SC['series']['end']
    t14, tv, tk, tm, tr = when('14', 'series'), when('व्रत', 'series'), when('अय्यप्पा की', 'series'), when('महिमा', 'series'), when('केरल', 'series')
    s = [forest_hills(t, 'g_se')]
    s.append(put(540, 1560, 0.85, ayyappa(t, glow=0.3)))
    lit = [True] * 14
    if t < tv: lit = [True] * 14
    elif t < tk: lit = [i < 5 for i in range(14)]
    elif t < tm: lit = [5 <= i < 11 for i in range(14)]
    elif t < tr: lit = [i >= 11 for i in range(14)]
    k = clamp((t - t14) / 1.2)
    s.append(series_dots(k, lit, 640))
    over = tag('अय्यप्पा कथा, भाग 1', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tv) / 0.3)), 70, '#FFD54A')
    over += tag('भाग 1 से 5: व्रत', 540, 330, popscale(t, tv) * (1 - clamp((t - tk) / 0.3)), 66, '#F7E07A')
    over += tag('भाग 6 से 11: कथा', 540, 330, popscale(t, tk) * (1 - clamp((t - tm) / 0.3)), 66, '#F2A65A')
    over += tag('भाग 12 से 14: महिमा', 540, 330, popscale(t, tm) * (1 - clamp((t - tr) / 0.3)), 66, '#9AD8F0')
    over += source_card('केरल मंदिर परंपरा, मान्यता', clamp((t - tr) / 0.4), 470)
    return S.frame('series', t, ''.join(s), over)


def scene_place(t):
    a, b = SC['place']['start'], SC['place']['end']
    tm = when('मंडल', 'place')
    s = [forest_hills(t, 'g_pl', temple_k=clamp((t - a - 0.3) / 0.8))]
    # pilgrims walking up the path
    for i in range(4):
        u = ((t - a) * 0.05 + i * 0.25) % 1.0
        x = 1100 - u * 900; y = 1880 - u * 360
        bob = -abs(math.sin(t * 6 + i)) * 10
        s.append(put(x, y + bob, 0.55 - 0.25 * u, pilgrim(t, i, 'stand', look=-4)))
    if t > tm:
        s.append(big_number(540, 760, popscale(t, tm), '41', 200))
    over = tag('सबरीमला, केरल', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tm) / 0.3)), 76, '#FFD54A')
    over += tag('मंडल व्रतम', 540, 330, popscale(t, tm), 80, '#FFD54A')
    return S.frame('place', t, ''.join(s), over)


def scene_start(t):
    a, b = SC['start']['start'], SC['start']['end']
    tml, tp = when('मालायिडल', 'start'), when('पुजारी', 'start')
    s = [forest_hills(t, 'g_st')]
    if t < tml:
        s.append(calendar_card(540, 900, popscale(t, a + 0.6) * 1.4, 'वृश्चिकम', 'पहला दिन'))
        s.append(put(200, 1860, 0.7, pilgrim(t, 1, 'pray', look=4)))
        s.append(put(880, 1860, 0.7, pilgrim(t, 2, 'pray', look=-4)))
    else:
        s.append(put(330, 1860, 0.85, guruswami(t, 'raise' if t < tp + 2 else 'stand', look=4)))
        s.append(put(720, 1860, 0.85, pilgrim(t, 1, 'pray', look=-4)))
        # the mala comes down onto the devotee's neck
        u = ease(clamp((t - tml - 0.4) / 1.6))
        my = 820 + u * (1860 - 0.85 * 640 - 820)
        s.append(bead_mala(720, my, 60 * 0.85 / 0.85, popscale(t, tml)))
        if u >= 1:
            s.append(f'<circle cx="720" cy="{1860-0.85*600:.0f}" r="{90+20*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".5"/>')
    over = tag('मंडल की शुरुआत', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tml) / 0.3)), 72, '#FFD54A')
    over += tag('मालायिडल', 540, 330, popscale(t, tml) * (1 - clamp((t - tp) / 0.3)), 80, '#FFD54A')
    over += tag('पुजारी या गुरुस्वामी', 540, 330, popscale(t, tp), 66)
    over += source_card('केरल पर्यटन, सबरीमला अनुष्ठान', clamp((t - tp - 2.5) / 0.4), 520)
    return S.frame('start', t, ''.join(s), over)


def scene_rules(t):
    a, b = SC['rules']['start'], SC['rules']['end']
    tb, ts, tsr, th, tsu = when('ब्रह्मचर्य', 'rules'), when('शाकाहारी', 'rules'), when('सूर्योदय', 'rules'), when('बाल कटवाना', 'rules'), when('विलासिता', 'rules')
    if tsr - 0.3 < t < th - 0.3:
        u = clamp((t - tsr + 0.3) / 3.5)
        s = [sky(*DAWN, 'g_rd'), f'<circle cx="540" cy="{1180-260*ease(u):.0f}" r="110" fill="#FFD27A" stroke="{O}" stroke-width="5"/>',
             f'<circle cx="540" cy="{1180-260*ease(u):.0f}" r="260" fill="url(#sunglow)" opacity=".6"/>']
        s.append(hill(150, 1200, 1.0, '#2A3A3A')); s.append(hill(930, 1200, 1.0, '#2A3A3A'))
        s.append(water(t, 1200, ('#3A5A7A', '#F2B27A')))
        dip = 60 * (0.5 + 0.5 * math.sin((t - tsr) * 2.5))
        s.append(f'<g><clipPath id="rclip"><rect x="0" y="0" width="1080" height="1420"/></clipPath><g clip-path="url(#rclip)">' + put(540, 1900 + dip, 0.9, pilgrim(t, 0, 'pray')) + '</g></g>')
        s.append(f'<path d="M380 1420 Q540 1390 700 1420" fill="none" stroke="#F2E2C0" stroke-width="6" opacity=".7"/>')
        for i in range(6):
            ph = (t * 1.5 + i / 6) % 1
            s.append(f'<circle cx="{460+i*32}" cy="{1400-ph*120:.0f}" r="{8*(1-ph):.1f}" fill="#BFE6FF" opacity="{1-ph:.2f}"/>')
        over = tag('सूर्योदय से पहले स्नान', 540, 330, popscale(t, tsr), 66, '#FFD54A')
        return S.frame('rules', t, ''.join(s), over)
    s = [forest_hills(t, 'g_ru')]
    s.append(put(540, 1880, 0.8, pilgrim(t, 1, 'pray')))
    if t < tsr:
        s.append(icon_card(280, 820, popscale(t, tb), 'ब्रह्मचर्य', lotus_seat()))
        s.append(icon_card(800, 820, popscale(t, ts), 'शाकाहार', leaf_plate()))
        over = tag('41 दिन के नियम', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    else:
        s.append(icon_card(280, 820, popscale(t, th), 'बाल, दाढ़ी, नाखून', scissors(), cross=clamp((t - th - 0.8) / 0.4)))
        s.append(icon_card(800, 820, popscale(t, tsu), 'सुख और विलासिता', f'<rect x="-90" y="-60" width="180" height="110" rx="14" fill="#E2A93B" stroke="{O}" stroke-width="5"/><circle cx="0" cy="-6" r="30" fill="#C8202E" stroke="{O}" stroke-width="4"/>', cross=clamp((t - tsu - 0.8) / 0.4)))
        over = tag('मना है', 540, 330, popscale(t, th), 80, '#FFD54A')
    return S.frame('rules', t, ''.join(s), over)


def scene_why(t):
    a, b = SC['why']['start'], SC['why']['end']
    tk, td = when('पर्यटन', 'why'), when('मान्यता', 'why')
    s = [forest_hills(t, 'g_wy')]
    if t < td:
        s.append(put(540, 1880, 0.8, pilgrim(t, 2, 'pray')))
        s.append(qmark(t, a + 0.2, 900) if t < tk else '')
        items = ['सादा जीवन', 'अनुशासन', 'अच्छी आदतें', 'प्रार्थना']
        ks = [popscale(t, when(w.split()[0], 'why')) for w in ['सादा', 'अनुशासन', 'अच्छी', 'प्रार्थना']]
        s.append(word_list(540, 760, items, ks, size=56, fill='#1E4630'))
        over = tag('क्यों?', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 90, '#FFD54A')
        over += source_card('केरल पर्यटन, सबरीमला', clamp((t - tk) / 0.4), 520)
    else:
        s.append(put(540, 1500, 0.8, ayyappa(t, glow=0.3 + 0.5 * clamp((t - td) / 1.5))))
        for i, x in enumerate((170, 910)):
            s.append(put(x, 1880, 0.62, pilgrim(t, i, 'pray', look=4 if x < 540 else -4)))
        s.append(put(540, 1880, 0.5, lamp(t)))
        over = tag('दर्शन की तैयारी', 540, 330, popscale(t, td), 74, '#FFD54A')
    return S.frame('why', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb = when('भाग 2', 'end')
    s = [forest_hills(t, 'g_en')]
    s.append(put(540, 1600, 0.78, ayyappa(t, glow=0.35)))
    s.append(series_dots(1.0, [i < 2 for i in range(14)], 560))
    s.append(put(200, 1880, 0.62, pilgrim(t, 0, 'pray', look=4)))
    s.append(put(880, 1880, 0.62, pilgrim(t, 1, 'pray', look=-4)))
    if t > tb:
        k = popscale(t, tb)
        s.append(f'<g transform="translate(540 740) scale({k:.2f})"><rect x="-300" y="-90" width="600" height="170" rx="36" fill="#FFD54A" stroke="#1A1030" stroke-width="8"/>'
                 f'<text y="26" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="72" fill="#2B1055">भाग 2, कल सुबह</text></g>')
    over = tag('अगले भाग में', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 72, '#FFD54A')
    over += tag('काले वस्त्र, माला, स्वामी', 540, 330, popscale(t, tb), 62)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'series': scene_series, 'place': scene_place, 'start': scene_start,
          'rules': scene_rules, 'why': scene_why, 'end': scene_end}
