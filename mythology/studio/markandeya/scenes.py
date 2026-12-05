import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, shiva_meditate, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
kailash_bg, linga, bilva = _hh.kailash_bg, _hh.linga, _hh.bilva
prince, bull = _hn.prince, _kd.bull
forest, water, tree, rishi = _pr.forest, _pr.water, _pr.tree, _pr.rishi

S = Story('/home/claude/markandeya/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# sages palette (brand.yaml); shiva was used for the morning video
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
NIGHT = ('#0E1414', '#1E2A2A', '#3E5A5A')
YAMA_SKIN, YAMA_CLOTH = '#3E5A6A', '#8E1B2A'


# ---------------- characters ----------------
def mrikandu(t, pose='stand', **kw): return asura(t, '#E0B088', '#E8802E', pose, beard=True, headwear='turban', seed=5, **kw)
def mother(t, **kw): return woman(t, '#E6B88E', '#E8913A', '#8E1B2A', **kw)
def markandeya(t, pose='namaste', **kw): return prince(t, '#E6B88E', pose=pose, bow=False, seed=3, **kw)
def parvati(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def deva(t, i, pose='pray'): return asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i % 3], pose, headwear='crown', seed=i)
def yamaduta(t, i, pose='stand'): return asura(t, ['#4A4A5A', '#3A4A4A'][i % 2], '#2A1A1A', pose, headwear='turban', expr='evil', seed=i + 20)


def gada(x, y, s=1.0, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s})"><rect x="-10" y="-300" width="20" height="300" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-340" rx="56" ry="70" fill="#C9A24A" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-50 -340 L50 -340 M0 -404 L0 -276" stroke="{O}" stroke-width="4" opacity=".4"/></g>')


def yama(t, pose='raise', expr='evil', glow=0.0, fallen=0.0):
    """Yamaraja: dark blue-green skin, red cloth, crown, mace in the left hand.
    pose 'raise' lifts the right hand that throws the noose (hand at 210,-770). Feet at 0,0.
    fallen 0..1 tips him onto his back."""
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#redglow)" opacity="{glow:.2f}"/>'
    g += gada(-100, -380, 0.9, -12)
    g += asura(t, YAMA_SKIN, YAMA_CLOTH, pose, beard=False, headwear='crown', expr=expr, seed=13)
    g += f'<path d="M-70 -598 L70 -440" stroke="#E2A93B" stroke-width="10"/>'
    if fallen > 0:
        g = f'<g transform="rotate({85*fallen:.1f} 0 0)">{g}</g>'
    return g


def noose(x0, y0, x1, y1, t, k=1.0, loop=60):
    """Rope from the hand (x0,y0) to a loop around (x1,y1). k 0..1 throws it out."""
    if k <= 0: return ''
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    mx, my = (x0 + xe) / 2, min(y0, ye) - 160 * k + 20 * math.sin(t * 5)
    d = f'M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {xe:.0f} {ye:.0f}'
    s = f'<path d="{d}" fill="none" stroke="{O}" stroke-width="16" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#C9A24A" stroke-width="9" stroke-linecap="round" stroke-dasharray="14 8"/>'
    r = loop * (0.5 + 0.5 * k)
    s += f'<ellipse cx="{xe:.0f}" cy="{ye:.0f}" rx="{r:.0f}" ry="{r*0.45:.0f}" fill="none" stroke="{O}" stroke-width="14"/><ellipse cx="{xe:.0f}" cy="{ye:.0f}" rx="{r:.0f}" ry="{r*0.45:.0f}" fill="none" stroke="#C9A24A" stroke-width="7"/>'
    return s


def buffalo(t, x, y, s, flip=1):
    return bull(t, x, y, s, buffalo=True, flip=flip)


def hermitage(t, gid, cols=SKY, ground=GROUND):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="{ground}"/>')
    s.append(tree(90, 1200, 1.0, t)); s.append(tree(990, 1200, 1.1, t))
    # hut
    s.append(f'<g transform="translate(800 1240)"><rect x="-150" y="-180" width="300" height="180" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-190 -170 L0 -320 L190 -170Z" fill="#B8863A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#5A3A2A" stroke="{O}" stroke-width="4"/></g>')
    return ''.join(s)


