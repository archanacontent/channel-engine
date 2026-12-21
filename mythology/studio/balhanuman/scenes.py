import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_kh = _load('khscenes', '/home/claude/kharmas/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_up = _load('upscenes', '/home/claude/utpanna/scenes.py')
_kv = _load('kvscenes', '/home/claude/kavach/scenes.py')
monkey, hanuman, HAN = _hn.monkey, _hn.hanuman, _hn.HAN
surya, indra, rishi, tree, water = _kh.surya, _pr.indra, _pr.rishi, _pr.tree, _pr.water
vajra, elephant, rocks, brahma, cave_inside = _dg.vajra, _mh.elephant, _mh.rocks, _br.brahma, _up.cave_inside
heaven_bg, bubble = _kv.heaven_bg, _kv.bubble

S = Story('/home/claude/balhanuman/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# hanuman palette (brand.yaml): Hanuman topic; the previous video used ekadashi
SKY = ('#4A1A0A', '#C8501E', '#F7A04A')
GROUND, ACCENT = '#7A3A1A', '#FFE7B0'
DAWN = ('#2A1A3A', '#C8501E', '#F7C07A')
NIGHT = ('#0E0820', '#2A1A48', '#4A2E6A')


# ---------------- characters and props (reusable) ----------------
def bal_hanuman(t, pose='stand', fly=0.0, look=0, mouth='smile', hurt=False):
    """Child Hanuman: orange fur, red langot, no crown, big round eyes. fly 0..1 tilts him into a leap. Feet at 0,0; draw at ~0.5 scale."""
    g = monkey(t, HAN[0], HAN[1], '#C8362E', pose=pose, look=look, seed=3, mouth=mouth, tailsway=1.4)
    if hurt:
        g += f'<path d="M-62 -700 q-14 20 -4 40" fill="none" stroke="#C8362E" stroke-width="8" stroke-linecap="round"/>'
    if fly > 0:
        g = f'<g transform="rotate({-55*fly:.1f} 0 -400)">{g}</g>'
    return g


def anjana(t, pose='stand', look=0, mouth='smile'):
    """Anjana, Hanuman's mother: warm skin, red saree with gold border."""
    return woman(t, '#D9A877', '#B8302A', '#E2A93B', pose=pose, look=look, mouth=mouth, seed=4)


def kesari(t, pose='stand', look=0):
    """Kesari, the vanara king: brown fur, blue dhoti, crown."""
    return monkey(t, '#A8642A', '#EBCB9F', '#3E6FB5', pose=pose, crown=True, look=look, seed=5)


def vayu(t, pose='stand', look=0, glow=0.0):
    """Vayu Dev: pale sky-blue skin, white-blue cloth, crown, swirling breeze around him. Feet at 0,0."""
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#blueaura)" opacity="{glow:.2f}"/>'
    g += asura(t, '#C8DCEC', '#6FB8E8', pose, headwear='crown', seed=17, look=look)
    for i in range(3):
        ph = (t * 1.2 + i / 3) % 1
        g += (f'<path d="M{-200+400*ph:.0f} {-300-160*i} q60 -40 120 0 t120 0" fill="none" stroke="#E6F6FF" stroke-width="9" '
              f'stroke-linecap="round" opacity="{0.8*math.sin(ph*math.pi):.2f}"/>')
    return g


def rahu(t, pose='evil', look=0):
    """Rahu: dark smoky skin, black cloth, crown, fierce face."""
    return asura(t, '#4A4A6A', '#1E1A2A', pose, headwear='crown', expr='evil', seed=19, look=look)


def jambavan(t, pose='stand', look=0):
    """Jambavan, the old bear king: dark brown fur, round ears, white beard, crown."""
    ears = ''.join(f'<circle cx="{x}" cy="-770" r="30" fill="#4A3426" stroke="{O}" stroke-width="5"/><circle cx="{x}" cy="-770" r="14" fill="#7A5A44"/>' for x in (-56, 56))
    return ears + asura(t, '#5A4030', '#8A5A2E', pose, beard=True, headwear='crown', seed=27, look=look)


def red_sun(x, y, r, t, k=1.0, bite=0.0):
    """The rising sun drawn like a ripe red fruit: a red disc with a small leaf; bite darkens one edge (Rahu)."""
    if k <= 0: return ''
    g = (f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="{r*2.0:.0f}" fill="url(#sunglow)"/>'
         f'<circle r="{r}" fill="#E8402A" stroke="#FFD27A" stroke-width="6"/><circle cx="{-r*0.3:.0f}" cy="{-r*0.3:.0f}" r="{r*0.28:.0f}" fill="#FF8A5A" opacity=".7"/>'
         f'<path d="M0 {-r} q20 -50 70 -50 q-20 40 -70 50Z" fill="#4E8F4A" stroke="{O}" stroke-width="4"/>')
    if bite > 0: g += f'<circle cx="{r*0.9:.0f}" cy="{-r*0.2:.0f}" r="{r*0.7*bite:.0f}" fill="#1E1A2A" opacity=".85"/>'
    return g + '</g>'


def fruit_tree_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid), f'<path d="M0 1150 Q300 1080 600 1130 T1080 1100 V1920 H0Z" fill="{GROUND}"/>']
    for x, sc in ((90, 1.1), (990, 1.0), (300, 0.7), (790, 0.75)):
        s.append(tree(x, 1190, sc, t, '#5A7A2A'))
        for i in range(3):
            s.append(f'<circle cx="{x+(i-1)*70*sc:.0f}" cy="{1190-300*sc+(i%2)*60*sc:.0f}" r="{16*sc:.0f}" fill="#E8402A" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)


def peak(x, y, s, col='#6A3A2A'):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-420 0 L-120 -520 L0 -440 L160 -640 L440 0Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M160 -640 L200 -540 L120 -560Z" fill="#F4E4C1"/></g>')


def flame_wind(t, x, y, k):
    """Cool wind lines streaming around a flying figure at x,y."""
    if k <= 0: return ''
    g = ''
    for i in range(6):
        ph = (t * 1.6 + i / 6) % 1
        a = i * math.pi / 3 + t
        rx, ry = x + 160 * math.cos(a), y + 120 * math.sin(a)
        g += f'<path d="M{rx:.0f} {ry:.0f} q40 -24 80 0 t80 0" fill="none" stroke="#E6F6FF" stroke-width="7" stroke-linecap="round" opacity="{k*0.8*math.sin(ph*math.pi):.2f}"/>'
    return g


def hermitage(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-200 0 L-200 -180 L200 -180 L200 0Z" fill="#C8A070" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-250 -170 L0 -330 L250 -170Z" fill="#9A7A3A" stroke="{O}" stroke-width="6"/><rect x="-50" y="-120" width="100" height="120" fill="#4A2E1E"/></g>')


def kalash_tip(x, y, ang):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f})"><path d="M-40 0 Q-50 -60 -20 -80 L20 -80 Q50 -60 40 0Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-24" y="-96" width="48" height="18" rx="6" fill="#C88A3A" stroke="{O}" stroke-width="4"/></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tn = when('नाम')
    s = [sky(*DAWN, 'g_hk'), red_sun(760, 520, 130 + 6 * math.sin(t * 3), t), '<path d="M0 1250 L300 1150 L620 1240 L1080 1120 V1920 H0Z" fill="#5A2A14"/>']
    u = ease((t - a - 0.4) / 2.2)
    x, y = 300 + 300 * u, 1700 - 700 * u
    s.append(flame_wind(t, x, y - 250, u))
    s.append(put(x, y, 0.62, bal_hanuman(t, 'carry', fly=u, look=4, mouth='wow')))
    over = tag('फल?', 760, 300, popscale(t, when('फल', 'hook')), 60)
    if t > tn: over += tag('नाम: हनुमान', 540, 1220, popscale(t, tn), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    tj, ta, tv = when('जाम्बवान', 'birth'), when('अंजना'), when('वायु देव', 'birth')
    if t < ta - 0.2:
        s = [sky(*NIGHT, 'g_bj'), stars(t, 5, 70, 900), water(t, 1250, ('#1E2A5A', '#6F8AC8'))]
        s.append(put(380, 1840, 0.95, jambavan(t, 'raise' if t > tj else 'stand', look=4)))
        s.append(put(800, 1840, 0.85, hanuman(t, pose='namaste', look=-4)))
        over = source_card('वाल्मीकि रामायण, किष्किंधा कांड 66', popscale(t, a + 0.3), y=300)
        over += tag('जाम्बवान', 380, 560, popscale(t, tj), 50)
        return S.frame('birth', t, ''.join(s), over)
    s = [fruit_tree_bg(t, 'g_bt')]
    s.append(put(320, 1840, 0.9, anjana(t, look=4)))
    s.append(put(720, 1840, 0.9, kesari(t, look=-4)))
    vk = clamp((t - tv + 0.3) / 0.6)
    if vk > 0: s.append(f'<g opacity="{vk:.2f}">{put(540, 1040 + 12 * math.sin(t*2), 0.55, vayu(t, "raise", glow=0.8))}</g>')
    over = tag('अंजना', 320, 1240, popscale(t, ta), 46) + tag('केसरी', 720, 1240, popscale(t, when('केसरी')), 46)
    if vk > 0: over += tag('पिता: वायु देव', 540, 300, popscale(t, tv), 54)
    return S.frame('birth', t, ''.join(s), over)


def scene_hunger(t):
    a, b = SC['hunger']['start'], SC['hunger']['end']
    tg, th = when('वन में'), when('भूख')
    s = [fruit_tree_bg(t, 'g_hu', cols=DAWN)]
    u = ease((t - tg) / 2.0)
    s.append(put(380 - 600 * u, 1840, 0.9, anjana(t, look=-4)))
    s.append(put(700, 1500, 0.55, bal_hanuman(t, 'scared' if t > th else 'stand', look=-3, mouth='open' if t > th else 'smile')))
    over = source_card('वाल्मीकि रामायण, उत्तर कांड 35', popscale(t, a + 0.3), y=300)
    if t > th:
        k = popscale(t, th)
        over += tag('भूख!', 700, 940, k, 60)
        for i in range(3):
            r = 40 + ((t - th) * 50 + i * 20) % 60
            over += f'<circle cx="700" cy="1110" r="{r:.0f}" fill="none" stroke="#FFE7B0" stroke-width="5" opacity="{0.7*(1-(r-40)/60):.2f}"/>'
    return S.frame('hunger', t, ''.join(s), over)


def scene_leap(t):
    a, b = SC['leap']['start'], SC['leap']['end']
    tf, tj, ty = when('पका फल'), when('उछल'), when('तीन सौ')
    rise = ease((t - a) / 2.5)
    s = [sky(*DAWN, 'g_lp'), red_sun(760, 1100 - 520 * rise, 130, t), '<path d="M0 1250 L300 1150 L620 1240 L1080 1120 V1920 H0Z" fill="#5A2A14"/>']
    u = ease((t - tj) / 2.4)
    x, y = 300 + 280 * u, 1800 - 900 * u
    s.append(flame_wind(t, x, y - 250, u * 0.6))
    s.append(put(x, y, 0.58, bal_hanuman(t, 'carry' if t > tj else 'point', fly=u, look=4, mouth='wow')))
    over = tag('पका फल?', 760, 260, popscale(t, tf), 56)
    if t > ty: over = tag('300 योजन', 540, 260, popscale(t, ty), 64)
    return S.frame('leap', t, ''.join(s), over)


def scene_surya(t):
    a, b = SC['surya']['start'], SC['surya']['end']
    tw, ts, tn = when('वायु देव', 'surya'), when('सूर्य देव', 'surya'), when('नहीं जलाया')
    s = [sky('#C8501E', '#F7A04A', '#FFE7B0', 'g_sr')]
    for i, (x, y, sc) in enumerate(((160, 1500, 1.4), (900, 1650, 1.2), (540, 1820, 2.0))):
        s.append(cloud(x + 30 * math.sin(t * 0.5 + i), y, sc, '#FFF2DC'))
    s.append(f'<g opacity="{0.35+0.65*clamp((t-ts+0.3)/0.6):.2f}">{put(780, 1300, 0.85, surya(t, "stand" if t < tn else "raise", look=-4, glow=1.0))}</g>')
    bob = 18 * math.sin(t * 2.4)
    s.append(flame_wind(t, 280, 960 + bob, clamp((t - tw) / 0.6)))
    s.append(put(280, 1250 + bob, 0.5, bal_hanuman(t, 'carry', fly=0.5, look=5, mouth='smile')))
    over = tag('ठंडी हवा', 280, 520, popscale(t, tw) * (1 - clamp((t - ts + 0.2) / 0.3)), 52)
    if t > ts: over += tag('यह तो बालक है', 540, 300, popscale(t, ts + 0.6), 54)
    if t > tn: over += tick(540, 480, popscale(t, tn), 0.8)
    return S.frame('surya', t, ''.join(s), over)


def tick(x, y, k, s=1.0):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k*s:.2f})"><circle r="80" fill="#2E8B57" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-36 0 L-8 28 L40 -30" fill="none" stroke="#FFF" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/></g>')


