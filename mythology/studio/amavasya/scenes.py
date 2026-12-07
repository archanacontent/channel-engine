import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
fire_pit = _hh.fire_pit
tree, rishi = _pr.tree, _pr.rishi
chandra, krishna = _sk.chandra, _dr.krishna

S = Story('/home/claude/amavasya/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# vishnu palette (brand.yaml): deep blue for the moonless night; temple was used for the last video
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
NIGHT = ('#050B1E', '#0B2447', '#19376D')
DAWN = ('#0B2447', '#576CBC', '#E8A07A')


# ---------------- characters ----------------
def devotee(t, pose='pray', **kw):
    """A householder in a white dhoti with an orange turban, offering tarpan. Feet at 0,0."""
    return asura(t, '#D9A877', '#F4F1EA', pose, beard=False, headwear='turban', seed=4, **kw)


def pitr(t, i=0, glow=0.6, o=0.55):
    """An ancestor (pitr): an old bearded figure drawn pale and see-through, with a soft halo.
    i 0..2 = father, grandfather, great-grandfather. Feet at 0,0."""
    body = asura(t, ['#E8D8C0', '#E0D0BC', '#D8CCC0'][i % 3], '#F4F1EA', 'pray', beard=True, headwear='turban', seed=30 + i)
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + f'<g opacity="{o:.2f}">{body}</g>'


def lota(x, y, s=1.0, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s})"><path d="M-40 -20 Q-60 30 0 50 Q60 30 40 -20 Q30 -40 22 -50 L-22 -50 Q-30 -40 -40 -20Z" fill="#C8743A" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-52" rx="30" ry="9" fill="#E8A060" stroke="{O}" stroke-width="4"/></g>')


def stream(x0, y0, x1, y1, t, k=1.0, til=True):
    """Water poured from (x0,y0) falling to (x1,y1), with black sesame seeds."""
    if k <= 0: return ''
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    d = f'M{x0:.0f} {y0:.0f} Q{x0+(xe-x0)*0.8:.0f} {y0:.0f} {xe:.0f} {ye:.0f}'
    s = f'<path d="{d}" fill="none" stroke="#BFE6FA" stroke-width="16" stroke-linecap="round" opacity=".85"/><path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="12 18" stroke-dashoffset="{-t*120:.0f}" opacity=".9"/>'
    if til:
        for i in range(6):
            u = ((t * 0.9 + i / 6) % 1) * k
            px = x0 + (xe - x0) * u + 6 * math.sin(i * 3)
            py = y0 + (ye - y0) * u * u
            s += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="5" ry="3" fill="#1A1010"/>'
    for i in range(3):
        r = 20 + 40 * ((t * 1.5 + i / 3) % 1)
        s += f'<ellipse cx="{xe:.0f}" cy="{ye:.0f}" rx="{r:.0f}" ry="{r*0.3:.0f}" fill="none" stroke="#DFF3FA" stroke-width="3" opacity="{1-r/60:.2f}"/>'
    return s


