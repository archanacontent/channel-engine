import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_ls = _load('lsscenes', '/home/claude/lakshmi/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
narada, putf = _sv.narada, _sv.putf
puri_temple, fire_pit, tree = _ls.puri_temple, _hh.fire_pit, _pr.tree

S = Story('/home/claude/jagannath/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# krishna palette (brand.yaml); vishnu was used for the morning video (Dhruva)
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
DUSK = ('#0E1438', '#1E3A8A', '#E8A07A')
NIGHT = ('#070A1E', '#0E1438', '#1E3A8A')
SAND = '#E8CFA0'
WOOD = '#B8865A'
SEA = ('<defs><linearGradient id="seab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2E7DBA"/>'
       '<stop offset="1" stop-color="#1E3A8A"/></linearGradient></defs>')


# ---------------- characters (reusable) ----------------
def indradyumna(t, pose='stand', **kw): return asura(t, '#E6B88E', '#C8362E', pose, headwear='crown', seed=6, **kw)
def gundicha(t, **kw): return woman(t, '#F2C79A', '#2E8B57', '#E2A93B', crown=True, **kw)


def carpenter(t, pose='stand', look=0, glow=0.0):
    """The old carpenter: white beard, turban, mallet and chisel. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#bglow)" opacity="{min(1,glow):.2f}"/>' if glow else ''
    g += asura(t, '#D9A877', '#B8A890', pose, beard=True, headwear='turban', seed=9, look=look)
    hx, hy = (210, -770) if pose == 'raise' else (100, -398)
    sw = 20 * math.sin(t * 8) if pose == 'raise' else 0
    g += (f'<g transform="translate({hx},{hy}) rotate({-30+sw:.0f})"><rect x="-8" y="-90" width="16" height="110" rx="5" fill="#7A4A26" stroke="{O}" stroke-width="4"/>'
          f'<rect x="-40" y="-130" width="80" height="50" rx="10" fill="#8A6A4A" stroke="{O}" stroke-width="5"/></g>')
    g += (f'<g transform="translate(-100,-398) rotate(20)"><rect x="-7" y="-10" width="14" height="70" fill="#C9D3E0" stroke="{O}" stroke-width="4"/>'
          f'<rect x="-10" y="-60" width="20" height="54" rx="5" fill="#7A4A26" stroke="{O}" stroke-width="4"/></g>')
    return g


IDOL = {'jag': ('#1C1A24', '#C8362E'), 'bal': ('#F4F1EA', '#C8362E'), 'sub': ('#F2C230', '#C8362E')}


def idol(who, paint=1.0, t=0.0, glow=0.0):
    """Wooden idol of Jagannath ('jag'), Balabhadra ('bal') or Subhadra ('sub') at Puri: big round eyes,
    arms without hands (none for Subhadra), no feet. paint=0 is bare wood. Base at 0,0, about 620 tall."""
    base, mouth = IDOL[who]
    col = mix(WOOD, base, paint)
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-330" rx="{240+30*glow:.0f}" ry="{380+30*glow:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-110 0 L-90 -300 L90 -300 L110 0Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-90 -280 Q0 -250 90 -280 M-100 -150 Q0 -120 100 -150" fill="none" stroke="#C8362E" stroke-width="10"/>'
    if who != 'sub':
        for sg in (-1, 1):
            g += f'<path d="M{sg*120} -390 L{sg*230} -360 Q{sg*250} -340 {sg*230} -320 L{sg*120} -300Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    w = 150 if who != 'sub' else 120
    g += f'<path d="M{-w} -300 L{-w+10} -520 Q0 -600 {w-10} -520 L{w} -300Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    hw = 170 if who != 'sub' else 130
    hy = -560
    g += f'<rect x="{-hw}" y="{hy-170}" width="{2*hw}" height="250" rx="{hw*0.6:.0f}" fill="{col}" stroke="{O}" stroke-width="6"/>'
    er = 52 if who == 'jag' else 40
    ex = 80 if who != 'sub' else 62
    for sx in (-ex, ex):
        if who == 'bal':
            g += f'<ellipse cx="{sx}" cy="{hy-50}" rx="{er+10}" ry="{er-6}" fill="#FFF" stroke="#C8362E" stroke-width="8"/>'
        else:
            g += f'<circle cx="{sx}" cy="{hy-50}" r="{er}" fill="#FFF" stroke="#C8362E" stroke-width="8"/>'
        g += f'<circle cx="{sx}" cy="{hy-50}" r="{er*0.42:.0f}" fill="#111"/>'
    g += f'<path d="M{-hw*0.6:.0f} {hy+20} Q0 {hy+80} {hw*0.6:.0f} {hy+20}" fill="none" stroke="{mouth}" stroke-width="14" stroke-linecap="round"/>'
    g += f'<path d="M-14 {hy-150} L0 {hy-100} L14 {hy-150}Z" fill="#E8913A"/>'
    g += f'<path d="M{-hw-10} {hy-150} Q0 {hy-260} {hw+10} {hy-150}" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
    return g


def sudarshana(paint=1.0, t=0.0):
    col = mix(WOOD, '#C8362E', paint)
    g = f'<rect x="-34" y="-760" width="68" height="760" rx="20" fill="{col}" stroke="{O}" stroke-width="6"/>'
    for y in range(-700, -40, 110): g += f'<circle cx="0" cy="{y}" r="22" fill="none" stroke="#E2A93B" stroke-width="6"/>'
    return g


def mix(c1, c2, k):
    k = clamp(k)
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * k):02X}' for x, y in zip(a, b))


def log_tree(x, y, s, t, glow=1.0):
    """The fragrant celestial tree from the sea (Skanda Purana, Purushottama Kshetra Mahatmya 18)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate({3*math.sin(t*1.5):.1f})">'
    if glow: g += f'<ellipse cx="0" cy="-20" rx="320" ry="140" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<rect x="-260" y="-60" width="520" height="90" rx="45" fill="#9C6A3C" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="260" cy="-15" rx="26" ry="45" fill="#C99A6A" stroke="{O}" stroke-width="5"/><ellipse cx="260" cy="-15" rx="12" ry="24" fill="none" stroke="#7A4A26" stroke-width="4"/>'
    for bx in (-160, -20, 120): g += f'<path d="M{bx} -60 q20 -70 60 -90" fill="none" stroke="#9C6A3C" stroke-width="16" stroke-linecap="round"/><circle cx="{bx+62}" cy="-152" r="26" fill="#3E8E5A" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def fragrance(x, y, t, k=1.0):
    if k <= 0: return ''
    g = ''
    for i in range(4):
        u = ((t * 0.5) + i / 4) % 1
        g += f'<path d="M{x-120+i*70} {y-200*u:.0f} q30 -30 0 -60 q-30 -30 0 -60" fill="none" stroke="#FFE7B0" stroke-width="7" stroke-linecap="round" opacity="{k*(1-u):.2f}"/>'
    return g


def chamber(x, y, s, t, door=0.0, light=0.0):
    """The covered altar chamber with a double door; door=1 fully open."""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-330" y="-560" width="660" height="560" fill="#D9C2A0" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-380 -560 L0 -800 L380 -560Z" fill="#C9A27A" stroke="{O}" stroke-width="7"/>'
    g += f'<circle cx="0" cy="-680" r="34" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-170" y="-400" width="340" height="400" fill="#2A1A10"/>'
    if light > 0: g += f'<rect x="-170" y="-400" width="340" height="400" fill="#FFE9A0" opacity="{light:.2f}"/>'
    dw = 170 * (1 - 0.85 * ease(door))
    g += f'<rect x="-170" y="-400" width="{dw:.0f}" height="400" fill="#7A4A26" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="{170-dw:.0f}" y="-400" width="{dw:.0f}" height="400" fill="#7A4A26" stroke="{O}" stroke-width="6"/>'
    if door < 0.05:
        g += f'<circle cx="-22" cy="-200" r="12" fill="#E2A93B" stroke="{O}" stroke-width="4"/><circle cx="22" cy="-200" r="12" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def drum(x, y, s, t, k=1.0):
    if k <= 0: return ''
    b = 6 * abs(math.sin(t * 9))
    return (f'<g transform="translate({x},{y-b:.0f}) scale({s*k:.2f})"><ellipse cx="0" cy="0" rx="90" ry="60" fill="#C8362E" stroke="{O}" stroke-width="6"/>'
            f'<ellipse cx="-80" cy="0" rx="20" ry="56" fill="#F4E4C1" stroke="{O}" stroke-width="5"/><ellipse cx="80" cy="0" rx="20" ry="56" fill="#F4E4C1" stroke="{O}" stroke-width="5"/></g>')


def notes(x, y, t, k=1.0, seed=1):
    if k <= 0: return ''
    r = random.Random(seed); g = ''
    for i in range(5):
        u = ((t * 0.4) + i / 5) % 1; dx = r.uniform(-120, 120)
        xx, yy = x + dx + 30 * math.sin(t * 2 + i), y - 360 * u
        g += f'<g opacity="{k*(1-u):.2f}"><ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="18" ry="13" fill="{ACCENT}" stroke="{O}" stroke-width="3"/><line x1="{xx+16:.0f}" y1="{yy:.0f}" x2="{xx+16:.0f}" y2="{yy-60:.0f}" stroke="{O}" stroke-width="5"/></g>'
    return g


def chisel_waves(x, y, t, k=1.0):
    if k <= 0: return ''
    g = ''
    for i in range(3):
        u = ((t * 1.4) + i / 3) % 1
        g += f'<path d="M{x-60-120*u:.0f} {y-80-80*u:.0f} Q{x-120-150*u:.0f} {y:.0f} {x-60-120*u:.0f} {y+80+80*u:.0f}" fill="none" stroke="#FFF" stroke-width="7" opacity="{k*(1-u):.2f}"/>'
        g += f'<path d="M{x+60+120*u:.0f} {y-80-80*u:.0f} Q{x+120+150*u:.0f} {y:.0f} {x+60+120*u:.0f} {y+80+80*u:.0f}" fill="none" stroke="#FFF" stroke-width="7" opacity="{k*(1-u):.2f}"/>'
    return g


def rays(t, k=1.0, x=540):
    if k <= 0: return ''
    g = ''
    for i in range(7):
        a = -30 + i * 10 + 3 * math.sin(t * 2 + i)
        g += f'<path d="M{x} 0 L{x+900*math.sin(math.radians(a))-30:.0f} 1500 L{x+900*math.sin(math.radians(a))+30:.0f} 1500Z" fill="url(#ray)" opacity="{0.5*k:.2f}"/>'
    return g


def trinity(t, x=540, y=1560, s=0.55, paint=1.0, glow=0.0, sud=True):
    g = ''
    if sud: g += put(x + 330 * s / 0.55, y, s * 0.8, sudarshana(paint, t))
    g += put(x - 300 * s / 0.55, y, s, idol('bal', paint, t, glow))
    g += put(x + 10 * s / 0.55, y + 20, s * 0.8, idol('sub', paint, t, glow))
    g += put(x + 290 * s / 0.55, y, s, idol('jag', paint, t, glow))
    return g


def shore(t, gid, cols=DUSK):
    s = [SEA, sky(*cols, gid)]
    s.append('<rect x="0" y="1000" width="1080" height="300" fill="url(#seab)"/>')
    for k in range(5):
        y = 1030 + k * 50; off = (t * 40 + k * 90) % 200
        s.append(f'<path d="M{-200+off:.0f} {y} ' + ' '.join('q50 -14 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".6"/>')
    s.append(f'<path d="M0 1270 Q300 1230 540 1270 T1080 1250 V1920 H0Z" fill="{SAND}"/>')
    return ''.join(s)


def ground_bg(t, gid, cols=SKY):
    return sky(*cols, gid) + stars(t, 21, 40, 600) + f'<path d="M0 1200 Q540 1160 1080 1200 V1920 H0Z" fill="{GROUND}"/>'


# ---------------- scenes ----------------
def scene_hook(t):
    s = [sky(*DUSK, 'g_hk'), f'<path d="M0 1250 Q540 1210 1080 1250 V1920 H0Z" fill="{SAND}"/>', puri_temple(540, 1250, 0.7, t)]
    s.append(trinity(t, 540, 1600, 0.5, 1.0, glow=0.5 + 0.2 * math.sin(t * 3), sud=False))
    ta = when('अधूरी')
    over = tag('अधूरी?', 540, 420, popscale(t, ta), 80, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_king(t):
    a = SC['king']['start']
    ti, tyj = when('इंद्रद्युम्न'), when('अश्वमेध')
    s = [shore(t, 'g_kg')]
    s.append(fire_pit(620, 1500, t) if True else '')
    s.append(f'<circle cx="620" cy="1420" r="{110+12*math.sin(t*6):.0f}" fill="url(#fireglow)" opacity=".8"/>')
    s.append(put(300, 1620, 0.48, indradyumna(t, 'pray' if t > tyj else 'stand', look=6)))
    s.append(put(880, 1620, 0.44, gundicha(t, pose='namaste', look=-6)))
    over = source_card('स्कंद पुराण, पुरुषोत्तम क्षेत्र माहात्म्य', popscale(t, a + 0.2) * (1 - clamp((t - ti + 0.3) / 0.3)), 420)
    over += tag('राजा इंद्रद्युम्न', 540, 420, popscale(t, ti) * (1 - clamp((t - tyj + 0.3) / 0.3)), 62)
    over += tag('अश्वमेध यज्ञ', 540, 420, popscale(t, tyj), 64)
    return S.frame('king', t, ''.join(s), over)


def scene_tree(t):
    a = SC['tree']['start']
    tn, tv = when('नारद'), when('वेदी')
    s = [shore(t, 'g_tr')]
    u = ease(clamp((t - a) / 3.0))
    lx, ly = 1300 - 700 * u, 1130 + 200 * u
    if t > tv:
        w = ease(clamp((t - tv) / 1.6)); lx, ly = 600 - 60 * w, 1330 + 120 * w
        s.append(f'<path d="M300 1520 L780 1520 L740 1470 L340 1470Z" fill="#C9A27A" stroke="{O}" stroke-width="6"/>')
    s.append(log_tree(lx, ly, 0.8, t))
    s.append(fragrance(lx, ly - 80, t, ease(clamp((t - a - 1.5) / 1.0))))
    s.append(put(230, 1620, 0.46, indradyumna(t, 'pray' if t > tn else 'stand', look=6)))
    if t > tn - 0.6:
        d = ease(clamp((t - tn + 0.6) / 1.4))
        s.append(put(870, 1620 - 500 * (1 - d), 0.46, narada(t, 'raise' if t > tn + 1 else 'stand', look=-6, glow=0.5)))
    over = tag('दिव्य वृक्ष', 540, 420, popscale(t, when('दिव्य वृक्ष')) * (1 - clamp((t - tn + 0.3) / 0.3)), 66)
    over += tag('विष्णु के रोम से', 540, 420, popscale(t, when('रोम')) * (1 - clamp((t - tv + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('वेदी पर स्थापित करो', 540, 420, popscale(t, tv), 60)
    return S.frame('tree', t, ''.join(s), over)


def scene_carpenter(t):
    a = SC['carpenter']['start']
    tv, tb, t15, tbj, tjh, tvi = (when('आकाशवाणी', 'carpenter'), when('बंद', 'carpenter'), when('पंद्रह दिन'), when('बाजे'),
                                  when('झाँके'), when('स्वयं भगवान'))
    s = [ground_bg(t, 'g_cp')]
    door = 1 - ease(clamp((t - tb) / 0.8))
    s.append(chamber(540, 1500, 1.0, t, door=door, light=0.3 * door))
    s.append(rays(t, popscale(t, tv) * (1 - clamp((t - tb - 1.5) / 0.6))))
    w = ease(clamp((t - a) / 2.5))
    if t < tb - 0.3:
        cx = 1100 - 560 * w
        s.append(put(cx, 1620, 0.48, carpenter(t, 'stand', look=-6)))
    elif t > tvi:
        k = ease(clamp((t - tvi) / 1.0))
        s.append(f'<circle cx="540" cy="1250" r="{200*k:.0f}" fill="url(#bglow)" opacity="{0.8*k:.2f}"/>')
        s.append(put(540, 1500, 0.4 * k, deity(t, 'vis', pose='namaste')))
    s.append(put(170, 1620, 0.44, indradyumna(t, 'pray', look=6)))
    if t > tbj:
        k = popscale(t, tbj)
        s.append(drum(860, 1560, 0.8, t, k) + notes(860, 1450, t, k, 2))
        s.append(drum(320, 1600, 0.6, t + 0.3, k) + notes(320, 1500, t, k, 3))
    if t > tb and t < tvi:
        s.append(chisel_waves(540, 1300, t, 0.35))
    over = tag('आकाशवाणी', 540, 420, popscale(t, tv) * (1 - clamp((t - t15 + 0.3) / 0.3)), 64)
    over += tag('15 दिन द्वार बंद', 540, 420, popscale(t, t15) * (1 - clamp((t - tbj + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('बाजे बजते रहें', 540, 420, popscale(t, tbj) * (1 - clamp((t - tjh + 0.3) / 0.3)), 62)
    over += tag('कोई न झाँके', 540, 420, popscale(t, tjh) * (1 - clamp((t - tvi + 0.3) / 0.3)), 62, '#FFB0A0')
    over += tag('बढ़ई, स्वयं विष्णु', 540, 420, popscale(t, tvi), 60, '#FFD54A')
    return S.frame('carpenter', t, ''.join(s), over)


def scene_forms(t):
    a = SC['forms']['start']
    tc, tj, tsy, tsf, tks, tl = (when('चार रूपों'), when('जगन्नाथ', 'forms'), when('श्याम'), when('सफेद'), when('केसर'), when('लाल'))
    s = [sky(*NIGHT, 'g_fm'), f'<path d="M0 1200 Q540 1160 1080 1200 V1920 H0Z" fill="#5A3A2A"/>']
    s.append(rays(t, ease(clamp((t - a) / 1.0)) * 0.8))
    s.append(f'<circle cx="540" cy="1250" r="{460+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".5"/>')
    k = ease(clamp((t - tc) / 1.0))
    pj = ease(clamp((t - tsy) / 1.0)); pb = ease(clamp((t - tsf) / 1.0)); ps = ease(clamp((t - tks) / 1.0)); pr = ease(clamp((t - tl) / 1.0))
    sc = 0.5
    g = ''
    g += put(860, 1600, sc * 0.8 * k, sudarshana(pr, t))
    g += put(240, 1600, sc * k, idol('bal', pb, t))
    g += put(550, 1620, sc * 0.8 * k, idol('sub', ps, t))
    g += put(750, 1600, sc * k, idol('jag', pj, t))
    s.append(g)
    for tt, x, y in ((tsy, 750, 1300), (tsf, 240, 1300), (tks, 550, 1360), (tl, 860, 1300)):
        if tt < t < tt + 1.2: s.append(sparkles(t, seed=int(x), n=8, area=(x - 120, 1100, x + 120, 1450)))
    names = [('बलभद्र', 240), ('सुभद्रा', 550), ('जगन्नाथ', 750), ('सुदर्शन', 900)]
    over = tag('चार रूप', 540, 420, popscale(t, tc) * (1 - clamp((t - tsy + 0.3) / 0.3)), 66, '#FFD54A')
    if tj < t < tsy:
        for i, (n, x) in enumerate(names): over += tag(n, x, 1130, popscale(t, tj + 0.5 * i), 40)
    over += tag('मेघ जैसा श्याम', 540, 420, popscale(t, tsy) * (1 - clamp((t - tsf + 0.3) / 0.3)), 60)
    over += tag('शंख जैसा सफेद', 540, 420, popscale(t, tsf) * (1 - clamp((t - tks + 0.3) / 0.3)), 60)
    over += tag('केसर और लाल', 540, 420, popscale(t, tks), 60)
    return S.frame('forms', t, ''.join(s), over)


def scene_door(t):
    a = SC['door']['start']
    tlp, tkh, tbd, tg, top = when('लोक परंपरा'), when('कथा है'), when('बंद', 'door'), when('गुंडिचा'), when('खोल')
    s = [ground_bg(t, 'g_dr', NIGHT)]
    door = ease(clamp((t - top - 0.4) / 1.0))
    s.append(chamber(540, 1500, 1.0, t, door=door, light=door))
    if t < tbd + 0.4:
        s.append(chisel_waves(540, 1250, t, 1.0 if t > tkh else 0.5))
    elif t < top:
        q = popscale(t, tbd + 0.5)
        s.append(f'<text x="540" y="1180" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{160*q:.0f}" fill="#FFF" stroke="{O}" stroke-width="10" paint-order="stroke">?</text>')
    if door > 0: s.append(f'<path d="M370 1500 L710 1500 L1000 1920 L80 1920Z" fill="#FFE9A0" opacity="{0.35*door:.2f}"/>')
    s.append(put(170, 1620, 0.46, indradyumna(t, 'raise' if t > top else 'stand', look=6)))
    s.append(put(900, 1620, 0.44, gundicha(t, pose='ask' if t > tg else 'stand', mouth='sad' if t > tg else 'smile', look=-6)))
    over = source_card('ओडिशा की लोक परंपरा', popscale(t, tlp) * (1 - clamp((t - tbd + 0.3) / 0.3)), 420)
    over += tag('आवाज़ बंद', 540, 420, popscale(t, tbd) * (1 - clamp((t - tg + 0.3) / 0.3)), 64)
    over += tag('रानी गुंडिचा', 900, 1180, popscale(t, tg) * (1 - clamp((t - top + 0.3) / 0.3)), 50)
    over += tag('समय से पहले', 540, 420, popscale(t, top), 64, '#FFB0A0')
    return S.frame('door', t, ''.join(s), over)


def scene_unfinished(t):
    a = SC['unfinished']['start']
    th, tp, tak, tvk = when('हाथ'), when('पछतावा'), when('आकाशवाणी', 'unfinished'), when('विश्वकर्मा')
    s = [sky('#3A2A1A', '#7A5A3A', '#C99A6A', 'g_uf'), f'<path d="M0 1250 L1080 1250 V1920 H0Z" fill="#6A4A2E"/>']
    s.append(rays(t, popscale(t, tak) * 0.9))
    s.append(trinity(t, 540, 1560, 0.5, 1.0, glow=0.3 if t > tak else 0.0, sud=False))
    # tools left on the floor, no carpenter
    s.append(f'<g transform="translate(860 1660) rotate(-10)"><rect x="-8" y="-90" width="16" height="110" rx="5" fill="#7A4A26" stroke="{O}" stroke-width="4"/><rect x="-40" y="-130" width="80" height="50" rx="10" fill="#8A6A4A" stroke="{O}" stroke-width="5"/></g>')
    if th < t < tp:
        k = popscale(t, th)
        for x in (125, 355, 715, 945):
            s.append(f'<circle cx="{x-0:.0f}" cy="1390" r="{60*k:.0f}" fill="none" stroke="#FFD54A" stroke-width="10" stroke-dasharray="14 10"/>')
    if t > tp:
        s.append(put(70, 1620, 0.36, indradyumna(t, 'pray', look=6)))
    over = tag('बढ़ई नहीं था', 540, 420, popscale(t, a + 0.2) * (1 - clamp((t - th + 0.3) / 0.3)), 64)
    over += tag('हाथ अधूरे', 540, 420, popscale(t, th) * (1 - clamp((t - tp + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('राजा का पछतावा', 540, 420, popscale(t, tp) * (1 - clamp((t - tak + 0.3) / 0.3)), 60)
    over += tag('इसी रूप में पूजा', 540, 420, popscale(t, tak) * (1 - clamp((t - tvk + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('विश्वकर्मा', 540, 420, popscale(t, tvk), 66)
    return S.frame('unfinished', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tn, tnm = when('नवकलेवर'), when('नीम की लकड़ी')
    if t < tn - 0.2:
        s = [sky(*DUSK, 'g_en'), f'<path d="M0 1250 Q540 1210 1080 1250 V1920 H0Z" fill="{SAND}"/>', puri_temple(540, 1250, 0.75, t)]
        s.append(trinity(t, 540, 1600, 0.5, 1.0, glow=0.5, sud=False))
    else:
        s = [ground_bg(t, 'g_en2', SKY)]
        s.append(tree(780, 1500, 1.6, t, '#4E8F4A'))
        k = ease(clamp((t - tnm) / 1.5))
        s.append(log_tree(380, 1480, 0.55 * k, t, glow=0.6) if k > 0 else '')
        s.append(put(380, 1620 - 420 * k, 0.35 * k, idol('jag', 0.0, t)) if k > 0.8 else '')
        s.append(sparkles(t, seed=61, n=12, area=(200, 1000, 900, 1500)))
    over = tag('पुरी', 540, 420, popscale(t, a + 0.2) * (1 - clamp((t - tn + 0.3) / 0.3)), 66)
    over += tag('नवकलेवर', 540, 420, popscale(t, tn) * (1 - clamp((t - tnm + 0.3) / 0.3)), 68, '#FFD54A')
    over += tag('नीम की लकड़ी, वही रूप', 540, 420, popscale(t, tnm), 58)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'king': scene_king, 'tree': scene_tree, 'carpenter': scene_carpenter, 'forms': scene_forms,
          'door': scene_door, 'unfinished': scene_unfinished, 'end': scene_end}
