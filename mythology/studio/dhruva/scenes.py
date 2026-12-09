import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_ls = _load('lsscenes', '/home/claude/lakshmi/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
narada, putf, closed_eyes = _sv.narada, _sv.putf, _sv.closed_eyes
prince, tree, throne, gold_palace, house, lotus = _hn.prince, _pr.tree, _pr.throne, _ls.gold_palace, _ls.house, _br.lotus

S = Story('/home/claude/dhruva/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# vishnu palette (brand.yaml); sages was used for the previous video
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
NIGHT = ('#050B1E', '#0B2447', '#19376D')
WARM = ('#19376D', '#576CBC', '#F2C98A')
FOREST = '#2E5A4A'
DH_SKIN = '#E6B88E'


# ---------------- characters (reusable) ----------------
def dhruva(t, pose='stand', walk=0.0, look=0, mouth='smile', eyes='open'):
    """Dhruva, the five-year-old prince: draw at about 0.6 of an adult's scale. Feet at 0,0."""
    g = prince(t, DH_SKIN, pose=pose, walk=walk, look=look, seed=2, mouth=mouth, bow=False)
    if eyes == 'closed': g += closed_eyes(DH_SKIN, xs=(-23, 23), hy=-698)
    return g


def dhruva_oneleg(t, glow=0.0):
    """Dhruva standing on one leg in namaste, eyes closed (Bhagavata 4.8.76)."""
    g = ''
    if glow > 0: g += f'<ellipse cx="0" cy="-440" rx="{300*glow+60:.0f}" ry="{520*glow+80:.0f}" fill="url(#halo)" opacity="{min(1,glow):.2f}"/>'
    body = dhruva(t, 'namaste', eyes='closed')
    g += f'<defs><clipPath id="oneleg"><rect x="-400" y="-1200" width="800" height="1012"/></clipPath></defs><g clip-path="url(#oneleg)">{body}</g>'
    g += ln(24, -200, 30, -12, 34, DH_SKIN) + f'<ellipse cx="46" cy="-2" rx="32" ry="14" fill="{DH_SKIN}" stroke="{O}" stroke-width="5"/>'
    g += ln(-24, -200, -120, -130, 34, DH_SKIN) + ln(-120, -130, 10, -110, 30, DH_SKIN)
    g += f'<path d="M-76 -410 L76 -410 L88 -205 Q44 -186 0 -222 Q-44 -186 -88 -205Z" fill="{BARK}" stroke="{O}" stroke-width="5"/>'
    return g


def uttama(t, **kw): return prince(t, '#F0C8A0', seed=5, bow=False, **kw)
def uttanapada(t, pose='stand', **kw): return asura(t, '#E0B088', '#2F6FB5', pose, headwear='crown', seed=3, **kw)
def suruchi(t, **kw): return woman(t, '#F2C79A', '#8E4AA6', '#E2A93B', crown=True, **kw)
def suniti(t, **kw): return woman(t, '#E6B88E', '#E8913A', '#8E1B2A', **kw)
def vis(t, **kw): return deity(t, 'vis', **kw)


def seated(inner, dhoti, skin, cut=-380):
    """Turns a standing figure (feet at 0,0) into one seated facing right. Seat line at about y=-60."""
    return (f'<defs><clipPath id="seat{abs(hash(dhoti))%999}"><rect x="-400" y="-1200" width="800" height="{1200+cut+260}"/></clipPath></defs>'
            f'<g clip-path="url(#seat{abs(hash(dhoti))%999})"><g transform="translate(0 260)">{inner}</g></g>'
            f'<path d="M-90 -150 L170 -150 Q205 -150 205 -105 L205 -60 L-90 -60Z" fill="{dhoti}" stroke="{O}" stroke-width="5"/>'
            + ln(175, -70, 175, -10, 36, skin) + f'<ellipse cx="195" cy="-2" rx="34" ry="14" fill="{skin}" stroke="{O}" stroke-width="5"/>')


def garuda(x, y, s, t, flap=1.0):
    """Garuda in flight, wings beating; Vishnu can stand on his back at about (0,-60)."""
    a = 26 * math.sin(t * 7) * flap
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    for sgn in (-1, 1):
        g += (f'<g transform="scale({sgn},1) rotate({-a:.1f} 60 -20)"><path d="M40 -40 Q260 -200 470 -150 Q380 -110 420 -60 Q320 -60 340 -10 Q220 -10 40 20Z" fill="#E8913A" stroke="{O}" stroke-width="6"/>'
              f'<path d="M120 -60 Q260 -150 400 -130 M140 -20 Q260 -80 360 -60" fill="none" stroke="#C8362E" stroke-width="6"/></g>')
    g += f'<ellipse cx="0" cy="0" rx="90" ry="60" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
    g += f'<circle cx="0" cy="-80" r="52" fill="#3E8E5A" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M30 -84 L96 -64 L34 -56Z" fill="#F2C230" stroke="{O}" stroke-width="5"/><circle cx="14" cy="-92" r="9" fill="#FFF" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M-20 -128 L0 -170 L20 -128Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def conch(x, y, s=1.0, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})">'
            f'<path d="M-50 -10 Q-40 -60 10 -56 Q60 -50 70 0 Q50 30 0 36 Q-40 34 -50 -10Z" fill="#FAF6EC" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-30 -20 Q0 -40 40 -20 M-34 4 Q0 -14 46 6" fill="none" stroke="#D8C8A8" stroke-width="4"/>'
            f'<path d="M66 -6 L94 -20 L90 14Z" fill="#FAF6EC" stroke="{O}" stroke-width="5"/></g>')


def pole_sky(t, cx=540, cy=560, k=1.0, seed=11, n=46, rmax=520, speed=0.06):
    """Stars wheeling round the pole star (Bhagavata 4.9.20: the luminaries circle it)."""
    r = random.Random(seed); g = ''
    for i in range(n):
        rad = r.uniform(90, rmax); a0 = r.uniform(0, 2 * math.pi); sz = r.uniform(2.5, 6)
        a = a0 + t * speed
        x, y = cx + rad * math.cos(a), cy + rad * math.sin(a) * 0.9
        trail = min(0.9, speed * 6)
        g += f'<path d="M{cx+rad*math.cos(a-trail):.1f} {cy+rad*math.sin(a-trail)*0.9:.1f} A{rad:.0f} {rad*0.9:.0f} 0 0 1 {x:.1f} {y:.1f}" fill="none" stroke="#BFD8FF" stroke-width="{sz*0.5:.1f}" opacity=".25"/>'
        g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{sz:.1f}" fill="#F4F1FF"/>'
    pr = 26 + 6 * math.sin(t * 3)
    g += f'<circle cx="{cx}" cy="{cy}" r="{120*k:.0f}" fill="url(#aglow)" opacity="{k:.2f}"/>'
    g += spark(cx, cy, pr * k + 8, 1) + f'<circle cx="{cx}" cy="{cy}" r="{10*k+4:.0f}" fill="#FFF8E0"/>'
    return g


def palace_bg(t, gid):
    s = [sky(*WARM, gid)]
    s.append(f'<path d="M0 1180 Q540 1140 1080 1180 V1920 H0Z" fill="#B88A5A"/>')
    s.append(f'<rect x="0" y="1500" width="1080" height="420" fill="#9A6A40" opacity=".5"/>')
    s.append(gold_palace(540, 1180, 1.25, t))
    return ''.join(s)


def woods_bg(t, gid, cols=SKY, river=False):
    s = [sky(*cols, gid), stars(t, 31, 50, 650)]
    s.append(f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="{FOREST}"/>')
    if river:
        s.append('<path d="M0 1250 Q400 1190 700 1240 T1080 1220 L1080 1330 Q700 1350 400 1310 T0 1340Z" fill="url(#river)"/>')
        for k in range(3):
            off = (t * 50 + k * 140) % 300
            s.append(f'<path d="M{-100+off+k*300:.0f} {1270+k*18} q40 -10 80 0" fill="none" stroke="#DFF3FA" stroke-width="5" opacity=".7"/>')
    for x, sc in ((90, 1.0), (990, 1.1), (270, 0.7), (820, 0.75)):
        s.append(tree(x, 1160, sc, t, '#2E6B4A'))
    return ''.join(s)


def tears(x, y, t, t0):
    if t < t0: return ''
    g = ''
    for i in range(3):
        u = ((t - t0) * 1.2 + i / 3) % 1
        g += f'<path d="M{x+(i%2)*14} {y+60*u:.0f} q-8 14 0 20 q8 -6 0 -20Z" fill="#9AD8F0" opacity="{1-u:.2f}"/>'
    return g


def icon(kind, x, y, k, t):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="92" fill="#0B2447" stroke="{ACCENT}" stroke-width="7"/>'
    if kind == 'fruit':
        g += f'<circle cx="-20" cy="10" r="34" fill="#E8602A" stroke="{O}" stroke-width="5"/><circle cx="26" cy="16" r="28" fill="#F2C230" stroke="{O}" stroke-width="5"/><path d="M-20 -24 q10 -24 26 -26" fill="none" stroke="#3E8E5A" stroke-width="7"/>'
    elif kind == 'leaf':
        g += f'<path d="M-40 40 Q-50 -40 40 -50 Q50 30 -40 40Z" fill="#9AA84A" stroke="{O}" stroke-width="5"/><path d="M-40 40 L30 -40" stroke="{O}" stroke-width="4"/>'
    elif kind == 'water':
        g += f'<path d="M0 -56 Q44 6 34 30 Q20 56 0 56 Q-20 56 -34 30 Q-44 6 0 -56Z" fill="#6FB8D8" stroke="{O}" stroke-width="5"/>'
    elif kind == 'air':
        w = 8 * math.sin(t * 5)
        g += ''.join(f'<path d="M-56 {yy} Q0 {yy-24+w:.0f} 40 {yy} q24 -4 14 -26" fill="none" stroke="#DCEBFF" stroke-width="8" stroke-linecap="round"/>' for yy in (-20, 16))
    elif kind == 'leg':
        g += f'<path d="M0 -60 L0 50 M0 -40 L-36 -6 L4 4" fill="none" stroke="{ACCENT}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>'
    return g + '</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    k = ease(clamp(t / 2.5))
    s = [sky(*NIGHT, 'g_hk'), pole_sky(t, 540, 560, k, speed=0.25)]
    s.append(f'<path d="M0 1500 Q540 1300 1080 1500 V1920 H0Z" fill="#0E1A3A"/>')
    s.append(put(540, 1600, 0.42, dhruva(t, 'namaste', look=0)))
    over = tag('अटल स्थान', 540, 830, popscale(t, when('अटल')), 64, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def king_on_throne(t, x, y, s, lap_child=None, look=0):
    g = throne(x, y, s * 1.1)
    k = seated(uttanapada(t, look=look), '#2F6FB5', '#E0B088')
    g += put(x - 30 * s, y - 150 * s, s, k)
    if lap_child is not None:
        g += put(x + 120 * s, y - 175 * s, s * 0.62, seated(lap_child, BARK, '#F0C8A0'))
    return g


def scene_lap(t):
    a = SC['lap']['start']
    tu, tp, tutt, tdh, tno = when('उत्तानपाद'), when('प्रिय'), when('उत्तम'), when('ध्रुव', 'lap'), when('नहीं', 'lap')
    s = [palace_bg(t, 'g_lp')]
    s.append(king_on_throne(t, 540, 1560, 0.62, uttama(t) if t > tutt else None, look=4 if t > tdh else 0))
    s.append(put(860, 1620, 0.48, suruchi(t, look=-6, pose='stand')))
    if t > tp: s.append(f'<circle cx="860" cy="1380" r="{90+10*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".5"/>')
    if t < tdh - 0.2:
        s.append(put(200, 1620, 0.46, suniti(t, look=6)))
    else:
        w = ease(clamp((t - tdh) / 1.8))
        s.append(put(150, 1620, 0.46, suniti(t, look=6)))
        s.append(put(150 + 200 * w, 1620, 0.32, dhruva(t, 'namaste' if w >= 1 else 'stand', walk=1.0 if w < 1 else 0, look=6,
                                                       mouth='sad' if t > tno else 'smile')))
    over = source_card('भागवत पुराण, स्कंध 4', popscale(t, a + 0.2) * (1 - clamp((t - tp + 0.3) / 0.3)), 420)
    over += tag('सुनीति', 200, 1180, popscale(t, when('सुनीति')) * (1 - clamp((t - tdh + 0.3) / 0.3)), 48)
    over += tag('सुरुचि', 860, 1180, popscale(t, when('सुरुचि')) * (1 - clamp((t - tutt + 0.3) / 0.3)), 48)
    over += tag('उत्तम', 640, 1120, popscale(t, tutt) * (1 - clamp((t - tdh + 0.3) / 0.3)), 48)
    over += tag('ध्रुव', 350, 1300, popscale(t, tdh) * (1 - clamp((t - tno + 0.3) / 0.3)), 52)
    over += tag('राजा ने नहीं उठाया', 540, 420, popscale(t, tno), 58, '#FFB0A0')
    return S.frame('lap', t, ''.join(s), over)


def scene_insult(t):
    tk, tt, tc = when('कोख', 'insult'), when('तपस्या'), when('चुप')
    s = [palace_bg(t, 'g_in')]
    s.append(king_on_throne(t, 600, 1560, 0.62, uttama(t), look=0))
    sk = 0.6 + 0.4 * abs(math.sin(t * 4))
    s.append(f'<circle cx="880" cy="1400" r="{170*sk:.0f}" fill="url(#cursglow)" opacity=".8"/>')
    s.append(putf(880, 1620, 0.48, suruchi(t, pose='curse', brows='angry', mouth='open' if t < tc else 'smile'), -1))
    shake = 6 * math.sin(t * 30) if tk < t < tk + 0.6 else 0
    s.append(put(260 + shake, 1620, 0.32, dhruva(t, 'stand', look=6, mouth='sad')))
    s.append(tears(268, 1395, t, tk + 0.4))
    over = tag('तुम योग्य नहीं', 540, 420, popscale(t, tk) * (1 - clamp((t - tt + 0.3) / 0.3)), 62, '#FFB0A0')
    over += tag('तपस्या करो, फिर जन्म लो', 540, 420, popscale(t, tt) * (1 - clamp((t - tc + 0.3) / 0.3)), 54)
    over += tag('राजा चुप रहे', 540, 420, popscale(t, tc), 62)
    return S.frame('insult', t, ''.join(s), over)


def scene_mother(t):
    a = SC['mother']['start']
    tch, tbs = when('चरणों'), when('भगवान के सिवा')
    s = [sky(*WARM, 'g_mo'), f'<path d="M0 1200 Q540 1170 1080 1200 V1920 H0Z" fill="#B88A5A"/>', house(780, 1230, 1.4, '#E8D2B0')]
    w = ease(clamp((t - a) / 2.0))
    s.append(put(900 - 380 * w, 1620, 0.32, dhruva(t, 'stand', walk=1.0 if w < 1 else 0, look=-6, mouth='sad')))
    s.append(tears(910 - 380 * w, 1395, t, a))
    s.append(put(300, 1620, 0.48, suniti(t, pose='bless' if t > tch else 'stand', look=6, mouth='smile' if t > tch else 'sad')))
    if t > tch:
        u = ease(clamp((t - tch) / 1.2))
        s.append(f'<circle cx="540" cy="{1000-60*u:.0f}" r="{140*u:.0f}" fill="url(#halo)"/>')
        s.append(lotus(540, 1000 - 60 * u, 2.2 * u))
        s.append(sparkles(t, seed=12, n=10, area=(380, 820, 700, 1120)))
    over = tag('माँ सुनीति', 300, 1200, popscale(t, a + 1.0) * (1 - clamp((t - tch + 0.3) / 0.3)), 50)
    over += tag('भगवान की पूजा करो', 540, 420, popscale(t, tch) * (1 - clamp((t - tbs + 0.3) / 0.3)), 60)
    over += tag('भगवान ही दुख हरेंगे', 540, 420, popscale(t, tbs), 60)
    return S.frame('mother', t, ''.join(s), over)


def scene_narada(t):
    a, b = SC['narada']['start'], SC['narada']['end']
    tn, tsi, tch, tsth = when('नारद मुनि'), when('सिर'), when('छोटे बालक'), when('स्थान', 'narada')
    s = [woods_bg(t, 'g_nr', SKY)]
    u = (t - a) / (b - a)
    dx = 200 + 300 * ease(clamp((t - a) / max(0.1, tn - a)))
    s.append(put(dx, 1620, 0.32, dhruva(t, 'namaste' if t > tsth else 'stand', walk=1.0 if t < tn else 0, look=6)))
    if t > tn - 0.6:
        d = ease(clamp((t - tn + 0.6) / 1.4))
        s.append(put(800, 1620 - 500 * (1 - d), 0.48, narada(t, 'raise' if tsi < t < tch + 1.5 else 'stand', look=-6, glow=0.5)))
    if t > tsth:
        s.append(f'<path d="M{dx:.0f} 1460 L{dx:.0f} 760" stroke="url(#beam)" stroke-width="90"/>')
        s.append(spark(dx, 760 + 20 * math.sin(t * 3), 40, 1))
    over = tag('नारद मुनि', 800, 1180, popscale(t, tn) * (1 - clamp((t - tch + 0.3) / 0.3)), 52)
    over += tag('तुम अभी छोटे हो', 540, 420, popscale(t, tch) * (1 - clamp((t - tsth + 0.3) / 0.3)), 60)
    over += tag('तीनों लोकों से ऊँचा स्थान', 540, 420, popscale(t, tsth), 54, '#FFD54A')
    return S.frame('narada', t, ''.join(s), over)


def scene_mantra(t):
    a, b = SC['mantra']['start'], SC['mantra']['end']
    tm, tom = when('मधुवन'), when('ॐ')
    s = [woods_bg(t, 'g_mt', WARM, river=True)]
    w = ease(clamp((t - a) / 2.5))
    s.append(put(150 + 330 * w, 1620, 0.32, dhruva(t, 'namaste' if w >= 1 else 'stand', walk=1.0 if w < 1 else 0, look=6)))
    s.append(put(840, 1620, 0.48, narada(t, 'stand', look=-6)))
    if t > when('बारह अक्षर'):
        tb = when('बारह अक्षर')
        for i in range(12):
            k = popscale(t, tb + 0.12 * i)
            if k > 0:
                ang = -math.pi / 2 + i * 2 * math.pi / 12 + t * 0.3
                x, y = 500 + 230 * math.cos(ang), 1100 + 230 * math.sin(ang)
                s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{16*k:.0f}" fill="{ACCENT}" stroke="{O}" stroke-width="4"/>')
    over = tag('मधुवन, यमुना तट', 540, 420, popscale(t, tm) * (1 - clamp((t - tom + 0.3) / 0.3)), 60)
    over += tag('ॐ नमो भगवते वासुदेवाय', 540, 420, popscale(t, tom), 56, '#FFD54A')
    return S.frame('mantra', t, ''.join(s), over)


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    marks = [when('पहले महीने'), when('दूसरे महीने'), when('तीसरे महीने'), when('चौथे महीने'), when('पाँचवें महीने')]
    m = sum(1 for x in marks if t > x - 0.1)
    s = [woods_bg(t, 'g_tp', NIGHT if (t * 0.8) % 2 > 1 else SKY, river=True)]
    # day and night passing
    ph = (t - a) * 1.6
    sx = 540 + 520 * math.cos(ph); sy = 760 - 300 * abs(math.sin(ph))
    s.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="44" fill="#FFE38A" stroke="{O}" stroke-width="4" opacity=".9"/>')
    if m < 5:
        s.append(put(540, 1620, 0.36, dhruva(t, 'namaste', eyes='closed')))
    else:
        s.append(put(540, 1620, 0.36, dhruva_oneleg(t, glow=ease(clamp((t - marks[4]) / 1.0)))))
    kinds = ['fruit', 'leaf', 'water', 'air', 'leg']
    for i in range(m):
        k = popscale(t, marks[i])
        big = i == m - 1
        x = 540 if big else 150 + i * 130
        y = 860 if big else 620
        s.append(icon(kinds[i], x, y, k * (1.25 if big else 0.6), t))
    labels = ['महीना 1: हर 3 दिन, फल', 'महीना 2: हर 6 दिन, घास, पत्ते', 'महीना 3: हर 9 दिन, जल', 'महीना 4: हर 12 दिन, वायु', 'महीना 5: एक पैर पर']
    over = ''
    for i in range(5):
        end = marks[i + 1] if i < 4 else 1e9
        over += tag(labels[i], 540, 420, popscale(t, marks[i]) * (1 - clamp((t - end + 0.3) / 0.3)), 52)
    return S.frame('tapas', t, ''.join(s), over)


def scene_tremble(t):
    a = SC['tremble']['start']
    ta, td = when('अँगूठे'), when('देवताओं')
    sh = 10 * math.sin(t * 25) * (1 if t > a + 0.2 else 0)
    tilt = 4 * ease(clamp((t - ta) / 1.5)) if t < td else 4
    s = [sky(*NIGHT, 'g_tr'), stars(t, 33, 60, 800)]
    g = f'<g transform="rotate({tilt+0.6*math.sin(t*9):.2f} 540 1500) translate({sh:.1f} 0)">'
    g += f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="{FOREST}"/>'
    for x, sc in ((90, 1.0), (990, 1.1)): g += tree(x, 1160, sc, t * 4, '#2E6B4A')
    g += put(540, 1620, 0.36, dhruva_oneleg(t, glow=0.9))
    g += '</g>'
    s.append(g)
    if t > ta:
        k = popscale(t, ta)
        s.append(f'<g transform="translate(830 800) scale({k:.2f}) rotate({8*math.sin(t*5):.1f})"><path d="M-150 40 Q0 110 150 40 L120 0 L-120 0Z" fill="#8A5A2E" stroke="{O}" stroke-width="6"/>'
                 f'<ellipse cx="0" cy="-40" rx="70" ry="48" fill="#9AA0AA" stroke="{O}" stroke-width="5"/><circle cx="60" cy="-60" r="30" fill="#9AA0AA" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M84 -50 Q110 -10 96 20" fill="none" stroke="{O}" stroke-width="10" stroke-linecap="round"/></g>')
    if t > td:
        for i in range(3):
            k = popscale(t, td + 0.25 * i)
            s.append(put(170 + i * 150, 1000 + 20 * math.sin(t * 3 + i), 0.24 * k, asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i], 'pray', headwear='crown', seed=i)))
    over = tag('तीनों लोक काँपे', 540, 420, popscale(t, a + 0.1) * (1 - clamp((t - td + 0.3) / 0.3)), 62)
    over += tag('देवताओं की साँस रुकी', 540, 420, popscale(t, td), 60, '#FFB0A0')
    return S.frame('tremble', t, ''.join(s), over)


def scene_vishnu(t):
    a = SC['vishnu']['start']
    th, to, tsh, tst = when('हृदय'), when('आँखें खोलीं'), when('शंख'), when('स्तुति')
    s = [woods_bg(t, 'g_vs', SKY, river=True)]
    s.append(f'<circle cx="720" cy="1250" r="{420+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".55"/>')
    d = ease(clamp((t - a) / 3.0))
    gx, gy = 1200 - 480 * d, 300 + 900 * d
    land = d >= 1
    if not land or t < th:
        s.append(garuda(gx, gy + 60, 0.55, t, 1.0))
        s.append(put(gx, gy, 0.42, vis(t, prop='chakra')))
    else:
        s.append(put(760, 1620, 0.48, vis(t, prop='chakra', pose='reach' if t > tsh else 'stand')))
        s.append(garuda(960, 1050 + 20 * math.sin(t * 2), 0.32, t, 0.4))
    eyes = 'closed' if t < to else 'open'
    s.append(put(380, 1620, 0.34, dhruva(t, 'namaste', eyes=eyes, look=6, mouth='open' if t > tst else 'smile')))
    if t < th + 1.0:
        hk = 1 - ease(clamp((t - th) / 1.0))
        s.append(f'<circle cx="380" cy="1560" r="{60*hk+10:.0f}" fill="url(#aglow)" opacity="{hk:.2f}"/>')
    if t > tsh:
        u = ease(clamp((t - tsh) / 1.2))
        cx, cy = 880 - 440 * u, 1460 + 40 * u
        s.append(conch(cx, cy, 0.9, -20))
        if u >= 1: s.append(sparkles(t, seed=17, n=14, area=(250, 1150, 560, 1500)))
    over = tag('भगवान विष्णु, गरुड़ पर', 540, 420, popscale(t, a + 0.3) * (1 - clamp((t - to + 0.3) / 0.3)), 56)
    over += tag('शंख का स्पर्श', 540, 420, popscale(t, tsh) * (1 - clamp((t - tst + 0.3) / 0.3)), 60)
    over += tag('ध्रुव की स्तुति', 540, 420, popscale(t, tst), 60, '#FFD54A')
    return S.frame('vishnu', t, ''.join(s), over)


def scene_boon(t):
    a = SC['boon']['start']
    tdl, tgr, tpr, t36 = when('ध्रुवलोक'), when('ग्रह'), when('प्रलय'), when('छत्तीस')
    k = ease(clamp((t - tdl) / 1.2))
    s = [sky(*NIGHT, 'g_bn'), pole_sky(t, 540, 620, k, speed=0.06 + 0.3 * clamp((t - tgr) / 1.0))]
    s.append(f'<path d="M0 1450 Q540 1380 1080 1450 V1920 H0Z" fill="#0E1A3A"/>')
    s.append(put(720, 1620, 0.44, vis(t, pose='point', prop='chakra')))
    s.append(put(360, 1620, 0.32, dhruva(t, 'namaste', look=0)))
    if t > t36:
        s.append(crown_icon_small(360, 1440, popscale(t, t36)))
    over = tag('ध्रुवलोक', 540, 420, popscale(t, tdl) * (1 - clamp((t - tgr + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('सब तारे परिक्रमा करते हैं', 540, 420, popscale(t, tgr) * (1 - clamp((t - tpr + 0.3) / 0.3)), 54)
    over += tag('प्रलय के बाद भी अटल', 540, 420, popscale(t, tpr) * (1 - clamp((t - t36 + 0.3) / 0.3)), 58)
    over += tag('36,000 वर्ष राज', 540, 420, popscale(t, t36), 62)
    return S.frame('boon', t, ''.join(s), over)


def crown_icon_small(x, y, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><path d="M-60 0 L-66 -90 L-30 -60 L0 -120 L30 -60 L66 -90 L60 0Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="0" cy="-60" r="12" fill="#D0353A" stroke="{O}" stroke-width="3"/></g>')


def scene_end(t):
    a = SC['end']['start']
    tdt = when('ध्रुव तारा')
    s = [sky(*NIGHT, 'g_en'), pole_sky(t, 540, 560, 1.0, speed=0.12)]
    s.append(f'<path d="M0 1350 Q540 1260 1080 1350 V1920 H0Z" fill="#0A1430"/>')
    s.append(put(540, 1540, 0.34, dhruva(t, 'namaste', look=0)))
    if t > tdt:
        k = popscale(t, tdt)
        s.append(f'<path d="M540 1120 L540 {1120-400*k:.0f}" stroke="{ACCENT}" stroke-width="10" stroke-dasharray="24 16" stroke-linecap="round"/>')
    over = source_card('भागवत पुराण 4.8 और 4.9', popscale(t, a + 0.2) * (1 - clamp((t - when('आज भी') + 0.3) / 0.3)), 1000)
    over += tag('उत्तर दिशा', 540, 1000, popscale(t, when('उत्तर दिशा')) * (1 - clamp((t - tdt + 0.3) / 0.3)), 60)
    over += tag('ध्रुव तारा', 540, 1000, popscale(t, tdt), 72, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'lap': scene_lap, 'insult': scene_insult, 'mother': scene_mother, 'narada': scene_narada,
          'mantra': scene_mantra, 'tapas': scene_tapas, 'tremble': scene_tremble, 'vishnu': scene_vishnu,
          'boon': scene_boon, 'end': scene_end}
