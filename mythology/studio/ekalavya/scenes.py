import sys, math, re, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sh = _load('shscenes', '/home/claude/shivaratri/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
bow_arrow, tree = _sh.bow_arrow, _pr.tree
pandava = _kd.pandava

S = Story('/home/claude/ekalavya/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml); devi was used for the previous video
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
DAY = ('#3E5A5A', '#7A9A90', '#CFE0D0')
DUSK = ('#1E2A2A', '#5A4A3A', '#D8A070')
EK_SKIN, EK_CLOTH = '#6E4A34', '#2E2824'
AR_SKIN, AR_CLOTH = '#D9A877', '#F2C230'
DR_SKIN, DR_CLOTH = '#E6B88E', '#F4F1EA'
CLAY = '<filter id="clay"><feColorMatrix type="matrix" values="0.30 0.35 0.10 0 0.30  0.22 0.27 0.08 0 0.17  0.14 0.17 0.05 0 0.08  0 0 0 1 0"/></filter>'

_TURBAN = re.compile(r'<path d="M-68 -720 Q-80 -810[^>]*/><path d="M-50 -760 Q0 -800 50 -770"[^>]*/><circle cx="0" cy="-762"[^>]*/>')


# ---------------- characters (reusable) ----------------
def figure(t, skin, cloth, pose='stand', hair='bald', beard=False, look=0, seed=0, expr='calm'):
    """The shared asura() body without the turban, with its own hair. Feet at 0,0; about 880 tall.
    hair: 'bald' (shaved with a shikha), 'grey' (grey hair and top knot), 'jata' (black matted locks)."""
    g = _TURBAN.sub('', asura(t, skin, cloth, pose, beard=beard, headwear='turban', expr=expr, seed=seed, look=look))
    if hair == 'bald':
        g += f'<path d="M-60 -730 Q-58 -772 0 -774 Q58 -772 60 -730" fill="none" stroke="{O}" stroke-width="5" opacity=".35"/>'
        g += f'<path d="M0 -770 q-16 -40 8 -62 q6 30 -8 62Z" fill="#2E211B" stroke="{O}" stroke-width="4"/>'
    else:
        col = '#D8D4CC' if hair == 'grey' else '#2A1E18'
        g += f'<path d="M-66 -702 Q-80 -790 0 -790 Q80 -790 66 -702 Q56 -742 0 -746 Q-56 -742 -66 -702Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
        if hair == 'grey':
            g += f'<ellipse cx="0" cy="-806" rx="34" ry="28" fill="{col}" stroke="{O}" stroke-width="5"/>'
        else:
            g += f'<path d="M-30 -786 Q-46 -860 0 -872 Q46 -860 30 -786Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
            g += f'<path d="M-24 -840 q24 10 48 0 M-22 -812 q22 10 44 0" stroke="#5A4232" stroke-width="5" fill="none"/>'
            sw = 4 * math.sin(t * 2 + seed)
            for sx in (-1, 1):
                g += f'<path d="M{sx*66} -712 q{sx*20+sw:.0f} 90 {sx*6:.0f} 170" fill="none" stroke="{O}" stroke-width="26" stroke-linecap="round"/>'
                g += f'<path d="M{sx*66} -712 q{sx*20+sw:.0f} 90 {sx*6:.0f} 170" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round"/>'
    return g


def _archer(t, skin, cloth, aim, ang, bow_stand, **kw):
    pose = kw.pop('pose', 'stand')
    if aim > 0:
        return figure(t, skin, cloth, 'pray', **kw) + bow_arrow(30, -505, 1.0, ang, aim)
    g = figure(t, skin, cloth, pose, **kw)
    if bow_stand and pose == 'stand': g += bow_arrow(-100, -398, 0.9, -90, 0.0, arrow=False)
    return g


def drona(t, pose='stand', look=0, glow=0.0):
    """Dronacharya: elderly brahmin teacher of archery, white beard, white cloth, a bow on his back. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    g += f'<path d="M-120 -760 Q-200 -480 -110 -180" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="M-120 -760 Q-200 -480 -110 -180" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/>'
    g += figure(t, DR_SKIN, DR_CLOTH, pose, hair='grey', beard=True, look=look, seed=3)
    g += f'<path d="M-84 -590 L84 -410" stroke="#E8913A" stroke-width="14" opacity=".9"/>'
    return g


def clay_drona(t, rise=1.0):
    """The clay image of Drona that Ekalavya made in the forest, on a mud base. Base at 0,0."""
    g = f'<g transform="translate(0 {-60}) scale(1 {max(0.01, rise):.3f})" filter="url(#clay)">{drona(0, "stand")}</g>'
    return g + f'<path d="M-170 0 L-140 -60 L140 -60 L170 0Z" fill="#8A5A3A" stroke="{O}" stroke-width="6"/>'


def ekalavya(t, pose='stand', aim=0.0, ang=0, bow=True, look=0):
    """Ekalavya, the Nishada prince: dark skin, black cloth, matted locks (Adi Parva). Feet at 0,0.
    aim 0..1 draws the bow at chest height."""
    g = _archer(t, EK_SKIN, EK_CLOTH, aim, ang, bow, pose=pose, hair='jata', look=look, seed=5)
    return g + f'<path d="M-80 -590 L80 -430" stroke="#7A5232" stroke-width="10"/>'


def arjuna(t, pose='stand', aim=0.0, ang=0, bow=True, look=0):
    """Arjuna: young Kuru prince in yellow with a crown and bow. Feet at 0,0."""
    g = asura(t, AR_SKIN, AR_CLOTH, 'pray' if aim > 0 else pose, headwear='crown', seed=2, look=look)
    if aim > 0: g += bow_arrow(30, -505, 1.0, ang, aim)
    elif bow and pose == 'stand': g += bow_arrow(-100, -398, 0.9, -90, 0.0, arrow=False)
    return g


def dog(t, bark=0.0, arrows=0, run=0.0, flip=1):
    """Hunting dog, side view facing left (flip=-1 faces right). Feet at 0,0; about 300 long.
    bark 0..1 opens the jaw; arrows sticks that many arrows out of the mouth."""
    b = 8 * math.sin(t * 20) * run
    lg = 18 * math.sin(t * 20) * run
    c, c2 = '#B8864E', '#8E623A'
    g = f'<g transform="scale({flip} 1)"><g transform="translate(0 {-abs(b):.1f})">'
    g += f'<path d="M150 -150 q60 -40 70 -100" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M150 -150 q60 -40 70 -100" fill="none" stroke="{c}" stroke-width="12" stroke-linecap="round"/>'
    for x, d in ((-90, lg), (-50, -lg), (100, -lg), (140, lg)):
        g += f'<path d="M{x} -120 L{x+d:.0f} -4" stroke="{O}" stroke-width="30" stroke-linecap="round"/><path d="M{x} -120 L{x+d:.0f} -4" stroke="{c2 if x in (-50, 140) else c}" stroke-width="20" stroke-linecap="round"/>'
    g += f'<ellipse cx="30" cy="-150" rx="150" ry="62" fill="{c}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-90 -170 L-140 -250" stroke="{O}" stroke-width="64" stroke-linecap="round"/><path d="M-90 -170 L-140 -250" stroke="{c}" stroke-width="52" stroke-linecap="round"/>'
    jaw = 26 * bark
    g += f'<g transform="translate(-150 -270)"><ellipse cx="0" cy="0" rx="62" ry="50" fill="{c}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-30 -10 L-110 0 L-110 18 L-30 24Z" fill="{c}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-30 30 L-104 {30+jaw:.0f} L-104 {44+jaw:.0f} L-30 46Z" fill="{c2}" stroke="{O}" stroke-width="5"/>'
    if jaw > 4: g += f'<path d="M-104 20 L-30 26 L-104 {30+jaw:.0f}Z" fill="#7A2A2A"/>'
    g += f'<circle cx="-112" cy="4" r="10" fill="{O}"/><circle cx="-6" cy="-14" r="9" fill="{O}"/>'
    g += f'<path d="M14 -40 q40 -10 40 50 q-30 -10 -40 -50Z" fill="{c2}" stroke="{O}" stroke-width="5"/>'
    for i in range(arrows):
        a = -18 + i * 6
        g += f'<g transform="translate(-100 {28+jaw/2:.0f}) rotate({180+a})"><line x1="0" y1="0" x2="120" y2="0" stroke="{O}" stroke-width="7"/><line x1="0" y1="0" x2="120" y2="0" stroke="#E9E2D0" stroke-width="3"/><path d="M110 -10 L132 0 L110 10Z" fill="#C8202E"/></g>'
    g += '</g></g></g>'
    return g


def hand(t, thumb=1.0, glow=0.0):
    """Close-up of a right hand, palm facing the viewer, fingers up. Wrist at 0,0; about 520 tall."""
    c = EK_SKIN
    g = f'<path d="M-130 0 L-140 -220 Q-140 -300 0 -300 Q140 -300 130 -200 L120 0Z" fill="{c}" stroke="{O}" stroke-width="8"/>'
    for x, h in ((-100, 200), (-36, 240), (28, 230), (90, 180)):
        g += f'<rect x="{x-28}" y="{-300-h}" width="56" height="{h+40}" rx="28" fill="{c}" stroke="{O}" stroke-width="8"/>'
    if glow > 0:
        g += f'<circle cx="-190" cy="-230" r="{120+40*glow:.0f}" fill="url(#aglow)" opacity="{glow:.2f}"/>'
    if thumb > 0:
        g += (f'<g opacity="{thumb:.2f}"><path d="M-130 -120 Q-220 -170 -230 -260 Q-236 -310 -196 -310 Q-170 -300 -160 -250 Q-150 -200 -120 -190Z" '
              f'fill="{c}" stroke="{O}" stroke-width="8"/></g>')
    g += f'<rect x="-150" y="-4" width="280" height="40" rx="14" fill="{EK_CLOTH}" stroke="{O}" stroke-width="6"/>'
    return g


def target(x, y, s, hit=0):
    """Archery target board on a post. Post foot at x,y."""
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-14" y="-420" width="28" height="420" fill="#6A4A2E" stroke="{O}" stroke-width="5"/>'
    for r, c in ((130, '#F4F1EA'), (100, '#C8202E'), (68, '#F4F1EA'), (36, '#C8202E')):
        g += f'<circle cx="0" cy="-460" r="{r}" fill="{c}" stroke="{O}" stroke-width="5"/>'
    for i in range(hit):
        g += f'<g transform="translate({-8+i*10} {-466+i*6}) rotate({200-i*6})"><line x1="0" y1="0" x2="110" y2="0" stroke="{O}" stroke-width="8"/><line x1="0" y1="0" x2="110" y2="0" stroke="#E9E2D0" stroke-width="4"/></g>'
    return g + '</g>'


def flying_arrow(x0, y0, x1, y1, u, drop=0.0):
    """Arrow travelling from (x0,y0) to (x1,y1) as u goes 0..1; drop bends the path down."""
    if u <= 0 or u >= 1: return ''
    x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + drop * 4 * u * u * 300
    dy = (y1 - y0) + drop * 8 * u * 300
    a = math.degrees(math.atan2(dy, x1 - x0))
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.1f})"><line x1="-120" y1="0" x2="0" y2="0" stroke="{O}" stroke-width="10" stroke-linecap="round"/>'
            f'<line x1="-120" y1="0" x2="0" y2="0" stroke="#E9E2D0" stroke-width="5"/><path d="M0 -12 L30 0 L0 12Z" fill="#B8C0C8" stroke="{O}" stroke-width="3"/>'
            f'<path d="M-120 0 l-20 -14 M-120 0 l-20 14" stroke="#C8202E" stroke-width="6"/></g>')


def woods(t, gid, cols=DAY):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1160 Q300 1090 600 1140 T1080 1110 V1920 H0Z" fill="{GROUND}"/>')
    for x, sc in ((60, 1.05), (1010, 1.15), (300, 0.7), (790, 0.75)):
        s.append(tree(x, 1190, sc, t, '#3E6A4A'))
    s.append(f'<path d="M0 1700 Q540 1660 1080 1700 V1920 H0Z" fill="#3A4A2E"/>')
    return ''.join(s)


def ground_bg(t, gid):
    """Training ground at Hastinapura."""
    s = [sky(*DAY, gid)]
    s.append(f'<path d="M0 1160 Q540 1120 1080 1160 V1920 H0Z" fill="#B8A070"/>')
    for x in (120, 960):
        s.append(f'<rect x="{x-24}" y="760" width="48" height="420" fill="#E8D2B0" stroke="{O}" stroke-width="5"/><path d="M{x-60} 760 L{x} 690 L{x+60} 760Z" fill="#C8362E" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M80 1160 L1000 1160" stroke="#8A6A4A" stroke-width="10"/>')
    return ''.join(s)


def leaves(t, seed=1, n=6):
    out = ''
    for i in range(n):
        u = ((t * 0.18 + i / n + seed * 0.13) % 1)
        x = (i * 197 + seed * 61) % 1000 + 40 + 40 * math.sin(t * 2 + i)
        out += f'<ellipse cx="{x:.0f}" cy="{300+1200*u:.0f}" rx="16" ry="8" fill="#7AA05A" stroke="{O}" stroke-width="3" transform="rotate({t*90+i*40:.0f} {x:.0f} {300+1200*u:.0f})" opacity=".8"/>'
    return out


# ---------------- scenes ----------------
def scene_hook(t):
    a = SC['hook']['start']
    ta = when('अँगूठा', 'hook')
    s = [woods(t, 'g_hk', SKY)]
    s.append(put(220, 1640, 0.78, drona(t, 'raise')))
    s.append(put(860, 1640, 0.78, ekalavya(t, 'pray', bow=False)))
    k = popscale(t, a + 0.6)
    pul = 1 + 0.04 * math.sin(t * 6)
    s.append(f'<g transform="translate(560 1080) scale({0.62*k*pul:.3f})">{hand(t, 1.0, 0.6+0.4*math.sin(t*4))}</g>')
    s.append(leaves(t, 2))
    over = tag('गुरु दक्षिणा?', 540, 470, popscale(t, ta), 72, '#FFD54A')
    return S.frame('hook', t, CLAY + ''.join(s), over)


def scene_school(t):
    a = SC['school']['start']
    td, ta, tv, tb = when('द्रोणाचार्य', 'school'), when('अर्जुन', 'school'), when('वचन', 'school'), when('बराबर')
    s = [ground_bg(t, 'g_sc')]
    s.append(target(880, 1330, 0.75, hit=min(4, int(max(0, t - a) / 2.2))))
    for i, x in enumerate((120, 330)):
        s.append(put(x, 1560 + 20 * i, 0.62, pandava(t, i + 3 if i else 0)))
    ar_hl = clamp((t - ta) / 0.5)
    if ar_hl > 0:
        s.append(f'<ellipse cx="540" cy="1250" rx="{200*ar_hl:.0f}" ry="{380*ar_hl:.0f}" fill="url(#halo)" opacity="{ar_hl:.2f}"/>')
    s.append(put(540, 1640, 0.72, arjuna(t, aim=1.0, ang=-8)))
    s.append(put(220 if t < tv else 300, 1700, 0.8, drona(t, 'raise' if t > tv else 'stand', look=4)))
    period = 2.2
    u = ((t - a) % period) / 0.7
    s.append(flying_arrow(640, 1270, 870, 990, u))
    over = source_card('महाभारत, आदि पर्व', popscale(t, a + 0.2) * (1 - clamp((t - td + 0.3) / 0.3)), 470)
    over += tag('गुरु द्रोणाचार्य', 540, 470, 0 if t > ta - 0.3 else popscale(t, td) * (t > td), 58)
    over += tag('अर्जुन', 540, 470, popscale(t, ta) * (1 - clamp((t - tb + 0.3) / 0.3)), 64, '#FFD54A')
    over += tag('कोई धनुर्धर तुम्हारे बराबर नहीं', 540, 470, popscale(t, tb), 52, '#FFD54A')
    return S.frame('school', t, ''.join(s), over)


def scene_refuse(t):
    a = SC['refuse']['start']
    th, tn = when('हिरण्यधनु'), when('होने के कारण', 'refuse')
    s = [ground_bg(t, 'g_rf')]
    w = ease(clamp((t - a) / 2.5))
    ex = 1200 - 460 * w
    s.append(put(300, 1680, 0.82, drona(t, 'raise' if t > tn else 'stand', look=5)))
    s.append(put(ex, 1680 - 10 * abs(math.sin(t * 6)) * (1 - w), 0.82, ekalavya(t, 'pray' if w >= 1 else 'stand', look=-5)))
    if t > tn:
        k = ease(clamp((t - tn) / 0.6))
        sh = 10 * math.sin(t * 10) * (1 - clamp((t - tn - 1.2) / 0.5))
        s.append(f'<g transform="translate({540+sh:.0f} 980)" opacity="{k:.2f}"><circle r="56" fill="#C8202E" stroke="{O}" stroke-width="6"/><path d="M-30 -30 L30 30 M30 -30 L-30 30" stroke="#FFF" stroke-width="14" stroke-linecap="round"/></g>')
    over = tag('एकलव्य', 540, 470, popscale(t, when('एकलव्य', 'refuse')) * (1 - clamp((t - th + 0.6) / 0.3)), 66, '#FFD54A')
    over += tag('निषादराज हिरण्यधनु का पुत्र', 540, 470, popscale(t, th - 0.3) * (1 - clamp((t - tn + 0.3) / 0.3)), 52)
    over += tag('शिष्य नहीं बनाया', 540, 470, popscale(t, tn), 60, '#FFB0A0')
    return S.frame('refuse', t, ''.join(s), over)


def scene_clay(t):
    a = SC['clay']['start']
    tv, tm, tn = when('वन', 'clay'), when('मिट्टी'), when('निपुण')
    s = [woods(t, 'g_cl')]
    if t < tv + 0.6:
        bow_k = ease(clamp((t - a - 0.3) / 0.8)) * (1 - ease(clamp((t - tv) / 0.6)))
        s.append(put(320, 1680, 0.8, drona(t, 'stand')))
        s.append(f'<g transform="translate(660 1680) rotate({-40*bow_k:.1f}) scale(0.8)">{ekalavya(t, "pray", bow=False)}</g>')
    else:
        rise = ease(clamp((t - tm) / 1.6))
        if rise > 0: s.append(put(250, 1700, 0.8, clay_drona(t, rise)))
        if t < tm + 1.6:
            s.append(put(560, 1700, 0.8, ekalavya(t, 'pray', bow=False)))
            for i in range(5):
                u = ((t * 1.2 + i / 5) % 1)
                s.append(f'<circle cx="{380+60*math.sin(i*2+t):.0f}" cy="{1640-120*u:.0f}" r="{12-6*u:.1f}" fill="#8A5A3A" opacity="{1-u:.2f}"/>')
        else:
            s.append(target(900, 1300, 0.7, hit=min(5, int((t - tm - 1.6) / 1.3))))
            s.append(put(560, 1700, 0.8, ekalavya(t, aim=1.0, ang=-12)))
            u = ((t - tm - 1.6) % 1.3) / 0.5
            s.append(flying_arrow(650, 1300, 890, 1000, u))
    if t > tn: s.append(sparkles(t, seed=9, n=10, area=(380, 900, 760, 1300)))
    s.append(leaves(t, 3))
    over = tag('वन में', 540, 470, popscale(t, tv) * (1 - clamp((t - tm + 0.3) / 0.3)), 60)
    over += tag('मिट्टी की मूर्ति, वही गुरु', 540, 470, popscale(t, tm) * (1 - clamp((t - tn + 0.3) / 0.3)), 56)
    over += tag('बहुत निपुण', 540, 470, popscale(t, tn), 64, '#FFD54A')
    return S.frame('clay', t, CLAY + ''.join(s), over)


def scene_dog(t):
    a = SC['dog']['start']
    tk, tb, ts = when('कुत्ता', 'dog'), when('भौंकने'), when('सात बाण')
    s = [woods(t, 'g_dg')]
    walk = ease(clamp((t - a) / 3.0))
    for i in range(3):
        s.append(put(-80 + 260 * walk + i * 120, 1600 + i * 20, 0.5, pandava(t, i)))
    run = ease(clamp((t - tk) / 2.0))
    dx = 260 + 360 * run
    bark = (0.5 + 0.5 * math.sin(t * 18)) if tb < t < ts + 0.2 else (0.3 if t >= ts + 0.2 else 0)
    narr = 0 if t < ts + 0.3 else min(7, int((t - ts - 0.3) / 0.12) + 1)
    if t > tk - 0.5:
        s.append(put(dx, 1720, 0.9, dog(t, bark, narr, run=1.0 if 0 < run < 1 else 0, flip=-1)))
    if tb < t < ts + 0.2:
        for i in range(3):
            r = 30 + 40 * ((t * 3 + i / 3) % 1)
            s.append(f'<path d="M{dx+150} {1500-r} q{r/2:.0f} {r:.0f} 0 {2*r:.0f}" fill="none" stroke="#FFF" stroke-width="6" opacity=".7" transform="translate({r:.0f} 0)"/>')
    s.append(put(930, 1700, 0.8, ekalavya(t, aim=1.0 if t > tb else 0, ang=176, bow=True)))
    if t > ts:
        for i in range(7):
            u = (t - ts - i * 0.12) / 0.3
            s.append(flying_arrow(880, 1290, dx + 150, 1490, u))
    over = tag('शिकार', 540, 470, popscale(t, when('शिकार')) * (1 - clamp((t - tb + 0.3) / 0.3)), 60)
    over += tag('सात बाण', 540, 470, popscale(t, ts), 76, '#FFD54A')
    return S.frame('dog', t, ''.join(s), over)


def scene_meet(t):
    a = SC['meet']['start']
    tc, tf, td = when('चकित'), when('ढूँढ़ा'), when('द्रोणाचार्य', 'meet')
    s = [woods(t, 'g_mt')]
    if t < tf:
        run = ease(clamp((t - a) / 2.0))
        s.append(put(1000 - 500 * run, 1720, 0.7, dog(t, 0.3, 7, run=1.0 if run < 1 else 0)))
        for i in range(3):
            s.append(put(140 + i * 150, 1640 + i * 15, 0.62, pandava(t, i, pose='raise' if t > tc else 'stand')))
        if t > tc: s.append(sparkles(t, seed=4, n=8, area=(80, 900, 600, 1200)))
    else:
        for i in range(2):
            s.append(put(170 + i * 170, 1660 + i * 15, 0.66, pandava(t, i)))
        s.append(put(520, 1660, 0.68, arjuna(t, look=5)))
        s.append(put(860, 1680, 0.82, ekalavya(t, 'stand', look=-5)))
    over = tag('राजकुमार चकित', 540, 470, popscale(t, tc) * (1 - clamp((t - tf + 0.3) / 0.3)), 60)
    over += tag('मैं द्रोणाचार्य का शिष्य हूँ', 540, 470, popscale(t, td), 54, '#FFD54A')
    return S.frame('meet', t, ''.join(s), over)


def scene_arjuna(t):
    a = SC['arjuna']['start']
    tv, ts = when('वचन', 'arjuna'), when('श्रेष्ठ')
    s = [ground_bg(t, 'g_ar')]
    s.append(f'<rect x="0" y="0" width="1080" height="1920" fill="#2A1E30" opacity=".35"/>')
    s.append(put(330, 1680, 0.84, drona(t, 'stand', look=5)))
    s.append(put(770, 1680, 0.84, arjuna(t, 'raise' if t > ts else 'pray', bow=False, look=-5)))
    if t > ts:
        k = popscale(t, ts)
        s.append(f'<g transform="translate(560 1000) scale({k:.2f})"><circle r="70" fill="#FFF8E0" stroke="{O}" stroke-width="6"/><text y="34" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="100" fill="#3C2668">?</text></g>')
    over = tag('अर्जुन ने वचन याद दिलाया', 540, 470, popscale(t, tv) * (1 - clamp((t - ts + 0.3) / 0.3)), 54)
    over += tag('यह शिष्य मुझसे श्रेष्ठ कैसे?', 540, 470, popscale(t, ts), 54, '#FFD54A')
    return S.frame('arjuna', t, ''.join(s), over)


def scene_ask(t):
    a = SC['ask']['start']
    tp, tg, te, tt = when('प्रणाम', 'ask'), when('गुरु दक्षिणा'), when('ऐसा कुछ नहीं'), when('दाहिने')
    s = [woods(t, 'g_as')]
    walk = ease(clamp((t - a) / 2.5))
    s.append(put(-100 + 360 * walk, 1680, 0.8, drona(t, 'raise' if t > tg else 'stand', look=5)))
    s.append(put(-200 + 330 * walk, 1660, 0.66, arjuna(t)))
    bow = ease(clamp((t - tp) / 0.6)) * (1 - ease(clamp((t - tg) / 0.6)))
    s.append(f'<g transform="translate(820 1690) rotate({-70*bow:.1f} 0 -40) scale(0.82)">{ekalavya(t, "pray", bow=False, look=-5)}</g>')
    if t > tt:
        k = popscale(t, tt)
        s.append(f'<g transform="translate(560 1020) scale({0.42*k:.3f})">{hand(t, 1.0, 0.8)}</g>')
    over = tag('गुरु दक्षिणा', 540, 470, popscale(t, tg) * (1 - clamp((t - te + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('गुरु के लिए सब कुछ', 540, 470, popscale(t, te) * (1 - clamp((t - tt + 0.3) / 0.3)), 58)
    over += tag('दाहिने हाथ का अँगूठा', 540, 470, popscale(t, tt), 58, '#FFB0A0')
    return S.frame('ask', t, CLAY + ''.join(s), over)


def scene_give(t):
    a, b = SC['give']['start'], SC['give']['end']
    u = clamp((t - a - 1.2) / 2.5)
    s = [sky(*SKY, 'g_gv'), stars(t, 8, 40, 900)]
    s.append(f'<circle cx="540" cy="1000" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".55"/>')
    s.append(f'<g transform="translate(600 1420) scale(1.05)">{hand(t, 1 - ease(u), 0.4 + 0.6 * math.sin(math.pi * u))}</g>')
    for i in range(10):
        v = clamp(u * 1.4 - i * 0.04)
        if 0 < v < 1:
            x = 400 - 300 * v + 30 * math.sin(i * 1.7 + t * 3); y = 1170 - 500 * v + 40 * math.cos(i * 2.3)
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{12*(1-v)+4:.1f}" fill="#FFE08A" opacity="{1-v:.2f}"/>')
    over = tag('बिना संकोच, प्रसन्न मन से', 540, 470, popscale(t, a + 0.3), 56, '#FFD54A')
    return S.frame('give', t, ''.join(s), over)


def scene_after(t):
    a = SC['after']['start']
    tf, tc = when('फुर्ती', 'after'), when('चिंता')
    s = [woods(t, 'g_af')]
    if t < tc:
        s.append(target(880, 1320, 0.72))
        s.append(put(480, 1700, 0.82, ekalavya(t, aim=0.6, ang=-10)))
        u = ((t - a) % 2.0) / 0.9
        s.append(flying_arrow(570, 1290, 860, 1020, u, drop=0.9))
        tl = tag('पहले जैसी फुर्ती नहीं', 540, 470, popscale(t, tf), 56, '#FFB0A0')
    else:
        s = [ground_bg(t, 'g_af2')]
        s.append(target(880, 1330, 0.72, hit=3))
        s.append(put(300, 1700, 0.8, drona(t, 'stand', look=5)))
        s.append(put(600, 1680, 0.76, arjuna(t, aim=1.0, ang=-8)))
        u = ((t - tc) % 1.6) / 0.5
        s.append(flying_arrow(690, 1300, 870, 1000, u))
        tl = tag('अर्जुन को दिया वचन सच रहा', 540, 470, popscale(t, tc), 54, '#FFD54A')
    return S.frame('after', t, ''.join(s), tl)


def scene_end(t):
    a = SC['end']['start']
    ts = when('यह कथा', 'end')
    s = [woods(t, 'g_en', DUSK)]
    s.append(f'<circle cx="540" cy="1000" r="{340+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".45"/>')
    s.append(put(330, 1700, 0.82, clay_drona(t)))
    s.append(put(760, 1700, 0.82, ekalavya(t, 'pray', bow=False, look=-5)))
    s.append(leaves(t, 6, 5))
    over = tag('वचन न टूटे', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - ts + 0.3) / 0.3)), 64, '#FFD54A')
    over += source_card('महाभारत, आदि पर्व (संभव पर्व)', popscale(t, ts), 470)
    return S.frame('end', t, CLAY + ''.join(s), over)


SCENES = {'hook': scene_hook, 'school': scene_school, 'refuse': scene_refuse, 'clay': scene_clay, 'dog': scene_dog,
          'meet': scene_meet, 'arjuna': scene_arjuna, 'ask': scene_ask, 'give': scene_give, 'after': scene_after,
          'end': scene_end}
