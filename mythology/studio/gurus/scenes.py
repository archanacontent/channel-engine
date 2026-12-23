import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dt = _load('dtscenes', '/home/claude/datta/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_dh = _load('dhscenes', '/home/claude/dhanush/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_sr = _load('srscenes', '/home/claude/shivaratri/scenes.py')
_vn = _load('vnscenes', '/home/claude/vinayaka/scenes.py')
_mk = _load('mkscenes', '/home/claude/meenakshi/scenes.py')
datta, ashram_bg, mountain_bg = _dt.datta, _dt.ashram_bg, _dt.mountain_bg
tree, rishi = _pr.tree, _pr.rishi
ascetic = _hn.ascetic
yadu_king = lambda t, **kw: _dh.king(t, 1, **kw)
chandra, snake = _sk.chandra, _sk.snake
hunter = _sr.hunter
globe = _vn.globe
soldier = _mk.soldier

S = Story('/home/claude/gurus/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml): a teaching from an avadhuta; the previous video (Annapurna) used devi
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
NIGHT = ('#0E1420', '#1E2A3A', '#3E5A5A')


# ---------------- characters and props (reusable) ----------------
def avadhuta(t, pose='namaste', look=0, glow=0.0):
    """The young avadhuta brahmana of Bhagavata 11.7: saffron robe, staff, calm. Feet at 0,0."""
    return ascetic(t, pose=pose, look=look, glow=glow)


def pingala(t, **kw):
    """Pingala of Videha: deep pink saree with a gold border."""
    return woman(t, '#E0B088', '#C8407A', '#F2C230', **kw)


def kanya(t, **kw):
    """The young girl who husks paddy: green saree, plain."""
    return woman(t, '#D9A877', '#4E9A5A', '#E2A93B', **kw)


def pigeon(x, y, s, t, flap=0.0, flip=1, seed=0, col='#9AA4B8'):
    """Side-view grey pigeon, feet at 0,0, facing right (flip=-1 faces left). flap 0..1 opens the wing."""
    bob = 4 * math.sin(t * 7 + seed)
    wa = -50 * flap * (0.5 + 0.5 * math.sin(t * 22 + seed))
    g = f'<g transform="translate({x:.0f},{y+bob:.0f}) scale({s*flip:.2f},{s:.2f})">'
    g += f'<path d="M-6 -10 L-10 0 M10 -10 L12 0" stroke="#D9363E" stroke-width="5" stroke-linecap="round"/>'
    g += f'<path d="M-70 -50 L-120 -70 L-110 -40Z" fill="#6A7488" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="-10" cy="-50" rx="70" ry="42" fill="{col}" stroke="{O}" stroke-width="5"/>'
    g += f'<g transform="rotate({wa:.0f} -10 -60)"><path d="M-30 -66 Q-10 -110 50 -80 Q20 -50 -40 -40Z" fill="#7A8498" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-20 -60 l40 -6 M-14 -50 l40 -6" stroke="#3E4658" stroke-width="3"/></g>'
    g += f'<circle cx="52" cy="-92" r="28" fill="{col}" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M40 -72 Q56 -60 70 -74" fill="#6FB89A" opacity=".8"/>'
    g += f'<circle cx="60" cy="-98" r="5" fill="{O}"/><path d="M78 -94 L96 -88 L78 -84Z" fill="#E8A040" stroke="{O}" stroke-width="2"/>'
    return g + '</g>'


def chick(x, y, s, t, seed=0):
    """A small pigeon chick with an open beak."""
    bob = 5 * abs(math.sin(t * 6 + seed))
    return (f'<g transform="translate({x:.0f},{y-bob:.0f}) scale({s:.2f})"><ellipse cx="0" cy="-30" rx="36" ry="30" fill="#C8CED8" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="18" cy="-62" r="20" fill="#C8CED8" stroke="{O}" stroke-width="4"/><circle cx="24" cy="-66" r="4" fill="{O}"/>'
            f'<path d="M36 -64 L52 -58 L36 -54Z" fill="#F2C230" stroke="{O}" stroke-width="2"/></g>')


def net(x, y, w, h, k=1.0, t=0.0):
    """A hunter's net dropped over the ground, k 0..1 drops it from above."""
    if k <= 0: return ''
    dy = -(1 - ease(k)) * 500
    g = f'<g transform="translate({x:.0f},{y+dy:.0f})" opacity="{min(1,k*2):.2f}">'
    for i in range(9):
        xx = -w / 2 + i * w / 8
        g += f'<path d="M{xx:.0f} {-h} Q{xx+8*math.sin(t*3+i):.0f} {-h/2} {xx:.0f} 0" stroke="#C8A060" stroke-width="5" fill="none"/>'
    for j in range(6):
        yy = -h + j * h / 5
        g += f'<path d="M{-w/2:.0f} {yy:.0f} Q0 {yy+14:.0f} {w/2:.0f} {yy:.0f}" stroke="#C8A060" stroke-width="5" fill="none"/>'
    return g + '</g>'


def python(x, y, s, t, k=1.0, open_mouth=0.0):
    """A thick brown python lying coiled, head resting, breathing slowly. Ground at y."""
    if k <= 0: return ''
    br = 1 + 0.03 * math.sin(t * 1.6)
    g = f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f},{s*br:.3f})">'
    body = 'M-260 -40 Q-300 -140 -160 -150 Q20 -160 120 -110 Q220 -60 120 -30 Q-20 0 -180 -20 Q-240 -30 -200 -70 Q-120 -110 40 -90'
    g += f'<path d="{body}" fill="none" stroke="{O}" stroke-width="78" stroke-linecap="round"/><path d="{body}" fill="none" stroke="#8A6A3A" stroke-width="66" stroke-linecap="round"/>'
    g += f'<path d="{body}" fill="none" stroke="#C8A060" stroke-width="16" stroke-dasharray="30 34" stroke-linecap="round"/>'
    m = 18 * open_mouth
    g += f'<ellipse cx="230" cy="-44" rx="74" ry="40" fill="#8A6A3A" stroke="{O}" stroke-width="6" transform="rotate(10 230 -44)"/>'
    g += f'<path d="M260 {-30-m:.0f} L304 {-34-m:.0f} M260 {-22+m:.0f} L304 -20" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="250" cy="-62" r="9" fill="#F2E2B0" stroke="{O}" stroke-width="3"/><circle cx="253" cy="-62" r="4" fill="{O}"/>'
    return g + '</g>'