def gopuram(x, y, s, glow=0.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<ellipse cx="0" cy="-380" rx="460" ry="520" fill="url(#halo)" opacity="{glow:.2f}"/>'
    w = 360
    for i in range(6):
        ww = w - i * 50; hh = 110
        yy = -i * hh
        g += f'<path d="M{-ww/2} {yy} L{ww/2} {yy} L{ww/2-20} {yy-hh} L{-ww/2+20} {yy-hh}Z" fill="{["#E8C070", "#D9A85A"][i % 2]}" stroke="{O}" stroke-width="5"/>'
        for k in range(-2, 3):
            g += f'<rect x="{k*ww/6-10:.0f}" y="{yy-hh+30}" width="20" height="50" rx="8" fill="#8A5A2E" opacity=".6"/>'
    g += f'<path d="M-70 -660 Q0 -760 70 -660Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    for k in (-40, 0, 40): g += f'<path d="M{k} -700 l0 -50" stroke="#E2A93B" stroke-width="10" stroke-linecap="round"/><circle cx="{k}" cy="-754" r="9" fill="#FFD54A" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M-60 0 L-60 -90 Q0 -140 60 -90 L60 0Z" fill="#5A3A2A" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def hug(x, y, s):
    """Two arms wrapped around the linga, drawn over it (boy behind on the left)."""
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-110 -250 Q-20 -210 40 -230" fill="none" stroke="{O}" stroke-width="40" stroke-linecap="round"/>'
            f'<path d="M-110 -250 Q-20 -210 40 -230" fill="none" stroke="#E6B88E" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M-110 -170 Q-10 -140 50 -170" fill="none" stroke="{O}" stroke-width="40" stroke-linecap="round"/>'
            f'<path d="M-110 -170 Q-10 -140 50 -170" fill="none" stroke="#E6B88E" stroke-width="28" stroke-linecap="round"/>'
            f'<circle cx="46" cy="-232" r="20" fill="#E6B88E" stroke="{O}" stroke-width="5"/><circle cx="54" cy="-172" r="20" fill="#E6B88E" stroke="{O}" stroke-width="5"/></g>')


def counter(n, k, x=860, y=560):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="92" fill="#1E2A2A" stroke="#FFD54A" stroke-width="8"/>'
            f'<text y="34" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="96" fill="#FFD54A">{n}</text></g>')


def linga_scene_bg(t, gid, cols=NIGHT):
    s = [sky(*cols, gid), stars(t, 8, 60, 800)]
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="#2E3A2E"/>')
    return ''.join(s)


# ---------------- scenes ----------------

def scene_hook(t):
    ty = when('यमराज')
    s = [linga_scene_bg(t, 'g_hk')]
    s.append(linga(430, 1560, 1.0, t, glow=0.6))
    s.append(put(250, 1600, 0.5, markandeya(t)))
    s.append(hug(430, 1560, 1.0))
    s.append(put(870, 1600, 0.55, yama(t, 'raise', glow=0.5)))
    k = ease(clamp((t - ty + 0.2) / 0.8))
    s.append(noose(870 + 210 * 0.55, 1600 - 770 * 0.55, 400, 1330, t, k))
    sh = ease(clamp((t - 0.6) / 1.5))
    s.append(f'<g opacity="{0.35+0.5*sh:.2f}">{place(430, 1060, 0.62, shiva_stand(t))}</g>')
    over = counter(16, popscale(t, when('सोलह साल')), 180, 520)
    over += tag('मार्कंडेय', 540, 330, popscale(t, 0.4), 72)
    return S.frame('hook', t, ''.join(s), over)


