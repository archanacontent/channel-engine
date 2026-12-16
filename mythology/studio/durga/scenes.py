import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_ut = _load('utscenes', '/home/claude/utpanna/scenes.py')
_sk = _load('skscenes', '/home/claude/skanda/scenes.py')
brahma, indra, vishnu = _pr.brahma, _pr.indra, _pr.vishnu
yama, bull, deva = _mk.yama, _mk.bull, _mk.deva
trishul, chakra, sword = _ut.trishul, _ut.chakra, _ut.sword
shiva_at = _sk.shiva_at

S = Story('/home/claude/durga/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# devi palette (brand.yaml)
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
NIGHT = ('#12060E', '#2A0E1E', '#4A1A2A')
SVARGA = ('#2A1A4A', '#6A3A7A', '#E8A07A')
SNOW = ('#2A2A4A', '#5A6A9A', '#C8D4EA')


# ---------------- characters (reusable) ----------------
def conch(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M-40 10 Q-50 -40 0 -60 Q50 -50 46 -6 Q30 30 -10 34 Q-36 30 -40 10Z" fill="#FFF8EE" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-20 -30 Q10 -40 24 -14 M-24 0 Q6 -10 22 10" fill="none" stroke="{O}" stroke-width="3" opacity=".5"/><path d="M40 -10 L66 -22 L60 6Z" fill="#FFF8EE" stroke="{O}" stroke-width="4"/></g>')


def bow(x, y, s=1.0, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.3f})"><path d="M-10 -150 Q-90 0 -10 150" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M-10 -150 Q-90 0 -10 150" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/><line x1="-10" y1="-150" x2="-10" y2="150" stroke="#F4EEDD" stroke-width="3"/></g>')


def vajra(x, y, s=1.0, ang=0):
    prong = lambda d: (f'<path d="M0 {d*18} Q-34 {d*50} -12 {d*90} M0 {d*18} L0 {d*100} M0 {d*18} Q34 {d*50} 12 {d*90}" fill="none" stroke="{O}" stroke-width="14" stroke-linecap="round"/>'
                       f'<path d="M0 {d*18} Q-34 {d*50} -12 {d*90} M0 {d*18} L0 {d*100} M0 {d*18} Q34 {d*50} 12 {d*90}" fill="none" stroke="#F2C230" stroke-width="7" stroke-linecap="round"/>')
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.3f})">{prong(-1)}{prong(1)}<ellipse rx="16" ry="22" fill="#E2A93B" stroke="{O}" stroke-width="4"/></g>'


