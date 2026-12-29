import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_dn = _load('dnscenes', '/home/claude/dhanush/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
_mn = _load('mnscenes', '/home/claude/meenakshi/scenes.py')
_mo = _load('moscenes', '/home/claude/mokshada/scenes.py')
_g2 = _load('g2scenes', '/home/claude/ganga2/scenes.py')
_sv = _load('svscenes', '/home/claude/shivaratri/scenes.py')
_es = _load('esscenes', '/home/claude/ekalavya/scenes.py')
tree, rishi, boy, throne, water = _pr.tree, _pr.rishi, _pr.boy, _pr.throne, _pr.water
vishvamitra, lion, elephant, parrot, court_bg, fish, deer = _dn.vishvamitra, _dg.lion, _mh.elephant, _mn.parrot, _mo.court_bg, _g2.fish, _sv.deer
bow_arrow = _es.bow_arrow

S = Story('/home/claude/shakuntala/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml): a story set in Kanva's hermitage; the morning video (Hidimba) used krishna
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
DAY = ('#3E5A5A', '#7A9A90', '#CFE0D0')
DUSK = ('#1E2A2A', '#5A4A3A', '#D8A070')
COURT = ('#2A2420', '#5A4A3A', '#B89A70')


# ---------------- characters and props (reusable) ----------------
def shakuntala(t, pose='stand', look=0, walk=0.0, glow=0.0, mouth='smile'):
    """Shakuntala of Kanva's hermitage: pale pink saree with a leaf-green border. Feet at 0,0."""
    return woman(t, '#E6B88E', '#E8A0B4', '#4E8F4A', pose=pose, look=look, walk=walk, glow=glow, seed=7, mouth=mouth)


def menaka(t, pose='stand', look=0, glow=0.5):
    """The apsara Menaka: sky-blue saree, crown, a soft glow. Feet at 0,0."""
    return woman(t, '#F2D3B0', '#5AB8E8', '#E2A93B', pose=pose, crown=True, look=look, glow=glow, seed=8)


def dushyanta(t, pose='stand', look=0, expr='calm'):
    """King Dushyanta: blue dhoti, gold crown. Feet at 0,0."""
    return asura(t, '#E0B088', '#3E6FB5', pose, headwear='crown', expr=expr, seed=41, look=look)


def durvasa(t, pose='stand', look=0, glow=0.0):
    """Sage Durvasa: red-orange cloth, white beard, angry brows, a fiery glow when he curses. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#cursglow)" opacity="{glow:.2f}"/>' if glow else ''
    return g + asura(t, '#C98F62', '#C8402E', pose, beard=True, headwear='turban', expr='evil', seed=42, look=look)


def fisherman(t, pose='stand', look=0):
    """A fisherman: dark skin, short checked lungi, head cloth. Feet at 0,0."""
    return asura(t, '#9A6A48', '#3E6A8A', pose, headwear='turban', seed=43, look=look)


def kanva(t, pose='stand', look=0, glow=0.0): return rishi(t, pose, look=look, glow=glow)


def ring(x, y, s, glow=0.0, ang=0):
    """The king's signet ring."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})">'
    if glow: g += f'<circle r="130" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + ('<circle r="56" fill="none" stroke="#1A1030" stroke-width="30"/><circle r="56" fill="none" stroke="#F2C230" stroke-width="20"/>'
                '<rect x="-34" y="-100" width="68" height="52" rx="12" fill="#3E6FB5" stroke="#1A1030" stroke-width="6"/><path d="M-14 -74 h28" stroke="#F2C230" stroke-width="6"/></g>')


def bird(x, y, s, t, ph=0, col='#F4F1EA'):
    f = 26 * math.sin(t * 9 + ph)
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-60 {-f:.0f} Q-30 -10 0 0 Q30 -10 60 {-f:.0f}" fill="none" stroke="{O}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M-60 {-f:.0f} Q-30 -10 0 0 Q30 -10 60 {-f:.0f}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round"/><circle cy="4" r="10" fill="{col}" stroke="{O}" stroke-width="4"/></g>')


def baby_wrap(x, y, s):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="0" rx="110" ry="54" fill="#F4F1EA" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="-70" cy="-20" r="40" fill="#E6B88E" stroke="{O}" stroke-width="5"/><path d="M-84 -24 q8 6 16 0 M-64 -24 q8 6 16 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/></g>')


def hermitage(t, gid, cols=DAY, hut=True):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="{GROUND}"/>')
    s.append(tree(90, 1200, 1.0, t, '#3E7A4A') + tree(990, 1200, 1.1, t, '#3E7A4A'))
    if hut:
        s.append(f'<g transform="translate(780 1230)"><rect x="-150" y="-180" width="300" height="180" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-190 -170 L0 -320 L190 -170Z" fill="#B8863A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#5A3A2A" stroke="{O}" stroke-width="4"/></g>')
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#3E4E30"/>')
    return ''.join(s)


def royal_court(t, gid):
    s = [court_bg(t, gid, COURT)]
    s.append(throne(540, 1420, 0.8))
    return ''.join(s)


def sky_voice(t, t0, x=540, y=0):
    """Light from the sky for an akashvani."""
    k = clamp((t - t0) / 0.6)
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    for i in range(7):
        a = -30 + i * 10 + 2 * math.sin(t * 2 + i)
        g += f'<path d="M{x} {y} L{x+900*math.sin(math.radians(a))-40:.0f} 1500 L{x+900*math.sin(math.radians(a))+40:.0f} 1500Z" fill="#FFF4C2" opacity=".14"/>'
    return g + f'<circle cx="{x}" cy="{y+120}" r="{220+20*math.sin(t*3):.0f}" fill="url(#halo)"/></g>'


def word_chip(x, y, k, txt, size=54):
    if k <= 0: return ''
    w = 80 + len(txt) * size * 0.55
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="-56" width="{w:.0f}" height="104" rx="32" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#FFE7B0">{txt}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tq = when('सच में', 'hook')
    s = [royal_court(t, 'g_hk')]
    s.append(put(330, 1800, 0.8, dushyanta(t, 'stand' if t < tq else 'raise', look=5)))
    s.append(put(780, 1800, 0.74, shakuntala(t, 'ask', look=-5, mouth='sad')))
    if t > tq:
        k = popscale(t, tq)
        s.append(f'<text x="330" y="{1000-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>')
    over = tag('अपनी ही पत्नी को भूले?', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tq) / 0.3)), 58, '#FFD54A')
    over += tag('सच में भूले थे?', 540, 330, popscale(t, tq), 68, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tm, tk = when('महाभारत', 'intro'), when('कालिदास', 'intro')
    s = [hermitage(t, 'g_in', SKY)]
    s.append(put(540, 1800, 0.8, shakuntala(t, 'stand')))
    s.append(word_chip(290, 900, popscale(t, tm), 'महाभारत'))
    s.append(word_chip(790, 900, popscale(t, tk), 'कालिदास'))
    over = tag('दो रूप', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
    over += source_card('आदि पर्व  |  अभिज्ञान शाकुंतलम्', clamp((t - tk - 0.4) / 0.4), 560)
    return S.frame('intro', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    tp = when('पक्षियों')
    if t < tp:
        s = [sky(*DUSK, 'g_bt'), f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="{GROUND}"/>']
        s.append(put(320, 1800, 0.76, vishvamitra(t, 'stand', look=5, glow=0.3)))
        s.append(put(760, 1800, 0.74, menaka(t, 'namaste', look=-5)))
    else:
        s = [hermitage(t, 'g_bt2', DAY, hut=False)]
        s.append(f'<circle cx="540" cy="1380" r="{230+10*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".6"/>' + baby_wrap(560, 1400, 1.3))
        for i in range(5):
            ang = t * 0.9 + i * 2 * math.pi / 5
            s.append(bird(540 + 300 * math.cos(ang), 1200 + 140 * math.sin(ang), 0.9, t, i))
        tk = when('कण्व')
        if t > tk:
            u = ease(clamp((t - tk) / 1.0))
            s.append(put(1100 - 220 * u, 1800, 0.74, kanva(t, 'raise', look=-5)))
    over = tag('विश्वामित्र और मेनका', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 58)
    over += tag('शकुंत = पक्षी', 540, 330, popscale(t, tp), 70, '#FFD54A')
    return S.frame('birth', t, ''.join(s), over)


def scene_meet(t):
    a, b = SC['meet']['start'], SC['meet']['end']
    ta, tb = when('आश्रम', 'meet'), when('भेंट')
    s = [hermitage(t, 'g_mt', DAY)]
    if t < ta:
        u = ease(clamp((t - a) / (ta - a)))
        s.append(deer(t, 900 - 700 * u, 1760, 0.6, 'stag', walk=1.0))
        s.append(put(-100 + 500 * u, 1800 - 12 * abs(math.sin(t * 6)), 0.78, dushyanta(t, 'raise', look=5)))
    else:
        s.append(put(320, 1800, 0.8, dushyanta(t, 'stand', look=5)))
        k = clamp((t - tb) / 0.6) if t > tb else 0
        s.append(put(780, 1800, 0.74, shakuntala(t, 'namaste' if t > tb else 'stand', look=-5)))
        if k > 0:
            for i in range(4):
                u = ((t - tb) * 0.6 + i / 4) % 1
                s.append(f'<path d="M{540+40*math.sin(i*2+t):.0f} {1250-300*u:.0f} c-20 -30 -60 0 0 40 c60 -40 20 -70 0 -40z" fill="#E84A6A" opacity="{(1-u)*k:.2f}"/>')
    over = tag('शिकार पर राजा', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ta) / 0.3)), 66)
    over += tag('कण्व ऋषि का आश्रम', 540, 330, popscale(t, ta) * (1 - clamp((t - tb) / 0.3)), 60)
    over += tag('शकुंतला से भेंट', 540, 330, popscale(t, tb), 64, '#FFD54A')
    return S.frame('meet', t, ''.join(s), over)


def scene_marry(t):
    a, b = SC['marry']['start'], SC['marry']['end']
    tv, tl = when('वचन', 'marry'), when('लौट गए')
    s = [hermitage(t, 'g_mr', DUSK)]
    if t < tl:
        s.append(f'<circle cx="540" cy="1300" r="{380+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".5"/>')
        s.append(put(360, 1800, 0.8, dushyanta(t, 'pray' if t > tv else 'stand', look=5)))
        s.append(put(720, 1800, 0.74, shakuntala(t, 'ask' if t > tv else 'namaste', look=-5)))
        r = random.Random(4)
        for i in range(12):
            u = ((t - a) * 0.4 + i / 12) % 1
            s.append(f'<circle cx="{r.uniform(200,880):.0f}" cy="{600+900*u:.0f}" r="9" fill="#F7A8C8" stroke="{O}" stroke-width="2" opacity="{1-u:.2f}"/>')
    else:
        u = ease(clamp((t - tl) / 2.0))
        s.append(put(720, 1800, 0.74, shakuntala(t, 'stand', look=-5, mouth='sad')))
        s.append(put(360 - 420 * u, 1800 - 12 * abs(math.sin(t * 6)), 0.8, dushyanta(t, 'raise', look=-5)))
    over = tag('गंधर्व विवाह', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tv) / 0.3)), 72, '#FFD54A')
    over += tag('पुत्र बनेगा उत्तराधिकारी', 540, 330, popscale(t, tv) * (1 - clamp((t - tl) / 0.3)), 54)
    over += tag('बुलाने का वचन', 540, 330, popscale(t, tl), 66)
    return S.frame('marry', t, ''.join(s), over)


