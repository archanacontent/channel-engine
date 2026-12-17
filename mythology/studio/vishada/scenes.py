import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_sh = _load('shscenes', '/home/claude/shivaratri/scenes.py')
_kh = _load('khscenes', '/home/claude/khandoba/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
krishna, bow_arrow, white_horse, conch, hanuman = _dr.krishna, _sh.bow_arrow, _kh.white_horse, _dg.conch, _hn.hanuman
rays, shake = _dg.rays, _dg.shake

S = Story('/home/claude/vishada/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# krishna palette (brand.yaml): Gita topic; the previous video used hanuman
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
DAWN = ('#1E2A5A', '#5A6AA8', '#E8B07A')
AR_SKIN, AR_CLOTH = '#D9A877', '#F2C230'


# ---------------- characters and props (reusable) ----------------
def bow(x, y, s=1.0, ang=-90):
    """Gandiva: a bow with no arrow, grip at x,y; ang=-90 stands it upright."""
    return bow_arrow(x, y, s, ang, 0.0, arrow=False)


def arjuna(t, pose='stand', bow_k=1.0, look=0, expr='calm'):
    """Arjuna: Kuru prince in yellow with a crown. Feet at 0,0.
    pose: stand (bow upright in left hand), raise (bow lifted high), sad (bow hangs low), pray (no bow).
    bow_k 0..1 fades the bow (0 hides it)."""
    base = {'stand': 'stand', 'raise': 'raise', 'sad': 'stand', 'pray': 'pray'}[pose]
    g = asura(t, AR_SKIN, AR_CLOTH, base, headwear='crown', seed=2, look=look, expr=expr)
    if bow_k > 0 and pose == 'stand':
        g += f'<g opacity="{bow_k:.2f}">{bow(-100, -398, 0.9)}</g>'
    elif bow_k > 0 and pose == 'raise':
        g += f'<g opacity="{bow_k:.2f}">{bow(210, -770, 0.95, -100)}</g>'
    elif bow_k > 0 and pose == 'sad':
        g += f'<g opacity="{bow_k:.2f}">{bow(-100, -380, 0.9, -60)}</g>'
    return g


def bhishma(t, pose='stand', look=0): return asura(t, '#E6B88E', '#F4F1EA', pose, beard=True, headwear='crown', seed=5, look=look)
def drona(t, pose='stand', look=0): return asura(t, '#D9A877', '#E8913A', pose, beard=True, headwear='turban', seed=6, look=look)
def dhritarashtra(t, look=0): return asura(t, '#E6B88E', '#7A3A8A', 'stand', beard=True, headwear='crown', seed=8, look=look)
def sanjaya(t, pose='stand', look=0): return asura(t, '#C98F62', '#F4F1EA', pose, headwear='turban', seed=9, look=look)


def flag(x, y, h, t, col='#C8202E', w=110, inner=''):
    """Pole with a waving triangular pennant; inner is drawn on the cloth (centre at x+w*0.4, y-h+40)."""
    wv = 12 * math.sin(t * 5 + x)
    g = f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}" stroke="{O}" stroke-width="10"/><line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}" stroke="#8A5A2E" stroke-width="5"/>'
    g += f'<path d="M{x} {y-h} Q{x+w*0.5} {y-h+wv-10:.0f} {x+w} {y-h+40+wv:.0f} Q{x+w*0.5} {y-h+70+wv:.0f} {x} {y-h+90}Z" fill="{col}" stroke="{O}" stroke-width="4"/>'
    return g + inner


def soldier(t, x, y, s, col, seed=0, flip=1):
    """Small foot soldier silhouette with a spear and a shield."""
    b = 4 * math.sin(t * 3 + seed)
    return (f'<g transform="translate({x:.0f},{y+b:.0f}) scale({s*flip:.2f} {s:.2f})">'
            f'<rect x="-22" y="-120" width="44" height="80" rx="16" fill="{col}" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-16" y="-44" width="12" height="44" fill="{O}"/><rect x="4" y="-44" width="12" height="44" fill="{O}"/>'
            f'<circle cx="0" cy="-142" r="24" fill="#C98F62" stroke="{O}" stroke-width="4"/><path d="M-24 -150 Q0 -186 24 -150Z" fill="#B8862B" stroke="{O}" stroke-width="3"/>'
            f'<line x1="30" y1="-30" x2="30" y2="-230" stroke="{O}" stroke-width="6"/><path d="M30 -250 L40 -226 L20 -226Z" fill="#D8E2EA" stroke="{O}" stroke-width="3"/>'
            f'<circle cx="-24" cy="-90" r="22" fill="#8A5A2E" stroke="{O}" stroke-width="4"/></g>')


def army(t, x0, x1, y, rows=3, col='#C8362E', seed=1, flip=1, s=0.7, flags=True):
    """Rows of soldiers between x0 and x1 with banners; farther rows are smaller and higher."""
    r = random.Random(seed); g = ''
    for row in range(rows):
        sc = s * (0.6 + 0.2 * row); yy = y + row * 70
        n = int(abs(x1 - x0) / (70 * sc)) + 1
        for i in range(n):
            x = x0 + (x1 - x0) * i / max(1, n - 1) + r.uniform(-8, 8)
            if flags and row == 0 and i % 4 == 1:
                g += flag(x, yy - 60, 260 * sc, t, col, 90 * sc)
            g += soldier(t, x, yy, sc, col if (i + row) % 2 else '#4A3A3A', seed + i, flip)
    return g


def wheel(x, y, r, t, spin=1.0):
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({t*160*spin:.1f})"><circle r="{r}" fill="none" stroke="{O}" stroke-width="{r*0.22:.0f}"/><circle r="{r}" fill="none" stroke="#B8862B" stroke-width="{r*0.13:.0f}"/>'
    g += ''.join(f'<line x1="0" y1="0" x2="{r*math.cos(i*math.pi/4):.0f}" y2="{r*math.sin(i*math.pi/4):.0f}" stroke="#7A4A26" stroke-width="9"/>' for i in range(8))
    return g + f'<circle r="{r*0.2:.0f}" fill="#E2A93B" stroke="{O}" stroke-width="4"/></g>'


def ape_banner(x, y, t, h=760, glow=0.0):
    """Arjuna's kapidhvaja: a tall pole with a pennant carrying Hanuman (Gita 1.20). Pole foot at x,y."""
    wv = 14 * math.sin(t * 4)
    g = f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}" stroke="{O}" stroke-width="14"/><line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}" stroke="#B8862B" stroke-width="7"/>'
    if glow > 0: g += f'<circle cx="{x+120}" cy="{y-h+110}" r="{170+10*math.sin(t*5):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M{x} {y-h} Q{x+140} {y-h+wv-20:.0f} {x+250} {y-h+100+wv:.0f} Q{x+140} {y-h+200+wv:.0f} {x} {y-h+220}Z" fill="#C8202E" stroke="{O}" stroke-width="6"/>'
    g += f'<g transform="translate({x+95},{y-h+182+wv*0.5:.0f}) scale(0.19)">{hanuman(t, pose="stand", look=4)}</g>'
    return g