def spear(x, y, s=1.0):
    """Agni's shakti: a long spear held upright, grip at x,y."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><rect x="-6" y="-200" width="12" height="320" fill="#8A5A2E" stroke="{O}" stroke-width="3"/>'
            f'<path d="M0 -290 Q-26 -230 -10 -196 L10 -196 Q26 -230 0 -290Z" fill="#FFB040" stroke="{O}" stroke-width="4"/></g>')


def bell(x, y, s=1.0, t=0.0):
    sw = 12 * math.sin(t * 7)
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({sw:.1f}) scale({s:.3f})"><rect x="-6" y="-40" width="12" height="24" fill="#C9A24A" stroke="{O}" stroke-width="3"/>'
            f'<path d="M-30 30 Q-32 -18 0 -20 Q32 -18 30 30 L38 40 L-38 40Z" fill="#E8C060" stroke="{O}" stroke-width="5"/><circle cx="0" cy="46" r="8" fill="#8A6A2A" stroke="{O}" stroke-width="3"/></g>')


# extra hands of the goddess (right side; left side mirrored), feet at 0,0
DG_HANDS = [(250, -840), (310, -660), (260, -480)]
DG_WEAPONS = ['trishul', 'sword', 'vajra', 'chakra', 'conch', 'bow']   # R0 R1 R2 L0 L1 L2
DG_SKIN, DG_SAREE, DG_BORDER = '#F2C79A', '#C8202E', '#F2C230'


def weapon_at(name, x, y, t, k=1.0):
    if k <= 0: return ''
    s = 0.6 + 0.4 * k
    if name == 'trishul': g = trishul(x, y - 20, 0.6 * s)
    elif name == 'sword': g = sword(x, y + 14, 18, 0.62 * s)
    elif name == 'vajra': g = vajra(x, y - 40, 0.8 * s, 20)
    elif name == 'chakra': g = chakra(x, y - 56, 34 * s, t)
    elif name == 'conch': g = conch(x - 10, y - 36, 0.9 * s)
    elif name == 'bow': g = bow(x - 10, y, 0.75 * s, -10)
    elif name == 'bell': g = bell(x, y + 34, 0.9 * s, t)
    elif name == 'shakti': g = spear(x, y, 0.8 * s)
    else: g = ''
    return f'<g opacity="{min(1, k*1.5):.2f}">{g}</g>'


def durga(t, pose='bless', arms=1.0, wk=None, glow=0.0, look=0, mouth='smile', brows=None, eye3=1.0, bellk=None):
    """Goddess Durga: red saree, gold crown, third eye, six extra arms holding trishul, sword, vajra (right) and
    chakra, conch, bow (left); main left hand holds Indra's bell. Feet at 0,0, head at about -712.
    arms 0..1 grows the extra arms out of the shoulders. wk maps weapon name to 0..1 (default all shown)."""
    wk = wk if wk is not None else {w: 1.0 for w in DG_WEAPONS + ['bell', 'shakti']}
    g = []
    if glow > 0:
        g.append(f'<ellipse cx="0" cy="-520" rx="{360*glow+80:.0f}" ry="{560*glow+90:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
    hands = []
    if arms > 0:
        for side in (1, -1):
            for i, (hx, hy) in enumerate(DG_HANDS):
                sx, sy = 70 * side, -585
                wob = 6 * math.sin(t * 3 + i + side)
                ex, ey = sx + arms * (hx * side - sx), sy + arms * (hy - sy) + wob
                mx, my = (sx + ex) / 2 + 40 * side * arms, (sy + ey) / 2 + 30
                g.append(poly([(sx, sy), (mx, my), (ex, ey)], 24, DG_SKIN))
                g.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="17" fill="{DG_SKIN}" stroke="{O}" stroke-width="5"/>')
                g.append(f'<rect x="{ex-13:.0f}" y="{ey+14:.0f}" width="26" height="9" rx="4" fill="#E2A93B" stroke="{O}" stroke-width="2"/>')
                hands.append((DG_WEAPONS[i if side == 1 else 3 + i], ex, ey))
    g.append(woman(t, DG_SKIN, DG_SAREE, DG_BORDER, pose=pose, crown=True, look=look, mouth=mouth, brows=brows))
    # third eye
    if eye3 > 0:
        g.append(f'<g opacity="{eye3:.2f}"><ellipse cx="0" cy="-742" rx="7" ry="12" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="0" cy="-742" r="4" fill="#C8202E"/></g>')
    # long open hair on the shoulders
    g.append(f'<path d="M-62 -700 Q-96 -620 -80 -560 L-64 -590 Q-72 -640 -56 -690Z M62 -700 Q96 -620 80 -560 L64 -590 Q72 -640 56 -690Z" fill="#2E211B" stroke="{O}" stroke-width="4"/>')
    if arms > 0:
        for name, x, y in hands:
            g.append(weapon_at(name, x, y, t, wk.get(name, 0) * clamp(arms * 1.2)))
    bk = wk.get('bell', 0) if bellk is None else bellk
    if pose in ('bless', 'stand'):
        g.append(weapon_at('bell', -90, -398, t, bk))
    if pose == 'bless':
        g.append(weapon_at('shakti', 172, -660, t, wk.get('shakti', 0)))
    return ''.join(g)


def lion(t, x, y, s, flip=1, run=0.0, roar=0.0, glow=0.0):
    """Durga's lion, side view facing left (flip=-1 faces right). Feet at y=0, about 560 wide and 420 tall at s=1.
    run 0..1 swings the legs, roar 0..1 opens the jaw."""
    bob = -abs(math.sin(t * 9)) * 18 * run
    g = f'<g transform="translate({x:.0f},{y+bob:.0f}) scale({s*flip:.3f} {s:.3f})">'
    if glow > 0: g += f'<ellipse cx="0" cy="-240" rx="420" ry="280" fill="url(#halo)" opacity="{glow:.2f}"/>'
    body, dark = '#E8A93A', '#C8862A'
    sw = math.sin(t * 9)
    for lx, ph, c in ((-120, 0, dark), (-70, math.pi, body), (150, math.pi, dark), (200, 0, body)):
        a = 26 * run * math.sin(t * 9 + ph)
        g += f'<g transform="rotate({a:.1f} {lx} -190)"><rect x="{lx-22}" y="-200" width="44" height="190" rx="18" fill="{c}" stroke="{O}" stroke-width="5"/>'
        g += f'<ellipse cx="{lx-8}" cy="-10" rx="32" ry="16" fill="{c}" stroke="{O}" stroke-width="5"/></g>'
    tw = 30 * math.sin(t * 3)
    g += f'<path d="M250 -260 Q330 {-300+tw:.0f} 340 {-400+tw:.0f}" fill="none" stroke="{O}" stroke-width="18" stroke-linecap="round"/><path d="M250 -260 Q330 {-300+tw:.0f} 340 {-400+tw:.0f}" fill="none" stroke="{body}" stroke-width="10" stroke-linecap="round"/>'
    g += f'<ellipse cx="342" cy="{-414+tw:.0f}" rx="20" ry="30" fill="#7A3A1A" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="50" cy="-260" rx="230" ry="100" fill="{body}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-80 -190 Q50 -150 220 -200" fill="none" stroke="#F7D07A" stroke-width="16" stroke-linecap="round" opacity=".6"/>'
    # mane and head
    hx, hy = -180, -320
    pts = []
    for i in range(22):
        ang = i / 22 * 2 * math.pi
        r = 135 if i % 2 == 0 else 105
        r += 6 * math.sin(t * 5 + i)
        pts.append(f'{hx + r*math.cos(ang):.0f},{hy + r*math.sin(ang):.0f}')
    g += f'<polygon points="{" ".join(pts)}" fill="#A8521E" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
    g += f'<circle cx="{hx}" cy="{hy}" r="92" fill="#C8682A"/>'
    g += f'<circle cx="{hx+40}" cy="{hy-80}" r="20" fill="{body}" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="{hx-14}" cy="{hy}" rx="70" ry="74" fill="{body}" stroke="{O}" stroke-width="5"/>'
    # muzzle and jaw
    jaw = 34 * roar
    g += f'<path d="M{hx-80} {hy+30} Q{hx-60} {hy+70+jaw:.0f} {hx-10} {hy+60+jaw:.0f} Q{hx+10} {hy+40} {hx-20} {hy+30}Z" fill="#F2D3A0" stroke="{O}" stroke-width="4"/>'
    if roar > 0.05:
        g += f'<path d="M{hx-84} {hy+28} Q{hx-50} {hy+40+jaw*0.8:.0f} {hx-16} {hy+34}" fill="#7A1A2A" stroke="{O}" stroke-width="3"/>'
        g += f'<path d="M{hx-70} {hy+30} l6 12 l6 -12 M{hx-40} {hy+32} l6 12 l6 -12" fill="#FFF"/>'
    g += f'<ellipse cx="{hx-84}" cy="{hy+4}" rx="24" ry="30" fill="#F2D3A0" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M{hx-104} {hy-14} L{hx-76} {hy-14} L{hx-90} {hy+4}Z" fill="#3A2020" stroke="{O}" stroke-width="3"/>'
    g += f'<ellipse cx="{hx-40}" cy="{hy-26}" rx="12" ry="10" fill="#FFF8D0" stroke="{O}" stroke-width="3"/><circle cx="{hx-44}" cy="{hy-26}" r="6" fill="{O}"/>'
    g += f'<path d="M{hx-58} {hy-44} q18 -10 32 0" fill="none" stroke="{O}" stroke-width="5" stroke-linecap="round"/>'
    return g + '</g>'


def durga_on_lion(t, x, y, s, flip=1, run=0.0, roar=0.0, glow=0.0, **kw):
    """Durga seated on her lion: her lower body is hidden by the lion's back."""
    dx = 70 * s * flip
    g = put(x + dx, y - 150 * s, 0.78 * s, durga(t, glow=glow, **kw))
    return g + lion(t, x, y, s, flip, run, roar)


