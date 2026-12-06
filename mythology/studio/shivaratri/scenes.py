import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
linga, bilva = _hh.linga, _hh.bilva
water, tree = _pr.water, _pr.tree
drop, lota = _nk.drop, _sk.lota

S = Story('/home/claude/shivaratri/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# shiva palette (brand.yaml); the previous video (Markandeya) used sages
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
NIGHT = ('#0B0A22', '#1A1740', '#2E2260')
DUSK = ('#1A1440', '#4A3A8A', '#E0907A')
DAY = ('#2E4A7A', '#6A8AB8', '#E8C890')
DAWN = ('#1A1440', '#5A3A7A', '#E8A07A')
HUNTER_SKIN, HUNTER_CLOTH = '#8A5A3A', '#6E4625'


# ---------------- characters (reusable) ----------------
def bow_arrow(x, y, s=1.0, ang=0, draw=1.0, arrow=True):
    """A held bow, pointing right (+x) before rotation. Grip at x,y."""
    pull = 50 * draw
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({s})">'
    g += f'<path d="M-{30+pull:.0f} 0 L-20 -170 M-{30+pull:.0f} 0 L-20 170" stroke="#F3E7C9" stroke-width="4"/>'
    bp = 'M-20 -170 Q70 0 -20 170'
    g += f'<path d="{bp}" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="{bp}" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/>'
    if arrow:
        g += f'<line x1="-{30+pull:.0f}" y1="0" x2="150" y2="0" stroke="{O}" stroke-width="12" stroke-linecap="round"/><line x1="-{30+pull:.0f}" y1="0" x2="150" y2="0" stroke="#E9E2D0" stroke-width="6" stroke-linecap="round"/>'
        g += f'<path d="M150 -16 L190 0 L150 16Z" fill="#B8C0C8" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def hunter(t, pose='stand', aim=0.0, ang=20, glow=0.0, bow=True, look=0):
    """Gurudruha, the Bhil hunter: dark skin, bark-brown cloth, orange turban. Feet at 0,0.
    aim 0..1 raises a drawn bow at chest height (hands at 0,-505). pose 'pray' without a bow is namaste."""
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    if aim > 0:
        g += asura(t, HUNTER_SKIN, HUNTER_CLOTH, 'pray', headwear='turban', seed=7, look=look)
        g += bow_arrow(30, -505, 1.0, ang, aim)
    else:
        g += asura(t, HUNTER_SKIN, HUNTER_CLOTH, pose, headwear='turban', seed=7, look=look)
        if bow and pose == 'stand':
            g += bow_arrow(-100, -398, 0.9, -90, 0.0, arrow=False)
    g += f'<path d="M-80 -590 L80 -430" stroke="#4A2E1A" stroke-width="10"/>'
    return g


def deer(t, x, y, s, kind='doe', flip=1, walk=0.0, drink=0.0, talk=0.0, o=1.0):
    """Side-view deer facing left (flip=-1 faces right). Feet at y=0. ~360 wide.
    kind 'doe', 'stag' (antlers) or 'fawn' (small, spotted). drink 0..1 lowers the head."""
    if kind == 'fawn': s *= 0.55
    col, belly = ('#C98A4A', '#F2DDB8') if kind != 'stag' else ('#A86A36', '#EED2A8')
    g = f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s*flip:.3f} {s:.3f})">'
    ph = t * 9
    for i, (lx, base) in enumerate(((-110, 0), (-80, 1.6), (90, 0.8), (120, 2.4))):
        sw = 14 * math.sin(ph + base) * walk
        g += f'<path d="M{lx} -170 L{lx+sw:.0f} -10" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M{lx} -170 L{lx+sw:.0f} -10" stroke="{col if i % 2 == 0 else "#8A5A2E"}" stroke-width="13" stroke-linecap="round"/>'
        g += f'<ellipse cx="{lx+sw:.0f}" cy="-6" rx="12" ry="8" fill="#3A2A1A"/>'
    bob = -abs(math.sin(ph)) * 8 * walk
    g += f'<g transform="translate(0 {bob:.1f})">'
    g += f'<path d="M150 -250 Q190 -270 180 -220 Q165 -230 150 -225Z" fill="#F4EEE6" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="0" cy="-225" rx="165" ry="78" fill="{col}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-120 -190 Q0 -150 120 -190 Q0 -170 -120 -190Z" fill="{belly}" opacity=".8"/>'
    if kind != 'stag':
        for sx, sy in ((-40, -250), (10, -265), (60, -245), (-10, -230), (90, -230)):
            g += f'<circle cx="{sx}" cy="{sy}" r="{9 if kind == "fawn" else 6}" fill="#F7E6C8" opacity=".85"/>'
    hd = 150 * drink
    nod = 8 * math.sin(t * 6) * talk
    g += f'<path d="M-120 -260 Q-150 {-330+hd*0.6:.0f} -150 {-380+hd:.0f} L-110 {-380+hd:.0f} Q-100 -320 -70 -270Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    g += f'<g transform="translate(-140 {-395+hd+nod:.0f}) rotate({-30*drink:.0f})">'
    if kind == 'stag':
        for sd in (-1, 1):
            g += f'<path d="M{10*sd} -30 Q{40*sd} -120 {20*sd} -170 M{25*sd} -90 Q{70*sd} -110 {80*sd} -150 M{20*sd} -140 Q{-10*sd} -170 {-20*sd} -190" fill="none" stroke="{O}" stroke-width="14" stroke-linecap="round"/>'
            g += f'<path d="M{10*sd} -30 Q{40*sd} -120 {20*sd} -170 M{25*sd} -90 Q{70*sd} -110 {80*sd} -150 M{20*sd} -140 Q{-10*sd} -170 {-20*sd} -190" fill="none" stroke="#E8D2A0" stroke-width="7" stroke-linecap="round"/>'
    g += f'<path d="M20 -30 Q70 -80 60 -10Z" fill="{col}" stroke="{O}" stroke-width="5"/><path d="M30 -30 Q60 -60 52 -16Z" fill="#F2B8A0"/>'
    g += f'<path d="M30 -20 Q20 -50 -20 -40 Q-80 -20 -90 20 Q-70 40 -20 30 Q30 20 30 -20Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="-88" cy="18" rx="12" ry="9" fill="#2A1A10"/>'
    blink = ((t + x * 0.01) % 3.7) < 0.12
    if blink: g += f'<path d="M-30 -8 q10 6 20 0" fill="none" stroke="{O}" stroke-width="4"/>'
    else: g += f'<ellipse cx="-20" cy="-8" rx="11" ry="12" fill="#2A1A10"/><circle cx="-23" cy="-12" r="4" fill="#FFF"/>'
    if talk > 0 and math.sin(t * 14) > 0: g += f'<path d="M-80 30 q14 8 26 0" fill="none" stroke="{O}" stroke-width="4"/>'
    g += '</g></g></g>'
    return g


