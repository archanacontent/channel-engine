import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_bh = _load('bhscenes', '/home/claude/balhanuman/scenes.py')
brahma, vishnu, rishi, baby, tree = _br.brahma, _pr.vishnu, _pr.rishi, _pr.baby, _pr.tree
ascetic, narada, parvati, tick = _hn.ascetic, _sv.narada, _vr.parvati, _bh.tick

S = Story('/home/claude/datta/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml): a rishi's ashram story; the previous video used surya
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
DAWN = ('#2A2A3A', '#6A6A7A', '#E8C8A0')


# ---------------- characters and props (reusable) ----------------
def anasuya(t, **kw):
    """Anasuya: saffron saree with a red border, hair in a bun, no crown."""
    return woman(t, '#E6B88E', '#E8913A', '#C8362E', **kw)


def atri(t, pose='pray', look=0, glow=0.0):
    """Atri Muni: the white-robed bearded rishi."""
    return rishi(t, pose, look=look, glow=glow)


def datta(t, pose='stand', look=0, glow=0.0):
    """Dattatreya with three heads (the Trimurti in one form), saffron robe. Feet at 0,0."""
    skin = '#E6B88E'
    side = ''
    for sx in (-1, 1):
        side += (f'<g transform="translate({sx*100},-720) scale(0.8)"><ellipse rx="54" ry="64" fill="{skin}" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-50 -30 Q-56 -120 0 -124 Q56 -120 50 -30 Q0 -60 -50 -30Z" fill="#3B2A22" stroke="{O}" stroke-width="5"/>'
                 f'<circle cx="0" cy="-118" r="26" fill="#3B2A22" stroke="{O}" stroke-width="4"/>'
                 f'<circle cx="-18" cy="0" r="6" fill="{O}"/><circle cx="18" cy="0" r="6" fill="{O}"/>'
                 f'<path d="M-12 30 q12 6 24 0" fill="none" stroke="{O}" stroke-width="4"/></g>')
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{300*glow+80:.0f}" ry="{460*glow+90:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + side + asura(t, skin, '#E8802E', pose, headwear='crown', seed=21, look=look)


def cradle(x, y, s, t, swing=1.0, babies=3, k=1.0):
    """A wooden cradle hanging from a frame, rocking, with up to three babies lying in it."""
    if k <= 0: return ''
    a = 6 * swing * math.sin(t * 2.4)
    g = f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<path d="M-330 0 L-300 -520 M330 0 L300 -520 M-320 -520 L320 -520" stroke="#6A4A2A" stroke-width="22" stroke-linecap="round" fill="none"/>'
    g += f'<g transform="rotate({a:.1f} 0 -520)">'
    g += f'<path d="M-200 -520 L-230 -200 M200 -520 L230 -200" stroke="#C8A060" stroke-width="6"/>'
    g += f'<path d="M-270 -200 L270 -200 Q260 -80 0 -70 Q-260 -80 -270 -200Z" fill="#C98A3A" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-240 -170 Q0 -150 240 -170" stroke="#E2A93B" stroke-width="10" fill="none"/>'
    for i in range(babies):
        g += baby(-150 + i * 150, -200, 1.1, 0, t)
        g += f'<circle cx="{-150+i*150-48}" cy="-238" r="5" fill="{["#C8362E", "#F2C230", "#F4F1EA"][i]}"/>'
    g += '</g></g>'
    return g


def drops(x0, y0, u, n=14, spread=380, seed=4):
    """Water sprinkled from a hand at x0,y0 in an arc to the right (u 0..1)."""
    if u <= 0 or u >= 1: return ''
    r = random.Random(seed); g = ''
    for i in range(n):
        dx = spread * (0.3 + 0.7 * r.random()) * u; dy = -260 * math.sin(u * math.pi) * (0.5 + r.random() * 0.5) + 420 * u * u
        g += f'<ellipse cx="{x0+dx:.0f}" cy="{y0+dy:.0f}" rx="9" ry="13" fill="#9AD8F0" stroke="#2F7598" stroke-width="2" opacity="{1-u*0.6:.2f}"/>'
    return g


def mountain_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid)]
    s.append('<path d="M-60 1180 L260 640 L420 820 L640 520 L900 900 L1140 760 V1300 H-60Z" fill="#4E6A62" stroke="#1E2A2A" stroke-width="5"/>')
    s.append('<path d="M640 520 L590 640 L640 620 L690 680 L720 600Z" fill="#C8D8D0"/>')
    s.append(f'<rect x="0" y="1260" width="1080" height="660" fill="{GROUND}"/>')
    # river Nirvindhya across the front
    s.append('<path d="M0 1440 Q300 1380 540 1450 T1080 1420 V1560 Q760 1520 540 1580 T0 1560Z" fill="url(#river)"/>')
    for k in range(4):
        off = (t * 50 + k * 260) % 1200 - 100
        s.append(f'<path d="M{off:.0f} {1490+k*14} q40 -10 80 0" fill="none" stroke="#E6F4FF" stroke-width="4" opacity=".7"/>')
    s.append(tree(110, 1300, 0.9, t) + tree(980, 1290, 0.8, t))
    return ''.join(s)


