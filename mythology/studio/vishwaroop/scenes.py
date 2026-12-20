import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f
from chars import _human_head


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


# Arjuna, Krishna, the chariot, Bhishma, Drona and the armies come from the Gita chapter 1 video (vishada);
# the Gita book, bubbles and question marks from Gita Jayanti Part 1; Karna from the kavach video.
_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
_gj = _load('gjscenes', '/home/claude/gitajayanti/scenes.py')
_kv = _load('kvscenes', '/home/claude/kavach/scenes.py')
krishna, arjuna, bow, in_chariot, army = _vs.krishna, _vs.arjuna, _vs.bow, _vs.in_chariot, _vs.army
bhishma, drona, sanjaya, dhritarashtra = _vs.bhishma, _vs.drona, _vs.sanjaya, _vs.dhritarashtra
rays, shake, conch = _vs.rays, _vs.shake, _vs.conch
qmark, bubble = _gj.qmark, _gj.bubble
karna = _kv.karna

S = Story('/home/claude/vishwaroop/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# krishna palette (brand.yaml): the Vishwaroop; the previous video (Vaikuntha Ekadashi) used ekadashi
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
COSMOS = ('#04061A', '#0E1438', '#1E3A8A')
FIRE = ('#2A0606', '#7A1A0A', '#E8702A')
VSKIN = '#5F8FD6'


def field_bg(t, gid, cols=SKY, armies=True):
    s = [sky(*cols, gid)]
    s.append('<path d="M0 1120 L240 1040 L520 1110 L780 1030 L1080 1100 V1300 H0Z" fill="#1E3A5A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="{GROUND}"/>')
    if armies:
        s.append(army(t, -40, 330, 1250, 2, '#C8362E', 3, 1, 0.75))
        s.append(army(t, 750, 1120, 1250, 2, '#2F6FB5', 4, -1, 0.75))
    return ''.join(s)


# ---------------- new character: the Vishwaroop (Gita 11) ----------------
def _weapon(i, t):
    kind = i % 4
    if kind == 0:  # chakra
        return (f'<g transform="rotate({t*220%360:.0f})"><circle r="30" fill="#FFE08A" stroke="{O}" stroke-width="4"/>'
                + ''.join(f'<path d="M0 -30 L7 -42 L-7 -42Z" fill="#FFE08A" stroke="{O}" stroke-width="2" transform="rotate({a})"/>' for a in range(0, 360, 45))
                + f'<circle r="10" fill="#E8913A"/></g>')
    if kind == 1:  # conch
        return f'<path d="M-26 10 Q-30 -30 0 -38 Q30 -30 24 0 Q12 26 -26 10Z" fill="#FFF6E0" stroke="{O}" stroke-width="4"/><path d="M-10 -10 q10 -10 20 0" fill="none" stroke="{O}" stroke-width="3"/>'
    if kind == 2:  # lotus
        return ''.join(f'<ellipse cx="0" cy="-18" rx="11" ry="24" fill="#F7A6C0" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in (-50, -25, 0, 25, 50)) + '<circle r="9" fill="#FFD54A"/>'
    return f'<rect x="-6" y="-70" width="12" height="80" fill="#8A6A3A" stroke="{O}" stroke-width="3"/><circle cy="-76" r="24" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'  # mace


def virat(t, mouths=0.0, fire=0.0, cosmos=1.0, pairs=7, heads=7):
    """The universal form: Vishnu-blue body with many arms holding chakra, conch, lotus and mace,
    a row of crowned heads, and stars and planets inside the body. Feet at 0,0 like the other characters.
    mouths 0..1 opens every mouth with fire inside; fire 0..1 turns the halo red; cosmos 0..1 fades in the stars."""
    s = []
    hc = '#FF6A3D' if fire > 0.5 else '#FFF3C4'
    s.append(f'<circle cx="0" cy="-640" r="{760+30*math.sin(t*2):.0f}" fill="url(#{"cursglow" if fire > 0.5 else "halo"})"/>')
    s.append(f'<g transform="translate(0 -640)">' + ''.join(
        f'<path d="M0 0 L{60*math.cos(math.radians(a+t*8)):.0f} {60*math.sin(math.radians(a+t*8)):.0f} L{900*math.cos(math.radians(a+3+t*8)):.0f} {900*math.sin(math.radians(a+3+t*8)):.0f}Z" fill="{hc}" opacity=".16"/>'
        for a in range(0, 360, 20)) + '</g>')
    # extra arms behind the body, fanning out from both shoulders
    for side in (-1, 1):
        for j in range(pairs):
            ang = -150 + j * (150 / max(1, pairs - 1)) + 6 * math.sin(t * 2.2 + j)
            ang = math.radians(ang if side > 0 else 180 - ang)
            sx, sy = 84 * side, -575
            mx, my = sx + 200 * math.cos(ang), sy + 200 * math.sin(ang)
            ex, ey = sx + 400 * math.cos(ang + 0.15 * side), sy + 400 * math.sin(ang + 0.15 * side)
            s.append(poly([(sx, sy), (mx, my), (ex, ey)], 30, VSKIN))
            s.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="20" fill="{VSKIN}" stroke="{O}" stroke-width="5"/>')
            s.append(f'<g transform="translate({ex:.0f},{ey-34:.0f})">{_weapon(j + (side > 0), t)}</g>')
    # side heads, smaller, in an arc behind the main head
    for i in range(heads - 1):
        side = -1 if i % 2 == 0 else 1
        n = i // 2 + 1
        hx, hy = side * 135 * n, -650 - 30 * (n == 1) + 25 * (n - 1)
        sc = 0.74 - 0.08 * n
        s.append(f'<g transform="translate({hx},{hy}) scale({sc:.2f}) translate(0 700)">{_head(t, mouths, fire)}</g>')
    s.append(deity(t, 'vis', pose='stand', eyes='open'))
    # the universe inside the body
    if cosmos > 0:
        rnd = random.Random(7)
        st = ''.join(f'<circle cx="{rnd.uniform(-80,80):.0f}" cy="{rnd.uniform(-600,-200):.0f}" r="{rnd.uniform(2,5)*(1+0.3*math.sin(t*4+k)):.1f}" fill="#FFF6D8"/>' for k in range(40))
        st += f'<circle cx="{-30+10*math.sin(t):.0f}" cy="-470" r="20" fill="#E8913A" stroke="#FFE7B0" stroke-width="3"/><ellipse cx="{-30+10*math.sin(t):.0f}" cy="-470" rx="34" ry="8" fill="none" stroke="#FFE7B0" stroke-width="3"/>'
        st += f'<circle cx="{40-10*math.sin(t):.0f}" cy="-320" r="16" fill="#6FB8D8" stroke="#FFE7B0" stroke-width="3"/>'
        s.append(f'<g opacity="{cosmos:.2f}"><path d="M-84 -600 Q-94 -490 -78 -410 L-96 -190 Q-48 -170 0 -205 Q48 -170 96 -190 L78 -410 Q94 -490 84 -600 Q0 -628 -84 -600Z" fill="#0B1030" stroke="{O}" stroke-width="5"/>{st}</g>')
    # main head on top with crown, mouth open when mouths > 0
    s.append(_head(t, mouths, fire, main=True))
    return ''.join(s)


def _head(t, mouths, fire, main=False):
    hy = -700
    g = _human_head(t, VSKIN, hy=hy, hair='none', tilak=True, eyes='open', mouth='open' if mouths > 0.3 else 'smile')
    g += (f'<path d="M-62 {hy-4} Q-66 {hy-74} 0 {hy-76} Q66 {hy-74} 62 {hy-4} Q50 {hy-44} 0 {hy-48} Q-50 {hy-44} -62 {hy-4}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>'
          f'<path d="M-58 {hy-50} L-62 {hy-150} Q-30 {hy-130} 0 {hy-200} Q30 {hy-130} 62 {hy-150} L58 {hy-50} Q0 {hy-72} -58 {hy-50}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
          f'<circle cx="0" cy="{hy-110}" r="13" fill="#C8362E" stroke="{O}" stroke-width="3"/>')
    if mouths > 0.3:
        r = 30 + 14 * mouths + 4 * math.sin(t * 9)
        g += f'<ellipse cx="0" cy="{hy+52}" rx="{r*1.3:.0f}" ry="{r:.0f}" fill="#3A0606" stroke="{O}" stroke-width="5"/>'
        g += f'<ellipse cx="0" cy="{hy+58}" rx="{r*0.8:.0f}" ry="{r*0.55:.0f}" fill="url(#fireglow)"/>'
        for k in (-1, 1):
            g += f'<path d="M{k*r*0.9:.0f} {hy+52-r*0.7:.0f} l{-k*10} 22 l{-k*10} -22Z" fill="#FFF" stroke="{O}" stroke-width="2"/>'
    return g


def sun_disc(x, y, r, t, k=1.0):
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="{r*2.2:.0f}" fill="url(#sunglow)"/>'
            f'<circle r="{r}" fill="#FFE8A0" stroke="#FFF6D8" stroke-width="4"/></g>')


def divine_eye(x, y, k, t):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="{120+8*math.sin(t*4):.0f}" fill="url(#halo)"/>'
            f'<path d="M-90 0 Q0 -70 90 0 Q0 70 -90 0Z" fill="#FFF6E0" stroke="{O}" stroke-width="6"/>'
            f'<circle r="30" fill="#2E7DBA" stroke="{O}" stroke-width="5"/><circle r="13" fill="#111"/><circle cx="-8" cy="-8" r="5" fill="#FFF"/></g>')