def scene_son(t):
    a, b = SC['son']['start'], SC['son']['end']
    tl, tn = when('शेरों', 'son'), when('सर्वदमन')
    s = [hermitage(t, 'g_sn', DAY, hut=False)]
    if t < tl:
        s.append(put(540, 1800, 0.78, shakuntala(t, 'hold', look=0)))
        s.append(baby_wrap(540, 1340, 0.7))
    else:
        s.append(tree(300, 1500, 0.9, t, '#3E7A4A') + tree(800, 1500, 0.9, t, '#3E7A4A'))
        s.append(f'<path d="M300 1380 Q340 1500 380 1600" stroke="#8A6A3A" stroke-width="8" fill="none"/>')
        s.append(lion(t, 230, 1760, 0.6, flip=-1, roar=0.5 + 0.5 * math.sin(t * 3)))
        s.append(elephant(t, 900, 1760, 0.42, flip=-1))
        s.append(put(560, 1800 - 20 * abs(math.sin(t * 5)), 0.62, boy(t, 0, 'raise' if t > tn else 'stand')))
    over = tag('छह साल का बालक', 540, 330, popscale(t, tl) * (1 - clamp((t - tn) / 0.3)), 62)
    over += tag('सर्वदमन', 540, 330, popscale(t, tn), 84, '#FFD54A')
    return S.frame('son', t, ''.join(s), over)