def chariot(t, back='', front='', run=0.0, horses=2, banner=True, glow=0.0, floor=''):
    """Arjuna's chariot facing right with white horses (Gita 1.14). Origin at the wheel's ground point.
    back: SVG of the standing warrior (feet at 0,-150 in chariot space). front: SVG of the charioteer, upper body above the rail.
    floor: SVG drawn on the chariot floor behind the rail (dropped weapons)."""
    g = ''
    for i in reversed(range(horses)):
        g += put(380 + i * 70, -10 - i * 34, 0.5, white_horse(t + i * 0.4, run))
    g += f'<path d="M150 -170 L330 -190" stroke="{O}" stroke-width="16"/><path d="M150 -170 L330 -190" stroke="#B8862B" stroke-width="8"/>'
    if banner: g += ape_banner(-230, -150, t, glow=glow)
    g += f'<clipPath id="chclip"><rect x="-600" y="-1600" width="1200" height="1460"/></clipPath><g clip-path="url(#chclip)">{back}</g>' + floor + front
    g += f'<path d="M-260 -380 L210 -380 L180 -130 L-240 -130Z" fill="#E2A93B" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-250 -330 L200 -330" stroke="#C8202E" stroke-width="14"/><path d="M-246 -190 L186 -190" stroke="#8A5A2E" stroke-width="8"/>'
    for i in range(5): g += f'<circle cx="{-200+i*90}" cy="-262" r="14" fill="#FFE08A" stroke="{O}" stroke-width="3"/>'
    g += wheel(-40, -110, 110, t, run)
    return g


