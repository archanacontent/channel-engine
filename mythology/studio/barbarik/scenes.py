import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
_ab = _load('abscenes', '/home/claude/abhimanyu/scenes.py')
_kv = _load('kvscenes', '/home/claude/kavach/scenes.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_gj = _load('gjscenes', '/home/claude/gajendra/scenes.py')
_pc = _load('pcscenes', '/home/claude/panchami/scenes.py')
krishna, army, bow = _vs.krishna, _vs.army, _vs.bow
bhima, ghatotkacha, old_brahmin, bubble = _kd.bhima, _kv.ghatotkacha, _kv.old_brahmin, _kv.bubble
durga, chakra_disc, temple = _dg.durga, _gj.chakra_disc, _pc.temple
big_x, tick = _ab.big_x, _ab.tick

S = Story('/home/claude/barbarik/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# krishna palette (brand.yaml): Khatu Shyam is worshipped as Krishna's name; the morning video used surya
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
DUSK = ('#0E1438', '#4A2E6A', '#C86A4A')
NIGHT = ('#0A0A24', '#1A1A48', '#2E2E6A')
BB_SKIN, BB_CLOTH = '#B8865A', '#2E5FA8'


# ---------------- characters and props (reusable) ----------------
def three_arrows(x, y, s, t, glow=1.0, spread=1.0):
    """Barbarik's three arrows, points up, with a soft glow. x,y is the base of the middle arrow."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if glow > 0: g += f'<ellipse cx="0" cy="-120" rx="{130+8*math.sin(t*4):.0f}" ry="190" fill="url(#aglow)" opacity="{glow:.2f}"/>'
    for i, a in enumerate((-14 * spread, 0, 14 * spread)):
        g += (f'<g transform="rotate({a:.0f})"><line x1="0" y1="0" x2="0" y2="-260" stroke="{O}" stroke-width="12"/><line x1="0" y1="0" x2="0" y2="-260" stroke="#C98A3A" stroke-width="6"/>'
              f'<path d="M0 -300 L-16 -256 L16 -256Z" fill="#E8E8F0" stroke="{O}" stroke-width="4"/>'
              f'<path d="M0 -10 L-18 10 L-18 40 L0 20 L18 40 L18 10Z" fill="#E8302E" stroke="{O}" stroke-width="3"/></g>')
    return g + '</g>'


def barbarik(t, pose='stand', look=0, arrows=True, bow_k=1.0, glow=0.0):
    """Barbarik, Ghatotkacha's son: young warrior, blue dhoti, curly black hair under a crown, quiver of three arrows.
    pose stand / raise / pray like asura(). Feet at 0,0, head at about -700."""
    g = ''
    if glow > 0: g += f'<ellipse cx="0" cy="-460" rx="{230+10*math.sin(t*3):.0f}" ry="460" fill="url(#halo)" opacity="{glow:.2f}"/>'
    if arrows:
        g += f'<g transform="translate(-60 -560) rotate(-18)"><rect x="-26" y="-60" width="52" height="200" rx="14" fill="#7A4A26" stroke="{O}" stroke-width="5"/>'
        g += ''.join(f'<line x1="{dx}" y1="-60" x2="{dx}" y2="-120" stroke="{O}" stroke-width="7"/><path d="M{dx} -120 l-10 -24 l20 0z" fill="#E8302E" stroke="{O}" stroke-width="3"/>' for dx in (-14, 0, 14)) + '</g>'
    g += asura(t, BB_SKIN, BB_CLOTH, pose, headwear='crown', seed=30, look=look)
    hy = -700
    g += ''.join(f'<circle cx="{cx}" cy="{hy+cy}" r="20" fill="#1E1410" stroke="{O}" stroke-width="4"/>' for cx, cy in ((-70, -20), (-74, 14), (70, -20), (74, 14), (-60, -46), (60, -46)))
    if bow_k > 0 and pose == 'raise': g += f'<g opacity="{bow_k:.2f}">{bow(210, -770, 0.95, -100)}</g>'
    elif bow_k > 0 and pose == 'stand': g += f'<g opacity="{bow_k:.2f}">{bow(100, -398, 0.9)}</g>'
    return g


def shyam_head(t, x, y, s, glow=1.0, garland=True, uid='a'):
    """Barbarik's head alone (the शीश worshipped at Khatu): crowned face with a halo and a flower garland. x,y is the chin."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if glow > 0: g += f'<circle cx="0" cy="-90" r="{220+10*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<clipPath id="hc_{uid}"><rect x="-170" y="-290" width="340" height="300"/></clipPath>'
    g += f'<g clip-path="url(#hc_{uid})"><g transform="translate(0 640)">{barbarik(t, "stand", arrows=False, bow_k=0)}</g></g>'
    if garland:
        g += ''.join(f'<circle cx="{110*math.cos(a):.0f}" cy="{-40+70*math.sin(a):.0f}" r="18" fill="{["#F7901E","#E8302E","#FFD54A"][i%3]}" stroke="{O}" stroke-width="3"/>'
                     for i, a in enumerate([math.pi * (0.05 + 0.9 * k / 10) for k in range(11)]))
    return g + '</g>'


def hill(x, y, s, col='#3A5A3A'):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-420 0 Q-250 -250 -60 -380 Q0 -410 60 -380 Q250 -250 420 0Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-60 -380 Q0 -410 60 -380 Q20 -330 -20 -340Z" fill="#FFFFFF" opacity=".15"/></g>')


def nectar_drops(x, y, t, t0, n=10, seed=5):
    """Glowing drops falling onto x,y after t0."""
    if t < t0: return ''
    r = random.Random(seed); g = ''
    for i in range(n):
        ph = r.uniform(0, 1.2); u = ((t - t0 + ph) % 1.2) / 1.2
        px = x + r.uniform(-70, 70); py = y - 360 + 360 * u
        g += f'<path d="M{px:.0f} {py-18:.0f} Q{px+10:.0f} {py:.0f} {px:.0f} {py+6:.0f} Q{px-10:.0f} {py:.0f} {px:.0f} {py-18:.0f}Z" fill="#BFEBFF" stroke="#5FB8FF" stroke-width="2" opacity="{1-u:.2f}"/>'
    return g


def scale_icon(x, y, k, tilt=0.0):
    """Balance scale tipping by tilt (-1..1): the lower pan is the losing side."""
    if k <= 0: return ''
    a = 18 * tilt
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="130" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
            f'<line x1="0" y1="70" x2="0" y2="-60" stroke="{O}" stroke-width="10"/><rect x="-40" y="66" width="80" height="16" rx="6" fill="{O}"/>'
            f'<g transform="translate(0 -60) rotate({a:.1f})"><line x1="-90" y1="0" x2="90" y2="0" stroke="{O}" stroke-width="10"/>'
            f'<path d="M-90 0 L-120 50 L-60 50Z M90 0 L60 50 L120 50Z" fill="#F2C230" stroke="{O}" stroke-width="4"/></g></g>')


def field_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1080 L260 1010 L520 1080 L800 1000 L1080 1070 V1300 H0Z" fill="{GROUND}" opacity=".7"/>')
    s.append('<rect x="0" y="1200" width="1080" height="720" fill="#2E4A3A"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tp, ts = when('एक पल'), when('सिर', 'hook')
    s = [field_bg(t, 'g_hk')]
    s.append(army(t, -40, 360, 1240, 3, '#C8362E', 2, 1, 0.55))
    s.append(army(t, 720, 1120, 1240, 3, '#2E5FA8', 3, -1, 0.55))
    s.append(hill(540, 1560, 1.0))
    if t < ts - 0.2: s.append(put(540, 1230, 0.62, barbarik(t, 'raise' if t > tp - 0.3 else 'stand', glow=0.5)))
    over = tag('एक पल में?', 540, 330, popscale(t, tp), 60)
    if t > ts - 0.2:
        k = popscale(t, ts - 0.2)
        over = f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{0.55*min(1,k):.2f}"/>' + tag('फिर सिर क्यों दिया?', 540, 330, k, 56) + f'<g opacity="{min(1,k):.2f}">{shyam_head(t, 540, 820, 1.3 * k, uid="hk")}</g>'
    return S.frame('hook', t, ''.join(s), over)


def scene_who(t):
    a, b = SC['who']['start'], SC['who']['end']
    tsk, tb, tg, ty = when('स्कंद पुराण', 'who'), when('भीम'), when('घटोत्कच'), when('युवा')
    s = [field_bg(t, 'g_wh', cols=DUSK)]
    if t < ty - 0.4:
        s.append(put(200, 1860, 0.78, bhima(t, 'stand', look=3)))
        gk = popscale(t, tg - 0.2)
        if gk > 0: s.append(put(530, 1860, 0.95 * gk, ghatotkacha(t, 'stand', look=3)))
        bk = popscale(t, a + 0.4)
        s.append(put(870, 1860, 0.82 * bk, barbarik(t, 'stand', look=-3)))
        over = tag('बर्बरीक', 870, 940, bk, 50)
        over += source_card('स्कंद पुराण, कौमारिका खंड', popscale(t, tsk), y=320)
        over += tag('भीम', 200, 1060, popscale(t, tb), 44) + tag('घटोत्कच', 530, 900, popscale(t, tg), 44)
        return S.frame('who', t, ''.join(s), over)
    g = ease((t - ty + 0.2) / 1.4)
    s.append(f'<circle cx="540" cy="1400" r="{260+200*g:.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1860, 0.35 + 0.7 * g, barbarik(t, 'raise' if g > 0.9 else 'stand', look=0, bow_k=g)))
    over = tag('पल भर में युवा', 540, 330, popscale(t, ty), 56)
    return S.frame('who', t, ''.join(s), over)


def scene_arrows(t):
    a, b = SC['arrows']['start'], SC['arrows']['end']
    tt, tv, th = when('तीन'), when('वचन', 'arrows'), when('हारने')
    s = [field_bg(t, 'g_ar')]
    if t < tv - 0.2:
        s.append(put(320, 1860, 0.95, barbarik(t, 'stand', look=4)))
        k = popscale(t, tt)
        if k > 0: s.append(three_arrows(720, 1360, 1.4 * k, t, spread=0.6 + 0.4 * math.sin(t * 2) ** 2))
        over = tag('लोक परंपरा', 540, 300, popscale(t, a + 0.3), 56) + source_card('खाटू की कथा', popscale(t, a + 0.7), y=470)
        over += tag('तीन अचूक बाण', 720, 1500, k, 50)
        return S.frame('arrows', t, ''.join(s), over)
    s.append(army(t, -40, 520, 1260, 3, '#C8362E', 2, 1, 0.6))
    s.append(army(t, 760, 1120, 1260, 1, '#2E5FA8', 3, -1, 0.6))
    tilt = clamp((t - th) / 0.8)
    s.append(put(540, 1860, 0.8, barbarik(t, 'raise' if t > th else 'stand', look=4 * tilt)))
    over = tag('वचन', 540, 300, popscale(t, tv), 60) + scale_icon(540, 560, popscale(t, tv + 0.3), tilt)
    if t > th: over += tag('हारने वाले के साथ', 540, 760, popscale(t, th), 50) + f'<path d="M640 1050 L{820+20*math.sin(t*4):.0f} 1120" stroke="#FFD54A" stroke-width="14" stroke-linecap="round"/><path d="M{850+20*math.sin(t*4):.0f} 1130 l-50 -2 l22 -42Z" fill="#FFD54A"/>'
    return S.frame('arrows', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tb, tbr, tgive = when('दोनों सेनाओं'), when('ब्राह्मण', 'ask'), when('बिना झिझके')
    if t < tbr - 0.3:
        s = [field_bg(t, 'g_as1', cols=DUSK)]
        s.append(army(t, -40, 480, 1260, 3, '#C8362E', 2, 1, 0.6))
        s.append(army(t, 600, 1120, 1260, 3, '#2E5FA8', 3, -1, 0.6))
        s.append(put(540, 1880, 0.8, krishna(t, pose='point', mood='smile')))
        over = tag('श्रीकृष्ण', 540, 300, popscale(t, a + 0.3), 52)
        over += big_x(260, 980, popscale(t, tb), 0.9) + big_x(820, 980, popscale(t, tb + 0.3), 0.9) + tag('दोनों सेनाओं का नाश', 540, 450, popscale(t, tb), 50)
        return S.frame('ask', t, ''.join(s), over)
    s = [field_bg(t, 'g_as2')]
    kv = clamp((t - tbr + 0.3) / 0.5)
    if t < tgive: s.append(put(320, 1860, 0.9, barbarik(t, 'pray' if t > tgive - 0.4 else 'stand', look=4)))
    s.append(f'<circle cx="790" cy="1450" r="{260+10*math.sin(t*3):.0f}" fill="url(#blueaura)" opacity="{0.6*kv:.2f}"/>')
    s.append(f'<g opacity="{kv:.2f}">{put(790, 1860, 0.88, old_brahmin(t, "raise", look=-4))}</g>')
    over = tag('ब्राह्मण वेश', 790, 820, popscale(t, tbr) * (t < tgive), 46) + tag('सिर का दान', 540, 300, popscale(t, when('सिर का दान')), 58)
    if t > tgive:
        k = clamp((t - tgive) / 0.5)
        over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{0.55*k:.2f}"/>' + shyam_head(t, 540, 920, 1.3 * popscale(t, tgive + 0.2), uid='as')
        over += tag('बिना झिझके', 540, 300, popscale(t, tgive), 58)
    return S.frame('ask', t, ''.join(s), over)


def scene_skanda(t):
    a, b = SC['skanda']['start'], SC['skanda']['end']
    tm, tc, tbr = when('एक मुहूर्त'), when('सुदर्शन'), when('ब्रह्मा जी')
    s = [field_bg(t, 'g_sk', cols=DUSK)]
    s.append(army(t, 560, 1120, 1250, 3, '#C8362E', 4, -1, 0.55))
    over = source_card('स्कंद पुराण, कौमारिका खंड 66', popscale(t, a + 0.3), y=300)
    if t < tc - 0.2:
        s.append(put(320, 1860, 0.9, barbarik(t, 'raise' if t > when('कहता', 'skanda') else 'stand', look=4)))
        over += tag('अलग कथा', 540, 460, popscale(t, a + 0.8) * (1 - clamp((t - tm + 0.6) / 0.3)), 52)
        if t > tm - 0.3: over += tag('एक मुहूर्त में!', 540, 460, popscale(t, tm), 56)
        return S.frame('skanda', t, ''.join(s), over)
    u = clamp((t - tc) / 1.2)
    s.append(put(860, 1860, 0.85, krishna(t, pose='point', prop='chakra', mood='smile')))
    if u < 1:
        s.append(put(320, 1860, 0.9, barbarik(t, 'stand', look=4)))
        s.append(chakra_disc(820 - 500 * u, 1080 - 30 * math.sin(u * math.pi), 60, t))
    else:
        s.append(shyam_head(t, 320, 1260, 0.9, uid='sk'))
        s.append(f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.7*(1-clamp((t-tc-1.2)/0.35)):.2f}"/>')
    over += tag('सुदर्शन चक्र', 540, 460, popscale(t, tc), 52)
    if t > tbr: over = source_card('स्कंद पुराण, कौमारिका खंड 66', 1, y=300) + tag('ब्रह्मा जी का श्राप', 540, 460, popscale(t, tbr), 54)
    return S.frame('skanda', t, ''.join(s), over)


def scene_watch(t):
    a, b = SC['watch']['start'], SC['watch']['end']
    tn, tw, tp = when('अमृत'), when('देखने'), when('पूजा', 'watch')
    if t < tw - 0.3:
        s = [sky(*NIGHT, 'g_wt1'), stars(t, 9, 80, 1000), '<rect x="0" y="1300" width="1080" height="620" fill="#2A2040"/>']
        s.append(put(330, 1860, 0.9, durga(t, 'bless', look=4)))
        s.append(shyam_head(t, 780, 1300, 0.95, glow=0.4 + 0.6 * clamp((t - tn) / 1.0), uid='w1'))
        s.append(nectar_drops(780, 1080, t, tn - 0.2))
        over = tag('देवी चंडिका', 330, 820, popscale(t, a + 0.3), 50) + tag('अमृत', 780, 600, popscale(t, tn), 56)
        return S.frame('watch', t, ''.join(s), over)
    s = [field_bg(t, 'g_wt2', cols=DUSK)]
    s.append(hill(820, 1240, 1.1, '#3A4A5A'))
    s.append(shyam_head(t, 830, 820, 0.6, uid='w2'))
    pulse = math.sin(t * 6)
    s.append(army(t, -40, 420, 1300, 3, '#C8362E', 2, 1, 0.6))
    s.append(army(t, 260 + 20 * pulse, 700, 1360, 2, '#2E5FA8', 3, -1, 0.6))
    s.append(f'<path d="M760 760 L120 1240 M780 780 L600 1300" stroke="#FFF2C0" stroke-width="6" stroke-dasharray="14 16" opacity=".5"/>')
    over = tag('पर्वत से युद्ध देखा', 540, 300, popscale(t, tw), 54)
    if t > tp - 0.6:
        k = popscale(t, tp - 0.6)
        over = put(540, 1880, 0.8 * k, krishna(t, pose='point', mood='smile')) + tag('पूजा जाएगा', 540, 300, popscale(t, tp), 58)
    return S.frame('watch', t, ''.join(s), over)


def scene_shyam(t):
    a, b = SC['shyam']['start'], SC['shyam']['end']
    tk, tr, tkd, th = when('कलियुग'), when('राजस्थान'), when('श्याम कुंड'), when('हारे का सहारा')
    if t < tr - 0.3:
        s = [sky(*SKY, 'g_sh1'), stars(t, 3, 60, 900), '<rect x="0" y="1300" width="1080" height="620" fill="#1E3A5A"/>']
        s.append(put(330, 1880, 0.85, krishna(t, pose='point', mood='smile')))
        s.append(shyam_head(t, 780, 1200, 1.0, uid='s1'))
        over = tag('लोक मान्यता', 540, 300, popscale(t, a + 0.3), 54)
        if t > tk: over += tag('कलियुग', 540, 440, popscale(t, tk), 50) + tag('श्याम', 780, 640, popscale(t, when('श्याम', 'shyam')), 64)
        return S.frame('shyam', t, ''.join(s), over)
    s = [sky('#1E3A8A', '#5A7AC8', '#F2C27A', 'g_sh2'), '<rect x="0" y="1380" width="1080" height="540" fill="#C8A070"/>']
    s.append(temple(540, 1400, 0.95, t))
    s.append(f'<rect x="420" y="1170" width="240" height="230" rx="20" fill="#3A1A10" stroke="{O}" stroke-width="5"/>')
    s.append(shyam_head(t, 540, 1360, 0.62, glow=0.8, uid='s2'))
    if t > tkd - 0.2:
        k = clamp((t - tkd + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}"><ellipse cx="540" cy="1650" rx="300" ry="70" fill="#2E7DBA" stroke="{O}" stroke-width="5"/><ellipse cx="540" cy="1640" rx="240" ry="44" fill="#6FB8D8" opacity=".6"/></g>')
    over = tag('खाटू, राजस्थान', 540, 300, popscale(t, tr), 54)
    if t > tkd: over += tag('श्याम कुंड', 540, 440, popscale(t, tkd), 50)
    if t > th - 0.2: over = tag('हारे का सहारा', 540, 330, popscale(t, th), 72)
    return S.frame('shyam', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'who': scene_who, 'arrows': scene_arrows, 'ask': scene_ask,
          'skanda': scene_skanda, 'watch': scene_watch, 'shyam': scene_shyam}