def scene_rahu(t):
    a, b = SC['rahu']['start'], SC['rahu']['end']
    tr, tl, ti = when('राहु', 'rahu'), when('लपका', 'rahu'), when('इंद्र', 'rahu')
    s = [sky('#2A1A3A', '#8A3A2A', '#F7A04A', 'g_rh')]
    s.append(red_sun(800, 480, 120, t, bite=clamp((t - tr) / 1.2) * (1 - clamp((t - tl) / 0.8))))
    if t < ti - 0.2:
        run = ease((t - tl - 0.3) / 1.4)
        s.append(put(760 + 500 * run, 1700 - 200 * run, 0.8, rahu(t, 'evil' if t < tl else 'stand', look=-4)))
        cx = 220 + 220 * ease((t - tl) / 1.0)
        s.append(put(cx, 1560, 0.5, bal_hanuman(t, 'carry', fly=0.4 + 0.3 * ease((t - tl) / 1.0), look=5, mouth='wow')))
        over = tag('राहु', 760, 520, popscale(t, tr), 52) if t < tl + 0.6 else tag('राहु भागा', 540, 300, popscale(t, tl + 0.6), 54)
        return S.frame('rahu', t, ''.join(s), over)
    s = [heaven_bg(t, 'g_rh2')]
    s.append(put(330, 1640, 0.85, rahu(t, 'raise', look=4)))
    s.append(put(760, 1640, 0.9, indra(t, 'stand', look=-4)))
    over = tag('शिकायत', 330, 680, popscale(t, ti), 50) + tag('इंद्र', 760, 680, popscale(t, ti + 0.4), 50)
    return S.frame('rahu', t, ''.join(s), over)