def scene_boon(t):
    a = SC['boon']['start']
    tc, t16, tlong, tpick = when('चुनाव'), when('सोलह वर्ष'), when('गुणहीन'), when('गुणी पुत्र')
    s = [hermitage(t, 'g_bn')]
    sh = ease(clamp((t - when('शिव जी का तप')) / 1.0))
    s.append(f'<circle cx="760" cy="1200" r="{380*sh:.0f}" fill="url(#halo)" opacity="{0.7*sh:.2f}"/>')
    if sh > 0: s.append(f'<g opacity="{sh:.2f}">{place(760, 1720, 0.62, shiva_stand(t))}</g>')
    s.append(put(280, 1720, 0.6, mrikandu(t, 'pray' if t < tpick else 'stand', look=6)))
    # the two choices as cards
    k1 = popscale(t, t16); k2 = popscale(t, tlong)
    pick = ease(clamp((t - tpick) / 0.5))
    if k1 > 0:
        sc = k1 * (1 + 0.15 * pick)
        s.append(f'<g transform="translate(300 700) scale({sc:.2f})"><rect x="-200" y="-150" width="400" height="300" rx="30" fill="#F4E4C1" stroke="{"#FFD54A" if pick else O}" stroke-width="{12 if pick else 6}"/>'
                 f'<text y="-50" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="58" fill="#2E5A2E">गुणी पुत्र</text>'
                 f'<text y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="76" fill="#8E1B2A">16 वर्ष</text></g>')
    if k2 > 0:
        o = 1 - 0.6 * pick
        s.append(f'<g opacity="{o:.2f}" transform="translate(780 700) scale({k2:.2f})"><rect x="-200" y="-150" width="400" height="300" rx="30" fill="#D8D4CC" stroke="{O}" stroke-width="6"/>'
                 f'<text y="-50" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="58" fill="#4A4A4A">गुणहीन पुत्र</text>'
                 f'<text y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="76" fill="#4A4A4A">लंबी आयु</text></g>')
    if pick > 0: s.append(sparkles(t, seed=3, n=12, area=(100, 520, 500, 900)))
    over = tag('ऋषि मृकंडु', 540, 330, popscale(t, when('ऋषि मृकंडु')) * (1 - clamp((t - tc + 0.3) / 0.3)), 62)
    over += tag('चुनाव', 540, 330, popscale(t, tc), 66)
    return S.frame('boon', t, ''.join(s), over)


def scene_boy(t):
    a = SC['boy']['start']
    tv, ts, tu = when('वेदों'), when('सोलहवाँ वर्ष'), when('उदास')
    s = [hermitage(t, 'g_by')]
    grow = 0.32 + 0.16 * ease(clamp((t - a) / 4.0))
    s.append(put(540, 1760, grow, markandeya(t, 'talk' if t > tv else 'stand')))
    if t > tv - 0.2:
        k = popscale(t, tv)
        s.append(f'<g transform="translate(760 1360) scale({k:.2f})"><rect x="-110" y="-30" width="220" height="60" rx="10" fill="#E8D2A0" stroke="{O}" stroke-width="5"/>'
                 + ''.join(f'<line x1="-90" y1="{-14+i*14}" x2="90" y2="{-14+i*14}" stroke="#7A5232" stroke-width="3"/>' for i in range(3)) + '</g>')
    s.append(put(170, 1780, 0.5, mrikandu(t, 'stand', look=6)))
    s.append(put(920, 1780, 0.5, mother(t, mouth='sad' if t > tu else 'smile', look=-6)))
    n = 16 if t > ts else int(8 + 8 * clamp((t - a) / max(0.5, ts - a)))
    over = counter(n, popscale(t, a + 0.3), 860, 560)
    over += tag('मार्कंडेय', 540, 330, popscale(t, a + 0.2), 66)
    return S.frame('boy', t, ''.join(s), over)


def scene_tapas(t):
    a = SC['tapas']['start']
    ttp = when('तप')
    s = [linga_scene_bg(t, 'g_tp', SKY)]
    s.append(linga(700, 1500, 0.9, t, glow=0.3 + 0.3 * ease(clamp((t - a) / 3))))
    for i, x in enumerate((540, 860)): s.append(diya(x, 1520, 1.2, t, seed=i))
    s.append(put(330, 1540, 0.5, markandeya(t, 'namaste')))
    if t > ttp: s.append(f'<circle cx="330" cy="1300" r="{240+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".55"/>')
    for i in range(4):
        u = ((t * 0.5 + i * 0.25) % 1)
        s.append(bilva(700 + 80 * math.sin(i * 2.3), 900 + 450 * u, 1.0, 1 - u))
    over = tag('शिवलिंग पूजा', 540, 330, popscale(t, when('शिवलिंग', 'tapas')), 64)
    return S.frame('tapas', t, ''.join(s), over)