def in_chariot(t, arj='', kr='', run=0.0, **kw):
    """Chariot with Arjuna standing at the back and Krishna driving at the front."""
    back = put(-90, -260, 0.62, arj) if arj else ''
    front = put(150, -250, 0.5, kr) if kr else ''
    return chariot(t, back, front, run, **kw)


def ring_waves(x, y, t, t0, col='#FFF4C2'):
    """Sound rings spreading from a conch."""
    if t < t0: return ''
    g = ''
    for i in range(4):
        ph = ((t - t0) * 0.9 + i / 4) % 1
        g += f'<circle cx="{x}" cy="{y}" r="{40+360*ph:.0f}" fill="none" stroke="{col}" stroke-width="{10*(1-ph):.1f}" opacity="{(1-ph)*0.8:.2f}"/>'
    return g


def x_icon(kind, x, y, k, crossed=0.0):
    """Round icon (win, crown, jewels, worlds) with a red cross drawn by crossed 0..1."""
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="96" fill="#1E2A5A" stroke="#FFD54A" stroke-width="7"/>'
    if kind == 'win':
        g += f'<path d="M-44 -50 L44 -50 L36 0 Q0 30 -36 0Z" fill="#FFD54A" stroke="{O}" stroke-width="5"/><rect x="-10" y="16" width="20" height="26" fill="#FFD54A" stroke="{O}" stroke-width="4"/><rect x="-34" y="40" width="68" height="16" rx="5" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
    elif kind == 'crown':
        g += f'<path d="M-56 30 L-62 -40 L-30 -10 L0 -56 L30 -10 L62 -40 L56 30Z" fill="#FFD54A" stroke="{O}" stroke-width="5"/><circle cx="0" cy="0" r="10" fill="#C8202E" stroke="{O}" stroke-width="3"/>'
    elif kind == 'jewels':
        for dx, dy, c in ((-30, 10, '#4FC3F7'), (26, 14, '#C8202E'), (0, -26, '#7FD36A')):
            g += f'<path d="M{dx} {dy-30} L{dx+24} {dy-6} L{dx} {dy+26} L{dx-24} {dy-6}Z" fill="{c}" stroke="{O}" stroke-width="4"/>'
    else:
        for i, c in enumerate(('#F2C230', '#5FA8E8', '#7A4A8A')):
            g += f'<circle cx="0" cy="{-48+i*48}" r="26" fill="{c}" stroke="{O}" stroke-width="4"/>'
    if crossed > 0:
        L = 70 * crossed
        g += f'<line x1="-70" y1="-70" x2="{-70+2*L:.0f}" y2="{-70+2*L:.0f}" stroke="#E8302E" stroke-width="16" stroke-linecap="round"/>'
    return g + '</g>'