def scene_vajra(t):
    a, b = SC['vajra']['start'], SC['vajra']['end']
    te, tf, tv = when('ऐरावत', 'vajra'), when('फल', 'vajra'), when('वज्र', 'vajra')
    s = [heaven_bg(t, 'g_vj')]
    s.append(_white_elephant(t, 700, 1650, 0.85))
    s.append(put(720, 1650 - 0.85 * 380, 0.6, indra(t, 'raise', look=-4)))
    if t < tv + 0.1: s.append(put(720, 1650 - 0.85 * 380, 0.6, vajra(210, -800, 1.2, 20)))
    u = ease((t - tf) / 1.2)
    hx, hy = 220 + 200 * u, 1300 - 100 * u
    s.append(put(hx, hy, 0.48, bal_hanuman(t, 'carry', fly=0.5, look=5, mouth='wow')))
    if t > tv:
        v = clamp((t - tv) / 0.5)
        vx, vy = 720 + 0.6 * 210 + (hx + 60 - 720 - 126) * v, 1650 - 228 - 480 + (hy - 400 - 1650 + 228 + 480) * v
        s.append(f'<circle cx="{vx:.0f}" cy="{vy:.0f}" r="120" fill="url(#sunglow)"/>' + vajra(vx, vy, 1.0, -60 + 300 * v))
    over = tag('ऐरावत', 700, 1250, popscale(t, te), 50)
    if t > tf: over += tag('यह भी फल?', 300, 760, popscale(t, tf) * (1 - clamp((t - tv) / 0.3)), 50)
    if tv + 0.45 < t < tv + 0.75: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.7*(1-(t-tv-0.45)/0.3):.2f}"/>'
    return S.frame('vajra', t, ''.join(s), over)