def scene_court(t):
    a, b = SC['court']['start'], SC['court']['end']
    tn = when('कुछ याद नहीं')
    s = [royal_court(t, 'g_ct')]
    u = ease(clamp((t - a) / 2.0))
    s.append(put(540, 1800, 0.72, dushyanta(t, 'raise' if t > tn else 'stand', look=5)))
    s.append(put(1150 - 300 * u, 1800, 0.66, shakuntala(t, 'stand', look=-5, walk=1 - u)))
    s.append(put(1350 - 300 * u, 1800, 0.44, boy(t, 0, 'stand')))
    if t < tn:
        s.append(put(-40 + 200 * u, 1800, 0.56, boy(t, 1, 'stand')))  # one of Kanva's disciples
    over = tag('हस्तिनापुर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tn) / 0.3)), 72)
    over += tag('मुझे कुछ याद नहीं', 540, 330, popscale(t, tn), 62, '#FFD54A')
    return S.frame('court', t, ''.join(s), over)


def scene_voice(t):
    a, b = SC['voice']['start'], SC['voice']['end']
    tv, tb = when('आकाशवाणी'), when('भरत', 'voice')
    s = [royal_court(t, 'g_vc'), sky_voice(t, tv)]
    s.append(put(300, 1800, 0.76, dushyanta(t, 'pray' if t > tv + 1 else 'stand', look=5)))
    s.append(put(760, 1800, 0.7, shakuntala(t, 'ask' if t < tv else 'stand', look=-5)))
    s.append(put(560, 1800, 0.46, boy(t, 0, 'namaste')))
    if t > tb:
        s.append(f'<circle cx="560" cy="1500" r="{200*popscale(t, tb):.0f}" fill="url(#halo)"/>')
    over = tag('सत्य सबसे बड़ा', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tv) / 0.3)), 66)
    over += tag('आकाशवाणी', 540, 330, popscale(t, tv) * (1 - clamp((t - tb) / 0.3)), 76, '#FFD54A')
    over += tag('भरत', 540, 330, popscale(t, tb), 90, '#FFD54A')
    return S.frame('voice', t, ''.join(s), over)


