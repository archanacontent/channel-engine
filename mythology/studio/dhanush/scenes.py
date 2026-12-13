import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hc = _load('hchars', '/home/claude/hanuman/chars.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_mk = _load('mkscenes', '/home/claude/meenakshi/scenes.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_legs, _human_head, RAMA, LAKSH = _hc._legs, _hc._human_head, _hc.RAMA, _hc.LAKSH
tree, petals = _pr.tree, _mk.petals

S = Story('/home/claude/dhanush/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# rama palette (brand.yaml)
SKY = ('#3A2A1A', '#8A5A2E', '#E8B06A')
GROUND, ACCENT = '#6B8F3A', '#F2C230'
DUSK = ('#1E140C', '#4A2E18', '#8A5A2E')
PEET = '#F2C230'


# ---------------- characters (reusable) ----------------
def yuvraj(t, skin=RAMA, pose='stand', look=0, seed=0, mouth='smile', walk=0.0, dhoti=PEET, glow=0.0):
    """Rama or Lakshmana as young princes at Mithila: yellow dhoti, crown, no bark cloth. Feet at 0,0; ~ 880 tall.
    pose: stand, namaste, talk, grip (both hands up at chest, to hold a bow), pull (left arm out, right drawn back)."""
    s = []
    if glow > 0:
        s.append(f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{480*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
    bob = -abs(math.sin(t * 6)) * 10 * walk
    s.append(f'<g transform="translate(0 {bob:.1f})">')
    s.append(_legs(t, skin, walk))
    s.append(f'<path d="M-80 -410 L80 -410 L92 -200 Q46 -180 0 -215 Q-46 -180 -92 -200Z" fill="{dhoti}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 -400 L-8 -215" stroke="{O}" stroke-width="4" opacity=".4"/>')
    s.append(f'<path d="M-78 -595 Q-86 -480 -70 -402 L70 -402 Q86 -480 78 -595 Q0 -620 -78 -595Z" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M28 -585 Q74 -490 64 -406 L70 -402 Q86 -480 78 -595Z" fill="#000" opacity=".1"/>')
    s.append(f'<path d="M-70 -592 Q10 -520 70 -440 L74 -462 Q10 -540 -54 -600Z" fill="#E8402A" stroke="{O}" stroke-width="4"/>')  # uttariya
    s.append(f'<rect x="-82" y="-424" width="164" height="22" rx="8" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-50 -588 Q0 -530 50 -588" fill="none" stroke="#E2A93B" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<path d="M-40 -584 Q0 -500 40 -584" fill="none" stroke="#F4F1EA" stroke-width="6" stroke-dasharray="4 8" stroke-linecap="round"/>')
    s.append(f'<rect x="-20" y="-640" width="40" height="52" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    sw = math.sin(t * 6) * 30 * walk
    g = 10 * math.sin(t * 5)
    if pose == 'talk':
        arms = [[(-76, -575), (-104, -480), (-96, -400)], [(76, -575), (150, -520), (190 + g, -600)]]
    elif pose == 'namaste':
        arms = [[(-76, -575), (-104, -480), (-14, -500)], [(76, -575), (104, -480), (14, -500)]]
    elif pose == 'grip':
        arms = [[(-76, -575), (-60, -470), (40, -470)], [(76, -575), (110, -500), (60, -470)]]
    elif pose == 'pull':
        arms = [[(-76, -575), (-170, -600), (-250, -620)], [(76, -575), (150, -610), (90, -640)]]
    else:
        arms = [[(-76, -575), (-100 - sw * 0.3, -480), (-92 - sw, -400)], [(76, -575), (100, -480), (104, -404)]]
    for a in arms: s.append(poly(a, 30, skin))
    for a in arms: s.append(f'<circle cx="{a[2][0]:.0f}" cy="{a[2][1]:.0f}" r="20" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    for x in (-88, 88): s.append(f'<rect x="{x-17}" y="-530" width="34" height="11" rx="5" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    s.append(_human_head(t, skin, hair='none', look=look, seed=seed, mouth=mouth))
    hy = -700
    s.append(f'<path d="M-64 {hy-4} Q-68 {hy-74} 0 {hy-74} Q68 {hy-74} 64 {hy-4} Q48 {hy-44} 0 {hy-46} Q-48 {hy-44} -64 {hy-4}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-56 {hy-46} L-60 {hy-118} L-30 {hy-88} L0 {hy-140} L30 {hy-88} L60 {hy-118} L56 {hy-46}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="0" cy="{hy-86}" r="10" fill="#D0353A" stroke="{O}" stroke-width="3"/>')
    s.append('</g>')
    return ''.join(s)


def rama(t, **kw): return yuvraj(t, RAMA, **kw)
def lakshmana(t, **kw): return yuvraj(t, LAKSH, seed=2, dhoti='#E8913A', **kw)


def janaka(t, pose='stand', look=0, glow=0.0):
    """King Janaka of Mithila: royal sage, white beard, crown, white and gold. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    return g + asura(t, '#E6B88E', '#F4F1EA', pose, beard=True, headwear='crown', seed=5, look=look)


def vishvamitra(t, pose='stand', look=0, glow=0.0):
    """Maharshi Vishvamitra: saffron cloth, white beard, matted top knot. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    g += asura(t, '#C98F62', '#E8802E', pose, beard=True, headwear='turban', seed=7, look=look)
    hy = -700
    g += (f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#5A463A" stroke="{O}" stroke-width="5"/>'
          f'<ellipse cx="0" cy="{hy-146}" rx="42" ry="44" fill="#5A463A" stroke="{O}" stroke-width="5"/>'
          f'<rect x="-40" y="{hy-118}" width="80" height="12" rx="6" fill="#E8802E" stroke="{O}" stroke-width="3"/>'
          f'<path d="M-58 {hy-50} Q0 {hy-74} 58 {hy-50}" fill="none" stroke="#F2EEE6" stroke-width="8" stroke-linecap="round"/>')
    return g


def sita(t, **kw): return woman(t, '#F2C79A', '#D9363E', '#E2A93B', crown=True, **kw)


def king(t, i=0, pose='stand', look=0):
    """A suitor king. i varies skin and dress."""
    sk = ['#E0B088', '#C98F62', '#D9A877', '#B07A50'][i % 4]
    dh = ['#3F6FA8', '#2E7D4F', '#8E4AA6', '#C8362E'][i % 4]
    return asura(t, sk, dh, pose, beard=False, headwear='crown', seed=i * 3, look=look)


def pinaka(t, span=900, bend=0.0, broken=0.0, glow=0.0, strung=0.0, draw=0.0, D=340):
    """Shiva's bow, drawn horizontally and centred at 0,0. span: tip to tip. bend: 0..1 extra curve.
    strung: 0..1 the string; broken: 0..1 the two halves fly apart."""
    h = span / 2; c = 140 + 120 * bend
    g = ''
    if glow > 0:
        g += f'<ellipse rx="{h*1.1:.0f}" ry="{c+120:.0f}" cy="{-c/2:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    if broken <= 0:
        if strung > 0:
            g += f'<path d="M{-h} 0 L0 {D*draw:.0f} L{h} 0" fill="none" stroke="#F3E7C9" stroke-width="6" opacity="{strung:.2f}"/>'
        p = f'M{-h} 0 Q0 {-2*c:.0f} {h} 0'
        g += f'<path d="{p}" fill="none" stroke="{O}" stroke-width="46" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#3A3A5A" stroke-width="32" stroke-linecap="round"/>'
        g += f'<path d="{p}" fill="none" stroke="#9AD8F0" stroke-width="5" stroke-dasharray="30 60" opacity=".7"/>'
        for u in (0.2, 0.8):
            x = (1 - u) ** 2 * -h + u ** 2 * h; y = 2 * (1 - u) * u * -2 * c
            g += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="22" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
        g += f'<rect x="-40" y="{-c-28:.0f}" width="80" height="56" rx="14" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
        return g
    # two halves fly apart and spin
    d = 260 * ease(broken); r = 40 * ease(broken)
    for sgn in (-1, 1):
        p = f'M{sgn*h} 0 Q{sgn*h*0.5:.0f} {-c*1.0:.0f} 0 {-c:.0f}'
        g += (f'<g transform="translate({sgn*d:.0f} {-d*0.3:.0f}) rotate({sgn*r:.0f} 0 {-c})">'
              f'<path d="{p}" fill="none" stroke="{O}" stroke-width="46" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#3A3A5A" stroke-width="32" stroke-linecap="round"/></g>')
    k = 1 - clamp(broken * 1.5)
    if k > 0:
        g += f'<circle cx="0" cy="{-c}" r="{60+380*(1-k):.0f}" fill="url(#fireglow)" opacity="{k:.2f}"/>'
        for i in range(10):
            a = i * 0.63
            g += f'<line x1="{60*math.cos(a):.0f}" y1="{-c+60*math.sin(a):.0f}" x2="{(80+300*(1-k))*math.cos(a):.0f}" y2="{-c+(80+300*(1-k))*math.sin(a):.0f}" stroke="#FFE7B0" stroke-width="8" stroke-linecap="round" opacity="{k:.2f}"/>'
    return g


def bow_chest(x, y, s, t, lid=0.0, run=0.0):
    """The eight-wheeled iron coffer holding the bow. lid 0..1 opens; run turns the wheels."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<rect x="-460" y="-250" width="920" height="210" rx="18" fill="#5A5E6A" stroke="{O}" stroke-width="7"/>'
    for i in range(5):
        g += f'<rect x="{-440+i*190}" y="-236" width="150" height="182" rx="10" fill="none" stroke="#8A8E9A" stroke-width="5"/>'
    for i in range(4):
        g += f'<circle cx="{-380+i*90}" cy="-160" r="8" fill="#E2A93B"/><circle cx="{110+i*90}" cy="-160" r="8" fill="#E2A93B"/>'
    ang = -lid * 70
    g += f'<g transform="rotate({ang:.0f} -470 -250)"><rect x="-480" y="-292" width="960" height="50" rx="14" fill="#6A6E7A" stroke="{O}" stroke-width="7"/></g>'
    rot = (t * 200 * run) % 360
    for i in range(4):
        for back in (1, 0):
            cx = -360 + i * 240 + (36 if back else 0)
            cy = -30 - (14 if back else 0)
            col = '#3A3E48' if back else '#4A4E5A'
            g += (f'<g transform="translate({cx},{cy}) rotate({rot:.0f})"><circle r="62" fill="{col}" stroke="{O}" stroke-width="6"/>'
                  + ''.join(f'<line x1="0" y1="0" x2="{56*math.cos(k*0.785):.0f}" y2="{56*math.sin(k*0.785):.0f}" stroke="#8A8E9A" stroke-width="6"/>' for k in range(8))
                  + '<circle r="12" fill="#E2A93B" stroke="#2B1B3A" stroke-width="4"/></g>')
    return g + '</g>'


def puller(x, y, s, t, i):
    """A small man hauling a rope (to the left)."""
    bob = 6 * abs(math.sin(t * 5 + i))
    sk = ['#D9A877', '#C98F62', '#B07A50'][i % 3]
    return (f'<g transform="translate({x:.0f},{y-bob:.0f}) scale({s:.2f}) rotate(-12)">'
            f'<line x1="-10" y1="-120" x2="-40" y2="0" stroke="{sk}" stroke-width="22" stroke-linecap="round"/><line x1="10" y1="-120" x2="30" y2="0" stroke="{sk}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M-30 -260 Q-36 -190 -26 -120 L26 -120 Q36 -190 30 -260Z" fill="{sk}" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-30 -150 L30 -150 L36 -90 L-36 -90Z" fill="#F4F1EA" stroke="{O}" stroke-width="4"/>'
            f'<line x1="-20" y1="-230" x2="-90" y2="-210" stroke="{sk}" stroke-width="18" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-300" r="40" fill="{sk}" stroke="{O}" stroke-width="5"/><path d="M-40 -310 Q0 -360 40 -310" fill="#F4F1EA" stroke="{O}" stroke-width="4"/></g>')


def plough(x, y, s, t, run=1.0):
    sw = 4 * math.sin(t * 5) * run
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate({sw:.1f})">'
            f'<line x1="-260" y1="-200" x2="60" y2="-20" stroke="#7A5232" stroke-width="22" stroke-linecap="round"/>'
            f'<line x1="60" y1="-20" x2="40" y2="-160" stroke="#7A5232" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M40 -30 L160 10 L40 10Z" fill="#8A8E9A" stroke="{O}" stroke-width="5"/></g>')


def mithila(t, gid, cols=SKY, mandap=True):
    """Janaka's court: sky, palace towers, a canopied hall floor."""
    s = [sky(*cols, gid)]
    s.append(f'<circle cx="820" cy="420" r="160" fill="url(#halo)" opacity=".7"/>')
    for x, h in ((90, 520), (300, 640), (780, 640), (990, 520)):
        s.append(f'<rect x="{x-80}" y="{1160-h}" width="160" height="{h}" fill="#E8C99A" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M{x-96} {1160-h} Q{x} {1160-h-160} {x+96} {1160-h}Z" fill="#D9363E" stroke="{O}" stroke-width="5"/>')
        s.append(f'<line x1="{x}" y1="{1160-h-150}" x2="{x}" y2="{1160-h-220}" stroke="{O}" stroke-width="5"/>')
        fl = 14 * math.sin(t * 4 + x)
        s.append(f'<path d="M{x} {1160-h-220} l{60+fl:.0f} 14 l{-60-fl:.0f} 16Z" fill="{ACCENT}" stroke="{O}" stroke-width="3"/>')
        for wy in range(1160 - h + 60, 1120, 110):
            s.append(f'<path d="M{x-26} {wy+60} V{wy+20} Q{x} {wy-10} {x+26} {wy+20} V{wy+60}Z" fill="#7A4A26" stroke="{O}" stroke-width="4"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="#C99A6A"/>')
    s.append('<path d="M0 1160 H1080 V1200 H0Z" fill="#8A5A2E"/>')
    for i in range(7):
        s.append(f'<path d="M{-80+i*190} 1920 L{140+i*150} 1200" stroke="#B0814D" stroke-width="4"/>')
    if mandap:
        s.append('<path d="M0 260 Q270 340 540 300 Q810 340 1080 260 V200 H0Z" fill="#D9363E" stroke="#2B1B3A" stroke-width="5"/>')
        s.append(_mk.garland(0, 540, 300, t) + _mk.garland(540, 1080, 300, t))
    return ''.join(s)


def field(t, gid):
    s = [sky(*SKY, gid)]
    s.append('<circle cx="840" cy="520" r="90" fill="#FFE7B0"/><circle cx="840" cy="520" r="220" fill="url(#halo)"/>')
    s.append('<path d="M-40 1060 L240 900 L460 1010 L700 880 L1120 1000 V1200 H-40Z" fill="#8A7A4A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1100" width="1080" height="820" fill="#9A6A3A"/>')
    for i in range(9):
        y = 1140 + i * 90
        s.append(f'<path d="M0 {y} Q540 {y-20} 1080 {y}" fill="none" stroke="#7A4A26" stroke-width="10"/>')
    s.append(tree(100, 1110, 0.9, t, '#4E8F4A') + tree(980, 1120, 0.8, t, '#4E8F4A'))
    return ''.join(s)


def baby(x, y, s, glow=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle r="{200*glow:.0f}" fill="url(#halo)"/>'
            f'<ellipse cx="0" cy="10" rx="90" ry="50" fill="#F4F1EA" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-90 10 Q0 -20 90 10" fill="#E8C060" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="-70" cy="-20" r="40" fill="#F2C79A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-86 -22 q6 5 12 0 M-66 -22 q6 5 12 0" fill="none" stroke="{O}" stroke-width="3"/><circle cx="-70" cy="-44" r="5" fill="#D0353A"/></g>')


def lotus_bloom(x, y, s, k):
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*k:.2f})">'
    for a in range(-60, 61, 30):
        g += f'<path d="M0 0 Q-34 -70 0 -130 Q34 -70 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="4" transform="rotate({a})"/>'
    return g + '</g>'


def thunderbolt(x, y, s, k):
    if k <= 0: return ''
    return (f'<g opacity="{k:.2f}" transform="translate({x},{y}) scale({s})"><path d="M0 0 L-60 160 L10 160 L-40 340 L110 120 L30 120 L80 0Z" fill="#FFE7B0" stroke="#FFD54A" stroke-width="8"/></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tk = when('कैसे तोड़')
    s = [mithila(t, 'g_hk', DUSK)]
    s.append('<circle cx="540" cy="1100" r="520" fill="url(#halo)" opacity=".8"/>')
    shake = 6 * math.sin(t * 30) * clamp((t - 1.2) / 0.3) * (1 - clamp((t - tk) / 0.2))
    for i, x in enumerate((220, 860)):
        s.append(put(x + shake, 1700, 0.5, king(t, i, 'evil', look=6 if x < 540 else -6)))
    br = clamp((t - tk - 0.6) / 1.0)
    s.append(f'<g transform="translate(540 1030)">' + pinaka(t, 860, bend=0.1 * abs(math.sin(t * 3)), broken=br, glow=0.6) + '</g>')
    if t > tk:
        s.append(f'<g opacity="{clamp((t-tk)/0.4):.2f}">' + put(540, 1760, 0.56, rama(t, pose='grip' if br <= 0 else 'stand', look=0)) + '</g>')
    over = tag('शिव धनुष', 540, 380, popscale(t, a + 0.6) * (1 - clamp((t - tk) / 0.3)), 66, '#FFD54A')
    over += tag('कैसे टूटा?', 540, 380, popscale(t, tk + 0.4), 66, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tm, tj = when('मिथिला', 'intro'), when('जनक', 'intro')
    s = [mithila(t, 'g_in', mandap=False)]
    u = clamp((t - a) / (tj - a + 0.5))
    x0 = 380 + 200 * ease(u)
    walk = 1.0 if u < 1 else 0.0
    s.append(put(x0 - 330, 1790, 0.62, rama(t, walk=walk, look=4)))
    s.append(put(x0 - 160, 1780, 0.6, lakshmana(t, walk=walk, look=4)))
    s.append(put(x0, 1760, 0.7, vishvamitra(t, 'stand', look=4)))
    k = clamp((t - tj + 0.2) / 0.6)
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">' + put(880, 1760, 0.7, janaka(t, 'pray', look=-6)) + '</g>')
    over = source_card('वाल्मीकि रामायण, बालकांड', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tm + 0.3) / 0.4)), 330)
    over += tag('मिथिला', 540, 380, popscale(t, tm) * (1 - clamp((t - tj) / 0.3)), 60, '#FFD54A')
    over += tag('राजा जनक', 840, 380, popscale(t, tj), 56)
    return S.frame('intro', t, ''.join(s), over)


def scene_origin(t):
    a, b = SC['origin']['start'], SC['origin']['end']
    ts, td, tdv = when('भगवान शिव'), when('देवताओं', 'origin'), when('देवरात')
    s = [sky('#141238', '#2E2260', '#5A3A7A', 'g_or'), stars(t, 5, 70, 900)]
    s.append('<path d="M-40 1300 L200 960 L420 1120 L640 880 L880 1100 L1120 960 V1920 H-40Z" fill="#3E3A6A"/>')
    s.append('<path d="M180 990 L200 960 L222 990Z M620 905 L640 880 L662 905Z" fill="#F4F1EA"/>')
    k = popscale(t, ts - 0.2)
    rise = 120 * (1 - ease(clamp((t - ts) / 1.2)))
    s.append(f'<g transform="translate(540 {760+rise:.0f}) scale({max(k,0.01):.2f})">' + pinaka(t, 820, glow=0.9) + '</g>')
    s.append(sparkles(t, seed=4, n=14, area=(120, 960, 400, 1000)))
    if t > td:
        for i, x in enumerate((260, 540, 820)):
            kk = clamp((t - td - i * 0.15) / 0.5)
            s.append(f'<g opacity="{kk:.2f}"><circle cx="{x}" cy="1350" r="130" fill="url(#halo)"/>' + put(x, 1640, 0.42, asura(t, '#F2D3B0', ['#E2A93B', '#3F6FA8', '#C8362E'][i], 'pray', headwear='crown', seed=i)) + '</g>')
    over = tag('भगवान शिव का धनुष', 540, 330, popscale(t, ts), 56, '#FFD54A')
    over += tag('देवरात, जनक जी के पूर्वज', 540, 470, popscale(t, tdv), 48)
    return S.frame('origin', t, ''.join(s), over)


def scene_sita(t):
    a, b = SC['sita']['start'], SC['sita']['end']
    tj, tk, ts = when('जोतते'), when('एक कन्या'), when('सीता', 'sita')
    s = [field(t, 'g_si')]
    u = clamp((t - a) / (tk - a))
    x = 900 - 420 * ease(u)
    s.append(f'<path d="M{x+60:.0f} 1560 L960 1560" stroke="#5A3418" stroke-width="16" stroke-linecap="round"/>')
    s.append(plough(x - 60, 1600, 1.0, t, run=1.0 if u < 1 else 0.0))
    s.append(put(x + 140, 1760, 0.68, janaka(t, 'stand' if u < 1 else 'raise', look=-6)))
    kb = clamp((t - tk + 0.3) / 0.7)
    if kb > 0:
        s.append(lotus_bloom(300, 1520, 1.2, kb * 0.8))
        s.append(baby(300, 1540, 1.5, kb))
        s.append(sparkles(t, seed=6, n=10, area=(150, 520, 1200, 1520)))
    over = tag('हल की रेखा से', 540, 360, popscale(t, tj + 0.4) * (1 - clamp((t - ts) / 0.3)), 56)
    over += tag('सीता', 540, 360, popscale(t, ts), 80, '#FFD54A')
    return S.frame('sita', t, ''.join(s), over)


def scene_vow(t):
    a, b = SC['vow']['start'], SC['vow']['end']
    tp = when('पराक्रम')
    s = [mithila(t, 'g_vw')]
    s.append(put(310, 1780, 0.8, janaka(t, 'raise', look=6)))
    s.append(put(770, 1780, 0.76, sita(t, pose='namaste', look=-4)))
    s.append(f'<g transform="translate(540 760) scale(.55)">' + pinaka(t, 820, glow=0.5 + 0.2 * math.sin(t * 3)) + '</g>')
    over = tag('शर्त: पराक्रम', 540, 360, popscale(t, tp), 64, '#FFD54A')
    return S.frame('vow', t, ''.join(s), over)


def scene_kings(t):
    a, b = SC['kings']['start'], SC['kings']['end']
    tu, ty, tse = when('उठा', 'kings'), when('एक साल'), when('सेना', 'kings')
    s = []
    if t < ty - 0.3:
        s.append(mithila(t, 'g_k1'))
        s.append(f'<g transform="translate(540 1500) scale(.8)">' + pinaka(t, 820) + '</g>')
        for i, x in enumerate((200, 420, 660, 880)):
            strain = math.sin(t * 22 + i) * 6 if t > tu - 0.8 else 0
            s.append(put(x + strain, 1820, 0.42, king(t, i, 'evil' if t > tu - 0.8 else 'stand', look=0)))
        over = tag('हिला तक न सके', 540, 360, popscale(t, tu), 58, '#FFD54A')
    else:
        s.append(mithila(t, 'g_k2', DUSK, mandap=False))
        for i in range(9):
            ang = i / 9 * math.pi
            xx = 540 + 470 * math.cos(ang + t * 0.15); yy = 1560 + 120 * math.sin(ang)
            s.append(put(xx, yy + 120, 0.42, king(t, i, 'raise', look=0)))
        if t > tse - 0.3:
            k = clamp((t - tse + 0.3) / 0.6)
            s.append(f'<rect width="1080" height="1920" fill="#FFE7B0" opacity="{0.35*k*(1-clamp((t-tse-0.6)/0.8)):.2f}"/>')
            s.append(sparkles(t, seed=9, n=20, area=(60, 1020, 200, 1200)))
        over = tag('एक साल घेरा', 540, 360, popscale(t, ty), 58)
        over += tag('देवताओं की सेना', 540, 500, popscale(t, tse), 52, '#FFD54A')
    return S.frame('kings', t, ''.join(s), over)


def scene_cart(t):
    a, b = SC['cart']['start'], SC['cart']['end']
    ta, tp = when('आठ पहियों'), when('पाँच हज़ार')
    s = [mithila(t, 'g_ct')]
    u = clamp((t - a) / (b - a - 0.6))
    cx = 1300 - 700 * ease(u)
    s.append(f'<line x1="{cx-420:.0f}" y1="1300" x2="-100" y2="1250" stroke="#C9A060" stroke-width="10"/>')
    for i in range(14):
        px = cx - 470 - i * 66
        if -60 < px < 1140:
            s.append(puller(px, 1520 - (i % 2) * 40, 0.8, t, i))
    s.append(bow_chest(cx, 1500, 0.68, t, run=1.0 - u))
    over = tag('आठ पहिये', 540, 360, popscale(t, ta), 58, '#FFD54A')
    if t > tp:
        n = int(5000 * ease(clamp((t - tp) / 1.4)))
        over += tag(f'{n} लोग', 540, 500, popscale(t, tp), 60)
    return S.frame('cart', t, ''.join(s), over)


def scene_lift(t):
    a, b = SC['lift']['start'], SC['lift']['end']
    tv, tb, tk = when('वत्स राम'), when('बीच से', 'lift'), when('खेल खेल')
    s = [mithila(t, 'g_lf')]
    s.append(put(160, 1780, 0.62, vishvamitra(t, 'raise' if t < tb else 'stand', look=6)))
    s.append(put(930, 1780, 0.62, janaka(t, 'pray', look=-6)))
    lid = clamp((t - tb + 1.6) / 0.8)
    s.append(bow_chest(540, 1820, 0.5, t, lid=lid))
    lift = ease(clamp((t - tk) / 1.0))
    s.append(put(540, 1700, 0.72, rama(t, pose='grip' if t > tb - 0.3 else 'stand', look=0)))
    by = 1790 - 330 * lift
    if t > tb - 0.6:
        s.append(f'<g transform="translate(540 {by:.0f}) scale(.72)">' + pinaka(t, 820, glow=0.3 + 0.4 * lift) + '</g>')
    over = tag('वत्स राम', 540, 360, popscale(t, tv) * (1 - clamp((t - tk) / 0.3)), 58)
    over += tag('खेल खेल में', 540, 360, popscale(t, tk), 62, '#FFD54A')
    return S.frame('lift', t, ''.join(s), over)


def scene_break(t):
    a, b = SC['break']['start'], SC['break']['end']
    tpr, tkh, ttt = when('प्रत्यंचा'), when('खींचा'), when('बीच से टूट')
    s = [mithila(t, 'g_bk', DUSK)]
    for i in range(10):
        s.append(put(60 + i * 106, 1900, 0.3, king(t, i, 'stand', look=0)))
    s.append('<circle cx="540" cy="1050" r="480" fill="url(#halo)" opacity=".8"/>')
    pull = ease(clamp((t - tkh) / 0.8))
    strung = clamp((t - tpr) / 0.5)
    s.append(put(400, 1640, 0.7, rama(t, pose='pull' if t > tkh else 'grip', look=-4)))
    br = clamp((t - ttt) / 1.2)
    bend = 0.3 + 0.7 * pull
    s.append(f'<g transform="translate(424 1190) rotate(-90) scale(.7)">' + pinaka(t, 820, bend=bend, strung=strung, broken=br, glow=0.5, draw=pull, D=70) + '</g>')
    if br > 0:
        fl = 1 - clamp((t - ttt) / 0.5)
        s.append(f'<rect width="1080" height="1920" fill="#FFF8E0" opacity="{0.8*fl:.2f}"/>')
    over = tag('प्रत्यंचा', 540, 360, popscale(t, tpr) * (1 - clamp((t - ttt) / 0.3)), 58)
    over += tag('धनुष टूटा!', 540, 360, popscale(t, ttt + 0.2), 72, '#FFD54A')
    return S.frame('break', t, ''.join(s), over)


def scene_thunder(t):
    a, b = SC['thunder']['start'], SC['thunder']['end']
    tb, tm = when('बिजली कड़कने'), when('सब मूर्छित')
    shake = 14 * math.sin(t * 40) * (1 - clamp((t - tb - 0.5) / 2.5))
    s = [f'<g transform="translate({shake:.1f} {shake*0.5:.1f})">', mithila(t, 'g_th', DUSK)]
    s.append(thunderbolt(300, 200, 1.0, abs(math.sin(t * 9)) * (1 - clamp((t - tb - 1.5) / 1.0))))
    s.append(thunderbolt(780, 260, 0.8, abs(math.sin(t * 7 + 1)) * (1 - clamp((t - tb - 1.5) / 1.0))))
    faint = ease(clamp((t - tm) / 0.8))
    for i, x in enumerate((90, 230, 850, 990)):
        s.append(f'<g transform="rotate({-80*faint if x<540 else 80*faint:.0f} {x} 1880)">' + put(x, 1880, 0.32, king(t, i, 'stand')) + '</g>')
    s.append(put(380, 1700, 0.5, vishvamitra(t, 'stand', look=4)))
    s.append(put(700, 1700, 0.5, janaka(t, 'stand', look=-4)))
    s.append(put(470, 1760, 0.44, rama(t, look=2)) + put(600, 1770, 0.42, lakshmana(t, look=-2)))
    s.append('</g>')
    over = tag('धरती काँपी', 540, 360, popscale(t, when('धरती काँप')), 62, '#FFD54A')
    over += tag('सिर्फ चार सजग', 540, 500, popscale(t, tm + 0.3), 52)
    return S.frame('thunder', t, ''.join(s), over)


def scene_janaka(t):
    a, b = SC['janaka']['start'], SC['janaka']['end']
    tk, td, ta = when('जनक कुल'), when('दशरथ'), when('अयोध्या', 'janaka')
    s = [mithila(t, 'g_jn')]
    if t < td - 0.3:
        s.append(put(230, 1780, 0.74, janaka(t, 'raise', look=6, glow=0.3)))
        s.append(put(560, 1780, 0.72, rama(t, pose='namaste', look=4)))
        s.append(put(860, 1780, 0.7, sita(t, pose='namaste', look=-4)))
        s.append(petals(t, seed=3, n=16))
    else:
        u = ease(clamp((t - td) / 2.5))
        s.append(f'<path d="M-40 1500 Q540 1440 1120 1500 L1120 1920 H-40Z" fill="#B0814D"/>')
        s.append(_sv.chariot(-200 + 1100 * u, 1640, 1.1, t, run=1.0))
    over = tag('जनक कुल का यश', 540, 360, popscale(t, tk) * (1 - clamp((t - td + 0.3) / 0.3)), 56, '#FFD54A')
    over += tag('दूत अयोध्या की ओर', 540, 360, popscale(t, ta), 54)
    return S.frame('janaka', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tm, tv, tg = when('मार्गशीर्ष'), when('विवाह पंचमी', 'end'), when('शुभकामनाएँ')
    s = [mithila(t, 'g_en')]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".9"/>')
    s.append(put(400, 1780, 0.8, rama(t, pose='namaste', look=4)))
    s.append(put(690, 1780, 0.78, sita(t, pose='namaste', look=-4)))
    s.append(f'<path d="M420 {1780-0.8*560:.0f} Q545 {1780-0.78*420:.0f} 670 {1780-0.78*560:.0f}" fill="none" stroke="#F7A01E" stroke-width="14" stroke-dasharray="2 18" stroke-linecap="round"/>')
    s.append(diya(140, 1820, 1.1, t, seed=1) + diya(940, 1820, 1.1, t, seed=2))
    s.append(petals(t, seed=8, n=24))
    over = tag('मार्गशीर्ष शुक्ल पंचमी', 540, 330, popscale(t, tm) * (1 - clamp((t - tg + 0.3) / 0.3)), 52)
    over += tag('विवाह पंचमी', 540, 330, popscale(t, tg), 70, '#FFD54A')
    kc = clamp((t - (b - 4.0)) / 0.5)
    over += source_card('वाल्मीकि रामायण, बालकांड 66 से 67', kc, 480) if kc > 0 else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'origin': scene_origin, 'sita': scene_sita, 'vow': scene_vow, 'kings': scene_kings,
          'cart': scene_cart, 'lift': scene_lift, 'break': scene_break, 'thunder': scene_thunder, 'janaka': scene_janaka, 'end': scene_end}