def _white_elephant(t, x, y, s):
    """Airavata: the war elephant drawn pale white with a soft glow."""
    return (f'<ellipse cx="{x}" cy="{y-180*s:.0f}" rx="{420*s:.0f}" ry="{300*s:.0f}" fill="url(#halo)" opacity=".7"/>'
            f'<g filter="url(#whiten)">{elephant(t, x, y, s, flip=-1)}</g>')


def scene_jaw(t):
    a, b = SC['jaw']['start'], SC['jaw']['end']
    tg, th, tn = when('पर्वत'), when('हनु'), when('हनुमान', 'jaw')
    s = [sky(*SKY, 'g_jw'), peak(540, 1500, 1.2), '<rect x="0" y="1490" width="1080" height="430" fill="#4A2412"/>']
    fall = ease((t - a) / 1.2)
    y = 300 + (1500 - 1.2 * 640 + 20 - 300) * fall
    s.append(put(732 - 80 * (1 - fall), y, 0.5, f'<g transform="rotate({70*(1-fall):.0f} 0 -400)">{bal_hanuman(t, "scared" if fall < 1 else "stand", hurt=t > tg, mouth="wow")}</g>'))
    if a + 1.1 < t < a + 1.6: s.append(rocks(t * 2, 732, 760, 5, 5))
    over = ''
    if t > th - 0.1:
        k = popscale(t, th - 0.1)
        over += (f'<g transform="translate(300 380) scale({k:.2f})"><circle r="150" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
                 f'<text x="0" y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="88" fill="#C8362E">हनु</text>'
                 f'<text x="0" y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#5A2A10">= जबड़ा</text></g>')
    if t > tn - 0.2: over = tag('हनु + मान = हनुमान', 540, 1250, popscale(t, tn - 0.2), 62)
    return S.frame('jaw', t, ''.join(s), over)