def kusha(x, y, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for a in (-18, -8, 0, 8, 18):
        g += f'<path d="M0 0 Q{a*2} -60 {a*4} -130" fill="none" stroke="#7FA83A" stroke-width="7" stroke-linecap="round"/>'
    return g + '<rect x="-14" y="-12" width="28" height="12" rx="4" fill="#C9A24A"/></g>'


def leaf_pindas(x, y, s, n, t, labels=()):
    """Three rice pindas on a leaf. n pindas shown (fractional pops the next one)."""
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-330 0 Q0 -120 330 0 Q0 90 -330 0Z" fill="#3E8E4A" stroke="{O}" stroke-width="6"/><path d="M-300 0 L300 0" stroke="#2E6B3A" stroke-width="5"/>'
    for i in range(3):
        k = clamp(n - i)
        if k <= 0: continue
        sc = popscale(k, 0, 1.0) if k < 1 else 1
        cx = -180 + i * 180
        g += f'<g transform="translate({cx},-40) scale({sc:.2f})"><circle r="62" fill="#F6F1E2" stroke="{O}" stroke-width="5"/><circle cx="-18" cy="-20" r="12" fill="#FFFFFF"/>'
        g += ''.join(f'<ellipse cx="{12*math.cos(j*2.1)+20*math.sin(j):.0f}" cy="{10*math.sin(j*1.7):.0f}" rx="4" ry="2.5" fill="#1A1010"/>' for j in range(5)) + '</g>'
        if i < len(labels):
            g += f'<text x="{cx}" y="100" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#FFE7B0" stroke="{O}" stroke-width="8" paint-order="stroke" opacity="{k:.2f}">{labels[i]}</text>'
    return g + '</g>'


# ---------------- backgrounds ----------------
def ghat(t, gid, cols=NIGHT, star=True):
    s = [sky(*cols, gid)]
    if star: s.append(stars(t, 4, 90, 900))
    s.append('<path d="M0 1050 L160 930 L330 1010 L520 900 L720 1000 L900 920 L1080 990 V1150 H0Z" fill="#0E1A38"/>')
    s.append(f'<rect x="0" y="1120" width="1080" height="800" fill="#1E3A6A"/>')
    for k in range(5):
        off = (t * 40 + k * 140) % 360
        s.append(f'<path d="M{-120+off+k*230:.0f} {1180+k*60} q50 -12 100 0" fill="none" stroke="#7FA8D8" stroke-width="4" opacity=".6"/>')
    # stone steps on the left
    for i in range(4):
        s.append(f'<rect x="0" y="{1520+i*100}" width="{460-i*70}" height="100" fill="{["#8A7A6A", "#7A6A5A"][i % 2]}" stroke="{O}" stroke-width="4"/>')
    return ''.join(s)


def altar_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid), stars(t, 7, 50, 700)]
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="{GROUND}"/>')
    s.append(tree(80, 1180, 1.0, t, '#2E5A4A')); s.append(tree(1000, 1180, 1.1, t, '#2E5A4A'))
    return ''.join(s)


def new_moon(x, y, r, t, k=1.0):
    """The empty place of the moon: a faint dark disc with a thin rim."""
    return (f'<circle cx="{x}" cy="{y}" r="{r*1.6:.0f}" fill="#000" opacity="{0.15*k:.2f}"/><circle cx="{x}" cy="{y}" r="{r}" fill="#0A1028" opacity="{k:.2f}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#9AB0E0" stroke-width="4" stroke-dasharray="10 12" opacity="{0.7*k:.2f}" transform="rotate({t*20:.0f} {x} {y})"/>')


# ---------------- scenes ----------------
def scene_hook(t):
    tp, tt = when('पितरों'), when('तर्पण')
    s = [ghat(t, 'g_hk')]
    s.append(new_moon(780, 420, 90, t))
    up = ease(clamp((t - tp + 0.3) / 1.2))
    for i, x in enumerate((300, 540, 780)):
        s.append(put(x, 1050 - 60 * up + 10 * math.sin(t * 2 + i), 0.36, pitr(t, i, glow=0.5 * up, o=0.5 * up)))
    pour = ease(clamp((t - tt + 0.2) / 0.6))
    s.append(put(660, 1800, 0.55, devotee(t, 'pray')))
    s.append(lota(600, 1560, 0.9, -60 * pour))
    s.append(stream(570, 1550, 450, 1760, t, pour))
    over = tag('पितृ तर्पण', 540, 330, popscale(t, tt), 72)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a = SC['today']['start']
    tc = when('चंद्रमा', 'today')
    s = [ghat(t, 'g_td')]
    # the moon wanes and disappears
    ph = clamp((t - a) / max(0.5, tc - a + 1.2))
    if ph < 1:
        s.append(chandra(540, 640, 140, t, phase=ph, bright=1 - 0.6 * ph, mid='mtd'))
    s.append(new_moon(540, 640, 140, t, ease(clamp((ph - 0.7) / 0.3))))
    for i, x in enumerate((180, 900)): s.append(diya(x, 1500, 1.4, t, seed=i))
    s.append(put(300, 1800, 0.5, devotee(t, 'pray', look=6)))
    over = tag('मार्गशीर्ष अमावस्या', 540, 330, popscale(t, a + 0.2), 66)
    over += tag('8 दिसंबर', 540, 470, popscale(t, a + 0.6), 50)
    return S.frame('today', t, ''.join(s), over)