def flower(x, y, s, t, col='#F28AB0', seed=0):
    sw = 4 * math.sin(t * 1.5 + seed)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate({sw:.1f})">'
    g += f'<path d="M0 0 Q-10 -80 0 -160" stroke="#3E7A3A" stroke-width="10" fill="none"/>'
    g += f'<path d="M0 -60 Q-50 -90 -60 -50 Q-30 -40 0 -60Z" fill="#5A9A4A" stroke="{O}" stroke-width="3"/>'
    for a in range(0, 360, 60):
        g += f'<ellipse cx="0" cy="-196" rx="22" ry="38" fill="{col}" stroke="{O}" stroke-width="4" transform="rotate({a} 0 -160)"/>'
    g += f'<circle cx="0" cy="-160" r="20" fill="#F2C230" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def bee(x, y, s, t, seed=0):
    """A honeybee with buzzing wings."""
    wf = 0.6 + 0.4 * abs(math.sin(t * 40 + seed))
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<ellipse cx="-8" cy="-30" rx="22" ry="{30*wf:.0f}" fill="#E8F4FF" stroke="{O}" stroke-width="3" opacity=".85"/>'
    g += f'<ellipse cx="14" cy="-30" rx="18" ry="{26*wf:.0f}" fill="#E8F4FF" stroke="{O}" stroke-width="3" opacity=".85"/>'
    g += f'<ellipse cx="0" cy="0" rx="40" ry="26" fill="#F2C230" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-12 -24 V24 M8 -25 V25" stroke="{O}" stroke-width="9"/>'
    g += f'<circle cx="40" cy="-4" r="16" fill="{O}"/><circle cx="46" cy="-8" r="4" fill="#FFF"/>'
    g += f'<path d="M-40 0 L-56 0" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def hive(x, y, s, t, k=1.0, drip=True):
    """A honeycomb hanging from a branch, honey dripping."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<path d="M-200 -10 L200 -10" stroke="#6A4A2E" stroke-width="24" stroke-linecap="round"/>'
    g += f'<path d="M-110 0 Q-130 160 0 230 Q130 160 110 0Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
    for r_ in range(4):
        for c in range(-2, 3):
            cx = c * 44 + (22 if r_ % 2 else 0); cy = 40 + r_ * 40
            if abs(cx) < 100 - r_ * 14:
                g += f'<path d="M{cx-20} {cy} l10 -17 h20 l10 17 l-10 17 h-20Z" fill="#F2C230" stroke="#B8802A" stroke-width="3"/>'
    if drip:
        d = (t * 0.8) % 1
        g += f'<ellipse cx="10" cy="{236+120*d:.0f}" rx="10" ry="14" fill="#E8A030" opacity="{1-d:.2f}"/>'
    return g + '</g>'


def honey_pot(x, y, s, k=1.0):
    if k <= 0: return ''
    return (f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-60 0 Q-90 -80 -50 -120 H50 Q90 -80 60 0Z" fill="#B8602A" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-56" y="-140" width="112" height="24" rx="8" fill="#8A4A1A" stroke="{O}" stroke-width="4"/><path d="M-40 -116 Q0 -100 40 -116" stroke="#F2C230" stroke-width="10" fill="none"/></g>')


def web(x, y, r, k=1.0, t=0.0):
    """A spider web drawn outward, k 0..1 (negative k is not drawn). k going back to 0 withdraws it."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f},{y:.0f})">'
    n = 10
    for i in range(n):
        a = i * 2 * math.pi / n
        g += f'<line x1="0" y1="0" x2="{r*k*math.cos(a):.0f}" y2="{r*k*math.sin(a):.0f}" stroke="#E8EEF4" stroke-width="3" opacity=".85"/>'
    rings = int(6 * k)
    for j in range(1, rings + 1):
        rr = r * j / 6
        pts = ' '.join(f'{rr*math.cos(i*2*math.pi/n):.0f},{rr*math.sin(i*2*math.pi/n):.0f}' for i in range(n))
        g += f'<polygon points="{pts}" fill="none" stroke="#E8EEF4" stroke-width="2.5" opacity=".8"/>'
    return g + '</g>'