def scene_vayu(t):
    a, b = SC['vayu']['start'], SC['vayu']['end']
    tc, tb, ts = when('गुफा'), when('बहना रोक'), when('साँस')
    if t < ts - 0.2:
        s = [cave_inside(t)]
        s.append(put(300, 1560, 0.95, vayu(t, 'stand', look=5, glow=0.6)))
        s.append(f'<g transform="translate(500 1462) rotate(90) scale(-1 1)">{put(0, 0, 0.38, bal_hanuman(t, "stand", hurt=True))}</g>')
        over = tag('वायु देव का क्रोध', 540, 300, popscale(t, a + 0.4), 54)
        if t > tb: over += tag('हवा बंद', 540, 450, popscale(t, tb), 56)
        return S.frame('vayu', t, ''.join(s), over)
    s = [sky('#3A3A3A', '#6A5A4A', '#9A8A6A', 'g_vy'), '<rect x="0" y="1200" width="1080" height="720" fill="#4A3A2A"/>']
    for x, sc in ((150, 0.9), (930, 1.0), (540, 0.8)): s.append(tree(x, 1240, sc, 0, '#6A6A3A'))
    s.append(put(330, 1840, 0.85, rishi(t, 'pray', look=3)))
    s.append(put(760, 1840, 0.85, anjana(t, 'stand', look=-3, mouth='wow')))
    over = tag('तीनों लोक', 540, 300, popscale(t, ts - 0.2), 54) + tag('साँस रुकी', 540, 450, popscale(t, ts + 0.4), 54)
    return S.frame('vayu', t, ''.join(s), over)


