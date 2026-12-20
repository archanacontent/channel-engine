import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


# King, queen, sage, kalash and tree from the Pradosh video; palace and mountains from Utpanna Ekadashi;
# the hut from Markandeya; moon phase, bubble and question mark from Gita Jayanti Part 1.
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_ut = _load('utscenes', '/home/claude/utpanna/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_gj = _load('gjscenes', '/home/claude/gitajayanti/scenes.py')
king, queen, rishi, kalash, tree, boy = _pr.king, _pr.queen, _pr.rishi, _pr.kalash, _pr.tree, _pr.boy
palace, mountains = _ut.palace, _ut.mountains
moon_phase, bubble, qmark = _gj.moon_phase, _gj.bubble, _gj.qmark

S = Story('/home/claude/mokshada/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ekadashi palette (brand.yaml); the previous video (Vishwaroop) used krishna
SKY = ('#0E2A1E', '#1E5A3A', '#6FAF6A')
GROUND, ACCENT = '#2E6B3A', '#F7E07A'
NIGHT = ('#06140E', '#0E2A1E', '#1E5A3A')
NARAKA = ('#1A0404', '#5A0A0A', '#B8301A')
HEAVEN = ('#F2E2B0', '#F7E07A', '#FFF6D8')


# ---------------- new characters and props ----------------
def old_king(t, pose='stand', look=0, expr='calm'):
    """King Vaikhanasa's father: grey-bearded king in purple with a crown. Feet at 0,0. Reusable for any old king."""
    return asura(t, '#E6B88E', '#6A3A8A', pose, beard=True, headwear='crown', seed=13, look=look, expr=expr)


def brahmin(t, i=0, pose='stand', look=0):
    return asura(t, ['#E0B088', '#D9A877', '#C98F62'][i % 3], '#F4F1EA', pose, beard=i != 1, headwear='none', seed=20 + i, look=look)


def flames(t, y, n=9, h=220, seed=1, o=1.0):
    rnd = random.Random(seed); s = []
    for i in range(n):
        x = -60 + i * (1200 / (n - 1)) + rnd.uniform(-30, 30)
        hh = h * (0.7 + 0.3 * math.sin(t * 6 + i * 1.7))
        w = 90 + rnd.uniform(0, 40)
        s.append(f'<path d="M{x-w:.0f} {y} Q{x-w*0.6:.0f} {y-hh*0.6:.0f} {x:.0f} {y-hh:.0f} Q{x+w*0.6:.0f} {y-hh*0.6:.0f} {x+w:.0f} {y}Z" fill="url(#flame)" opacity="{o*0.9:.2f}"/>')
    return ''.join(s)


def naraka_bg(t, gid, calm=0.0):
    s = [sky(*NARAKA, gid)]
    s.append('<path d="M0 1350 Q540 1300 1080 1350 V1920 H0Z" fill="#2A0A0A"/>')
    s.append(flames(t, 1420, 10, 260, 2, 1 - calm))
    s.append(flames(t + 0.4, 1920, 8, 360, 5, 1 - calm))
    return ''.join(s)


def heaven_bg(t, gid):
    s = [sky(*HEAVEN, gid)]
    for i, (x, y) in enumerate(((200, 1500), (540, 1600), (880, 1480), (360, 1750), (760, 1760))):
        dx = 20 * math.sin(t * 0.8 + i)
        s.append(f'<g transform="translate({x+dx:.0f},{y})"><ellipse rx="220" ry="80" fill="#FFFFFF" opacity=".9"/><ellipse cx="-120" cy="-30" rx="110" ry="70" fill="#FFFFFF" opacity=".9"/><ellipse cx="110" cy="-40" rx="130" ry="80" fill="#FFFFFF" opacity=".9"/></g>')
    return ''.join(s)


def chains(x, y, s=1.0, k=1.0, broken=0.0):
    """Two chains from above that hold a figure at x,y; broken 0..1 snaps and drops them."""
    if k <= 0: return ''
    g = ''
    for sx in (-1, 1):
        drop = 300 * broken
        for j in range(8):
            cy = y - 900 + j * 60 + drop * (j / 8)
            g += f'<ellipse cx="{x+sx*140*s+sx*drop*0.2*(j/8):.0f}" cy="{cy:.0f}" rx="16" ry="26" fill="none" stroke="#6A6A72" stroke-width="9" opacity="{k*(1-broken):.2f}"/>'
    return g


def diya(x, y, s, t):
    f = 1 + 0.12 * math.sin(t * 9 + x)
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle cy="-40" r="70" fill="url(#halo)"/>'
            f'<path d="M-50 0 Q0 36 50 0 L40 -14 L-40 -14Z" fill="#C8702A" stroke="{O}" stroke-width="5"/>'
            f'<g transform="translate(0 -14) scale(1 {f:.2f})"><path d="M0 -60 Q20 -24 12 -6 Q0 4 -12 -6 Q-20 -24 0 -60Z" fill="url(#flame)"/></g></g>')


def punya(x, y, k, t):
    """The merit of the fast as a glowing golden orb."""
    if k <= 0: return ''
    r = 60 + 6 * math.sin(t * 5)
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="{r*2.6:.0f}" fill="url(#halo)"/><circle r="{r:.0f}" fill="#FFE98A" stroke="#FFF6D8" stroke-width="6"/>'
            f'<text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#8A4A0A">पुण्य</text></g>')