def scene_reason(t):
    a, b = SC['reason']['start'], SC['reason']['end']
    tp = when('प्रजा')
    s = [royal_court(t, 'g_rs')]
    s.append(put(320, 1800, 0.78, dushyanta(t, 'pray', look=5)))
    s.append(put(760, 1800, 0.72, shakuntala(t, 'stand', look=-5)))
    if t > tp:
        k = popscale(t, tp)
        for i in range(5):
            x = 140 + i * 200
            s.append(f'<g opacity="{0.8*k:.2f}">' + put(x, 1020 + 10 * math.sin(t * 3 + i), 0.24, asura(t, '#C98F62', ['#5A2A2A', '#3A2A4A', '#4A3A1A'][i % 3], 'stand', headwear='turban', seed=50 + i)) + '</g>')
            s.append(f'<text x="{x+50}" y="{820+8*math.sin(t*4+i):.0f}" font-family="{FONT}" font-weight="700" font-size="{60*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="6" paint-order="stroke">?</text>')
    over = tag('भूले नहीं थे', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 72, '#FFD54A')
    over += tag('प्रजा के संदेह का डर', 540, 330, popscale(t, tp), 58)
    return S.frame('reason', t, ''.join(s), over)


def scene_ring(t):
    a, b = SC['ring']['start'], SC['ring']['end']
    tr = when('अंगूठी', 'ring')
    s = [hermitage(t, 'g_rg', DAY)]
    s.append(put(330, 1800, 0.8, dushyanta(t, 'raise' if t > tr else 'stand', look=5)))
    s.append(put(760, 1800, 0.74, shakuntala(t, 'give' if t > tr else 'stand', look=-5)))
    if t > tr:
        u = ease(clamp((t - tr) / 1.0))
        s.append(ring(480 + 260 * u, 900 + 300 * u, 0.9, glow=0.7))
    over = source_card('कालिदास, अभिज्ञान शाकुंतलम्', clamp((t - a - 0.3) / 0.4), 560)
    over += tag('राजा की अंगूठी', 540, 330, popscale(t, tr), 66, '#FFD54A')
    return S.frame('ring', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    tc, tn = when('श्राप', 'curse'), when('निशानी')
    s = [hermitage(t, 'g_cs', DUSK if t > tc else DAY)]
    s.append(put(760, 1800, 0.74, shakuntala(t, 'namaste' if t > tn - 1.5 else 'stand', look=2 if t < tc else -5, mouth='sad' if t > tc else 'smile')))
    if t < tc:
        k = popscale(t, a + 1.5)
        s.append(f'<g transform="translate(860 1100) scale({k:.2f})"><ellipse rx="130" ry="90" fill="#FFF8EC" stroke="{O}" stroke-width="5"/>' + put(0, 70, 0.16, dushyanta(t)) + '</g>')
    u = ease(clamp((t - a) / 1.5))
    s.append(put(-100 + 420 * u, 1800, 0.8, durvasa(t, 'raise' if tc < t < tn else ('bless' if False else 'stand'), look=5, glow=0.8 if tc < t < tn else 0.0)))
    if tc < t < tn:
        for i in range(5):
            uu = ((t - tc) * 1.2 + i / 5) % 1
            s.append(f'<circle cx="{420+340*uu:.0f}" cy="{1000+120*math.sin(uu*6+i):.0f}" r="{16*(1-uu)+6:.0f}" fill="#FF6A3D" opacity="{1-uu:.2f}"/>')
    over = tag('दुर्वासा ऋषि', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tc) / 0.3)), 70)
    over += tag('वह तुम्हें भूल जाएगा', 540, 330, popscale(t, tc) * (1 - clamp((t - tn) / 0.3)), 60, '#FFD54A')
    over += tag('निशानी से याद आएगा', 540, 330, popscale(t, tn), 60)
    return S.frame('curse', t, ''.join(s), over)