def big_x(x, y, k, s=1.0):
    if k <= 0: return ''
    L = 34 * s * k
    return (f'<g transform="translate({x},{y})"><line x1="{-L:.0f}" y1="{-L:.0f}" x2="{L:.0f}" y2="{L:.0f}" stroke="#E8302E" stroke-width="14" stroke-linecap="round"/>'
            f'<line x1="{L:.0f}" y1="{-L:.0f}" x2="{-L:.0f}" y2="{L:.0f}" stroke="#E8302E" stroke-width="14" stroke-linecap="round"/></g>')


def tiny_warrior(t, i):
    f = [bhishma, drona, lambda t_, **kw: karna(t_, armour=0.0, earrings=0.0, glow=0.0, **kw),
         lambda t_, **kw: asura(t_, '#E6B88E', '#7A3A8A', 'raise', headwear='crown', seed=4, **kw),
         lambda t_, **kw: asura(t_, '#C98F62', '#E8913A', 'raise', headwear='turban', seed=12, **kw)][i % 5]
    return f(t)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [field_bg(t, 'g_hk')]
    rise = ease((t - a - 0.4) / 2.4)
    s.append(f'<g opacity="{0.25+0.6*rise:.2f}">' + put(540, 1500 + 300 * (1 - rise), 1.05, virat(t, cosmos=rise)) + '</g>')
    s.append(put(540, 1880, 0.7, in_chariot(t, arjuna(t, 'stand', look=4), krishna(t, pose='stand'), 0.0, horses=1)))
    over = tag('गीता, अध्याय 11', 540, 300, popscale(t, a + 0.3), 56)
    over += qmark(880, 520 + 16 * math.sin(t * 3), popscale(t, when('विराट') + 0.6))
    return S.frame('hook', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    ti = when('योग्य')
    s = [field_bg(t, 'g_ak', armies=True)]
    s.append(f'<circle cx="760" cy="1250" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".7"/>')
    kneel = ease((t - ti) / 0.8)
    s.append(put(300, 1860 + 50 * kneel, 0.9, arjuna(t, 'pray', look=6)))
    s.append(put(760, 1860, 0.9, krishna(t, pose='stand')))
    over = source_card('गीता 11.3 और 11.4', popscale(t, a + 0.3), y=330)
    if t < ti:
        over += tag('ग्यारहवाँ अध्याय', 540, 560, popscale(t, when('ग्यारहवें')), 52)
    else:
        over += bubble(330, 620, 'अपना ईश्वरीय रूप दिखाइए', popscale(t, when('ईश्वरीय')), 48)
    return S.frame('ask', t, ''.join(s), over)


def scene_eyes(t):
    a, b = SC['eyes']['start'], SC['eyes']['end']
    td = when('दिव्य दृष्टि')
    s = [sky(*COSMOS, 'g_ey'), stars(t, 4, 120, 1200), f'<rect x="0" y="1480" width="1080" height="440" fill="{GROUND}"/>']
    s.append(put(330, 1860, 0.95, arjuna(t, 'pray', look=6)))
    s.append(put(760, 1860, 0.95, krishna(t, pose='point' if t > td - 0.4 else 'stand')))
    k = clamp((t - td) / 0.8)
    if k > 0:
        # a beam from Krishna's raised hand to Arjuna's eyes
        hx, hy = 760 + 0.95 * 286, 1860 - 0.95 * 604
        ax, ay = 330, 1860 - 0.95 * 710
        s.append(f'<path d="M{hx:.0f} {hy:.0f} L{hx+(ax-hx)*k:.0f} {hy+(ay-hy)*k:.0f}" stroke="#FFF3C4" stroke-width="{18+6*math.sin(t*10):.0f}" stroke-linecap="round" opacity=".85"/>')
        s.append(f'<circle cx="{ax}" cy="{ay:.0f}" r="{120*k+10*math.sin(t*6):.0f}" fill="url(#halo)"/>')
    over = source_card('गीता 11.8', popscale(t, a + 0.3), y=330)
    if t < td:
        over += divine_eye(540, 620, popscale(t, when('इन आँखों')), t) + big_x(540, 620, clamp((t - when('नहीं देख')) / 0.3), 2.2)
    else:
        over += divine_eye(540, 620, popscale(t, td) * 1.2, t) + tag('दिव्य दृष्टि', 540, 820, popscale(t, td + 0.2), 60)
    return S.frame('eyes', t, ''.join(s), over)


def scene_suns(t):
    a, b = SC['suns']['start'], SC['suns']['end']
    th = when('हज़ार'); tt = when('तेज')
    s = [sky('#2A1A0A', '#E8702A', '#FFD27A', 'g_sn'), f'<rect x="0" y="1480" width="1080" height="440" fill="#7A4A2A"/>']
    rnd = random.Random(3)
    n = int(26 * clamp((t - th) / 2.2))
    for i in range(n):
        x, y = rnd.uniform(80, 1000), rnd.uniform(180, 1250)
        s.append(sun_disc(x, y - 40 * clamp((t - th) / 3), rnd.uniform(26, 60), t, popscale(t, th + i * 0.08)))
    # Sanjaya tells Dhritarashtra in the palace corner
    s.append(put(240, 1880, 0.72, sanjaya(t, 'raise', look=4)))
    s.append(put(820, 1880, 0.72, dhritarashtra(t, look=-4)))
    if t > tt:
        s.append(put(540, 1300, 0.9, virat(t, cosmos=0.0, pairs=4, heads=3)))
    wash = 0.55 * clamp((t - tt) / 0.6) * (0.8 + 0.2 * math.sin(t * 5))
    s.append(f'<rect width="1080" height="1920" fill="#FFF8E0" opacity="{wash:.2f}"/>')
    over = source_card('गीता 11.12', popscale(t, a + 0.3), y=330)
    over += tag('संजय', 240, 1060, popscale(t, a + 0.5), 44)
    if t > th:
        cnt = int(1000 * clamp((t - th) / 1.6))
        over += tag(f'{cnt} सूर्य', 540, 560, popscale(t, th), 64)
    return S.frame('suns', t, ''.join(s), over)


def scene_cosmos(t):
    a, b = SC['cosmos']['start'], SC['cosmos']['end']
    tb = when('भुजाएँ'); ta = when('आदि')
    s = [sky(*COSMOS, 'g_cs'), stars(t, 9, 200, 1900)]
    grow = ease((t - a) / 1.5)
    s.append(put(540, 1980, 0.7 + 0.5 * grow, virat(t, cosmos=1.0, pairs=3 + int(5 * clamp((t - tb + 0.3) / 1.0)), heads=1 + 2 * int(3 * clamp((t - tb) / 1.2)))))
    s.append(put(540, 1940, 0.3, arjuna(t, 'pray', look=0)))
    over = source_card('गीता 11.13 और 11.16', popscale(t, a + 0.3), y=300)
    if t < tb:
        over += tag('पूरा ब्रह्मांड', 540, 500, popscale(t, when('ब्रह्मांड')), 56)
    elif t < ta:
        for i, (w, x) in enumerate((('भुजाएँ', 230), ('मुख', 540), ('आँखें', 850))):
            over += tag(w, x, 500, popscale(t, when(w, 'cosmos')), 52)
    else:
        for i, (w, x) in enumerate((('आदि', 230), ('मध्य', 540), ('अंत', 850))):
            tw = when(w, 'cosmos')
            over += tag(w, x, 500, popscale(t, tw), 52) + big_x(x, 640, clamp((t - tw - 0.3) / 0.3), 1.2)
    return S.frame('cosmos', t, ''.join(s), over)


def scene_mouths(t):
    a, b = SC['mouths']['start'], SC['mouths']['end']
    tm = when('भयानक')
    s = [sky(*FIRE, 'g_mo'), stars(t, 11, 60, 900)]
    op = clamp((t - a - 0.6) / 1.0)
    vs = 1.25
    s.append(put(540, 2280, vs, virat(t, mouths=op, fire=op, cosmos=0.6)))
    # warriors fly up and shrink into the main mouth
    mx, my = 540, 2280 - vs * (700 - 52)
    for i, w in enumerate(('भीष्म', 'द्रोण', 'कर्ण', None, None)):
        t0 = (when(w, 'mouths') if w else tm + 0.5 * (i - 2)) + 0.2
        u = clamp((t - t0) / 2.4)
        if t < t0 - 0.6: continue
        sx = 160 + i * 190
        x = sx + (mx - sx) * ease(u); y = 1880 + (my - 1880) * ease(u)
        sc = 0.42 * (1 - 0.95 * ease(u))
        if sc < 0.03: continue
        s.append(f'<g transform="translate({x:.0f},{y:.0f}) rotate({30*u*(1 if i%2 else -1):.0f}) scale({sc:.3f})">{tiny_warrior(t, i)}</g>')
    over = source_card('गीता 11.26 और 11.27', popscale(t, a + 0.3), y=300)
    for i, (w, x) in enumerate((('भीष्म', 230), ('द्रोण', 540), ('कर्ण', 850))):
        over += tag(w, x, 1180, popscale(t, when(w, 'mouths')), 50)
    return S.frame('mouths', t, ''.join(s), over)


def scene_kaal(t):
    a, b = SC['kaal']['start'], SC['kaal']['end']
    tw = when('बिना भी'); tn = when('निमित्त')
    s = [sky('#1A0606', '#4A0A1A', '#A8402E', 'g_kl'), stars(t, 12, 80, 1000), f'<rect x="0" y="1500" width="1080" height="420" fill="#3A2020"/>']
    s.append(f'<g opacity=".85">' + put(540, 1640, 0.95, virat(t, mouths=0.0, fire=1.0, cosmos=0.8, pairs=6, heads=5)) + '</g>')
    if t < tn:
        fade = 1 - 0.8 * clamp((t - tw) / 1.5)
        s.append(f'<g opacity="{fade:.2f}">' + army(t, -40, 1120, 1560, 2, '#C8362E', 9, -1, 0.6) + '</g>')
    s.append(put(540, 1900, 0.62, arjuna(t, 'raise' if t > tn else 'stand', look=0)))
    over = ''
    if t < tn:
        over += source_card('गीता 11.32', popscale(t, a + 0.3), y=300)
        over += label('मैं काल हूँ', 470, clamp((t - when('काल', 'kaal')) / 0.4), 110, '#FFD54A')
    else:
        over += source_card('गीता 11.33', popscale(t, tn - 0.1), y=300)
        over += label('निमित्त बनो', 470, clamp((t - tn) / 0.4), 110, '#FFD54A')
    return S.frame('kaal', t, ''.join(s), over)


def scene_fear(t):
    a, b = SC['fear']['start'], SC['fear']['end']
    tc = when('चार भुजाओं')
    s = [sky(*FIRE, 'g_fr'), f'<rect x="0" y="1500" width="1080" height="420" fill="#3A2020"/>']
    s.append(f'<g opacity=".6">' + put(540, 1700, 1.0, virat(t, mouths=0.6, fire=1.0, cosmos=0.5, pairs=6, heads=5)) + '</g>')
    tr = 0.6 if t < tc else 0.25
    s.append(f'<g transform="{shake(t, tr)}">{put(540, 1900, 0.95, arjuna(t, "pray", look=0, expr="scared" if False else "calm"))}</g>')
    for i in range(3):
        y = (t * 200 + i * 90) % 260
        s.append(f'<path d="M{620+i*16} {1000+y:.0f} q8 14 0 22 q-8 -8 0 -22Z" fill="#9AD8F0" opacity="{1-y/260:.2f}"/>')
    over = source_card('गीता 11.45 और 11.46', popscale(t, a + 0.3), y=300)
    if t < tc:
        over += tag('अर्जुन डर गए', 540, 520, popscale(t, a + 0.3), 56)
    else:
        over += bubble(540, 560, 'चार भुजाओं वाला रूप दिखाइए', popscale(t, tc), 48)
    return S.frame('fear', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tv = when('वेदों'); tb = when('अनन्य')
    s = [field_bg(t, 'g_en', cols=('#1E2A5A', '#2E7DBA', '#F2C27A'), armies=False)]
    shrink = ease((t - a - 0.2) / 1.6)
    if shrink < 1:
        s.append(f'<g opacity="{1-shrink:.2f}">' + put(760, 1860, 1.1 - 0.15 * shrink, virat(t, cosmos=1 - shrink, pairs=5, heads=3)) + '</g>')
    s.append(f'<circle cx="760" cy="1250" r="{400+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity="{0.4+0.5*shrink:.2f}"/>')
    s.append(f'<g opacity="{shrink:.2f}">' + put(760, 1860, 0.95, krishna(t, pose='stand')) + '</g>')
    s.append(put(300, 1860 + (40 if t > tb else 0), 0.9, arjuna(t, 'pray', look=6)))
    if t > tb:
        rnd = random.Random(5)
        for i in range(14):
            u = ((t - tb) * 0.4 + i / 14) % 1
            s.append(f'<ellipse cx="{rnd.uniform(60,1020):.0f}" cy="{200+1300*u:.0f}" rx="12" ry="20" fill="#F7A6C0" stroke="{O}" stroke-width="2" transform="rotate({rnd.uniform(0,90):.0f} 0 0)" opacity=".9"/>')
    over = ''
    if t < tv:
        over += source_card('गीता 11.50', popscale(t, a + 0.3), y=330)
        over += tag('सौम्य रूप', 540, 560, popscale(t, when('सौम्य')), 56)
    elif t < tb:
        over += source_card('गीता 11.53', 1, y=330)
        for w, x in (('वेद', 230), ('तप', 540), ('दान', 850)):
            tw = when({'वेद': 'वेदों', 'तप': 'तप', 'दान': 'दान'}[w], 'end')
            over += tag(w, x, 560, popscale(t, tw), 56) + big_x(x, 700, clamp((t - tw - 0.3) / 0.3), 1.2)
    else:
        over += source_card('गीता 11.54', 1, y=330)
        over += label('अनन्य भक्ति', 540, clamp((t - tb) / 0.4), 120, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'ask': scene_ask, 'eyes': scene_eyes, 'suns': scene_suns, 'cosmos': scene_cosmos,
          'mouths': scene_mouths, 'kaal': scene_kaal, 'fear': scene_fear, 'end': scene_end}