def ashram_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid)]
    s.append('<path d="M-40 1060 L200 820 L380 960 L560 760 L780 980 L1120 860 V1200 H-40Z" fill="#5E7A6A" opacity=".8"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="{GROUND}"/>')
    s.append('<path d="M0 1160 Q540 1110 1080 1160 V1230 Q540 1180 0 1230Z" fill="#6A7A4A"/>')
    s.append(tree(110, 1200, 1.0, t) + tree(990, 1220, 0.9, t))
    s.append(f'<g transform="translate(780,1190)"><path d="M-170 0 V-170 H170 V0Z" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-210 -160 L0 -330 L210 -160Z" fill="#8A6A3A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#4A3A2A"/></g>')
    return ''.join(s)


def heaven_bg(t, gid):
    s = [sky('#2A1E4A', '#5A4A8A', '#C8A8E0', gid), stars(t, 5, 50, 800)]
    for i, (x, y, sc) in enumerate(((180, 1250, 2.2), (540, 1320, 2.8), (900, 1250, 2.2), (300, 1500, 2.6), (800, 1520, 2.6))):
        s.append(cloud(x + 20 * math.sin(t * 0.8 + i), y, sc, '#F4EEFF', 0.95))
    s.append('<rect x="0" y="1560" width="1080" height="360" fill="#E8E0F8"/>')
    return ''.join(s)