def scene_lost(t):
    a, b = SC['lost']['start'], SC['lost']['end']
    tg, tp = when('गिर', 'lost'), when('नहीं पहचाना')
    if t < tp:
        s = [sky(*DAY, 'g_ls'), f'<path d="M0 1100 Q300 1060 600 1090 T1080 1080 V1300 H0Z" fill="{GROUND}"/>', water(t, 1300)]
        s.append(f'<rect x="0" y="1250" width="1080" height="60" fill="#8A7A5A"/>')
        s.append(put(540, 1280, 0.62, shakuntala(t, 'stand', look=3)))
        if t > tg:
            u = ease(clamp((t - tg) / 1.2))
            s.append(ring(640, 1000 + 600 * u, 0.6, ang=300 * u))
            k = clamp((t - tg - 1.1) / 0.8)
            if k > 0:
                for r_ in (60, 120, 180):
                    s.append(f'<ellipse cx="640" cy="1600" rx="{r_*k:.0f}" ry="{r_*0.3*k:.0f}" fill="none" stroke="#CFE8F8" stroke-width="5" opacity="{1-k:.2f}"/>')
    else:
        s = [royal_court(t, 'g_ls2')]
        s.append(put(330, 1800, 0.78, dushyanta(t, 'raise', look=5)))
        s.append(put(760, 1800, 0.72, shakuntala(t, 'ask', look=-5, mouth='sad')))
    over = tag('अंगूठी नदी में', 540, 330, popscale(t, tg) * (1 - clamp((t - tp) / 0.3)), 66, '#FFD54A')
    over += tag('नहीं पहचाना', 540, 330, popscale(t, tp), 72)
    return S.frame('lost', t, ''.join(s), over)