def scene_manu(t):
    a, b = SC['manu']['start'], SC['manu']['end']
    tm, td, tk, ts, ta = when('एक महीना'), when('एक दिन और एक रात'), when('कृष्ण पक्ष', 'manu'), when('शुक्ल पक्ष'), when('अंतिम दिन')
    s = [altar_bg(t, 'g_mn', NIGHT)]
    # a month as a wheel: dark half = their day, bright half = their night
    k = popscale(t, tm)
    if k > 0:
        cx, cy, r = 540, 900, 300
        s.append(f'<g transform="translate({cx} {cy}) scale({k:.2f})">'
                 f'<path d="M0 {-r} A{r} {r} 0 0 1 0 {r}Z" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M0 {-r} A{r} {r} 0 0 0 0 {r}Z" fill="#141C3A" stroke="{O}" stroke-width="6"/>'
                 f'<text x="-150" y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#FFE7B0">कृष्ण पक्ष</text>'
                 f'<text x="-150" y="50" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="{ACCENT}">दिन</text>'
                 f'<text x="150" y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#3A2A6A">शुक्ल पक्ष</text>'
                 f'<text x="150" y="50" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#5A3A2A">रात</text>')
        # the pointer walks round the month; it stops at the end of the dark half (Amavasya) at the end
        u = clamp((t - tm) / max(1, ta - tm))
        ang = 180 + 360 * u if t < ta else 360
        ang = ang + 0 * t
        s.append(f'<g transform="rotate({ang:.1f})"><line x1="0" y1="0" x2="0" y2="{-r+30}" stroke="#E2A93B" stroke-width="14" stroke-linecap="round"/></g><circle r="22" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        if t > ta:
            s.append(f'<g transform="translate(0 {-r})" ><circle r="{46+6*math.sin(t*6):.0f}" fill="#0A1028" stroke="{ACCENT}" stroke-width="8"/></g>')
        s.append('</g>')
    # ancestors awake in the dark half, asleep in the bright half
    awake = 1.0 if (tk - 0.2 < t < ts - 0.2 or t > ta) else 0.45
    for i, x in enumerate((200, 540, 880)):
        s.append(put(x, 1820, 0.4, pitr(t, i, glow=0.5 * awake, o=0.35 + 0.4 * awake)))
    over = source_card('मनुस्मृति 1.66', popscale(t, a + 0.3), 420)
    over += tag('1 महीना = पितरों का 1 दिन', 540, 1460, popscale(t, td), 50)
    over += tag('अमावस्या', 540, 1290, popscale(t, ta), 60)
    return S.frame('manu', t, ''.join(s), over)


def scene_vedic(t):
    a = SC['vedic']['start']
    tpy, tpu, tam = when('पिंड पितृ यज्ञ'), when('न पूर्व में'), when('अमावस्या', 'vedic')
    s = [altar_bg(t, 'g_vd', NIGHT)]
    # east and west skies, both empty
    k = popscale(t, tpu)
    for x, lab in ((200, 'पूर्व'), (880, 'पश्चिम')):
        if k > 0:
            s.append(f'<g transform="translate({x} 700) scale({k:.2f})">{new_moon(0, 0, 70, t)}'
                     f'<path d="M-60 -60 L60 60 M60 -60 L-60 60" stroke="#E86A5A" stroke-width="12" stroke-linecap="round"/>'
                     f'<text y="140" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="52" fill="#FFE7B0">{lab}</text></g>')
    s.append(fire_pit(540, 1560, t))
    s.append(f'<circle cx="540" cy="1460" r="{200+15*math.sin(t*5):.0f}" fill="url(#aglow)" opacity=".5"/>')
    s.append(put(260, 1800, 0.55, rishi(t, 'pray', look=6)))
    s.append(put(820, 1800, 0.5, devotee(t, 'pray', look=-6)))
    over = source_card('शतपथ ब्राह्मण 2.4.2', popscale(t, a + 0.3), 420)
    over += tag('पिंड पितृ यज्ञ', 540, 1060, popscale(t, tpy) * (1 - clamp((t - tpu + 0.3) / 0.3)), 64)
    over += tag('अमावस्या', 540, 1060, popscale(t, tam), 66)
    return S.frame('vedic', t, ''.join(s), over)


def scene_time(t):
    a = SC['time']['start']
    t1, t2, t3, tl = when('पूर्वाह्न'), when('मध्याह्न'), when('अपराह्न'), when('दोपहर के बाद')
    s = [sky('#3A6AA8', '#8AB8E0', '#F2D3A0', 'g_tm')]
    s.append(f'<path d="M0 1250 Q540 1200 1080 1250 V1920 H0Z" fill="#4A6A3A"/>')
    # the sun travels across three sectors of the day
    cx, cy, R = 540, 1250, 460
    secs = [(t1, 'देव', '#F7D060', 180, 240), (t2, 'मनुष्य', '#F2A65A', 240, 300), (t3, 'पितृ', '#9AB0E0', 300, 360)]
    for tk_, lab, col, a0, a1 in secs:
        k = ease(clamp((t - tk_ + 0.2) / 0.5))
        if k <= 0: continue
        p0 = (cx + R * math.cos(math.radians(a0)), cy + R * math.sin(math.radians(a0)))
        p1 = (cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1)))
        s.append(f'<path d="M{cx} {cy} L{p0[0]:.0f} {p0[1]:.0f} A{R} {R} 0 0 1 {p1[0]:.0f} {p1[1]:.0f}Z" fill="{col}" opacity="{0.35*k:.2f}" stroke="{O}" stroke-width="4"/>')
        am = math.radians((a0 + a1) / 2)
        s.append(f'<text x="{cx+R*0.62*math.cos(am):.0f}" y="{cy+R*0.62*math.sin(am)+20:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="58" fill="#1A1030" opacity="{k:.2f}">{lab}</text>')
    u = clamp((t - a) / max(1, tl - a))
    ang = math.radians(185 + 170 * u)
    sx, sy = cx + (R + 60) * math.cos(ang), cy + (R + 60) * math.sin(ang)
    s.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="110" fill="url(#aglow)"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="56" fill="#FFE38A" stroke="{O}" stroke-width="5"/>')
    # the three who receive: a god, a man, an ancestor
    s.append(put(220, 1820, 0.42, asura(t, '#E8B88A', '#3E6FB5', 'stand', headwear='crown', seed=2)))
    s.append(put(540, 1820, 0.42, devotee(t, 'stand')))
    s.append(put(860, 1820, 0.42, pitr(t, 1, glow=0.6 if t > t3 else 0.2, o=0.8)))
    over = tag('दोपहर के बाद', 540, 330, popscale(t, tl), 64)
    return S.frame('time', t, ''.join(s), over)