def dream_cloud(x, y, k, inner, gid):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})">'
    for cx, cy, r in ((-200, 0, 150), (0, -60, 200), (200, 0, 150), (0, 90, 170), (-120, 100, 120), (130, 100, 120)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r+6}" fill="{O}"/>'
    for cx, cy, r in ((-200, 0, 150), (0, -60, 200), (200, 0, 150), (0, 90, 170), (-120, 100, 120), (130, 100, 120)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#F4E8FF"/>'
    g += f'<clipPath id="{gid}"><ellipse cx="0" cy="20" rx="300" ry="210"/></clipPath><g clip-path="url(#{gid})">{inner}</g>'
    g += '</g>'
    for i, (dx, dy, r) in enumerate(((150, 300, 34), (200, 380, 22))):
        g += f'<circle cx="{x+dx*k:.0f}" cy="{y+dy*k:.0f}" r="{r*k:.0f}" fill="#F4E8FF" stroke="{O}" stroke-width="5"/>'
    return g


def court_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid)]
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="#8A5A3A"/>')
    for x in (90, 990):
        s.append(f'<rect x="{x-40}" y="500" width="80" height="820" fill="#E8C878" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 500 Q540 380 1080 500 L1080 440 Q540 320 0 440Z" fill="#C8202E" stroke="{O}" stroke-width="5"/>')
    return ''.join(s)


def ashram_bg(t, gid, cols=SKY):
    s = [sky(*cols, gid), mountains(snow=True)]
    s.append(f'<g transform="translate(830 1330)"><rect x="-150" y="-180" width="300" height="180" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-190 -170 L0 -320 L190 -170Z" fill="#B8863A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#5A3A2A" stroke="{O}" stroke-width="4"/></g>')
    s.append(tree(110, 1330, 0.9, t, '#2E6B4A'))
    return ''.join(s)