def spider(x, y, s, t):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    for sd in (-1, 1):
        for i in range(4):
            a = (-50 + i * 30) * math.pi / 180; w = 6 * math.sin(t * 8 + i)
            g += f'<path d="M0 0 Q{sd*60*math.cos(a):.0f} {-40+60*math.sin(a)+w:.0f} {sd*96*math.cos(a):.0f} {20+80*math.sin(a):.0f}" stroke="{O}" stroke-width="7" fill="none"/>'
    g += f'<ellipse cx="0" cy="20" rx="34" ry="40" fill="#3A2A3A" stroke="{O}" stroke-width="4"/><circle cx="0" cy="-26" r="22" fill="#3A2A3A" stroke="{O}" stroke-width="4"/>'
    g += f'<circle cx="-8" cy="-30" r="5" fill="#FFF"/><circle cx="8" cy="-30" r="5" fill="#FFF"/>'
    return g + '</g>'


def okhli(x, y, s, t, pound=1.0):
    """Mortar and a long pestle that rises and falls with pound 0..1."""
    lift = 140 * pound * abs(math.sin(t * 3.2))
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-80 0 L-60 -150 H60 L80 0Z" fill="#8A6A4A" stroke="{O}" stroke-width="6"/>'
            f'<ellipse cx="0" cy="-150" rx="66" ry="16" fill="#E8D8A0" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-14" y="{-560-lift:.0f}" width="28" height="430" rx="12" fill="#B8864A" stroke="{O}" stroke-width="5"/></g>')


def bangle_arm(x, y, s, t, n=8, shake=1.0, k_drop=0.0):
    """A forearm with bangles; n bangles remain. Bangles jingle when shake > 0."""
    j = 6 * shake * math.sin(t * 18)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate({j:.1f})">'
    g += f'<path d="M-260 30 Q-40 -10 160 0" stroke="{O}" stroke-width="86" stroke-linecap="round" fill="none"/><path d="M-260 30 Q-40 -10 160 0" stroke="#D9A877" stroke-width="74" stroke-linecap="round" fill="none"/>'
    g += f'<circle cx="190" cy="0" r="52" fill="#D9A877" stroke="{O}" stroke-width="6"/>'
    cols = ['#D9363E', '#F2C230', '#2E7DBA', '#4E9A5A']
    for i in range(n):
        bx = 100 - i * 26
        g += f'<ellipse cx="{bx}" cy="2" rx="12" ry="50" fill="none" stroke="{O}" stroke-width="16"/><ellipse cx="{bx}" cy="2" rx="12" ry="50" fill="none" stroke="{cols[i%4]}" stroke-width="9"/>'
    return g + '</g>'


def falling_bits(x, y, t, t0, n=6, seed=2):
    """Broken bangle pieces falling from x,y after t0."""
    if t < t0: return ''
    r = random.Random(seed); g = ''
    u = t - t0
    for i in range(n):
        dx = r.uniform(-80, 80) + r.uniform(-40, 40) * u; dy = 600 * u * u + 40 * u
        if dy > 500: continue
        g += f'<path d="M{x+dx:.0f} {y+dy:.0f} a30 30 0 0 1 40 0" stroke="{["#D9363E","#F2C230","#2E7DBA"][i%3]}" stroke-width="9" fill="none" transform="rotate({u*300+i*40:.0f} {x+dx:.0f} {y+dy:.0f})"/>'
    return g