def scene_pinda(t):
    a = SC['pinda']['start']
    tj = when('जल', 'pinda')
    s = [altar_bg(t, 'g_pd')]
    n = 3 * clamp((t - when('पिता')) / 2.4)
    s.append(leaf_pindas(540, 1300, 1.25, n, t, ('पिता', 'दादा', 'परदादा')))
    for i, x in enumerate((200, 540, 880)):
        k = clamp(n - i)
        s.append(put(x, 1000 + 8 * math.sin(t * 2 + i), 0.34, pitr(t, i, glow=0.5 * k, o=0.15 + 0.5 * k)))
    pour = ease(clamp((t - tj + 0.2) / 0.6))
    if pour > 0:
        s.append(lota(860, 1500, 1.0, -60 * pour))
        s.append(stream(840, 1490, 720, 1560, t, pour, til=False))
    over = tag('तीन पिंड', 540, 330, popscale(t, when('तीन पिंड')), 70)
    return S.frame('pinda', t, ''.join(s), over)


def scene_tarpan(t):
    a = SC['tarpan']['start']
    tw, tm = when('तृप्', 'tarpan'), when('तिल और कुश')
    s = [ghat(t, 'g_tp', DAWN, star=False)]
    s.append(f'<circle cx="540" cy="1080" r="{140}" fill="url(#aglow)" opacity=".7"/>')
    # devotee standing waist-deep, offering water
    s.append(put(600, 1900, 0.62, devotee(t, 'pray', look=-4)))
    s.append(f'<rect x="300" y="1640" width="700" height="280" fill="#1E3A6A" opacity=".85"/>')
    pour = 0.5 + 0.5 * math.sin((t - a) * 1.4)
    s.append(lota(560, 1610, 0.9, -70 * pour))
    s.append(stream(530, 1600, 420, 1700, t, max(0.3, pour)))
    s.append(kusha(640, 1600, 0.5))
    up = ease(clamp((t - tm) / 1.5))
    for i, x in enumerate((250, 540, 830)):
        s.append(put(x, 900 - 40 * up, 0.32, pitr(t, i, glow=0.3 + 0.4 * up, o=0.3 + 0.4 * up)))
    if up > 0: s.append(sparkles(t, seed=6, n=14, area=(120, 960, 300, 950)))
    over = tag('तृप् = तृप्त करना', 540, 330, popscale(t, tw) * (1 - clamp((t - tm + 0.3) / 0.3)), 60)
    over += tag('जल, तिल, कुश', 540, 330, popscale(t, tm), 66)
    over += source_card('मान्यता', popscale(t, when('मान्यता है')), 1180) if t < tm + 2.5 else ''
    return S.frame('tarpan', t, ''.join(s), over)