def putf(x, y, s, inner, flip=1):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s*flip:.3f} {s:.3f})">{inner}</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [naraka_bg(t, 'g_hk')]
    s.append(chains(540, 1500, 1.0, 1.0))
    s.append(f'<g transform="translate(0 {8*math.sin(t*3):.1f})">{put(540, 1500, 0.95, old_king(t, "pray", expr="calm"))}</g>')
    s.append(put(900, 1920, 0.7, king(t, 'raise', look=-6)))
    over = tag('नरक', 540, 320, popscale(t, when('नरक', 'hook')), 64)
    over += tag('पिता', 300, 560, popscale(t, when('पिता', 'hook')), 56)
    over += qmark(820, 560 + 14 * math.sin(t * 3), popscale(t, when('मुक्त', 'hook') + 0.2))
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tp = when('परंपरा')
    s = [sky(*NIGHT, 'g_in'), stars(t, 3, 110, 900), moon_phase(860, 560 + 16 * math.sin(t * 0.6), 80, 0.86)]
    s.append(f'<rect x="0" y="1420" width="1080" height="500" fill="{GROUND}"/>')
    s.append(f'<circle cx="540" cy="1150" r="{420+25*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".8"/>')
    s.append(put(540, 1560, 0.85, deity(t, 'vis', pose='stand')))
    s.append(kalash(250, 1700, 0.8, t, glow=0.5))
    for i, x in enumerate((700, 820, 940)):
        s.append(diya(x, 1700, 0.9, t))
    over = ''
    if t < tp:
        over += label('मोक्षदा एकादशी', 360, clamp((t - a - 0.2) / 0.4), 104, '#FFD54A')
        over += tag('व्रत कथा', 540, 520, popscale(t, when('व्रत कथा')), 56)
    else:
        over += source_card('ब्रह्मांड पुराण (परंपरा अनुसार)', popscale(t, tp), y=360)
    return S.frame('intro', t, ''.join(s), over)