def battle_bg(t, gid, cols=SKY, armies=True, sun=True):
    s = [sky(*cols, gid)]
    if sun: s.append('<circle cx="820" cy="520" r="260" fill="url(#sunglow)"/><circle cx="820" cy="520" r="80" fill="#FFE8A0" opacity=".9"/>')
    s.append(f'<path d="M0 1120 L240 1040 L520 1110 L780 1030 L1080 1100 V1300 H0Z" fill="#1E3A5A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="{GROUND}"/>')
    s.append(f'<rect x="0" y="1240" width="1080" height="30" fill="#24583C"/>')
    if armies:
        s.append(army(t, -40, 330, 1250, 2, '#C8362E', 3, 1, 0.75))
        s.append(army(t, 750, 1120, 1250, 2, '#2F6FB5', 4, -1, 0.75))
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [battle_bg(t, 'g_hk')]
    tm = when('मना', 'hook')
    slip = ease((t - tm + 0.2) / 0.9)
    s.append(put(540, 1780, 0.95, arjuna(t, 'sad', bow_k=0, look=-3)))
    # Gandiva sliding down and falling away from the left hand
    bx, by = 445 + 30 * slip, 1405 + 330 * slip
    s.append(f'<g transform="translate({bx:.0f},{by:.0f}) rotate({-90+70*slip:.0f})">{bow(0, 0, 0.9, 0)}</g>')
    over = tag('कुरुक्षेत्र', 540, 300, popscale(t, a + 0.3), 60)
    k = popscale(t, tm)
    if k > 0:
        over += f'<g transform="translate(860 560) scale({k:.2f})"><circle r="90" fill="#FFD54A" stroke="{O}" stroke-width="7"/><text y="40" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="120" fill="#2B1055">?</text></g>'
    return S.frame('hook', t, ''.join(s), over)


def scene_field(t):
    a, b = SC['field']['start'], SC['field']['end']
    ta = when('आमने-सामने')
    if t < ta - 0.2:
        s = [sky('#1A1030', '#3C2668', '#6A4A8A', 'g_fd'), '<rect x="0" y="1300" width="1080" height="620" fill="#3A2240"/>']
        s.append('<rect x="80" y="1060" width="920" height="40" rx="10" fill="#7A3A8A" stroke="#2B1B3A" stroke-width="5"/>')
        for x in (140, 940): s.append(f'<rect x="{x-30}" y="500" width="60" height="800" fill="#5A3A6A" stroke="{O}" stroke-width="5"/>')
        s.append(put(330, 1760, 0.85, dhritarashtra(t, look=4)))
        s.append(put(760, 1760, 0.8, sanjaya(t, 'raise' if t > when('संजय') else 'stand', look=-4)))
        # Sanjaya's vision: the field appears in a glowing circle
        kv = clamp((t - when('कुरुक्षेत्र में क्या')) / 0.6)
        over = source_card('भगवद गीता, अध्याय 1', popscale(t, when('पहले अध्याय')), y=330) if t < when('कुरुक्षेत्र में क्या') else ''
        if kv > 0:
            r = 220 * kv
            over += (f'<clipPath id="vis"><circle cx="540" cy="520" r="{r:.0f}"/></clipPath><circle cx="540" cy="520" r="{r+16:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="6"/>'
                     f'<g clip-path="url(#vis)"><g transform="translate(540 520) scale(0.4) translate(-540 -1100)">{battle_bg(t, "g_fdv")}</g></g>')
        return S.frame('field', t, ''.join(s), over)
    s = [battle_bg(t, 'g_fd2', armies=False)]
    u = ease((t - ta + 0.2) / 2.0)
    s.append(army(t, -400 + 360 * u, -40 + 360 * u, 1250, 3, '#C8362E', 3, 1, 0.8))
    s.append(army(t, 1120 - 360 * u, 1480 - 360 * u, 1250, 3, '#2F6FB5', 4, -1, 0.8))
    over = tag('कौरव', 230, 900, popscale(t, ta + 0.4), 50) + tag('पांडव', 850, 900, popscale(t, ta + 0.6), 50)
    return S.frame('field', t, ''.join(s), over)