def mahisha(t, pose='evil', look=0, glow=0.0, expr='evil'):
    """Mahishasura in his asura form: dark skin, crown and curved buffalo horns. Feet at 0,0."""
    g = ''
    if glow > 0: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#redglow)" opacity="{glow:.2f}"/>'
    g += asura(t, '#4A3A4E', '#2A1A1A', pose, headwear='crown', expr=expr, seed=5, look=look)
    for sx in (-1, 1):
        d = f'M{sx*52} -740 Q{sx*150} -760 {sx*170} -830 Q{sx*176} -870 {sx*150} -900 Q{sx*140} -840 {sx*110} -800 Q{sx*80} -770 {sx*52} -712Z'
        g += f'<path d="{d}" fill="#E8DCC0" stroke="{O}" stroke-width="5"/>'
    return g


def buffalo(t, x, y, s, flip=1, run=0.0, glow=0.0):
    """Mahisha's buffalo form: the dark buffalo from kedar/scenes.py with a charging bob."""
    bob = -abs(math.sin(t * 8)) * 20 * run
    return f'<g transform="translate(0 {bob:.1f})">{bull(t, x, y, s, buffalo=True, flip=flip, glow=glow)}</g>'


def ground(y=1500, col=GROUND):
    return f'<rect x="0" y="{y}" width="1080" height="{1920-y}" fill="{col}"/>'