def scene_gita(t):
    a = SC['gita']['start']
    tg, tq, tmn = when('भगवद्गीता'), when('मासानां'), when('महीनों में')
    s = [sky(*SKY, 'g_gt'), stars(t, 9, 60, 700)]
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    k = ease(clamp((t - a) / 1.0))
    s.append(f'<circle cx="540" cy="1250" r="{300+260*k:.0f}" fill="url(#halo)" opacity="{0.7*k:.2f}"/>')
    s.append(f'<g opacity="{0.3+0.7*k:.2f}">{put(540, 1820, 0.62, krishna(t))}</g>')
    if t > tq: s.append(sparkles(t, seed=8, n=16, area=(150, 930, 700, 1500)))
    over = source_card('भगवद्गीता 10.35', popscale(t, tg), 420)
    over += tag('मासानां मार्गशीर्षोऽहम्', 540, 620, popscale(t, tq), 60)
    over += tag('महीनों में मैं मार्गशीर्ष हूँ', 540, 760, popscale(t, tmn), 48)
    return S.frame('gita', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    ts, tp = when('स्नान'), when('पूर्वजों')
    s = [ghat(t, 'g_en')]
    s.append(new_moon(780, 420, 80, t))
    # floating lamps drifting on the river
    for i in range(5):
        x = (120 + i * 210 + (t - a) * 30) % 1180 - 50
        s.append(diya(x, 1260 + 40 * (i % 2), 1.0, t, seed=i))
    s.append(put(260, 1760, 0.5, devotee(t, 'pray', look=6)))
    up = ease(clamp((t - tp) / 2.5))
    for i, x in enumerate((540, 720, 900)):
        s.append(put(x, 1000 - 200 * up, 0.3, pitr(t, i, glow=0.5, o=0.6 * (1 - 0.5 * up))))
    if up > 0: s.append(sparkles(t, seed=12, n=20, area=(400, 1040, 200, 900)))
    over = tag('स्नान, दान, तर्पण', 540, 330, popscale(t, ts), 64)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'manu': scene_manu, 'vedic': scene_vedic, 'time': scene_time,
          'pinda': scene_pinda, 'tarpan': scene_tarpan, 'gita': scene_gita, 'end': scene_end}