def scene_yama(t):
    a = SC['yama']['start']
    tdu, tya, tgr, tpa = when('यमदूत'), when('यमराज', 'yama'), when('कसकर पकड़'), when('पाश')
    s = [linga_scene_bg(t, 'g_ym', ('#1A0A0A', '#3A1A1A', '#6A2A2A'))]
    s.append(f'<circle cx="400" cy="1300" r="300" fill="url(#halo)" opacity=".55"/>')
    s.append(linga(430, 1560, 1.0, t, glow=0.4))
    hold = ease(clamp((t - tgr + 0.2) / 0.5))
    s.append(put(250 + 40 * hold, 1600, 0.5, markandeya(t, 'namaste' if hold < 0.5 else 'stand')))
    if hold > 0: s.append(f'<g opacity="{hold:.2f}">{hug(430, 1560, 1.0)}</g>')
    if t < tya:
        # messengers try to come close and are pushed back by his radiance
        push = 40 * abs(math.sin((t - tdu) * 3)) if t > tdu else 0
        for i, x in enumerate((780, 950)):
            k = ease(clamp((t - tdu + 0.5) / 0.8))
            s.append(f'<g opacity="{k:.2f}">{put(x + push, 1620, 0.42, yamaduta(t, i, "raise"))}</g>')
        if t > tdu: s.append(f'<circle cx="430" cy="1300" r="{330+30*math.sin(t*6):.0f}" fill="none" stroke="#FFE7B0" stroke-width="10" opacity=".6"/>')
    else:
        k = ease(clamp((t - tya + 0.3) / 0.8))
        s.append(f'<g opacity="{k:.2f}">{buffalo(t, 820, 1660, 0.45, flip=-1)}{put(860, 1640, 0.56, yama(t, "raise", glow=0.5))}</g>')
        kn = ease(clamp((t - tpa + 0.3) / 0.7))
        s.append(noose(860 + 210 * 0.56, 1640 - 770 * 0.56, 410, 1340, t, kn, loop=110))
    over = tag('यमदूत', 540, 330, popscale(t, tdu) * (1 - clamp((t - tya + 0.3) / 0.3)), 64)
    over += tag('यमराज', 540, 330, popscale(t, tya), 70)
    return S.frame('yama', t, ''.join(s), over)


def scene_shiva(t):
    a = SC['shiva']['start']
    tsh, tpr, tka = when('भगवान शिव', 'shiva'), when('प्रहार'), when('कालांतक')
    s = [linga_scene_bg(t, 'g_sv', ('#141238', '#2E2260', '#5A3A7A'))]
    burst = ease(clamp((t - a) / 0.8))
    s.append(f'<circle cx="430" cy="1300" r="{200+500*burst:.0f}" fill="url(#halo)" opacity="{0.8*burst:.2f}"/>')
    s.append(linga(430, 1560, 1.0, t, glow=0.8))
    rise = ease(clamp((t - a - 0.2) / 1.2))
    s.append(f'<g opacity="{rise:.2f}">{place(430, 1620 - 140 * rise, 0.7, shiva_stand(t, look=4))}</g>')
    s.append(put(170, 1660, 0.42, markandeya(t, 'namaste', look=6)))
    hit = ease(clamp((t - tpr - 0.4) / 0.6))
    if tpr - 0.4 < t < tpr + 0.6:
        s.append(f'<circle cx="680" cy="1350" r="{120+200*clamp((t-tpr+0.4)):.0f}" fill="url(#aglow)" opacity=".8"/>')
    s.append(put(640 + 60 * hit, 1660, 0.52, yama(t, 'stand', fallen=hit * 0.9)))
    if t > tka: s.append(sparkles(t, seed=5, n=18, area=(150, 900, 600, 1500)))
    over = tag('कालांतक', 540, 330, popscale(t, tka), 80)
    over += tag('काल का अंत करने वाले', 540, 470, popscale(t, when('काल का अंत')), 50)
    return S.frame('shiva', t, ''.join(s), over)