def rays(cx, cy, t, n=14, r0=120, r1=900, o=0.35, col='#FFE7A0'):
    g = ''
    for i in range(n):
        a = i / n * 2 * math.pi + t * 0.25
        g += (f'<path d="M{cx+r0*math.cos(a-0.05):.0f} {cy+r0*math.sin(a-0.05):.0f} L{cx+r1*math.cos(a-0.09):.0f} {cy+r1*math.sin(a-0.09):.0f} '
              f'L{cx+r1*math.cos(a+0.09):.0f} {cy+r1*math.sin(a+0.09):.0f} L{cx+r0*math.cos(a+0.05):.0f} {cy+r0*math.sin(a+0.05):.0f}Z" fill="{col}" opacity="{o:.2f}"/>')
    return g


def half_moon(x, y, r=70):
    return (f'<circle cx="{x}" cy="{y}" r="{r*2.2:.0f}" fill="url(#moonglow)"/><path d="M{x} {y-r} A{r} {r} 0 0 1 {x} {y+r}Z" fill="#FFF6D8"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#FFF6D8" stroke-opacity=".25" stroke-width="3"/>')


def arrows(t, seed=1, n=8, y0=700, y1=1300, dir_=1):
    r = random.Random(seed); g = ''
    for i in range(n):
        ph = (t * 0.9 + r.random()) % 1
        x = 100 + 880 * ph if dir_ > 0 else 980 - 880 * ph
        y = r.uniform(y0, y1) - 120 * math.sin(ph * math.pi)
        g += f'<g transform="translate({x:.0f},{y:.0f}) rotate({-15*math.cos(ph*math.pi)*dir_ + (0 if dir_>0 else 180):.0f})"><line x1="-50" y1="0" x2="40" y2="0" stroke="#F4EEDD" stroke-width="5"/><path d="M40 -9 L62 0 L40 9Z" fill="#D8E2EA"/></g>'
    return g


def shake(t, k):
    return f'translate({k*12*math.sin(t*53):.1f} {k*9*math.cos(t*47):.1f})'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tj = when('तेज', 'hook')
    u = clamp((t - a) / (b - a))
    s = [sky(*SKY, 'g_hk'), stars(t, 3, 50, 800), ground(1520)]
    s.append(f'<circle cx="540" cy="1150" r="{300+300*u:.0f}" fill="url(#halo)"/>')
    s.append(rays(540, 1150, t, o=0.18 + 0.15 * u))
    s.append(put(540, 1880, 0.92, durga(t, arms=0.4 + 0.6 * ease(u), glow=0.6)))
    for i in range(8):
        ang = t * 1.4 + i * 0.8
        s.append(spark(540 + 380 * math.cos(ang), 1150 + 300 * math.sin(ang), 20, 0.8))
    over = tag('देवी दुर्गा का जन्म', 540, 300, popscale(t, a + 0.3), 64, '#FFD54A')
    over += tag('देवताओं के तेज से?', 540, 450, popscale(t, tj), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    ta, ts = when('अष्टमी', 'today'), when('दुर्गा सप्तशती', 'today')
    rise = ease(clamp((t - a) / 3.0))
    s = [sky(*NIGHT, 'g_td'), stars(t, 5, 90, 1100), half_moon(860, 640 - 120 * rise, 70), ground(1450, '#3A1220')]
    s.append(f'<rect x="300" y="1060" width="480" height="420" rx="20" fill="#6A2030" stroke="{O}" stroke-width="6"/>'
             f'<path d="M270 1070 L540 860 L810 1070Z" fill="#8E2A3A" stroke="{O}" stroke-width="6"/>')
    s.append('<circle cx="540" cy="1260" r="200" fill="url(#halo)"/>')
    s.append(put(540, 1460, 0.42, durga(t, glow=0.3)))
    for i, x in enumerate((140, 260, 820, 940)):
        s.append(diya(x, 1560, 1.3, t, seed=i))
    over = tag('मासिक दुर्गाष्टमी', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - ts + 0.3) / 0.3)), 68, '#FFD54A')
    over += tag('शुक्ल पक्ष की अष्टमी', 540, 450, popscale(t, ta) * (1 - clamp((t - ts + 0.3) / 0.3)), 54)
    over += source_card('दुर्गा सप्तशती · मार्कंडेय पुराण', clamp((t - ts) / 0.4), 330)
    return S.frame('today', t, ''.join(s), over)