def scene_boons(t):
    a, b = SC['boons']['start'], SC['boons']['end']
    tt, tv, tsu, tbr, tin = when('छूकर'), when('वर दिए'), when('सौवाँ'), when('अस्त्र'), when('इच्छा')
    s = [heaven_bg(t, 'g_bn')]
    s.append(put(300, 1700, 0.85, brahma(t, 'raise' if t > tt else 'stand', look=4, glow=0.6)))
    alive = clamp((t - tt - 0.6) / 0.6)
    s.append(f'<circle cx="680" cy="1440" r="{200*alive+40:.0f}" fill="url(#halo)" opacity="{alive:.2f}"/>')
    s.append(put(680, 1700, 0.5, bal_hanuman(t, 'stand' if alive < 1 else 'namaste', look=-4, mouth='smile')))
    s.append(put(900, 1700, 0.8, vayu(t, 'stand', look=-4, glow=0.4 * alive)))
    over = tag('फिर जीवित', 680, 1100, popscale(t, tt + 0.6) * (1 - clamp((t - tv) / 0.3)), 50)
    icons = [(tsu, 'सूर्य: तेज', '#E8702A'), (tbr, 'ब्रह्मा: अस्त्र से अभय', '#C8362E'), (tin, 'इंद्र: इच्छा मृत्यु', '#3E6FB5')]
    for i, (t0, txt, col) in enumerate(icons):
        if t > t0 - 0.1: over += tag(txt, 540, 280 + i * 150, popscale(t, t0 - 0.1), 50)
    return S.frame('boons', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    tu, tr, tb = when('उत्पात'), when('श्राप'), when('बल भूल')
    s = [fruit_tree_bg(t, 'g_cs', cols=('#3A2A1A', '#8A5A2E', '#E8B06A')), hermitage(540, 1300, 1.0)]
    if t < tr - 0.2:
        jump = abs(math.sin(t * 5)) * 120
        s.append(put(700, 1840 - jump, 0.62, monkey(t, HAN[0], HAN[1], '#C8362E', pose='carry', look=-3, mouth='open', seed=3)))
        s.append(kalash_tip(860, 1700, 60 + 30 * math.sin(t * 4)) + kalash_tip(470, 1760, -80))
        s.append(put(260, 1840, 0.8, rishi(t, 'stand', look=4)))
        over = tag('उत्पात', 540, 300, popscale(t, tu), 56)
        return S.frame('curse', t, ''.join(s), over)
    s.append(put(250, 1840, 0.82, rishi(t, 'raise', look=4)))
    s.append(put(480, 1840, 0.78, asura(t, '#D9A877', '#E8913A', 'raise', beard=True, headwear='turban', seed=31, look=4)))
    fade = clamp((t - tb) / 1.0)
    s.append(f'<circle cx="800" cy="1400" r="{260*(1-fade)+30:.0f}" fill="url(#fireglow)" opacity="{0.8*(1-fade):.2f}"/>')
    s.append(put(800, 1840, 0.62, monkey(t, HAN[0], HAN[1], '#C8362E', pose='scared', look=-3, seed=3)))
    over = tag('भृगु और अंगिरा कुल', 540, 300, popscale(t, tr - 0.2), 50)
    if t > tb: over += tag('बल भूल जाएगा', 540, 450, popscale(t, tb), 54) + tag('याद दिलाने तक', 540, 590, popscale(t, when('याद')), 48)
    return S.frame('curse', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tj, tl = when('जाम्बवान', 'end'), when('लंका')
    s = [sky(*SKY, 'g_en'), water(t, 1180, ('#2E4A7A', '#8AB0D8'))]
    s.append('<path d="M0 1500 Q540 1430 1080 1500 V1920 H0Z" fill="#C8A070"/>')
    grow = ease((t - tl + 0.4) / 1.6)
    s.append(f'<circle cx="680" cy="{1840-700*(0.95+0.5*grow):.0f}" r="{300+200*grow:.0f}" fill="url(#halo)" opacity="{0.4+0.5*grow:.2f}"/>')
    s.append(put(320, 1860, 0.85, jambavan(t, 'raise', look=4)))
    s.append(put(700, 1860, 0.95 + 0.5 * grow, hanuman(t, pose='stand', look=-2)))
    over = tag('बल याद आया', 540, 300, popscale(t, tj + 0.6), 56)
    if t > tl: over += tag('लंका की ओर', 540, 450, popscale(t, tl), 54)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'birth': scene_birth, 'hunger': scene_hunger, 'leap': scene_leap, 'surya': scene_surya,
          'rahu': scene_rahu, 'vajra': scene_vajra, 'jaw': scene_jaw, 'vayu': scene_vayu, 'boons': scene_boons,
          'curse': scene_curse, 'end': scene_end}

# a white-tint filter for Airavata, added to the shared defs
import common_v as _cv
if 'whiten' not in _cv.XDEFS:
    _cv.XDEFS = _cv.XDEFS.replace('</defs>', '<filter id="whiten"><feColorMatrix type="matrix" values="0.35 0.35 0.35 0 0.45  0.35 0.35 0.35 0 0.47  0.35 0.35 0.35 0 0.52  0 0 0 1 0"/></filter></defs>')