def scene_revive(t):
    a = SC['revive']['start']
    tst, tdv, tli, t16 = when('मृत्यु रुक'), when('देवताओं'), when('फिर से जीवित'), when('सदा सोलह वर्ष')
    s = [kailash_bg(t, 'g_rv', 'dusk')]
    if t < tdv - 0.2:
        # a still world: an hourglass that stops
        k = popscale(t, tst)
        if k > 0:
            s.append(f'<g transform="translate(540 820) scale({k:.2f})"><path d="M-90 -140 L90 -140 L10 0 L90 140 L-90 140 L-10 0Z" fill="#F4E4C1" stroke="{O}" stroke-width="7"/>'
                     f'<path d="M-50 -100 L50 -100 L6 -20 L-6 -20Z" fill="#E2A93B"/><path d="M-60 130 L60 130 L20 90 L-20 90Z" fill="#E2A93B"/>'
                     f'<rect x="-100" y="-160" width="200" height="22" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/><rect x="-100" y="138" width="200" height="22" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/></g>')
        s.append(put(640, 1760, 0.5, yama(t, 'stand', expr='calm', fallen=0.9)))
        s.append(place(330, 1800, 0.7, shiva_stand(t)))
    else:
        up = ease(clamp((t - tli) / 1.0))
        for i, x in enumerate((90, 990)):
            s.append(put(x, 1800, 0.38, deva(t, i)))
        s.append(place(320, 1800, 0.66, shiva_stand(t, look=4)))
        s.append(put(700, 1760, 0.5, yama(t, 'pray' if up > 0.8 else 'stand', expr='calm', fallen=0.9 * (1 - up))))
        if up > 0: s.append(f'<circle cx="720" cy="1450" r="{260*up:.0f}" fill="url(#halo)" opacity="{0.6*up:.2f}"/>')
        k = ease(clamp((t - t16 + 0.3) / 0.6))
        if k > 0:
            s.append(f'<g opacity="{k:.2f}">{put(520, 1400, 0.36, markandeya(t, "namaste"))}</g>')
            s.append(sparkles(t, seed=11, n=14, area=(380, 700, 1300, 1800)))
    over = counter(16, popscale(t, t16), 860, 560)
    over += tag('देवताओं की प्रार्थना', 540, 330, popscale(t, tdv), 56)
    return S.frame('revive', t, ''.join(s), over)


def scene_temple(t):
    a = SC['temple']['start']
    s = [sky('#3A2E2A', '#7A6250', '#D9B07A', 'g_tm')]
    s.append(f'<rect x="0" y="1380" width="1080" height="540" fill="#8A6A4A"/>')
    k = ease(clamp((t - a) / 1.2))
    s.append(gopuram(540, 1400, 1.05, glow=0.4 * k))
    for i, x in enumerate((160, 920)): s.append(diya(x, 1520, 1.6, t, seed=i))
    over = tag('तिरुक्कडैयूर, तमिलनाडु', 540, 330, popscale(t, when('तिरुक्कडैयूर')), 58)
    over += source_card('मंदिर परंपरा', popscale(t, a + 1.5), 520)
    return S.frame('temple', t, ''.join(s), over)


def scene_purana(t):
    a = SC['purana']['start']
    tvar, tbm = when('वर देते'), when('बुढ़ापा और मृत्यु')
    s = [kailash_bg(t, 'g_pr', 'gold')]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".5"/>')
    s.append(place(330, 1780, 0.66, shiva_stand(t, look=4)))
    s.append(put(620, 1740, 0.52, parvati(t, pose='bless', look=6)))
    s.append(put(880, 1800, 0.44, markandeya(t, 'namaste', look=-6)))
    if t > tvar:
        k = ease(clamp((t - tvar) / 1.0))
        s.append(f'<circle cx="880" cy="1500" r="{280*k:.0f}" fill="url(#halo)" opacity="{0.6*k:.2f}"/>')
    if t > tbm: s.append(sparkles(t, seed=14, n=16, area=(650, 1060, 1100, 1700)))
    over = source_card('भागवत पुराण 12.10.36', popscale(t, a + 0.3), 420)
    over += tag('वरदान', 540, 620, popscale(t, tvar), 60)
    return S.frame('purana', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tb, to = when('भक्ति'), when('ॐ नमः शिवाय')
    s = [sky(*SKY, 'g_en'), stars(t, 9, 60, 700)]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".6"/>')
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="{GROUND}"/>')
    s.append(linga(660, 1520, 0.9, t, glow=0.6))
    for i, x in enumerate((480, 860)): s.append(diya(x, 1540, 1.2, t, seed=i))
    s.append(put(320, 1560, 0.5, markandeya(t, 'namaste')))
    if t > to: s.append(sparkles(t, seed=12, n=20, area=(100, 980, 500, 1400)))
    over = tag('ॐ नमः शिवाय', 540, 330, popscale(t, to), 70)
    over += tag('भक्ति', 540, 330, popscale(t, tb) * (1 - clamp((t - to + 0.3) / 0.3)), 66)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'boon': scene_boon, 'boy': scene_boy, 'tapas': scene_tapas, 'yama': scene_yama,
          'shiva': scene_shiva, 'revive': scene_revive, 'temple': scene_temple, 'purana': scene_purana, 'end': scene_end}