def scene_war(t):
    a, b = SC['war']['start'], SC['war']['end']
    tm, ti = when('महिषासुर', 'war'), when('इंद्र', 'war')
    s = [sky(*SKY, 'g_wr'), ground(1450)]
    s.append(arrows(t, 1, 7, 800, 1200, 1) + arrows(t + 0.4, 2, 7, 800, 1200, -1))
    adv = 20 * math.sin(t * 2)
    for i, x in enumerate((110, 250)):
        s.append(put(x + adv, 1820, 0.48, deva(t, i, 'raise')))
    s.append(put(330 + adv, 1880, 0.6, indra(t, 'raise')))
    for i, x in enumerate((820, 960)):
        s.append(put(x - adv, 1820, 0.48, asura(t, ['#6A4A6A', '#5A3A4A'][i], '#2A1A1A', 'evil', headwear='turban', expr='evil', seed=i + 3)))
    s.append(put(720 - adv, 1880, 0.62, mahisha(t, 'evil', look=-6, glow=0.5 if t > tm else 0)))
    yrs = int(100 * clamp((t - a - 0.3) / 2.5))
    over = source_card('देवी माहात्म्य, अध्याय 2', clamp((t - a - 0.1) / 0.4) * (1 - clamp((t - a - 2.6) / 0.3)), 330)
    over += tag(f'{yrs} साल का युद्ध', 540, 330, popscale(t, a + 2.9) * (1 - clamp((t - tm + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('महिषासुर बनाम इंद्र', 540, 330, popscale(t, tm), 60, '#FFD54A')
    return S.frame('war', t, ''.join(s), over)


def scene_defeat(t):
    a, b = SC['defeat']['start'], SC['defeat']['end']
    ts, tm = when('सूर्य', 'defeat'), when('मनुष्यों')
    if t < tm - 0.2:
        s = [sky(*SVARGA, 'g_df'), stars(t, 7, 40, 700)]
        for i, (cx, cy) in enumerate(((180, 1500), (540, 1560), (900, 1500))):
            s.append(cloud(cx, cy, 2.2, '#F4E4F4', 0.95))
        s.append(f'<rect x="400" y="1180" width="280" height="300" rx="20" fill="#E2A93B" stroke="{O}" stroke-width="6"/><rect x="380" y="1450" width="320" height="50" rx="14" fill="#C98A2A" stroke="{O}" stroke-width="5"/>')
        s.append(put(540, 1560, 0.78, mahisha(t, 'raise', glow=0.6)))
        names = ['सूर्य', 'अग्नि', 'वायु', 'चंद्र', 'यम', 'वरुण']
        for i, n in enumerate(names):
            k = ease(clamp((t - ts - i * 0.45) / 0.9))
            if k <= 0: continue
            x0, y0 = 120 + i * 168, 620
            x, y = x0 + (540 - x0) * k, y0 + (1050 - y0) * k
            r = 58 * (1 - 0.6 * k)
            s.append(f'<g opacity="{1-0.7*k:.2f}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#3C2668" stroke="#FFD54A" stroke-width="4"/>'
                     f'<text x="{x:.0f}" y="{y+r*0.3:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{r*0.62:.0f}" fill="#FFE7B0">{n}</text></g>')
        over = tag('महिषासुर बना इंद्र', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ts + 0.3) / 0.3)), 62, '#FFD54A')
        over += tag('देवताओं के अधिकार छिने', 540, 330, popscale(t, ts), 54)
    else:
        s = [sky(*SKY, 'g_df2'), ground(1420, '#4A2A2A')]
        s.append('<path d="M0 1420 L160 1180 L320 1420Z M700 1420 L880 1120 L1080 1420Z" fill="#3A1A24"/>')
        for i in range(4):
            x = 120 + i * 190 + 60 * (t - tm)
            s.append(put(x, 1860, 0.5, deva(t, i, 'stand')))
        over = tag('धरती पर भटकते देवता', 540, 330, popscale(t, tm), 58, '#FFD54A')
    return S.frame('defeat', t, ''.join(s), over)


def scene_refuge(t):
    a, b = SC['refuge']['start'], SC['refuge']['end']
    tsh, tk = when('शिव', 'refuge'), when('क्रोध')
    k = clamp((t - tk) / 0.6)
    s = [sky(*SVARGA, 'g_rf'), stars(t, 9, 40, 700), ground(1500, '#4A2A4A')]
    if k > 0:
        s.append(f'<circle cx="760" cy="1250" r="{460*k:.0f}" fill="url(#redglow)"/>')
    s.append(f'<g transform="{shake(t, 0.6*k*(1-clamp((t-tk-1.2)/0.5)))}">')
    s.append(shiva_at(640, 1880, 0.62, t))
    s.append(put(900, 1880, 0.6, vishnu(t, brows='angry' if k > 0 else None)))
    s.append('</g>')
    walk = ease(clamp((t - a) / 3.0))
    s.append(put(80 + 180 * walk, 1880, 0.52, brahma(t, 'stand', look=6)))
    for i in range(2):
        s.append(put(-60 + 180 * walk - i * 120, 1840, 0.42, deva(t, i, 'pray')))
    over = tag('ब्रह्मा जी के साथ देवता', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tsh + 0.3) / 0.3)), 56)
    over += tag('शिव और विष्णु के पास', 540, 330, popscale(t, tsh) * (1 - clamp((t - tk + 0.3) / 0.3)), 58, '#FFD54A')
    over += tag('क्रोध', 540, 330, popscale(t, tk), 78, '#FF8A6A')
    return S.frame('refuge', t, ''.join(s), over)