def head_fire(x, y, t, k):
    """The fire of tapas rising from a rishi's head (Bhagavata 4.1.21)."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f})">'
    for i in range(5):
        xx = -40 + i * 20; h = (90 + 50 * abs(math.sin(t * 6 + i))) * k
        g += f'<path d="M{xx-16} 0 Q{xx-10} {-h*0.6:.0f} {xx} {-h:.0f} Q{xx+10} {-h*0.6:.0f} {xx+16} 0Z" fill="#FFB040" opacity=".85"/>'
    return g + '<circle r="60" fill="url(#fireglow)"/></g>'


def trimurti(t, xs=(220, 540, 860), y=1760, s=0.62, k=(1, 1, 1), glow=0.6):
    """Brahma, Vishnu and Shiva side by side. k fades each one in."""
    g = ''
    if k[0] > 0: g += f'<g opacity="{k[0]:.2f}">{put(xs[0], y + 60*(1-k[0]), s, brahma(t, "stand", glow=glow))}</g>'
    if k[1] > 0: g += f'<g opacity="{k[1]:.2f}">{put(xs[1], y + 60*(1-k[1]), s, vishnu(t))}</g>'
    if k[2] > 0: g += f'<g opacity="{k[2]:.2f}">{place(xs[2], y + 60*(1-k[2]), s * 1.5, shiva_stand(t))}</g>'
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tb = when('नन्हे बालक', 'hook'); tj = when('दत्त जयंती', 'hook')
    s = [ashram_bg(t, 'g_hk')]
    morph = ease((t - tb - 1.4) / 0.8)
    if morph < 1:
        s.append(f'<g opacity="{1-morph:.2f}">{trimurti(t, s=0.6)}</g>')
    if morph > 0:
        s.append(f'<circle cx="540" cy="1500" r="{360*morph:.0f}" fill="url(#halo)"/>')
        s.append(cradle(540, 1520, 0.95, t, 1.0, 3, morph))
    over = tag('त्रिदेव', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tj + 0.2) / 0.3)), 60)
    if t > tb + 0.5: over += tag('नन्हे बालक?', 540, 470, popscale(t, tb + 0.5) * (1 - clamp((t - tj + 0.2) / 0.3)), 56, '#FFD54A')
    if t > tj: over += tag('दत्त जयंती', 540, 330, popscale(t, tj), 64, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    tr, tn, te = when('ऋक्ष पर्वत'), when('निर्विंध्या'), when('एक पैर')
    s = [mountain_bg(t, 'g_tp')]
    if t < tr - 0.2:
        s.append(put(400, 1820, 0.9, atri(t, 'stand', look=4)))
        s.append(put(700, 1820, 0.82, anasuya(t, pose='namaste', look=-4)))
        over = source_card('भागवत पुराण, स्कंध 4, अध्याय 1', popscale(t, a + 0.3), y=300)
        over += tag('अत्रि मुनि', 400, 560, popscale(t, when('अत्रि मुनि', 'tapas')), 48) + tag('अनसूया', 700, 700, popscale(t, when('अनसूया', 'tapas')), 48)
        return S.frame('tapas', t, ''.join(s), over)
    glow = 0.3 + 0.3 * clamp((t - te) / 1.5) + 0.08 * math.sin(t * 4)
    s.append(put(540, 1400, 0.85, atri(t, 'pray', glow=glow)))
    s.append(head_fire(540, 1400 - 0.85 * 860, t, clamp((t - te - 0.6) / 1.0)))
    over = tag('ऋक्ष पर्वत', 540, 300, popscale(t, tr), 52)
    if t > tn: over += tag('निर्विंध्या नदी', 540, 440, popscale(t, tn), 48)
    if t > te: over += tag('सौ वर्ष, एक पैर पर', 540, 580, popscale(t, te), 50, '#FFD54A')
    return S.frame('tapas', t, ''.join(s), over)


def scene_appear(t):
    a, b = SC['appear']['start'], SC['appear']['end']
    tb, tv, tm, tp = when('ब्रह्मा', 'appear'), when('विष्णु', 'appear'), when('महेश'), when('पुत्र', 'appear')
    s = [ashram_bg(t, 'g_ap', DAWN)]
    s.append(f'<circle cx="540" cy="1200" r="{420+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    k = tuple(ease(clamp((t - x + 0.2) / 0.7)) for x in (tb, tv, tm))
    s.append(trimurti(t, xs=(190, 430, 690), y=1640, s=0.55, k=k))
    s.append(put(910, 1800, 0.55, atri(t, 'pray', look=-5)))
    over = ''
    for i, (txt, x, tt) in enumerate((('ब्रह्मा', 190, tb), ('विष्णु', 430, tv), ('महेश', 690, tm))):
        over += tag(txt, x, 300 + (i % 2) * 120, popscale(t, tt) * (1 - clamp((t - tp + 1.2) / 0.3)), 48)
    if t > tp - 1.0:
        over += tag('हमारे अंश, तुम्हारे पुत्र', 540, 330, popscale(t, tp - 1.0), 50, '#FFD54A')
        for i, x in enumerate((360, 540, 720)):
            kk = popscale(t, tp + 0.2 * i)
            if kk > 0: over += f'<g transform="translate({x},560) scale({kk:.2f})"><circle r="70" fill="url(#halo)"/>{baby(30, 10, 0.9, 0, t)}</g>'
    return S.frame('appear', t, ''.join(s), over)


def scene_folk(t):
    a, b = SC['folk']['start'], SC['folk']['end']
    s = [ashram_bg(t, 'g_fk')]
    s.append(put(300, 1840, 0.85, woman(t, '#D9A877', '#E8913A', '#C8362E', pose='stand', old=True, look=4)))
    for i, x in enumerate((620, 800)):
        s.append(put(x, 1840, 0.6, maid(t, i, look=-4, mouth='open' if (t * 2 + i) % 2 < 1 else 'smile')))
    over = source_card('लोक परंपरा', popscale(t, a + 0.3), y=320) + tag('कई रूप', 540, 520, popscale(t, when('कई रूप')), 52)
    return S.frame('folk', t, ''.join(s), over)


def scene_narada(t):
    a, b = SC['narada']['start'], SC['narada']['end']
    tp, tpr, tx = when('पतिव्रत'), when('प्रशंसा'), when('परीक्षा', 'narada')
    s = [heaven_bg(t, 'g_nd')]
    s.append(put(230, 1800, 0.6, narada(t, 'raise' if t < tx else 'stand', look=5, glow=0.3)))
    for i, (f, x, tt) in enumerate(((saraswati, 460, when('सरस्वती')), (lakshmi, 670, when('लक्ष्मी')), (parvati, 870, when('पार्वती')))):
        kk = ease(clamp((t - tt + 0.2) / 0.5))
        pose = 'ask' if t > tx else ('namaste' if t > tpr else 'stand')
        s.append(f'<g opacity="{kk:.2f}">{put(x, 1800 + 40*(1-kk), 0.56, f(t, pose=pose, look=-4, mouth="sad" if tpr < t < tx else "smile"))}</g>')
    over = ''
    if t > tp - 0.3 and t < tx - 0.2:
        over += tag('अनसूया का पतिव्रत', 540, 330, popscale(t, tp - 0.3), 52)
        k = popscale(t, tp)
        if k > 0: over += f'<g transform="translate(540,560) scale({k:.2f})"><circle r="120" fill="url(#halo)"/>{put(0, 110, 0.28, anasuya(t, pose="namaste"))}</g>'
    if t > tx: over += tag('परीक्षा', 540, 330, popscale(t, tx), 64, '#FFD54A')
    return S.frame('narada', t, ''.join(s), over)


def scene_test(t):
    a, b = SC['test']['start'], SC['test']['end']
    ts, tsad, tf, tc, tv = when('स्नान'), when('साधु'), when('भोजन', 'test'), when('शर्त'), when('बिना वस्त्र')
    s = [ashram_bg(t, 'g_ts')]
    if t < tsad - 0.2:
        u = ease((t - a) / 2.5)
        s.append(put(540 + 500 * u, 1820, 0.8, atri(t, 'stand', look=5)))
        s.append(f'<path d="M0 1700 Q540 1660 1080 1700 V1760 H0Z" fill="url(#river)" opacity=".8"/>')
        over = tag('स्नान के लिए', 540, 320, popscale(t, ts), 52)
        return S.frame('test', t, ''.join(s), over)
    s.append(put(220, 1840, 0.8, anasuya(t, pose='namaste' if t < tc else 'stand', look=4, mouth='sad' if t > tv else 'smile')))
    for i, x in enumerate((520, 720, 920)):
        u = ease(clamp((t - tsad - 0.2 * i) / 1.2))
        s.append(put(1200 - (1200 - x) * u, 1840, 0.72, ascetic(t, pose='namaste' if t > tf else 'stand', look=-4)))
    over = tag('साधु बनकर', 540, 300, popscale(t, tsad), 52) * 1 if t < tf - 0.2 else ''
    if t > tf - 0.2 and t < tc - 0.2: over += tag('भोजन दो', 540, 300, popscale(t, tf - 0.2), 56)
    if t > tc - 0.2: over += tag('कठिन शर्त', 540, 300, popscale(t, tc - 0.2), 58, '#FF8A6A')
    if t > tv: over += f'<rect width="{W}" height="{H}" fill="#3A0A14" opacity="{0.18*clamp((t-tv)/0.6):.2f}"/>'
    return S.frame('test', t, ''.join(s), over)


def scene_water(t):
    a, b = SC['water']['start'], SC['water']['end']
    tj, tb, tm, tp = when('जल'), when('नन्हे बालक', 'water'), when('माँ'), when('पालने')
    s = [ashram_bg(t, 'g_wt')]
    s.append(put(240, 1840, 0.82, anasuya(t, pose='namaste' if t < tj else ('give' if t < tm else 'hold'), look=4, glow=0.35 + 0.15 * math.sin(t * 3))))
    morph = ease(clamp((t - tb) / 0.7))
    if t < tp - 0.3:
        for i, x in enumerate((540, 730, 920)):
            if morph < 1: s.append(f'<g opacity="{1-morph:.2f}">{put(x, 1840, 0.72 * (1 - 0.6 * morph), ascetic(t, pose="namaste", look=-4))}</g>')
            if morph > 0: s.append(f'<g opacity="{morph:.2f}"><circle cx="{x}" cy="1470" r="{120*morph:.0f}" fill="url(#halo)"/>{baby(x + 40, 1480, 1.6, 0.0, t)}</g>')
        s.append(drops(380, 1840 - 0.82 * 470, clamp((t - tj) / 0.9), spread=560))
        if t > tm:
            s.append(diya(540, 1520, 1.2, t))
    else:
        s.append(cradle(680, 1600, 0.9, t, 1.0, 3, ease(clamp((t - tp + 0.3) / 0.5))))
    over = ''
    if t > tj and t < tb: over += tag('जल छिड़का', 540, 320, popscale(t, tj), 54)
    if t > tb: over += tag('तीनों देव, नन्हे बालक', 540, 320, popscale(t, tb), 50, '#FFD54A')
    if t > tb and 0 < t - tb < 0.3: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.45*(1-(t-tb)/0.3):.2f}"/>'
    if t > tp: over += tag('पालना', 540, 460, popscale(t, tp), 50)
    return S.frame('water', t, ''.join(s), over)


def scene_devis(t):
    a, b = SC['devis']['start'], SC['devis']['end']
    tv, tr = when('विनती'), when('असली रूप')
    s = [ashram_bg(t, 'g_dv')]
    s.append(put(200, 1840, 0.8, anasuya(t, pose='stand' if t < tr else 'bless', look=4)))
    if t < tr + 0.3:
        s.append(cradle(450, 1560, 0.7, t, 1.0, 3, 1 - clamp((t - tr) / 0.3)))
    else:
        k = ease(clamp((t - tr - 0.3) / 0.6))
        s.append(trimurti(t, xs=(380, 560, 740), y=1600, s=0.42, k=(k, k, k), glow=0.4))
    for i, (f, x) in enumerate(((saraswati, 660), (lakshmi, 820), (parvati, 980))):
        u = ease(clamp((t - a - 0.3 * i) / 1.4))
        y = 1860 if t < tr + 0.3 else 1900
        s.append(put(1250 - (1250 - x) * u, y, 0.58, f(t, pose='namaste' if t > tv else 'stand', look=-4, walk=1 - u)))
    over = tag('देवियों की विनती', 540, 300, popscale(t, tv), 52) if t < tr else tag('असली रूप', 540, 300, popscale(t, tr), 56, '#FFD54A')
    if 0 < t - tr - 0.3 < 0.3: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.5*(1-(t-tr-0.3)/0.3):.2f}"/>'
    return S.frame('devis', t, ''.join(s), over)


def scene_boon(t):
    a, b = SC['boon']['start'], SC['boon']['end']
    tv, tp = when('वर', 'boon'), when('पुत्र', 'boon')
    s = [ashram_bg(t, 'g_bn', DAWN)]
    s.append(f'<circle cx="640" cy="1250" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(trimurti(t, xs=(460, 680, 900), y=1700, s=0.52, glow=0.6))
    s.append(put(190, 1840, 0.8, anasuya(t, pose='namaste', look=4)))
    over = tag('वर माँगो', 540, 300, popscale(t, tv), 56)
    if t > tp - 0.5: over += tag('मेरे पुत्र बनें', 540, 440, popscale(t, tp - 0.5), 54, '#FFD54A')
    if t > tp: over += sparkles(t, seed=6, n=16, area=(300, 1040, 700, 1300))
    return S.frame('boon', t, ''.join(s), over)


def scene_sons(t):
    a, b = SC['sons']['start'], SC['sons']['end']
    ts, td, tdu, tm = when('सोम'), when('दत्तात्रेय', 'sons'), when('दुर्वासा'), when('तीन मुख')
    s = [ashram_bg(t, 'g_sn')]
    if t < tm - 0.3:
        s.append(put(540, 1880, 0.7, anasuya(t, pose='bless', look=0)))
        for i, (txt, x, tt, mark) in enumerate((('सोम', 220, ts, '#F4F1EA'), ('दत्तात्रेय', 540, td, '#E8802E'), ('दुर्वासा', 860, tdu, '#C8362E'))):
            k = popscale(t, tt)
            if k <= 0: continue
            y = 900 + (60 if i != 1 else 0)
            s.append(f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="150" fill="url(#halo)"/>'
                     f'<circle r="110" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>{baby(30, 20, 1.6, 0, t)}'
                     f'<circle cx="-48" cy="-30" r="8" fill="{mark}" stroke="{O}" stroke-width="2"/></g>')
        over = source_card('भागवत पुराण 4.1.33', popscale(t, a + 0.3), y=300)
        for i, (txt, x, tt) in enumerate((('सोम: ब्रह्मा', 220, ts), ('दत्तात्रेय: विष्णु', 540, td), ('दुर्वासा: शिव', 860, tdu))):
            if t > tt: over += tag(txt, x, 520 + (i % 2) * 120, popscale(t, tt), 40)
        return S.frame('sons', t, ''.join(s), over)
    s.append(f'<circle cx="540" cy="1250" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    k = ease(clamp((t - tm + 0.3) / 0.7))
    s.append(f'<g opacity="{k:.2f}">{put(540, 1860, 0.9, datta(t, "pray", glow=0.6))}</g>')
    over = tag('तीन मुख, एक रूप', 540, 320, popscale(t, tm), 56, '#FFD54A')
    return S.frame('sons', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    td = when('दत्त जयंती', 'answer')
    s = [ashram_bg(t, 'g_an', DAWN)]
    s.append(moon(860, 360, 80))
    s.append(f'<circle cx="540" cy="1250" r="{360+16*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1760, 0.82, datta(t, 'stand', glow=0.5)))
    for i, x in enumerate((150, 930)): s.append(diya(x, 1720, 1.6, t, seed=i))
    if t > td:
        for i, x in enumerate((250, 830)):
            s.append(put(x, 1880, 0.5, maid(t, i, pose='namaste', look=(4 if i == 0 else -4))))
    over = tag('मार्गशीर्ष पूर्णिमा', 540, 300, popscale(t, a + 0.3), 52)
    if t > td: over += tag('दत्त जयंती', 540, 450, popscale(t, td), 64, '#FFD54A')
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'tapas': scene_tapas, 'appear': scene_appear, 'folk': scene_folk, 'narada': scene_narada,
          'test': scene_test, 'water': scene_water, 'devis': scene_devis, 'boon': scene_boon, 'sons': scene_sons,
          'answer': scene_answer}