def scene_fish(t):
    a, b = SC['fish']['start'], SC['fish']['end']
    tr, ty = when('वही अंगूठी'), when('सब याद')
    if t < ty:
        s = [sky(*DAY, 'g_fs'), water(t, 1250)]
        s.append(f'<rect x="0" y="1210" width="1080" height="50" fill="#8A7A5A"/>')
        s.append(put(360, 1240, 0.7, fisherman(t, 'raise' if t > tr else 'stand', look=5)))
        u = ease(clamp((t - a) / 1.2))
        s.append(fish(640, 1500 - 420 * u, 2.2, ang=-20 + 20 * math.sin(t * 6)))
        if t > tr:
            k = popscale(t, tr)
            s.append(ring(700, 860, 0.8 * k, glow=0.8))
    else:
        s = [royal_court(t, 'g_fs2')]
        k = clamp((t - ty) / 0.6)
        s.append(f'<circle cx="440" cy="1200" r="{360*k:.0f}" fill="url(#halo)" opacity=".7"/>')
        s.append(put(440, 1800, 0.82, dushyanta(t, 'raise', look=5)))
        s.append(ring(640, 940, 0.9, glow=0.9))
        s.append(put(860, 1800, 0.6, fisherman(t, 'pray', look=-5)))
        for i in range(10):
            uu = ((t - ty) * 0.5 + i / 10) % 1
            s.append(f'<circle cx="{300+40*i:.0f}" cy="{1500-700*uu:.0f}" r="7" fill="#FFF4C2" opacity="{(1-uu)*k:.2f}"/>')
    over = tag('मछली के पेट में', 540, 330, popscale(t, tr) * (1 - clamp((t - ty) / 0.3)), 64)
    over += tag('सब याद आ गया', 540, 330, popscale(t, ty), 66, '#FFD54A')
    return S.frame('fish', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb, tm, tf = when('भरत', 'end'), when('मिलन'), when('महाभारत', 'end')
    if t < tf:
        s = [hermitage(t, 'g_en', SKY)]
        s.append(lion(t, 820, 1760, 0.5, flip=1, roar=0.3 * abs(math.sin(t * 2))))
        s.append(put(600, 1800 - 14 * abs(math.sin(t * 5)), 0.56, boy(t, 0, 'raise')))
        s.append(put(220, 1800, 0.76, dushyanta(t, 'stand', look=5)))
        if t > tm:
            u = ease(clamp((t - tm) / 1.0))
            s.append(f'<g opacity="{u:.2f}">' + put(960 - 60 * u, 1800, 0.7, shakuntala(t, 'namaste', look=-5, glow=0.3)) + '</g>')
    else:
        s = [hermitage(t, 'g_en2', DUSK)]
        s.append(put(360, 1800, 0.76, dushyanta(t, 'pray', look=5)))
        s.append(put(720, 1800, 0.72, shakuntala(t, 'stand', look=-5, glow=0.3)))
        s.append(word_chip(290, 860, popscale(t, tf), 'महाभारत: भूले नहीं', 46))
        s.append(word_chip(790, 860, popscale(t, when('कालिदास', 'end')), 'कालिदास: श्राप', 46))
    over = tag('मारीच ऋषि का आश्रम', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 58)
    over += tag('भरत', 540, 330, popscale(t, tb) * (1 - clamp((t - tf) / 0.3)), 90, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'birth': scene_birth, 'meet': scene_meet, 'marry': scene_marry, 'son': scene_son,
          'court': scene_court, 'voice': scene_voice, 'reason': scene_reason, 'ring': scene_ring, 'curse': scene_curse,
          'lost': scene_lost, 'fish': scene_fish, 'end': scene_end}