def scene_tejas(t):
    a, b = SC['tejas']['start'], SC['tejas']['end']
    tt, ti, tp, tn = when('तेज', 'tejas'), when('इंद्र', 'tejas'), when('पर्वत'), when('नारी')
    s = [sky(*NIGHT, 'g_tj'), stars(t, 11, 90, 1100), ground(1560, '#2A0E1E')]
    srcs = [(170, 1270), (400, 1270), (680, 1270), (910, 1270)]
    figs = [put(170, 1570, 0.42, vishnu(t)), put(400, 1570, 0.42, brahma(t)), shiva_at(680, 1570, 0.42, t), put(910, 1570, 0.42, indra(t))]
    s += figs
    cx, cy = 540, 760
    for i, (x, y) in enumerate(srcs):
        st = tt if i < 3 else ti
        k = ease(clamp((t - st) / 1.0))
        if k <= 0: continue
        ex, ey = x + (cx - x) * k, y + (cy - y) * k
        s.append(f'<line x1="{x}" y1="{y}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="#FFE7A0" stroke-width="{26+6*math.sin(t*9+i):.0f}" stroke-linecap="round" opacity=".7"/>')
        s.append(f'<line x1="{x}" y1="{y}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" opacity=".9"/>')
    gm = ease(clamp((t - tt) / 3.0))
    if gm > 0:
        r = 140 + 260 * ease(clamp((t - tp) / 1.2)) if t > tp else 140 * gm
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r*1.8:.0f}" fill="url(#fireglow)"/>')
        if t > tp:
            h = r * 1.3
            s.append(f'<path d="M{cx-r:.0f} {cy+r*0.6:.0f} L{cx} {cy-h:.0f} L{cx+r:.0f} {cy+r*0.6:.0f}Z" fill="#FFD27A" opacity="{0.75*(1-clamp((t-tn)/0.8)):.2f}"/>')
    if t > tn:
        k = clamp((t - tn) / 1.0)
        s.append(f'<g opacity="{k:.2f}">{put(cx, cy + 520, 0.7, durga(t, arms=k, glow=0.8, wk={}))}</g>')
        s.append(rays(cx, cy, t, o=0.25 * k))
    over = tag('महान तेज', 540, 300, popscale(t, tt) * (1 - clamp((t - tp + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('तेज का पर्वत', 540, 300, popscale(t, tp) * (1 - clamp((t - tn + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('नारी रूप', 540, 300, popscale(t, tn), 70, '#FFD54A')
    return S.frame('tejas', t, ''.join(s), over)


def scene_body(t):
    a, b = SC['body']['start'], SC['body']['end']
    tm, tk, tb, tc, te = when('मुख'), when('केश'), when('भुजाएँ'), when('चरण'), when('तीन नेत्र')
    arms = 0.15 + 0.85 * ease(clamp((t - tb) / 1.2))
    s = [sky(*SKY, 'g_bd'), stars(t, 13, 40, 700), ground(1560)]
    s.append('<circle cx="540" cy="1200" r="560" fill="url(#halo)"/>')
    s.append(put(540, 1900, 1.0, durga(t, arms=arms, wk={}, glow=0.4, eye3=clamp((t - te) / 0.5))))
    # highlight ring on the part being named
    spots = [(tm, 540, 1188, 90), (tk, 540, 1120, 120), (tb, 540, 1300, 300), (tc, 540, 1880, 120), (te, 540, 1158, 40)]
    cur = None
    for st, x, y, r in spots:
        if t >= st - 0.1: cur = (st, x, y, r)
    if cur:
        st, x, y, r = cur
        p = 1 + 0.08 * math.sin(t * 8)
        s.append(f'<circle cx="{x}" cy="{y}" r="{r*p:.0f}" fill="none" stroke="#FFE7A0" stroke-width="8" stroke-dasharray="18 14" opacity="{clamp((t-st+0.1)/0.3):.2f}"/>')
    labels = [(tm, 'शिव → मुख'), (tk, 'यम → केश'), (tb, 'विष्णु → भुजाएँ'), (tc, 'ब्रह्मा → चरण'), (te, 'अग्नि → तीन नेत्र')]
    over = ''
    for i, (st, txt) in enumerate(labels):
        nx = labels[i + 1][0] if i + 1 < len(labels) else 1e9
        over += tag(txt, 540, 300, popscale(t, st) * (1 - clamp((t - nx + 0.3) / 0.3)), 60, '#FFD54A')
    return S.frame('body', t, ''.join(s), over)


def scene_weapons(t):
    a, b = SC['weapons']['start'], SC['weapons']['end']
    order = [('trishul', 'त्रिशूल', 'शिव'), ('chakra', 'चक्र', 'विष्णु'), ('conch', 'शंख', 'वरुण'), ('shakti', 'शक्ति', 'अग्नि'),
             ('bow', 'धनुष-बाण', 'वायु'), ('vajra', 'वज्र', 'इंद्र'), ('bell', 'घंटा', 'इंद्र'), ('sword', 'तलवार', 'काल')]
    times = [when(w[1], 'weapons') for w in order]
    s = [sky(*SKY, 'g_wp'), stars(t, 15, 40, 700), ground(1560)]
    s.append('<circle cx="540" cy="1200" r="540" fill="url(#halo)"/>')
    wk = {}
    for (key, _, _), st in zip(order, times):
        k = ease(clamp((t - st - 0.5) / 0.4))
        wk[key] = max(wk.get(key, 0), k)
    s.append(put(540, 1900, 1.0, durga(t, wk=wk, glow=0.4)))
    # weapon flying in from the top edge
    for j, ((key, nm, god), st) in enumerate(zip(order, times)):
        u = clamp((t - st) / 0.5)
        if 0 < u < 1:
            x, y = 540 + 380 * (1 - u) * (1 if j % 2 else -1), 200 + 700 * ease(u)
            s.append(weapon_at(key, x, y, t, 1.0) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="70" fill="url(#halo)"/>')
    over = tag('देवताओं के अस्त्र', 540, 300, popscale(t, a + 0.2) * (1 - clamp((t - times[0] + 0.3) / 0.3)), 62, '#FFD54A')
    for i, ((key, nm, god), st) in enumerate(zip(order, times)):
        nx = times[i + 1] if i + 1 < len(times) else 1e9
        over += tag(f'{god} → {nm}', 540, 300, popscale(t, st) * (1 - clamp((t - nx + 0.2) / 0.2)), 62, '#FFD54A')
    return S.frame('weapons', t, ''.join(s), over)


def scene_lion(t):
    a, b = SC['lion']['start'], SC['lion']['end']
    ts = when('सिंह', 'lion')
    s = [sky(*SNOW, 'g_ln'), stars(t, 17, 40, 600)]
    s.append('<path d="M-40 1300 L200 760 L360 1000 L560 600 L780 980 L920 800 L1120 1300Z" fill="#4A5A8A"/>'
             '<path d="M480 720 L560 600 L640 720 L600 700 L560 680 L520 700Z M150 870 L200 760 L250 870 L200 850Z" fill="#EEF4F8"/>')
    s.append(ground(1300, '#5A3A4A'))
    u = ease(clamp((t - ts + 0.6) / 1.6))
    lx = 1300 - 620 * u
    ly = 1700 - 140 * math.sin(math.pi * clamp((t - ts + 0.6) / 1.6))
    s.append(put(250, 1880, 0.62, durga(t, glow=0.3, look=6)))
    s.append(lion(t, lx, ly, 0.85, 1, run=1 - clamp((t - ts - 1.2) / 0.5), roar=clamp((t - ts - 1.2) / 0.3) * (0.6 + 0.4 * math.sin(t * 6)), glow=0.3))
    over = tag('हिमालय का उपहार', 540, 300, popscale(t, a + 0.2) * (1 - clamp((t - ts + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('सवारी: सिंह', 540, 300, popscale(t, ts), 66, '#FFD54A')
    return S.frame('lion', t, ''.join(s), over)


def scene_roar(t):
    a, b = SC['roar']['start'], SC['roar']['end']
    tk, tj, tm = when('काँप'), when('जय हो'), when('महिषासुर', 'roar')
    s = [sky(*SKY, 'g_ro'), stars(t, 19, 40, 700)]
    # ocean waves
    wv = 30 + 40 * clamp((t - tk) / 0.6)
    d = 'M0 1500 ' + ' '.join(f'Q{x+45} {1500 - wv*math.sin(t*5+x/80):.0f} {x+90} 1500' for x in range(0, 1080, 90)) + ' V1920 H0Z'
    s.append(f'<path d="{d}" fill="#3A1A4A" stroke="{O}" stroke-width="4"/>')
    sh = clamp((t - a) / 0.4) * (1 - clamp((t - tj) / 0.6)) * (0.6 + 0.4 * math.sin(t * 3))
    s.append(f'<g transform="{shake(t, sh)}">')
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        s.append(f'<circle cx="540" cy="1050" r="{150+700*ph:.0f}" fill="none" stroke="#FFE7A0" stroke-width="{12*(1-ph):.1f}" opacity="{0.8*(1-ph):.2f}"/>')
    roaring = t < tm
    s.append(durga_on_lion(t, 520, 1720, 0.95, flip=1, roar=0.8 if roaring else 0.3, mouth='open' if roaring else 'smile', glow=0.5))
    s.append('</g>')
    if t > tj and t < tm:
        for i in range(10):
            z = ((t - tj) * 0.5 + i / 10) % 1
            s.append(f'<circle cx="{60+i*105:.0f}" cy="{200+900*z:.0f}" r="12" fill="{["#F7A01E","#FFFFFF","#E8302E","#F2C230"][i%4]}" opacity="{1-z:.2f}"/>')
    if t > tm:
        u = ease(clamp((t - tm) / 1.5))
        s.append(f'<g opacity="{u:.2f}">' + ''.join(put(1180 - 160 * u + i * 110, 1900 - i * 30, 0.42, asura(t, '#5A3A4A', '#2A1A1A', 'evil', headwear='turban', expr='evil', seed=i)) for i in range(3)) + '</g>')
        s.append(put(1240 - 340 * u, 1900, 0.62, mahisha(t, 'evil', look=-6, glow=0.4)))
    over = tag('अट्टहास', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tj + 0.3) / 0.3)), 76, '#FFD54A')
    over += tag('जय हो!', 540, 300, popscale(t, tj) * (1 - clamp((t - tm + 0.3) / 0.3)), 80, '#FFD54A')
    over += tag('महिषासुर दौड़ा', 540, 300, popscale(t, tm), 64, '#FF8A6A')
    return S.frame('roar', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky(*NIGHT, 'g_en'), stars(t, 21, 90, 1100), half_moon(860, 380, 56), ground(1500, '#3A1220')]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)"/>')
    s.append(durga_on_lion(t, 520, 1720, 0.9, glow=0.4))
    for i, x in enumerate((110, 970)):
        s.append(diya(x, 1600, 1.3, t, seed=i))
    over = tag('मासिक दुर्गाष्टमी', 540, 300, popscale(t, a + 0.2), 70, '#FFD54A')
    over += source_card('देवी माहात्म्य (दुर्गा सप्तशती), अध्याय 2', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'war': scene_war, 'defeat': scene_defeat, 'refuge': scene_refuge,
          'tejas': scene_tejas, 'body': scene_body, 'weapons': scene_weapons, 'lion': scene_lion, 'roar': scene_roar,
          'end': scene_end}