def scene_king(t):
    a, b = SC['king']['start'], SC['king']['end']
    s = [sky(*SKY, 'g_kg'), f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>', palace(540, 1300, 1.6)]
    w = ease((t - a) / 2.6)
    s.append(put(-120 + 660 * w, 1880, 0.95, king(t, 'stand' if w >= 1 else 'stand', look=4 if w < 1 else 0)))
    for i, x in enumerate((140, 940)):
        k = popscale(t, when('वैखानस') + 0.3 * i)
        if k > 0: s.append(put(x, 1900, 0.6 * k, boy(t, i, pose='namaste', look=(4 if i == 0 else -4))))
    over = tag('चंपक नगर', 540, 320, popscale(t, when('चंपक')), 60)
    over += tag('राजा वैखानस', 540, 520, popscale(t, when('वैखानस')), 60)
    over += tag('कथा', 180, 520, popscale(t, a + 0.3), 44)
    return S.frame('king', t, ''.join(s), over)


def scene_dream(t):
    a, b = SC['dream']['start'], SC['dream']['end']
    tf = when('पिता कह रहे')
    s = [sky(*NIGHT, 'g_dr'), stars(t, 6, 60, 700), f'<rect x="0" y="1360" width="1080" height="560" fill="#3A2A3A"/>']
    # bed with the sleeping king
    s.append(f'<rect x="120" y="1500" width="840" height="140" rx="20" fill="#8A3A2A" stroke="{O}" stroke-width="6"/><rect x="140" y="1440" width="800" height="80" rx="30" fill="#F4E8D8" stroke="{O}" stroke-width="5"/>')
    toss = 4 * math.sin(t * 2.4) * clamp((t - tf) / 0.6)
    s.append(f'<g transform="translate(560 1470) rotate({-90+toss:.1f}) scale(0.6)">{king(t, "stand")}</g>')
    inner = naraka_bg(t, 'g_dri') + chains(540, 1500) + put(540, 1500, 0.9, old_king(t, 'raise' if t > tf else 'pray'))
    k = popscale(t, when('सपने') + 0.2)
    s.append(dream_cloud(540, 820, k, f'<g transform="translate(-243 -500) scale(0.45)">{inner}</g>', 'dc1'))
    over = ''
    if t < tf:
        over += tag('सपना', 540, 300, popscale(t, when('सपने')), 58)
    else:
        over += bubble(540, 300, 'बेटा, मुझे मुक्त कराओ', popscale(t, tf), 54)
    return S.frame('dream', t, ''.join(s), over)


def scene_brahmins(t):
    a, b = SC['brahmins']['start'], SC['brahmins']['end']
    tm = when('पर्वत मुनि')
    s = [court_bg(t, 'g_br')]
    s.append(put(260, 1880, 0.9, king(t, 'raise' if t < tm else 'stand', look=6)))
    for i, x in enumerate((600, 780, 960)):
        s.append(put(x, 1880 + (i % 2) * 20, 0.78, brahmin(t, i, 'raise' if (i == 1 and t > tm) else 'stand', look=-4)))
    over = tag('ब्राह्मण', 780, 1010, popscale(t, when('ब्राह्मणों')), 52)
    if t > tm:
        k = popscale(t, tm)
        over += (f'<g transform="translate(540 480) scale({k:.2f})"><rect x="-300" y="-150" width="600" height="300" rx="30" fill="#1E5A3A" stroke="#FFD54A" stroke-width="7"/>'
                 f'<path d="M-260 110 L-120 -60 L-40 30 L60 -110 L180 30 L260 -30 V120 H-260Z" fill="#2E4A5A" stroke="{O}" stroke-width="4"/>'
                 f'<path d="M30 -70 L60 -110 L90 -70Z" fill="#EEF4F8"/></g>')
        over += tag('पर्वत मुनि का आश्रम', 540, 720, popscale(t, tm + 0.2), 50)
    return S.frame('brahmins', t, ''.join(s), over)


def scene_muni(t):
    a, b = SC['muni']['start'], SC['muni']['end']
    tb = when('उन्होंने बताया'); ta = when('अन्याय')
    s = [ashram_bg(t, 'g_mn')]
    s.append(put(330, 1880, 0.9, rishi(t, 'pray', glow=0.4 + 0.3 * math.sin(t * 2) ** 2)))
    s.append(put(800, 1880, 0.85, king(t, 'pray', look=-6)))
    over = tag('ध्यान', 330, 320, popscale(t, when('ध्यान')), 56)
    vk = popscale(t, when('पिछला जन्म'))
    if vk > 0:
        inner = (f'<rect x="-280" y="-200" width="560" height="400" fill="#4A3A6A"/>'
                 + put(-110, 190, 0.42, old_king(t, 'stand', look=6) if t < ta else asura(t, '#E6B88E', '#6A3A8A', 'evil', beard=True, headwear='crown', seed=13, look=6))
                 + put(120, 190, 0.42, woman(t, '#F2D3B0', '#2E7D4F', '#E2A93B', crown=True, mouth='sad' if t > ta else 'smile', look=-6)))
        over = (f'<g transform="translate(540 560) scale({vk:.2f})"><circle r="250" fill="#FFF6E0" stroke="#FFD54A" stroke-width="10"/>'
                f'<clipPath id="pv"><circle r="240"/></clipPath><g clip-path="url(#pv)">{inner}</g></g>')
        over += tag('पिछला जन्म', 540, 280, vk, 52)
    if t > ta:
        over += tag('पत्नी के साथ अन्याय', 540, 880, popscale(t, ta), 52)
    return S.frame('muni', t, ''.join(s), over)


def scene_remedy(t):
    a, b = SC['remedy']['start'], SC['remedy']['end']
    tp = when('पुण्य', 'remedy')
    s = [ashram_bg(t, 'g_rm', cols=('#0E2A1E', '#3E7A5A', '#E8C878'))]
    s.append(put(330, 1880, 0.9, rishi(t, 'raise', glow=0.5)))
    s.append(put(800, 1880, 0.85, king(t, 'pray', look=-6)))
    over = ''
    if t < tp:
        over += moon_phase(540, 520, 90, 0.86)
        over += tag('मार्गशीर्ष शुक्ल एकादशी', 540, 300, popscale(t, when('मार्गशीर्ष')), 52)
        over += tag('व्रत', 540, 720, popscale(t, when('व्रत', 'remedy')), 56)
    else:
        u = ease((t - tp - 0.6) / 1.6)
        over += punya(540, 600 - 160 * u, popscale(t, tp), t)
        over += tag('पिता को दो', 540, 900, popscale(t, when('पिता को', 'remedy')), 54)
    return S.frame('remedy', t, ''.join(s), over)


def scene_fast(t):
    a, b = SC['fast']['start'], SC['fast']['end']
    tr = when('अर्पित')
    s = [sky(*NIGHT, 'g_fs'), stars(t, 8, 60, 800), f'<rect x="0" y="1300" width="1080" height="620" fill="#6A4A3A"/>']
    s.append(f'<circle cx="540" cy="1080" r="{360+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".8"/>')
    s.append(put(540, 1330, 0.6, deity(t, 'vis', pose='stand')))
    s.append(kalash(540, 1440, 0.5, t, glow=0.4))
    for x in (200, 880): s.append(diya(x, 1420, 1.0, t))
    fam = [(250, king(t, 'pray', look=4)), (480, queen(t, pose='namaste', look=4)), (700, boy(t, 0, pose='namaste', look=-4)), (880, boy(t, 1, pose='namaste', look=-4))]
    for i, (x, f) in enumerate(fam):
        k = popscale(t, when('परिवार') + 0.15 * i)
        if k > 0: s.append(put(x, 1900, (0.72 if i < 2 else 0.55) * k, f))
    over = tag('परिवार के साथ व्रत', 540, 300, popscale(t, when('परिवार')), 56)
    if t > tr:
        u = ease((t - tr) / 2.0)
        over += punya(540, 900 - 380 * u, popscale(t, tr), t)
        over += f'<path d="M540 {900-380*u+120:.0f} L540 1200" stroke="#FFF3C4" stroke-width="10" stroke-dasharray="20 16" opacity="{1-u:.2f}"/>'
    return S.frame('fast', t, ''.join(s), over)


def scene_free(t):
    a, b = SC['free']['start'], SC['free']['end']
    ts = when('स्वर्ग')
    calm = clamp((t - when('मुक्त', 'free')) / 1.2)
    s = [naraka_bg(t, 'g_fr', calm=calm)]
    s.append(f'<rect width="1080" height="1920" fill="#FFF6D8" opacity="{0.85*clamp((t-ts+0.6)/1.2):.2f}"/>')
    if t > ts - 0.6: s.append(f'<g opacity="{clamp((t-ts+0.6)/1.2):.2f}">{heaven_bg(t, "g_fh")}</g>')
    up = 0.7 * ease((t - when('मुक्त', 'free')) / 2.5)
    s.append(chains(540, 1500 - 300 * up, 1.0, 1.0, broken=calm))
    s.append(f'<ellipse cx="540" cy="{1100-300*up:.0f}" rx="{300*up+40:.0f}" ry="{520*up+60:.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1500 - 300 * up, 0.95, old_king(t, 'raise' if up > 0.3 else 'pray')))
    over = tag('कथा', 180, 320, popscale(t, a + 0.3), 44)
    over += tag('मुक्त', 220, 700, popscale(t, when('मुक्त', 'free')), 64)
    if t > ts: over += tag('स्वर्ग', 860, 700, popscale(t, ts), 64)
    return S.frame('free', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    td = when('20 दिसंबर')
    s = [sky(*SKY, 'g_en'), f'<rect x="0" y="1420" width="1080" height="500" fill="{GROUND}"/>']
    s.append(f'<circle cx="540" cy="1150" r="{440+25*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1600, 0.9, deity(t, 'vis', pose='stand')))
    for x in (160, 300, 780, 920): s.append(diya(x, 1720, 0.9, t))
    over = ''
    if t < td:
        over += label('मोक्षदा', 360, clamp((t - when('मोक्षदा', 'end')) / 0.4), 130, '#FFD54A')
        over += tag('मोक्ष देने वाली', 540, 540, popscale(t, when('मोक्ष देने')), 58)
    else:
        over += label('मोक्षदा एकादशी', 360, 1, 104, '#FFD54A')
        over += tag('20 दिसंबर 2026', 540, 540, popscale(t, td), 58)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'king': scene_king, 'dream': scene_dream, 'brahmins': scene_brahmins,
          'muni': scene_muni, 'remedy': scene_remedy, 'fast': scene_fast, 'free': scene_free, 'end': scene_end}