def scene_conch(t):
    a, b = SC['conch']['start'], SC['conch']['end']
    u = ease((t - a) / 2.4)
    th = when('हनुमान जी')
    run = 1.0 if u < 1 else 0.0
    s = [battle_bg(t, 'g_cn')]
    blow_k = when('पांचजन्य'); blow_a = when('देवदत्त')
    kr = krishna(t, pose='reach' if blow_k < t < th else 'stand')
    ar = arjuna(t, 'raise' if blow_a < t < th else 'stand')
    x = -500 + 900 * u
    s.append(put(x, 1560, 0.85, in_chariot(t, ar, kr, run, glow=clamp((t - th) / 0.4))))
    over = ''
    if blow_k < t < th:
        over += conch(x + 0.85 * (150 + 0.5 * 256), 1560 + 0.85 * (-250 - 0.5 * 540), 0.9)
        over += ring_waves(x + 0.85 * 290, 1560 + 0.85 * (-520), t, blow_k)
        over += tag('पांचजन्य', 760, 360, popscale(t, blow_k), 54)
    if blow_a < t < th:
        over += ring_waves(x + 0.85 * 40, 1560 + 0.85 * (-760), t, blow_a, '#FFD54A')
        over += tag('देवदत्त', 330, 470, popscale(t, blow_a), 54)
    if t >= th:
        over += tag('ध्वजा पर हनुमान जी', 540, 300, popscale(t, th), 50)
    return S.frame('conch', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tb = when('दोनों सेनाओं के बीच')
    u = ease((t - tb) / 3.5)
    s = [battle_bg(t, 'g_ak', armies=False)]
    s.append(army(t, -100, 260, 1250, 3, '#C8362E', 3, 1, 0.8))
    s.append(army(t, 820, 1180, 1250, 3, '#2F6FB5', 4, -1, 0.8))
    ar = arjuna(t, 'raise' if t > when('धनुष', 'ask') else 'stand', look=4)
    kr = krishna(t, pose='stand')
    s.append(put(80 + 270 * u, 1620, 0.72, in_chariot(t, ar, kr, 1.0 if 0 < u < 1 else 0.0)))
    over = ''
    if t > tb:
        k = clamp((t - tb) / 0.4)
        over += f'<g opacity="{k:.2f}"><path d="M420 1080 L660 1080" stroke="#FFD54A" stroke-width="12" stroke-dasharray="26 18" stroke-dashoffset="{-t*60:.0f}"/><path d="M660 1056 L700 1080 L660 1104Z" fill="#FFD54A"/></g>'
        over += tag('दोनों सेनाओं के बीच', 540, 300, popscale(t, tb), 50)
    if t > when('लड़ना', 'ask'):
        over = tag('किन से लड़ना है?', 540, 300, popscale(t, when('लड़ना', 'ask')), 54)
    return S.frame('ask', t, ''.join(s), over)


KIN = ['दादा', 'गुरु', 'मामा', 'भाई', 'बेटे', 'पोते', 'मित्र']


def scene_see(t):
    a, b = SC['see']['start'], SC['see']['end']
    tk = when('दादा')
    s = [battle_bg(t, 'g_se', armies=False, sun=t < tk - 0.2)]
    s.append(army(t, -40, 1120, 1240, 2, '#C8362E', 7, -1, 0.7))
    if t < tk - 0.2:
        p = ease((t - a) / 1.2)
        s.append(put(330, 1790, 0.85, bhishma(t, look=4)))
        s.append(put(760, 1790, 0.85, drona(t, look=-4)))
        s.append(put(-260 + 300 * p, 1900, 0.75, in_chariot(t, arjuna(t, 'stand', look=4), krishna(t), 1 - p, banner=False, horses=0)))
        over = tag('भीष्म', 330, 820, popscale(t, when('भीष्म')), 52) + tag('द्रोण', 760, 820, popscale(t, when('द्रोण')), 52)
        return S.frame('see', t, ''.join(s), over)
    # faces of kin pop up one by one across the field
    s.append(put(540, 1930, 0.9, in_chariot(t, arjuna(t, 'sad', look=0), krishna(t), 0.0, banner=False, horses=0)))
    over = ''
    for i, w in enumerate(KIN):
        tw = when(w, 'see')
        k = popscale(t, tw)
        if k <= 0: continue
        x = 180 + (i % 4) * 240; y = 520 + (i // 4) * 330
        if i >= 4: x += 120
        fig = [bhishma, drona, lambda t_, **kw: asura(t_, '#D9A877', '#3E8E5A', 'stand', beard=True, headwear='turban', seed=3, **kw),
               lambda t_, **kw: asura(t_, '#E6B88E', '#7A3A8A', 'stand', headwear='crown', seed=4, **kw),
               lambda t_, **kw: asura(t_, '#D9A877', '#C8362E', 'stand', headwear='crown', seed=10, **kw),
               lambda t_, **kw: asura(t_, '#E6B88E', '#2F6FB5', 'stand', headwear='turban', seed=11, **kw),
               lambda t_, **kw: asura(t_, '#C98F62', '#E8913A', 'stand', headwear='crown', seed=12, **kw)][i]
        over += (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="110" fill="#F4E4C1" stroke="#FFD54A" stroke-width="7"/>'
                 f'<clipPath id="kc{i}"><circle r="104"/></clipPath><g clip-path="url(#kc{i})">{put(0, 470, 0.62, fig(t))}</g></g>')
        over += tag(w, x, y + 150, k, 44)
    return S.frame('see', t, ''.join(s), over)


def scene_body(t):
    a, b = SC['body']['start'], SC['body']['end']
    tf = when('फिसलने'); ts = when('त्वचा')
    tr = clamp((t - when('काँपने')) / 0.4)
    s = [sky(*DAWN, 'g_bd'), f'<rect x="0" y="1500" width="1080" height="420" fill="{GROUND}"/>']
    if t > ts: s.append(f'<circle cx="540" cy="1000" r="{520+20*math.sin(t*7):.0f}" fill="url(#cursglow)" opacity="{clamp((t-ts)/0.5):.2f}"/>')
    s.append(f'<g transform="{shake(t, 0.5*tr)}">{put(540, 2050, 1.35, arjuna(t, "sad", bow_k=0, look=0))}</g>')
    slip = ease((t - tf) / 1.2)
    bx, by = 540 - 135 + 20 * slip, 2050 - 1.35 * 380 + 420 * slip
    s.append(f'<g transform="translate({bx:.0f},{by:.0f}) rotate({-60+55*slip:.0f})">{bow(0, 0, 1.2, 0)}</g>')
    # sweat drops
    if t > when('मुँह सूख'):
        for i in range(5):
            ph = ((t - a) * 0.8 + i / 5) % 1
            x = 470 + i * 34; y = 2050 - 1.35 * 760 + 160 * ph
            s.append(f'<path d="M{x} {y:.0f} q8 14 0 22 q-8 -8 0 -22Z" fill="#BFE8FF" stroke="{O}" stroke-width="2" opacity="{1-ph:.2f}"/>')
    over = tag('गांडीव', 540, 300, popscale(t, tf), 60)
    if t < tf: over = tag('मुँह सूखा, शरीर काँपा', 540, 300, popscale(t, when('मुँह सूख')), 50)
    return S.frame('body', t, ''.join(s), over)


def scene_refuse(t):
    a, b = SC['refuse']['start'], SC['refuse']['end']
    s = [sky(*SKY, 'g_rf'), f'<rect x="0" y="1480" width="1080" height="440" fill="{GROUND}"/>']
    s.append(put(320, 1840, 0.85, arjuna(t, 'pray', look=6)))
    s.append(put(780, 1840, 0.85, krishna(t, pose='stand')))
    tl = when('तीनों लोकों')
    over = ''
    if t < tl:
        for i, (w, kind) in enumerate((('जीत', 'win'), ('राज्य', 'crown'), ('सुख', 'jewels'))):
            tw = when(w, 'refuse')
            over += x_icon(kind, 240 + i * 300, 520, popscale(t, tw), clamp((t - tw - 0.4) / 0.3))
    else:
        over += x_icon('worlds', 540, 540, popscale(t, tl) * 1.4, clamp((t - tl - 1.2) / 0.4))
        over += tag('तीनों लोक', 540, 300, popscale(t, tl), 54)
    return S.frame('refuse', t, ''.join(s), over)


def scene_sit(t):
    a, b = SC['sit']['start'], SC['sit']['end']
    tb = when('बैठ'); tn = when('मैं नहीं लड़ूँगा'); tc = when('चुप')
    sit = ease((t - tb + 0.3) / 0.8)
    s = [battle_bg(t, 'g_st', cols=DAWN)]
    drop = ease((t - when('धनुष', 'sit')) / 0.7)
    floor = ''
    if drop > 0:
        floor = (f'<g transform="translate({-40+60*drop:.0f},{-560+300*drop:.0f}) rotate({-90+90*drop:.0f})">{bow(0, 0, 0.7, 0)}</g>'
                 + ''.join(f'<line x1="{-200+i*24}" y1="{-560+330*drop-i*6:.0f}" x2="{-40+i*24}" y2="{-600+330*drop-i*6:.0f}" stroke="#E9E2D0" stroke-width="7"/>' for i in range(3)))
    arj = put(-90, -260 + 260 * sit, 0.62, arjuna(t, 'pray' if t > tn else 'stand', bow_k=1 - drop, look=-2))
    kr = put(150, -250, 0.5, krishna(t))
    s.append(put(540, 1640, 1.05, chariot(t, arj, kr, 0.0, floor=floor)))
    over = source_card('गीता 1.47', popscale(t, when('आख़िरी श्लोक')), y=330) if t < tn else ''
    if t > tn:
        over += f'<g transform="translate(540 360) scale({popscale(t, tn):.2f})"><rect x="-300" y="-90" width="600" height="150" rx="40" fill="#FFFFFF" stroke="{O}" stroke-width="6"/><path d="M-40 60 L0 120 L30 60Z" fill="#FFFFFF" stroke="{O}" stroke-width="6"/><path d="M-36 56 L28 56" stroke="#FFFFFF" stroke-width="10"/><text y="12" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#2B1055">{"मैं नहीं लड़ूँगा" if t < tc else "..."}</text></g>'
        over += source_card('गीता 2.9', popscale(t, tn + 0.3), y=600)
    return S.frame('sit', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tg = when('गीता का उपदेश')
    s = [sky(*SKY, 'g_en'), stars(t, 5, 40, 700), f'<rect x="0" y="1500" width="1080" height="420" fill="{GROUND}"/>']
    s.append(f'<circle cx="660" cy="1150" r="{480+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(rays(660, 1150, t, o=0.25 * clamp((t - a) / 1.0)))
    s.append(put(700, 1860, 0.95, krishna(t, pose='point' if t > when('बोलते') else 'stand')))
    s.append(put(290, 1900, 0.7, arjuna(t, 'pray', look=6)))
    over = label('गीता का उपदेश', 400, clamp((t - tg) / 0.4), 110)
    if t > tg:
        over += (f'<g transform="translate(540 600) scale({popscale(t, tg + 0.3):.2f})"><rect x="-200" y="-110" width="400" height="220" rx="14" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
                 + ''.join(f'<line x1="-150" y1="{-50+i*40}" x2="{150-(i%2)*60}" y2="{-50+i*40}" stroke="#B89A72" stroke-width="8" stroke-linecap="round"/>' for i in range(4)) + '</g>')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'field': scene_field, 'conch': scene_conch, 'ask': scene_ask, 'see': scene_see,
          'body': scene_body, 'refuse': scene_refuse, 'sit': scene_sit, 'end': scene_end}