def bilva_tree(x, y, s, t, shake=0.0):
    """Bilva tree; branch seat at (x, y-520*s). shake 0..1 sways the crown."""
    sw = 2 * math.sin(t * 1.3) + 6 * shake * math.sin(t * 30)
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-50 0 Q-30 -300 -40 -520 L40 -520 Q30 -300 60 0Z" fill="#6A4A2E" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-30 -480 Q-200 -560 -300 -540 M30 -480 Q200 -560 300 -560" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round"/>'
    g += f'<path d="M-30 -480 Q-200 -560 -300 -540 M30 -480 Q200 -560 300 -560" fill="none" stroke="#6A4A2E" stroke-width="22" stroke-linecap="round"/>'
    g += f'<g transform="rotate({sw:.1f} 0 -520)">'
    for cx, cy, r in ((-260, -680, 150), (0, -780, 190), (260, -690, 160), (-120, -880, 130), (140, -880, 130)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2E6B3A" stroke="{O}" stroke-width="6"/>'
    rnd = random.Random(4)
    for _ in range(26):
        g += bilva(rnd.uniform(-360, 360), rnd.uniform(-960, -600), 1.1)
    for cx in (-200, 60, 230):
        g += f'<circle cx="{cx}" cy="{-640+cx%50}" r="20" fill="#B8C04A" stroke="{O}" stroke-width="4"/>'
    g += '</g></g>'
    return g


def leaves_front(x, y, s, t):
    """A clump of foliage drawn over the hunter so he looks hidden among the branches."""
    sw = 2 * math.sin(t * 1.5)
    g = f'<g transform="translate({x},{y}) scale({s}) rotate({sw:.1f})">'
    for cx, cy, r in ((-150, -40, 90), (150, -30, 90), (0, 10, 80)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2E6B3A" stroke="{O}" stroke-width="5"/>'
    rnd = random.Random(9)
    for _ in range(10): g += bilva(rnd.uniform(-220, 220), rnd.uniform(-80, 60), 1.0)
    return g + '</g>'


def falling(t, t0, x0, y0, y1, n=6, seed=1):
    """Bilva leaves and water drops falling from the tree onto the linga, from time t0 for ~1.6 s."""
    if t < t0: return ''
    rnd = random.Random(seed); out = ''
    for i in range(n):
        d = rnd.uniform(0, 0.6); u = clamp((t - t0 - d) / 1.0)
        if u <= 0 or u >= 1: continue
        xx = x0 + rnd.uniform(-90, 90) + 30 * math.sin(u * 6 + i)
        yy = y0 + (y1 - y0) * u * u
        out += bilva(xx, yy, 1.2, 1.0) if i % 2 == 0 else drop(xx, yy, 12, '#9AD8F0')
    return out


def vimana(x, y, s, t, glow=0.6):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    g += f'<ellipse cx="0" cy="-60" rx="320" ry="200" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-260 0 L260 0 L220 50 L-220 50Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
    for k in range(-3, 4): g += f'<circle cx="{k*70}" cy="25" r="10" fill="#FFF2C0" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M-200 0 L-200 -40 M200 0 L200 -40" stroke="{O}" stroke-width="10"/>'
    for sd in (-1, 1):
        g += f'<path d="M{sd*260} 20 Q{sd*360} {-40+10*math.sin(t*8):.0f} {sd*400} 40 Q{sd*330} 30 {sd*260} 40Z" fill="#FFF8E0" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def night_pond(t, gid, cols=NIGHT, moon=True):
    s = [sky(*cols, gid), stars(t, 5, 70, 900)]
    if moon: s.append(_sk.chandra(880, 300, 60, t, phase=0.92, bright=0.6, mid='m_' + gid))
    s.append(f'<path d="M0 1120 Q300 1060 600 1100 T1080 1080 V1920 H0Z" fill="#26304A"/>')
    s.append(tree(70, 1160, 0.9, t, '#1E3A2E')); s.append(tree(1010, 1160, 1.0, t, '#1E3A2E'))
    s.append(water(t, 1480, ('#1E3A6A', '#6FA8D8'), 520, 1080, 160))
    s.append(f'<rect x="0" y="1640" width="1080" height="280" fill="#1E2438"/>')
    return ''.join(s)


def counter(n, k, x=860, y=560, sub=''):
    if k <= 0: return ''
    g = (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="92" fill="#141238" stroke="#FFD54A" stroke-width="8"/>'
         f'<text y="34" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="96" fill="#FFD54A">{n}</text>')
    if sub: g += f'<text y="140" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="40" fill="#FFE7B0" stroke="#141238" stroke-width="8" paint-order="stroke">{sub}</text>'
    return g + '</g>'


TREE_X, TREE_Y, TREE_S = 330, 1560, 0.9
SEAT = (TREE_X, TREE_Y - 520 * TREE_S)
LINGA = (520, 1580, 0.65)


def tree_with_hunter(t, aim=0.0, shake=0.0, glow=0.0, ang=25, pose='stand', bow=True):
    s = bilva_tree(TREE_X, TREE_Y, TREE_S, t, shake)
    s += put(SEAT[0] + 20, SEAT[1] + 20, 0.42, hunter(t, pose, aim, ang, glow, bow, look=4))
    s += leaves_front(SEAT[0] + 20, SEAT[1] + 20, 0.9, t)
    return s


# ---------------- scenes ----------------

def scene_hook(t):
    s = [night_pond(t, 'g_hk')]
    lg = ease(clamp((t - 1.0) / 1.0))
    s.append(linga(*LINGA[:2], LINGA[2], t, glow=0.3 + 0.5 * lg))
    s.append(tree_with_hunter(t, aim=1.0, shake=clamp((t - 2.2) / 0.3) * (1 - clamp((t - 3.4) / 0.4))))
    s.append(falling(t, 2.4, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 8, 3))
    s.append(falling(t, 5.4, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 8, 4))
    s.append(deer(t, 820 - 60 * ease(clamp(t / 2)), 1560, 0.7, 'doe', walk=1 - clamp(t / 2), drink=ease(clamp((t - 2.2) / 0.6))))
    over = tag('शिव पुराण कथा', 540, 330, popscale(t, 0.4), 64)
    over += tag('मोक्ष', 540, 480, popscale(t, when('मोक्ष')), 60)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a = SC['today']['start']
    tk, ts = when('कृष्ण पक्ष'), when('सोमवार')
    s = [sky(*SKY, 'g_td'), stars(t, 8, 80, 900)]
    s.append(_sk.chandra(540, 760, 120, t, phase=0.9 + 0.03 * math.sin(t), bright=0.7 + 0.2 * ease(clamp((t - tk) / 1)), mid='m_td'))
    s.append(f'<path d="M0 1200 Q540 1140 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    s.append(linga(540, 1560, 0.9, t, glow=0.5))
    for i, x in enumerate((220, 860)): s.append(diya(x, 1540, 1.5, t, seed=i))
    for i in range(4):
        u = ((t * 0.4 + i * 0.25) % 1)
        s.append(bilva(540 + 90 * math.sin(i * 2.1), 900 + 420 * u, 1.2, 1 - u))
    over = tag('मासिक शिवरात्रि', 540, 330, popscale(t, a + 0.2), 70)
    k = popscale(t, tk) * (1 - clamp((t - ts + 0.3) / 0.3))
    over += tag('कृष्ण चतुर्दशी', 540, 480, k, 56)
    over += tag('सोमवार, 7 दिसंबर', 540, 480, popscale(t, ts), 56)
    return S.frame('today', t, ''.join(s), over)


def hut(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-150" y="-170" width="300" height="170" fill="#A87A4A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-200 -160 L0 -310 L200 -160Z" fill="#C9A24A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#4A2E1A" stroke="{O}" stroke-width="4"/></g>')


def scene_hunter(t):
    a = SC['hunter']['start']
    th, tb, tv = when('हिरणों'), when('भूख'), when('पूरे वन')
    s = [sky(*DAY, 'g_hu')]
    s.append(f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="#3E5A3A"/>')
    for x, sc in ((90, 1.0), (980, 1.1), (300, 0.7), (780, 0.75)): s.append(tree(x, 1180, sc, t))
    if t < tb:
        k = clamp((t - th) / 3.0)
        s.append(put(480, 1600, 0.5, hunter(t, 'stand', aim=1.0 if t > th else 0.0, ang=-5)))
        if t > th:
            for i, (dx, kd) in enumerate(((0, 'stag'), (200, 'doe'))):
                s.append(deer(t, 820 + dx + 500 * k, 1500 - 20 * i, 0.45, kd, flip=-1, walk=1.0))
    elif t < tv:
        s.append(hut(740, 1440, 1.0))
        s.append(put(520, 1620, 0.42, woman(t, '#D9A877', '#F4F1EA', '#8A5A3A', old=True, mouth='sad')))
        s.append(put(760, 1620, 0.42, asura(t, '#C9976A', '#F4F1EA', 'stand', beard=True, headwear='turban', seed=3)))
        s.append(put(930, 1630, 0.4, woman(t, '#A87A50', '#3E8E5A', '#E2A93B', mouth='sad')))
        s.append(put(260, 1630, 0.5, hunter(t, 'stand', look=6)))
    else:
        u = clamp((t - tv) / max(1.0, SC['hunter']['end'] - tv))
        s.append(put(150 + 700 * u, 1620, 0.5, hunter(t, 'stand', look=4)))
        for i, x in enumerate((380, 720)):
            s.append(f'<text x="{x}" y="{900+20*math.sin(t*3+i)}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFE7B0" stroke="{O}" stroke-width="6" paint-order="stroke" opacity="{ease(clamp((t-tv-0.5-i*0.5)/0.4)):.2f}">?</text>')
    over = tag('गुरुद्रुह, भील शिकारी', 540, 330, popscale(t, when('गुरुद्रुह')), 58)
    over += source_card('शिव पुराण, कोटिरुद्र संहिता 40', popscale(t, a + 0.3) * (1 - clamp((t - th + 0.5) / 0.4)), 520)
    return S.frame('hunter', t, ''.join(s), over)


def scene_tree(t):
    a = SC['tree']['start']
    tsh, tb, tp, ts = when('शिवरात्रि', 'tree'), when('बेल के पेड़'), when('पानी', 'tree'), when('उसने सोचा')
    s = [sky(*DUSK, 'g_tr')]
    s.append(f'<circle cx="860" cy="1050" r="{110-60*clamp((t-a)/8):.0f}" fill="#F7B060" opacity=".8"/>')
    s.append(f'<path d="M0 1120 Q300 1060 600 1100 T1080 1080 V1920 H0Z" fill="#3A3A5A"/>')
    s.append(water(t, 1480, ('#3A4A8A', '#E0A07A'), 520, 1080, 160))
    s.append(f'<rect x="0" y="1640" width="1080" height="280" fill="#2A2A40"/>')
    s.append(bilva_tree(TREE_X, TREE_Y, TREE_S, t))
    climb = ease(clamp((t - tb) / 1.5))
    hy = 1600 + (SEAT[1] + 20 - 1600) * climb
    s.append(put(SEAT[0] + 20 - 150 * (1 - climb), hy, 0.42, hunter(t, 'stand', aim=1.0 if t > ts else 0.0, ang=25, look=4)))
    if climb > 0.95: s.append(leaves_front(SEAT[0] + 20, SEAT[1] + 20, 0.9, t))
    if t > tp - 0.2: s.append(lota(SEAT[0] + 150, SEAT[1] + 10, 0.9 * popscale(t, tp)))
    over = tag('शिवरात्रि', 540, 330, popscale(t, tsh) * (1 - clamp((t - tb + 0.3) / 0.3)), 70)
    over += tag('बेल का पेड़', 540, 330, popscale(t, tb), 64)
    return S.frame('tree', t, ''.join(s), over)


def pond_night_with_linga(t, gid, lit, cols=NIGHT):
    s = night_pond(t, gid, cols)
    if lit > 0: s += f'<g opacity="{lit:.2f}">{linga(*LINGA[:2], LINGA[2], t, glow=0.6)}</g>'
    return s


def scene_doe(t):
    a = SC['doe']['start']
    ttr, tl, tpuja = when('तीर चढ़ाया'), when('शिवलिंग', 'doe'), when('पहले पहर की पूजा')
    lit = ease(clamp((t - tl + 0.3) / 0.8))
    s = [pond_night_with_linga(t, 'g_do', lit)]
    aim = ease(clamp((t - ttr + 0.3) / 0.4))
    shake = clamp((t - ttr) / 0.2) * (1 - clamp((t - ttr - 1.2) / 0.4))
    s.append(tree_with_hunter(t, aim=aim, shake=shake))
    s.append(falling(t, ttr + 0.3, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 10, 5))
    w = clamp((t - a) / 2.5)
    s.append(deer(t, 1150 - 330 * ease(w), 1560, 0.7, 'doe', walk=1 - w, drink=ease(clamp((t - a - 2.6) / 0.5)) * (1 - aim)))
    if t > tpuja: s.append(sparkles(t, seed=2, n=12, area=(150, 450, 1100, 1500)))
    over = counter(1, popscale(t, a + 0.2), 860, 560, 'पहला पहर')
    over += tag('पहले पहर की पूजा', 540, 330, popscale(t, tpuja), 58)
    return S.frame('doe', t, ''.join(s), over)


def scene_promise(t):
    a = SC['promise']['start']
    tc, tl, tsp, tgo = when('बच्चों'), when('लौट आऊँगी'), when('सत्य की शपथ'), when('जाने दिया')
    s = [sky(*NIGHT, 'g_pm'), stars(t, 7, 70, 900)]
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="#26304A"/>')
    s.append(bilva_tree(160, 1700, 1.0, t))
    s.append(put(200, 1700 - 520 + 20, 0.46, hunter(t, 'stand', aim=1.0 if t < tgo else 0.0, ang=15, look=6)))
    s.append(leaves_front(200, 1200, 1.0, t))
    go = ease(clamp((t - tgo - 0.3) / 1.8))
    s.append(deer(t, 700 + 420 * go, 1600, 0.95, 'doe', flip=-1 if go > 0 else 1, walk=1.0 if 0 < go < 1 else 0.0, talk=1.0 if t < tgo else 0.0))
    if tc - 0.2 < t < tgo:
        k = popscale(t, tc)
        s.append(f'<g transform="translate(780 820) scale({k:.2f})"><ellipse rx="230" ry="150" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<circle cx="-150" cy="160" r="22" fill="#F4E4C1" stroke="{O}" stroke-width="5"/>'
                 f'{deer(t, -60, 90, 0.5, "fawn")}{deer(t, 110, 90, 0.5, "fawn")}</g>')
    over = tag('वचन', 540, 330, popscale(t, tl) * (1 - clamp((t - tsp + 0.3) / 0.3)), 66)
    over += tag('सत्य की शपथ', 540, 330, popscale(t, tsp), 64)
    return S.frame('promise', t, ''.join(s), over)


def scene_others(t):
    a = SC['others']['start']
    t3, tsh, tvc = when('तीसरे पहर'), when('शिवलिंग', 'others'), when('वचन', 'others')
    s = [pond_night_with_linga(t, 'g_ot', 1.0, ('#0B0A22', '#1E1A4A', '#3A2A6A'))]
    second = t < t3
    t0 = a if second else t3
    aim = ease(clamp((t - t0 - 1.0) / 0.4)) * (1 - clamp((t - tvc - 0.6) / 0.4))
    s.append(tree_with_hunter(t, aim=aim, shake=clamp((t - t0 - 1.1) / 0.2) * (1 - clamp((t - t0 - 2.2) / 0.3))))
    s.append(falling(t, a + 1.3, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 8, 6))
    s.append(falling(t, t3 + 1.3, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 8, 7))
    s.append(falling(t, tsh, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 8, 8))
    w = clamp((t - t0) / 1.5)
    s.append(deer(t, 1150 - 350 * ease(w), 1580, 0.72, 'doe' if second else 'stag', walk=1 - w, talk=1.0 if t > tvc else 0.0))
    over = counter(2 if second else 3, popscale(t, t0 + 0.2), 860, 560, 'दूसरा पहर' if second else 'तीसरा पहर')
    over += tag('बहन' if second else 'हिरण', 540, 330, popscale(t, when('बहन') if second else t3 + 0.6), 66)
    return S.frame('others', t, ''.join(s), over)


def scene_back(t):
    a = SC['back']['start']
    tch, tag2, tpuja = when('बच्चे'), when('फिर धनुष'), when('चौथे पहर की पूजा')
    s = [pond_night_with_linga(t, 'g_bk', 1.0, DAWN)]
    aim = ease(clamp((t - tag2 + 0.2) / 0.4))
    s.append(tree_with_hunter(t, aim=aim, shake=clamp((t - tag2) / 0.2) * (1 - clamp((t - tag2 - 1.2) / 0.3))))
    s.append(falling(t, tag2 + 0.2, LINGA[0], SEAT[1] + 100, LINGA[1] - 150, 10, 9))
    w = clamp((t - a) / 2.5)
    for i, kd in enumerate(('doe', 'doe', 'stag')):
        s.append(deer(t, 1250 + 250 * i - (520 + 0) * ease(w), 1540 + 30 * i, 0.55, kd, walk=1 - w))
    if t > tch - 0.4:
        wc = clamp((t - tch + 0.4) / 2.0)
        for i in range(2):
            s.append(deer(t, 1200 + 120 * i - 300 * ease(wc), 1600, 0.55, 'fawn', walk=1 - wc))
    if t > tpuja: s.append(sparkles(t, seed=4, n=14, area=(120, 480, 1100, 1500)))
    over = counter(4, popscale(t, a + 0.2), 860, 560, 'चौथा पहर')
    over += tag('वचन निभाया', 540, 330, popscale(t, when('साथ लौटे')), 62)
    return S.frame('back', t, ''.join(s), over)


def scene_change(t):
    a = SC['change']['start']
    tg, tp, tt, td = when('ज्ञान'), when('पछतावा'), when('तीर', 'change'), when('तुम धन्य हो')
    s = [sky(*DAWN, 'g_ch'), stars(t, 3, 40, 700)]
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="#2E3050"/>')
    s.append(linga(480, 1600, 0.55, t, glow=0.7))
    burn = ease(clamp((t - a) / 1.0))
    s.append(bilva_tree(160, 1700, 1.0, t))
    aim = 1 - ease(clamp((t - tt) / 0.8))
    glow = 0.3 + 0.4 * ease(clamp((t - tg) / 1.0))
    s.append(put(200, 1200, 0.46, hunter(t, 'pray' if aim < 0.05 else 'stand', aim=aim, ang=15, glow=glow, bow=False, look=6)))
    s.append(leaves_front(200, 1200, 1.0, t))
    if t < tg + 1.5:
        rnd = random.Random(3)
        for i in range(10):
            u = ((t - a) * 0.8 + i * 0.1) % 1
            s.append(f'<circle cx="{200+rnd.uniform(-120,120):.0f}" cy="{1100-260*u:.0f}" r="{10*(1-u):.1f}" fill="#3A2A2A" opacity="{0.7*(1-u)*burn:.2f}"/>')
    for i, kd in enumerate(('doe', 'doe', 'stag')):
        s.append(deer(t, 690 + 150 * i, 1560 + 20 * i, 0.45, kd, talk=1.0 if tt > t > tp else 0.0))
    if t > td: s.append(sparkles(t, seed=6, n=16, area=(520, 1060, 1200, 1550)))
    over = tag('ज्ञान', 540, 330, popscale(t, tg) * (1 - clamp((t - tp + 0.3) / 0.3)), 70)
    over += tag('पछतावा', 540, 330, popscale(t, tp) * (1 - clamp((t - td + 0.3) / 0.3)), 66)
    over += tag('तुम धन्य हो', 540, 330, popscale(t, td), 66)
    return S.frame('change', t, ''.join(s), over)


def scene_shiva(t):
    a = SC['shiva']['start']
    tg, tr, tm, tv = when('गुह'), when('श्रीराम'), when('मुक्ति'), when('विमान')
    s = [sky('#141238', '#2E2260', '#E0A07A', 'g_sh'), stars(t, 9, 40, 600)]
    burst = ease(clamp((t - a) / 0.8))
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="{GROUND}"/>')
    s.append(f'<circle cx="430" cy="1250" r="{200+420*burst:.0f}" fill="url(#halo)" opacity="{0.8*burst:.2f}"/>')
    s.append(linga(430, 1620, 0.6, t, glow=0.8))
    rise = ease(clamp((t - a - 0.2) / 1.2))
    s.append(f'<g opacity="{rise:.2f}">{place(430, 1640 - 120 * rise, 0.72, shiva_stand(t, look=-4))}</g>')
    s.append(put(150, 1640, 0.44, hunter(t, 'pray', glow=0.4, bow=False, look=6)))
    up = ease(clamp((t - tv + 0.3) / 2.5))
    if t < tm - 0.3:
        for i, kd in enumerate(('doe', 'doe', 'stag')):
            s.append(deer(t, 720 + 140 * i, 1560 + 30 * i, 0.42, kd))
    else:
        vy = 1420 - 800 * up
        s.append(vimana(780, vy, 0.7, t))
        for i, kd in enumerate(('doe', 'doe', 'stag')):
            s.append(deer(t, 670 + 110 * i, vy - 4, 0.3, kd, o=1.0))
        s.append(sparkles(t, seed=8, n=14, area=(600, 1080, vy - 400, vy + 80)))
    if tr - 0.2 < t < tm - 0.3:
        k = popscale(t, tr)
        s.append(f'<g transform="translate(760 820) scale({k:.2f})"><rect x="-230" y="-120" width="460" height="240" rx="30" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<text y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#5A2A10">श्रृंगवेरपुर</text>'
                 f'<text y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#2E5A2E">श्रीराम आएँगे</text></g>')
    over = tag('भगवान शिव', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tg + 0.3) / 0.3)), 66)
    over += tag('गुह', 540, 330, popscale(t, tg) * (1 - clamp((t - tm + 0.3) / 0.3)), 80)
    over += tag('मुक्ति', 540, 330, popscale(t, tm), 70)
    return S.frame('shiva', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tvy, tr, th = when('व्याधेश्वर'), when('व्रतों का राजा'), when('हर हर महादेव')
    s = [sky(*SKY, 'g_en'), stars(t, 9, 60, 700)]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".6"/>')
    s.append(f'<path d="M0 1150 Q540 1100 1080 1150 V1920 H0Z" fill="{GROUND}"/>')
    s.append(linga(540, 1560, 1.0, t, glow=0.6))
    for i, x in enumerate((220, 860)): s.append(diya(x, 1540, 1.5, t, seed=i))
    for i in range(5):
        u = ((t * 0.45 + i * 0.2) % 1)
        s.append(bilva(540 + 100 * math.sin(i * 2.3), 850 + 450 * u, 1.3, 1 - u))
    if t > th: s.append(sparkles(t, seed=12, n=20, area=(100, 980, 600, 1400)))
    over = tag('व्याधेश्वर', 540, 330, popscale(t, tvy) * (1 - clamp((t - tr + 0.3) / 0.3)), 72)
    over += tag('व्रतों का राजा', 540, 330, popscale(t, tr) * (1 - clamp((t - th + 0.3) / 0.3)), 66)
    over += tag('हर हर महादेव', 540, 330, popscale(t, th), 70)
    over += source_card('शिव पुराण, कोटिरुद्र संहिता 40', popscale(t, a + 0.3), 560)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'hunter': scene_hunter, 'tree': scene_tree, 'doe': scene_doe,
          'promise': scene_promise, 'others': scene_others, 'back': scene_back, 'change': scene_change,
          'shiva': scene_shiva, 'end': scene_end}