def arrow_maker(t, look=0):
    """A craftsman seated on the ground, eyes fixed on an arrow shaft he is straightening. Feet at 0,0."""
    g = asura(t, '#C98F62', '#5A6A8A', 'pray', headwear='turban', seed=4, look=look)
    g += f'<g transform="rotate({-8+3*math.sin(t*2):.1f} 0 -505)"><rect x="-260" y="-512" width="520" height="12" rx="5" fill="#C8A060" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M260 -506 l40 -14 l0 28Z" fill="#8E99A8" stroke="{O}" stroke-width="3"/><path d="M-260 -506 l-30 -18 m30 18 l-30 18" stroke="#D9363E" stroke-width="6"/></g>'
    return g


def doorway(x, y, s, lit=1.0):
    """A house front with an open door and a lamp."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><rect x="-260" y="-560" width="520" height="560" fill="#C89A6A" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-300 -540 L0 -720 L300 -540Z" fill="#8A4A2A" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-110" y="-400" width="220" height="400" fill="#3A2A2A" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-110" y="-400" width="220" height="400" fill="#FFD27A" opacity="{0.35*lit:.2f}"/></g>')


def night_bg(t, gid, moon_k=1.0):
    s = [sky(*NIGHT, gid), stars(t, 4, 80, 900)]
    if moon_k > 0: s.append(f'<g opacity="{moon_k:.2f}">{moon(860, 330, 70)}</g>')
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="#2E3A2E"/>')
    return ''.join(s)


def palace_court(t, gid):
    s = [sky(*SKY, gid)]
    s.append(f'<rect x="0" y="1200" width="1080" height="720" fill="#8A7A5A"/>')
    for x in (120, 960):
        s.append(f'<rect x="{x-40}" y="560" width="80" height="660" fill="#E8D8B0" stroke="{O}" stroke-width="5"/><rect x="{x-60}" y="530" width="120" height="40" fill="#C8A060" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M60 560 Q540 380 1020 560" stroke="#C8A060" stroke-width="30" fill="none"/>')
    return ''.join(s)


def guru_count(n, k, x=880, y=560):
    """A round card showing how many gurus have been shown so far."""
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="86" fill="#3C2668" stroke="#FFD54A" stroke-width="6"/>'
            f'<text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#FFD54A">{n}</text>'
            f'<text y="64" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="24" fill="#FFE7B0">गुरु</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tp, tb, tc = when('कबूतर', 'hook'), when('मधुमक्खी', 'hook'), when('चौबीस गुरु', 'hook')
    s = [ashram_bg(t, 'g_hk')]
    s.append(f'<circle cx="540" cy="1300" r="{360+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1860, 0.85, avadhuta(t, 'namaste', glow=0.4)))
    kp = ease(clamp((t - tp) / 0.6))
    if kp > 0: s.append(pigeon(200 + 40 * (1 - kp), 1200 - 300 * (1 - kp), 1.1, t, flap=1 - kp * 0.8))
    kb = ease(clamp((t - tb) / 0.6))
    if kb > 0: s.append(bee(860 + 40 * math.sin(t * 3), 1150 + 30 * math.cos(t * 4), 1.6 * kb, t))
    over = tag('कबूतर गुरु?', 280, 330, popscale(t, tp + 0.2) * (1 - clamp((t - tc + 0.2) / 0.3)), 52)
    if t > tb: over += tag('मधुमक्खी गुरु?', 760, 470, popscale(t, tb + 0.2) * (1 - clamp((t - tc + 0.2) / 0.3)), 52, '#FFD54A')
    if t > tc: over += tag('24 गुरु', 540, 360, popscale(t, tc), 72, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_yadu(t):
    a, b = SC['yadu']['start'], SC['yadu']['end']
    ty, ta, tl = when('यदु', 'yadu'), when('अवधूत', 'yadu'), when('लोभ')
    s = [mountain_bg(t, 'g_yd')]
    u = ease(clamp((t - a) / 2.5))
    s.append(put(-100 + 360 * u, 1840, 0.8, yadu_king(t, pose='stand' if t < tl else 'raise', look=5)))
    if t > ta - 0.4:
        k = ease(clamp((t - ta + 0.4) / 0.6))
        s.append(f'<g opacity="{k:.2f}">{put(760, 1840, 0.8, avadhuta(t, "namaste", look=-4, glow=0.3))}</g>')
    over = source_card('भागवत पुराण, स्कंध 11, अध्याय 7', popscale(t, a + 0.3), y=300) if t < ta else ''
    if t > ta and t < tl: over += tag('राजा यदु', 260, 560, popscale(t, ta), 48) + tag('युवा अवधूत', 760, 700, popscale(t, ta + 0.3), 48)
    if t > tl:
        over += tag('लोभ और काम की आग', 540, 320, popscale(t, tl), 50, '#FF8A6A')
        k = clamp((t - tl) / 0.8)
        for i in range(5):
            xx = 120 + i * 210; h = (80 + 40 * abs(math.sin(t * 6 + i))) * k
            over += f'<path d="M{xx-30} 1300 Q{xx-20} {1300-h*0.6:.0f} {xx} {1300-h:.0f} Q{xx+20} {1300-h*0.6:.0f} {xx+30} 1300Z" fill="#FF8A3D" opacity=".55"/>'
    return S.frame('yadu', t, ''.join(s), over)


def scene_reply(t):
    a, b = SC['reply']['start'], SC['reply']['end']
    tc, tp = when('चौबीस गुरुओं'), when('दत्तात्रेय', 'reply')
    s = [ashram_bg(t, 'g_rp')]
    if t < tp - 0.3:
        s.append(put(540, 1860, 0.9, avadhuta(t, 'namaste', glow=0.4)))
        icons = [globe(0, 0, 50, t), chandra(0, 0, 44, t, mid='rp1'), pigeon(10, 40, 0.6, t), python(0, 30, 0.3, t),
                 bee(0, 0, 1.0, t), web(0, 0, 50, 1.0, t) + spider(0, 0, 0.5, t)]
        for i, ic in enumerate(icons):
            ang = -math.pi + (i + 0.5) * math.pi / len(icons)
            k = popscale(t, tc + 0.15 * i)
            if k <= 0: continue
            x = 540 + 330 * math.cos(ang); y = 1000 + 300 * math.sin(ang)
            s.append(f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="78" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>{ic}</g>')
        over = tag('24 गुरु', 540, 300, popscale(t, tc), 64, '#FFD54A')
        return S.frame('reply', t, ''.join(s), over)
    k = ease(clamp((t - tp + 0.3) / 0.7))
    s.append(f'<circle cx="540" cy="1250" r="{380*k:.0f}" fill="url(#halo)"/>')
    s.append(f'<g opacity="{k:.2f}">{put(540, 1860, 0.88, datta(t, "pray", glow=0.6))}</g>')
    over = source_card('परंपरा', popscale(t, tp - 0.3), y=300) + tag('दत्तात्रेय', 540, 480, popscale(t, tp), 60, '#FFD54A')
    return S.frame('reply', t, ''.join(s), over)


def scene_earth(t):
    a, b = SC['earth']['start'], SC['earth']['end']
    tpr, ts, td = when('पृथ्वी'), when('सताएँ'), when('धैर्य')
    s = [sky(*SKY, 'g_er'), stars(t, 2, 40, 700)]
    s.append(globe(540, 980, 320, t, spin=0.15))
    if t > ts:
        r = random.Random(3)
        for i in range(6):
            u = ((t - ts) * 0.9 + i / 6) % 1
            x0 = r.uniform(140, 940)
            s.append(f'<circle cx="{x0 + (540 - x0) * u * 0.3:.0f}" cy="{300 + 400 * u:.0f}" r="18" fill="#8A6A4A" stroke="{O}" stroke-width="4" opacity="{1-u:.2f}"/>')
    over = guru_count(1, popscale(t, tpr)) + tag('पृथ्वी', 540, 300, popscale(t, tpr), 60)
    if t > td: over += tag('धैर्य', 540, 1460, popscale(t, td), 66, '#FFD54A')
    return S.frame('earth', t, ''.join(s), over)


def scene_moon(t):
    a, b = SC['moon']['start'], SC['moon']['end']
    tv, tj, ta = when('वही'), when('जन्म', 'moon'), when('आत्मा')
    s = [night_bg(t, 'g_mn', moon_k=0)]
    ph = 0.5 + 0.5 * math.sin((t - a) * 1.4)
    s.append(chandra(540, 820, 170, t, phase=ph * 0.95, mid='mn1'))
    if t > tj:
        k = ease(clamp((t - tj) / 0.6))
        for i, (x, sc) in enumerate(((240, 0.45), (540, 0.6), (840, 0.55))):
            kk = ease(clamp((t - tj - 0.4 * i) / 0.5))
            if kk <= 0: continue
            if i == 0: inner = _pr.baby(0, -60, 1.6, 0, t)
            elif i == 1: inner = put(0, 0, 1, yadu_king(t, look=0))
            else: inner = put(0, 0, 1, rishi(t, 'stand'))
            s.append(f'<g opacity="{kk:.2f}">{put(x, 1700, sc, inner) if i else put(x, 1600, 1, inner)}</g>')
    if t > ta:
        s.append(f'<circle cx="540" cy="820" r="{230+10*math.sin(t*4):.0f}" fill="url(#halo)"/>')
    over = guru_count(6, popscale(t, a + 0.3)) + tag('चंद्रमा', 540, 300, popscale(t, a + 0.3), 56)
    if t > tv and t < tj: over += tag('चंद्रमा वही रहता है', 540, 440, popscale(t, tv), 48, '#FFD54A')
    if t > ta: over += tag('आत्मा नहीं बदलती', 540, 440, popscale(t, ta), 50, '#FFD54A')
    return S.frame('moon', t, ''.join(s), over)


def scene_pigeon(t):
    a, b = SC['pigeon']['start'], SC['pigeon']['end']
    tm, th, tma, tl = when('मोह', 'pigeon'), when('शिकारी'), when('माँ उनके'), when('सीख यह', 'pigeon')
    s = [ashram_bg(t, 'g_pg')]
    s.append(tree(170, 1400, 1.4, t))
    nk = clamp((t - th - 0.3) / 0.6)
    if t < tl:
        for i, x in enumerate((420, 520, 620)):
            s.append(chick(x, 1440, 1.2, t, seed=i))
        if t < tma:
            s.append(pigeon(300, 1440, 1.1, t, flap=0.0, seed=1))
            s.append(pigeon(760, 1440, 1.1, t, flap=0.0, flip=-1, seed=2, col='#B0B8C8'))
        else:
            u = ease(clamp((t - tma) / 0.6))
            s.append(pigeon(300 + 120 * u, 1440 - 200 * math.sin(u * math.pi), 1.1, t, flap=1 - u, seed=1))
            u2 = ease(clamp((t - tma - 2.2) / 0.6))
            s.append(pigeon(760 - 140 * u2, 1440 - 200 * math.sin(u2 * math.pi), 1.1, t, flap=1 - u2, flip=-1, seed=2, col='#B0B8C8'))
        if t > th:
            s.append(put(960, 1860, 0.62, hunter(t, 'stand', look=-5)))
            s.append(net(520, 1460, 520, 260, nk, t))
        over = guru_count(8, popscale(t, a + 0.3)) + tag('कबूतर', 540, 300, popscale(t, a + 0.3), 56)
        if t > tm and t < th: over += tag('मोह', 540, 440, popscale(t, tm), 56, '#FFD54A')
        if t > th: over += tag('शिकारी का जाल', 540, 440, popscale(t, th), 50, '#FF8A6A')
        return S.frame('pigeon', t, ''.join(s), over)
    s.append(net(520, 1460, 520, 260, 1.0, t))
    for i, x in enumerate((420, 520, 620)): s.append(chick(x, 1440, 1.2, t, seed=i))
    s.append(f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{0.25*clamp((t-tl)/0.6):.2f}"/>')
    over = tag('अधिक मोह, दुख', 540, 360, popscale(t, tl), 60, '#FFD54A')
    return S.frame('pigeon', t, ''.join(s), over)


def scene_python(t):
    a, b = SC['python']['start'], SC['python']['end']
    tsn = when('संतोष')
    s = [mountain_bg(t, 'g_py')]
    s.append(python(440, 1480, 1.4, t, open_mouth=0.0))
    # a fruit rolls to the python by itself
    u = ease(clamp((t - tsn + 0.8) / 1.2))
    if u > 0:
        s.append(f'<circle cx="{1100 - 220 * u:.0f}" cy="1440" r="34" fill="#E8913A" stroke="{O}" stroke-width="5" transform="rotate({u*-360:.0f} {1100-220*u:.0f} 1440)"/>')
    over = guru_count(9, popscale(t, a + 0.3)) + tag('अजगर', 540, 300, popscale(t, a + 0.3), 56)
    if t > tsn: over += tag('जो मिले, उसमें संतोष', 540, 440, popscale(t, tsn), 50, '#FFD54A')
    return S.frame('python', t, ''.join(s), over)


def scene_bee(t):
    a, b = SC['bee']['start'], SC['bee']['end']
    ts, th, tsg = when('शास्त्र'), when('शहद'), when('संग्रह')
    s = [ashram_bg(t, 'g_be')]
    if t < th - 0.3:
        fx = (200, 420, 640, 860)
        for i, x in enumerate(fx): s.append(flower(x, 1500, 1.1, t, ['#F28AB0', '#F2C230', '#B07AE0', '#F28A5A'][i], seed=i))
        seg = ((t - a) * 0.7) % len(fx); i0 = int(seg); u = seg - i0
        x0, x1 = fx[i0], fx[(i0 + 1) % len(fx)]
        bx = x0 + (x1 - x0) * ease(u); by = 1270 - 140 * math.sin(u * math.pi)
        s.append(bee(bx, by, 1.4, t))
        if t > ts:
            for i, x in enumerate((300, 540, 780)):
                k = popscale(t, ts + 0.2 * i)
                if k > 0: s.append(f'<g transform="translate({x},820) scale({k:.2f})"><rect x="-90" y="-60" width="180" height="120" rx="12" fill="#F4E4C1" stroke="#7A5232" stroke-width="5"/><path d="M-60 -20 h120 M-60 10 h120 M-60 40 h80" stroke="#7A5232" stroke-width="6"/></g>')
        over = guru_count(12, popscale(t, a + 0.3)) + tag('मधुमक्खी', 540, 300, popscale(t, a + 0.3), 56)
        if t > ts: over += tag('हर शास्त्र का सार', 540, 1040, popscale(t, ts), 50, '#FFD54A')
        return S.frame('bee', t, ''.join(s), over)
    s.append(tree(540, 1400, 1.8, t))
    taken = ease(clamp((t - th - 1.4) / 1.0))
    s.append(hive(540, 920, 1.3 * (1 - 0.4 * taken), t))
    for i in range(4): s.append(bee(540 + 220 * math.cos(t * 2 + i * 1.6), 1050 + 120 * math.sin(t * 3 + i), 0.9, t, seed=i))
    s.append(put(960 - 200 * ease(clamp((t - th) / 1.2)), 1860, 0.72, asura(t, '#B07A50', '#5A3A1A', 'raise', headwear='turban', seed=11, look=-5)))
    s.append(honey_pot(820, 1700, 1.0, taken))
    over = tag('जमा किया शहद', 540, 300, popscale(t, th - 0.3), 52) if t < tsg else tag('संग्रह मत करो', 540, 300, popscale(t, tsg), 58, '#FFD54A')
    return S.frame('bee', t, ''.join(s), over)


def scene_pingala(t):
    a, b = SC['pingala']['start'], SC['pingala']['end']
    tv, tc, tsl, td = when('वैराग्य'), when('चैन'), when('भागवत कहता'), when('सबसे बड़ा')
    s = [night_bg(t, 'g_pn')]
    s.append(doorway(540, 1500, 1.25, lit=1.0 if t < tc else 0.2))
    if t < tc:
        look = int(6 * math.sin(t * 1.5))
        s.append(put(540, 1840, 0.8, pingala(t, pose='stand', look=look, mouth='sad' if t > tv - 2 else 'smile')))
        if t < tv:
            for i in range(2):
                u = ((t - a) * 0.25 + i * 0.5) % 1
                s.append(f'<g opacity="{0.5:.2f}">{put(-150 + 1380 * u, 1880, 0.55, asura(t, "#5A4A5A", "#3A2A3A", "stand", headwear="turban", seed=i))}</g>')
        else:
            s.append(f'<circle cx="540" cy="1300" r="{300*clamp((t-tv)/1.0):.0f}" fill="url(#halo)"/>')
    else:
        s.append(f'<g transform="translate(820,1440) rotate(-90)">{put(0, 0, 0.62, pingala(t, pose="stand", mouth="smile"))}</g>')
        for i in range(3):
            u = ((t - tc) * 0.5 + i / 3) % 1
            s.append(f'<text x="{700+60*u:.0f}" y="{1500-200*u:.0f}" font-family="{FONT}" font-weight="700" font-size="{40+30*u:.0f}" fill="#FFE7B0" opacity="{1-u:.2f}">Z</text>')
    over = source_card('भागवत पुराण 11.8', popscale(t, a + 0.3), y=300) if t < tv else ''
    over += guru_count(17, popscale(t, a + 0.3))
    if t > tv and t < tc: over += tag('वैराग्य', 540, 340, popscale(t, tv), 60, '#FFD54A')
    if t > tc and t < tsl: over += tag('चैन की नींद', 540, 340, popscale(t, tc), 56)
    if t > tsl: over += tag('आशा ही सबसे बड़ा दुख', 540, 340, popscale(t, tsl), 50, '#FFD54A')
    return S.frame('pingala', t, ''.join(s), over)


def scene_bangles(t):
    a, b = SC['bangles']['start'], SC['bangles']['end']
    tch, tb, te, tl = when('चूड़ियाँ खनक'), when('तोड़ दीं'), when('एक ही'), when('अकेले')
    s = [ashram_bg(t, 'g_bg')]
    if t < tch:
        s.append(put(400, 1840, 0.8, kanya(t, pose='hold', look=4)))
        s.append(okhli(600, 1840, 0.8, t))
        over = guru_count(20, popscale(t, a + 0.3)) + tag('कन्या', 540, 300, popscale(t, a + 0.3), 56)
        return S.frame('bangles', t, ''.join(s), over)
    n = 8
    if t > tb: n = max(1, 8 - int((t - tb) / 0.35))
    shake = 1.0 if t < tb + 3 else 0.0
    s.append(f'<circle cx="540" cy="1120" r="380" fill="url(#halo)" opacity=".6"/>')
    s.append(bangle_arm(520, 1120, 1.4, t, n=n, shake=shake))
    if t > tb:
        for j in range(7):
            t0 = tb + 0.35 * (j + 1)
            if t0 < t < t0 + 1.2: s.append(falling_bits(560 - j * 36, 1140, t, t0, n=3, seed=j))
    if shake > 0 and t < tb:
        for i in range(3):
            u = ((t - tch) * 1.5 + i / 3) % 1
            s.append(f'<text x="{620+80*i}" y="{960-120*u:.0f}" font-family="{FONT}" font-weight="700" font-size="54" fill="#FFE7B0" opacity="{1-u:.2f}">♪</text>')
    over = tag('खन खन', 540, 320, popscale(t, tch), 56) if t < tb else ''
    if t > te and t < tl: over += tag('हर हाथ में एक', 540, 320, popscale(t, te), 54, '#FFD54A')
    if t > tl: over += tag('अकेले, शांत मन', 540, 320, popscale(t, tl), 56, '#FFD54A')
    return S.frame('bangles', t, ''.join(s), over)


def scene_arrow(t):
    a, b = SC['arrow']['start'], SC['arrow']['end']
    tr = when('राजा की सवारी')
    s = [palace_court(t, 'g_ar')]
    if t > tr - 0.6:
        u = clamp((t - tr + 0.6) / 4.5)
        x0 = 1300 - 1700 * u
        s.append(put(x0, 1520, 0.45, yadu_king(t, look=-4)))
        for i in range(3):
            s.append(put(x0 + 170 + i * 130, 1520 + 4 * abs(math.sin(t * 6 + i)), 0.42, soldier(t, i)))
        s.append(f'<path d="M{x0-50:.0f} 1110 Q{x0:.0f} 1050 {x0+50:.0f} 1110" stroke="#F2C230" stroke-width="12" fill="none"/>' if 0 < x0 < 1080 else '')
    s.append(put(300, 1840, 0.82, arrow_maker(t, look=3)))
    over = guru_count(21, popscale(t, a + 0.3)) + tag('एकाग्रता', 540, 300, popscale(t, a + 0.6), 56, '#FFD54A')
    return S.frame('arrow', t, ''.join(s), over)


def scene_spider(t):
    a, b = SC['spider']['start'], SC['spider']['end']
    tsm, tbh = when('समेट', 'spider'), when('भगवान')
    s = [night_bg(t, 'g_sp', moon_k=0.6)]
    s.append(f'<path d="M60 600 L60 1500 M1020 600 L1020 1500" stroke="#6A4A2E" stroke-width="30"/>')
    if t < tbh:
        k = ease(clamp((t - a) / 2.2)) if t < tsm else 1 - ease(clamp((t - tsm - 0.3) / 1.5))
        s.append(web(540, 1000, 430, k, t))
        s.append(spider(540, 1000 + 20 * math.sin(t * 3), 1.3, t))
        over = guru_count(23, popscale(t, a + 0.3)) + tag('मकड़ी', 540, 300, popscale(t, a + 0.3), 56)
        if t > tsm: over += tag('जाल समेटती है', 540, 440, popscale(t, tsm), 50, '#FFD54A')
        return S.frame('spider', t, ''.join(s), over)
    k = 0.5 + 0.5 * math.sin((t - tbh) * 1.6 - math.pi / 2)
    s.append(f'<circle cx="540" cy="1000" r="{140+300*k:.0f}" fill="url(#halo)"/>')
    s.append(globe(540, 1000, 60 + 220 * k, t, spin=0.3))
    over = tag('भगवान: सृष्टि रचते, समेटते', 540, 300, popscale(t, tbh), 48, '#FFD54A')
    return S.frame('spider', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    tsh, tm = when('शरीर', 'answer'), when('आसक्ति')
    s = [ashram_bg(t, 'g_an')]
    s.append(f'<circle cx="540" cy="1250" r="{360+16*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(700, 1860, 0.85, avadhuta(t, 'namaste', look=-4, glow=0.4)))
    s.append(put(300, 1860, 0.8, yadu_king(t, pose='pray' if t > tm else 'stand', look=4)))
    if t > tm:
        s.append(sparkles(t, seed=6, n=16, area=(120, 960, 700, 1300)))
        for i in range(6):
            u = ((t - tm) * 0.6 + i / 6) % 1
            s.append(f'<path d="M{200+i*30} {1300-400*u:.0f} q10 -20 20 0" stroke="#FFE7B0" stroke-width="4" fill="none" opacity="{1-u:.2f}"/>')
    over = tag('शरीर भी गुरु', 540, 300, popscale(t, tsh), 56) if t < tm else tag('आसक्ति से मुक्त', 540, 300, popscale(t, tm), 58, '#FFD54A')
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'yadu': scene_yadu, 'reply': scene_reply, 'earth': scene_earth, 'moon': scene_moon,
          'pigeon': scene_pigeon, 'python': scene_python, 'bee': scene_bee, 'pingala': scene_pingala,
          'bangles': scene_bangles, 'arrow': scene_arrow, 'spider': scene_spider, 'answer': scene_answer}
