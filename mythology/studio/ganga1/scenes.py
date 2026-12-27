import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dh = _load('dhscenes', '/home/claude/dhanush/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_nk = _load('nkscenes', '/home/claude/nachiketa/scenes.py')
_ah = _load('ahscenes', '/home/claude/ahalya/scenes.py')
_dv = _load('dvscenes', '/home/claude/dhruva/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_rk = _load('rkscenes', '/home/claude/ravankailash/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
vishvamitra, yuvraj, rama = _dh.vishvamitra, _dh.yuvraj, _dh.rama
king, rishi, indra = _pr.king, _pr.rishi, _pr.indra
horse, elephant, ash_bed, smoke = _nk.horse, _nk.elephant, _ah.ash_bed, _ah.smoke
garuda, brahma, lotus, yajna = _dv.garuda, _br.brahma, _br.lotus, _br.yajna
shiva_on, cracks = _rk.shiva_on, _mh.cracks

S = Story('/home/claude/ganga1/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# sages palette (brand.yaml); the previous video (Narada's pride) used vishnu
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
DAY = ('#3E5A5A', '#7A9A90', '#E2DCC0')
UNDER = ('#120C0A', '#2A1E16', '#4A3626')
FIRE = ('#2A1A12', '#6A3A22', '#C8703A')


# ---------------- characters (reusable) ----------------
def sagara(t, pose='stand', look=0):
    """King Sagara of Ayodhya: crown, white beard, red and gold."""
    return asura(t, '#E6B88E', '#C8362E', pose, beard=True, headwear='crown', seed=3, look=look)


def keshini(t, **kw): return woman(t, '#F2D3B0', '#3F6FA8', '#E2A93B', crown=True, **kw)
def sumati(t, **kw): return woman(t, '#E6B88E', '#2E8B57', '#E2A93B', crown=True, **kw)
def bhrigu(t, pose='stand', look=0, glow=0.0): return rishi(t, pose, look, glow)
def sagara_son(t, i=0, pose='stand', look=0): return yuvraj(t, ['#E0B088', '#C98F62', '#D9A877', '#B07A50'][i % 4], pose=pose, look=look, seed=i, dhoti=['#E2A93B', '#C8362E', '#3F6FA8', '#2E8B57'][i % 4])
def anshuman(t, pose='stand', look=0, glow=0.0, **kw): return yuvraj(t, '#E6B88E', pose=pose, look=look, seed=7, dhoti='#E8913A', glow=glow, **kw)
def dilipa(t, pose='stand', look=0): return asura(t, '#E0B088', '#2E5A8A', pose, headwear='crown', seed=6, look=look)


def bhagiratha(t, pose='stand', look=0, glow=0.0):
    """Bhagiratha the king turned ascetic: bark cloth, matted hair, gold armlets; pose 'tapas' raises both arms."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    if pose == 'tapas':
        body = asura(t, '#D9A877', '#9C6A3C', 'stand', headwear='turban', seed=8, look=look)
        body = body.replace('<circle cx="-100" cy="-398"', '<circle cx="-100" cy="-398" opacity="0"').replace('<circle cx="100" cy="-398"', '<circle cx="100" cy="-398" opacity="0"')
        arms = poly([(-80, -575), (-110, -760), (-70, -930)], 32, '#D9A877') + poly([(80, -575), (110, -760), (70, -930)], 32, '#D9A877')
        hands = '<circle cx="-70" cy="-936" r="21" fill="#D9A877" stroke="#2B1B3A" stroke-width="5"/><circle cx="70" cy="-936" r="21" fill="#D9A877" stroke="#2B1B3A" stroke-width="5"/>'
        g += _no_arms(body) + arms + hands
    else:
        g += asura(t, '#D9A877', '#9C6A3C', pose, headwear='turban', seed=8, look=look)
    hy = -700
    g += (f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#4A362A" stroke="{O}" stroke-width="5"/>'
          f'<ellipse cx="0" cy="{hy-146}" rx="42" ry="44" fill="#4A362A" stroke="{O}" stroke-width="5"/>')
    return g


def _no_arms(body):
    """Drops the default hanging arms from an asura() body so raised arms can be drawn instead."""
    import re
    return re.sub(r'<path d="M-?80\.0 -575\.0[^"]*"[^>]*/>', '', body)


def kapila(t, glow=0.5, eyes='closed'):
    """Sage Kapila (Vishnu, per Valmiki 1-40) seated in meditation, bluish halo."""
    g = f'<ellipse cx="0" cy="-420" rx="{300*glow+60:.0f}" ry="{420*glow+80:.0f}" fill="url(#blueaura)" opacity="{min(1,glow):.2f}"/>'
    g += asura(t, '#E0B088', '#F2C230', 'pray', beard=True, headwear='turban', seed=12)
    if eyes == 'closed':
        for ex in (-24, 24):
            g += f'<ellipse cx="{ex}" cy="-700" rx="13" ry="12" fill="#E0B088"/><path d="M{ex-12} -699 q12 8 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
    hy = -700
    g += (f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#5A463A" stroke="{O}" stroke-width="5"/>'
          f'<ellipse cx="0" cy="{hy-146}" rx="42" ry="44" fill="#5A463A" stroke="{O}" stroke-width="5"/>')
    return g


def disguised_indra(t, pose='evil', look=0):
    """Indra in a rakshasa form, as Valmiki says (1-39): dark skin, fangs, still the blue of Indra's dhoti."""
    return asura(t, '#4A5A3A', '#3E6FB5', pose, headwear='crown', expr='evil', seed=14, look=look)


# ---------------- places and props (reusable) ----------------
def ayodhya(t, gid, cols=DAY):
    return _dh.mithila(t, gid, cols, mandap=False)


def underworld(t, gid, depth=1.0):
    """Cut-away earth: the surface band at the top, rock layers going down into Patala."""
    s = [sky(*UNDER, gid)]
    for i, col in enumerate(('#6A4A2A', '#5A3E26', '#4A3220', '#3A281A')):
        y = 200 + i * 220
        s.append(f'<path d="M0 {y} Q540 {y+40} 1080 {y} V{y+240} H0Z" fill="{col}" opacity="{0.9 if depth > i/4 else 0.4:.2f}"/>')
    r = random.Random(2)
    for i in range(24):
        s.append(f'<ellipse cx="{r.uniform(0,1080):.0f}" cy="{r.uniform(260,1100):.0f}" rx="{r.uniform(20,50):.0f}" ry="{r.uniform(10,22):.0f}" fill="#2A1C12" opacity=".6"/>')
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#3A2A1E"/>')
    s.append('<path d="M0 1150 Q540 1110 1080 1150" fill="none" stroke="#1A1008" stroke-width="8"/>')
    return ''.join(s)


def spade(x, y, ang, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({s})"><rect x="-8" y="-240" width="16" height="230" rx="6" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-34 -10 L34 -10 L26 50 Q0 70 -26 50Z" fill="#9AA4B0" stroke="{O}" stroke-width="5"/></g>')


def counter_big(x, y, text, k, size=120, col='#FFD54A'):
    if k <= 0: return ''
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}" '
            f'stroke="{O}" stroke-width="9" paint-order="stroke" transform="translate({x} {y}) scale({k:.3f}) translate({-x} {-y})">{text}</text>')


def crowd(t, n_rows=2, per=6, y0=1700, s=0.26, pose='stand', walk=0.0, look=0):
    g = ''
    for r in range(n_rows):
        for i in range(per):
            x = 120 + i * (840 / (per - 1)) + (40 if r % 2 else 0)
            y = y0 - r * 110 - 10 * abs(math.sin(t * 6 + i)) * walk
            g += put(x, y, s * (1 - 0.1 * r), sagara_son(t, i + r, pose, look))
    return g


def hum_wave(x, y, t, t0):
    """Kapila's hum: rings of fire spreading out."""
    if t < t0: return ''
    g = ''
    for i in range(4):
        u = (t - t0) * 0.9 - i * 0.18
        if 0 < u < 1:
            g += f'<ellipse cx="{x}" cy="{y}" rx="{120+900*u:.0f}" ry="{60+300*u:.0f}" fill="none" stroke="#FF8A3D" stroke-width="{18*(1-u)+2:.0f}" opacity="{1-u:.2f}"/>'
    return g


def five_fires(x, y, t, k=1.0):
    """Panchagni: four fires around the ascetic, the sun above as the fifth."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    for dx, dy in ((-260, 0), (260, 0), (-150, 80), (150, 80)):
        for j in range(5):
            h = 90 + 50 * abs(math.sin(t * 7 + j + dx))
            xx = x + dx - 40 + j * 20
            g += f'<path d="M{xx-22} {y+dy} Q{xx} {y+dy-h*1.4:.0f} {xx+22} {y+dy}Z" fill="url(#flame)" opacity=".95"/>'
        g += f'<ellipse cx="{x+dx}" cy="{y+dy+4}" rx="60" ry="14" fill="#5A3A22" stroke="{O}" stroke-width="4"/>'
    g += f'<circle cx="{x}" cy="{y-1080}" r="80" fill="#FFE7B0"/><circle cx="{x}" cy="{y-1080}" r="220" fill="url(#sunglow)"/>'
    return g + '</g>'


def ganga_fall(x, y0, y1, t, k=1.0, w=260):
    """A heavy torrent coming down from the clouds; k 0..1 is how far it has fallen."""
    if k <= 0: return ''
    yb = y0 + (y1 - y0) * ease(k)
    g = f'<path d="M{x-w/2} {y0} Q{x-w/2-30} {(y0+yb)/2:.0f} {x-w*0.7:.0f} {yb:.0f} L{x+w*0.7:.0f} {yb:.0f} Q{x+w/2+30} {(y0+yb)/2:.0f} {x+w/2} {y0}Z" fill="#8FD0EA" stroke="#2F7598" stroke-width="6" opacity=".95"/>'
    for i in range(6):
        u = (t * 1.4 + i / 6) % 1
        yy = y0 + (yb - y0) * u
        g += f'<path d="M{x-w*0.4:.0f} {yy:.0f} q{w*0.2:.0f} 30 {w*0.4:.0f} 0 t{w*0.4:.0f} 0" fill="none" stroke="#FFFFFF" stroke-width="6" opacity=".7"/>'
    return g


def gen_row(t, k_list, hl=None, y=820):
    """Four generations: Sagara, Anshuman, Dilipa, Bhagiratha, as round portraits."""
    names = ['सगर', 'अंशुमान', 'दिलीप', 'भगीरथ']
    g = ''
    for i, k in enumerate(k_list):
        if k <= 0: continue
        x = 190 + i * 233
        ring = '#FFD54A' if hl == i else '#F4E4C1'
        g += f'<g transform="translate({x} {y}) scale({0.85*k:.2f})"><circle r="110" fill="#3C2668" stroke="{ring}" stroke-width="8"/>'
        fig = [sagara, lambda t: anshuman(t), dilipa, lambda t: bhagiratha(t)][i](t)
        g += f'<clipPath id="gc{i}"><circle r="104"/></clipPath><g clip-path="url(#gc{i})"><g transform="translate(0 140) scale(0.3)">{fig}</g></g>'
        g += f'<text y="170" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#FFE7B0" stroke="{O}" stroke-width="6" paint-order="stroke">{names[i]}</text></g>'
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tp, ts, tr = when('तीन पीढ़ियाँ', 'hook'), when('साठ हज़ार', 'hook'), when('राख', 'hook')
    s = [sky(*DAY, 'g_hk')]
    s.append(f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>')
    if t < ts:
        s.append(cloud(540, 420, 2.4, '#F4EEFF'))
        s.append(ganga_fall(540, 470, 1150, t, clamp((t - a - 0.3) / 1.6)))
        s.append(gen_row(t, [clamp((t - tp - i * 0.25) / 0.3) for i in range(3)], y=1360))
    else:
        s.append(crowd(t, 2, 6, 1780, 0.26))
        k = clamp((t - tr) / 0.8)
        for i in range(3):
            s.append(ash_bed(200 + i * 340, 1800, 0.9, t, k))
        if k > 0: s.append(f'<rect x="0" y="1200" width="1080" height="720" fill="#8A8480" opacity="{0.45*k:.2f}"/>')
    over = tag('3 पीढ़ियाँ?', 540, 330, popscale(t, tp) * (1 - clamp((t - ts) / 0.3)), 70, '#FFD54A')
    over += tag('60,000 राजकुमार राख?', 540, 330, popscale(t, ts), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tv = when('विश्वामित्र जी')
    s = [sky(*DAY, 'g_in'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>']
    s.append('<rect x="0" y="1300" width="1080" height="160" fill="url(#river)" opacity=".8"/>')
    s.append(put(330, 1840, 0.74, vishvamitra(t, 'raise' if t > tv else 'stand', look=5, glow=0.25)))
    s.append(put(760, 1840, 0.62, rama(t, pose='namaste', look=-5)))
    over = source_card('वाल्मीकि रामायण, बालकांड 38 से 42', clamp((t - a - 0.2) / 0.4), 330)
    return S.frame('intro', t, ''.join(s), over)


def scene_sagar(t):
    a, b = SC['sagar']['start'], SC['sagar']['end']
    tk, tb, tas, ts = when('केशिनी'), when('भृगु ऋषि'), when('असमंज'), when('साठ हज़ार', 'sagar')
    s = [ayodhya(t, 'g_sg')]
    if t < tb:
        s.append(put(540, 1840, 0.72, sagara(t, 'stand')))
        if t > tk:
            s.append(put(250, 1840, 0.62, keshini(t, pose='namaste', look=5)) + put(830, 1840, 0.62, sumati(t, pose='namaste', look=-5)))
    else:
        s.append(put(540, 1840, 0.66, bhrigu(t, 'raise', look=0, glow=0.5)))
        s.append(put(200, 1860, 0.56, keshini(t, pose='hold', look=5)) + put(880, 1860, 0.56, sumati(t, pose='hold', look=-5)))
        if t > tas:
            s.append(put(200, 1500 - 20 * math.sin(t * 3), 0.2, yuvraj(t, '#E6B88E', pose='stand', seed=9)) + counter_big(200, 1250, '1', popscale(t, tas), 100))
        if t > ts:
            k = clamp((t - ts) / 1.2)
            r = random.Random(1)
            for i in range(int(40 * k)):
                s.append(f'<circle cx="{700+r.uniform(0,340):.0f}" cy="{1000+r.uniform(0,420):.0f}" r="14" fill="#F2C79A" stroke="{O}" stroke-width="3"/>')
            s.append(counter_big(880, 1000, '60,000', popscale(t, ts), 96))
    over = tag('राजा सगर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 70, '#FFD54A')
    over += tag('केशिनी और सुमति', 540, 330, popscale(t, tk) * (1 - clamp((t - tb) / 0.3)), 60)
    over += tag('भृगु ऋषि का वरदान', 540, 330, popscale(t, tb), 58, '#FFD54A')
    return S.frame('sagar', t, ''.join(s), over)


def scene_horse(t):
    a, b = SC['horse']['start'], SC['horse']['end']
    ti, tg = when('इंद्र', 'horse'), when('घोड़ा', 'horse')
    s = [ayodhya(t, 'g_hs')]
    s.append(yajna(300, 1640, t, 1.2))
    s.append(put(300, 1880, 0.5, sagara(t, 'pray', look=6)))
    u = ease(clamp((t - tg - 0.3) / 1.6))
    if t > ti:
        s.append(f'<g opacity="{clamp((t-ti)/0.4):.2f}">' + put(760 + 500 * u, 1780, 0.6, disguised_indra(t, 'evil', look=6)) + '</g>')
    s.append(horse(720 + 500 * u, 1700, 1.0, t))
    over = tag('अश्वमेध यज्ञ', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ti) / 0.3)), 66, '#FFD54A')
    over += tag('इंद्र, राक्षस के रूप में', 540, 330, popscale(t, ti) * (1 - clamp((t - tg) / 0.3)), 54)
    over += tag('घोड़ा चोरी!', 540, 330, popscale(t, tg), 70, '#FFD54A')
    return S.frame('horse', t, ''.join(s), over)


def scene_dig(t):
    a, b = SC['dig']['start'], SC['dig']['end']
    tk, tp, td = when('धरती खोद'), when('पाताल'), when('दिग्गज')
    if t < tp:
        s = [ayodhya(t, 'g_dg')]
        s.append(put(540, 1860, 0.6, sagara(t, 'raise')))
        if t > tk:
            for i in range(5):
                ang = -30 + 50 * abs(math.sin(t * 5 + i))
                s.append(put(140 + i * 200 if i < 2 else 140 + (i + 1) * 160, 1900, 0.32, sagara_son(t, i, 'grip')) + spade(150 + i * 200 if i < 2 else 150 + (i + 1) * 160, 1760, ang, 0.8))
    else:
        s = [underworld(t, 'g_dg', clamp((t - tp) / 2))]
        for i in range(4):
            dy = 30 * math.sin(t * 5 + i)
            s.append(put(160 + i * 250, 1300 + dy, 0.24, sagara_son(t, i, 'grip')) + spade(170 + i * 250, 1240 + dy, -30 + 40 * abs(math.sin(t * 6 + i)), 0.6))
        if t > td:
            for i in range(4):
                k = clamp((t - td - i * 0.3) / 0.5)
                if k > 0:
                    s.append(f'<g opacity="{k:.2f}">' + elephant(150 + i * 260, 1700, 0.75, t) + '</g>')
    over = tag('धरती खोद डालो', 540, 330, popscale(t, tk) * (1 - clamp((t - tp) / 0.3)), 64, '#FFD54A')
    over += tag('पाताल तक', 540, 330, popscale(t, tp) * (1 - clamp((t - td) / 0.3)), 70)
    over += tag('चारों दिग्गज', 540, 330, popscale(t, td), 66, '#FFD54A')
    return S.frame('dig', t, ''.join(s), over)


def scene_kapila(t):
    a, b = SC['kapila']['start'], SC['kapila']['end']
    tk, tg, tc = when('कपिल मुनि', 'kapila'), when('घोड़ा', 'kapila'), when('चोर')
    s = [underworld(t, 'g_kp')]
    s.append(put(330, 1720, 0.7, kapila(t, glow=0.4 + 0.1 * math.sin(t * 2))))
    if t > tg: s.append(horse(800, 1600, 0.9, t))
    if t > tc:
        u = ease(clamp((t - tc - 0.3) / 1.6))
        for i in range(4):
            s.append(put(1180 - 380 * u + i * 110, 1900, 0.34, sagara_son(t, i, 'talk' if i % 2 else 'grip', look=-6)) + spade(1190 - 380 * u + i * 110, 1720, -50, 0.7))
    over = tag('उत्तर-पूर्व में', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 64)
    over += tag('कपिल मुनि', 540, 330, popscale(t, tk) * (1 - clamp((t - tc) / 0.3)), 70, '#FFD54A')
    over += tag('मुनि को चोर समझा', 540, 330, popscale(t, tc), 60)
    return S.frame('kapila', t, ''.join(s), over)


def scene_ash(t):
    a, b = SC['ash']['start'], SC['ash']['end']
    th, tr, tb = when('हुंकार'), when('राख के ढेर'), when('ब्रह्मा जी', 'ash')
    s = [underworld(t, 'g_as')]
    if t < tb:
        s.append(put(330, 1720, 0.7, kapila(t, glow=0.5 + 0.5 * clamp((t - th) / 0.3), eyes='open' if t > th else 'closed')))
        s.append(hum_wave(330, 1400, t, th))
        k = clamp((t - tr) / 0.6)
        for i in range(4):
            x = 640 + i * 120
            if k < 1: s.append(f'<g opacity="{1-k:.2f}">' + put(x, 1900, 0.34, sagara_son(t, i, 'grip', look=-6)) + '</g>')
        if t > th + 0.4:
            s.append(f'<rect width="1080" height="1920" fill="#FF6A2A" opacity="{0.25*clamp((t-th-0.4)/0.3)*(1-k):.2f}"/>')
        s.append(ash_bed(820, 1880, 1.0, t, k) + smoke(820, 1700, t, k))
    else:
        s.append(cloud(540, 1100, 2.4, '#F4EEFF', 0.9))
        s.append(put(330, 1180, 0.5, brahma(t, 'raise', glow=0.3)))
        s.append(lotus(760, 1180, 3.0) + put(760, 1170, 0.5, deity(t, 'vis', pose='namaste')))
        s.append(ash_bed(540, 1820, 1.2, t, 1.0))
    over = tag('एक हुंकार', 540, 330, popscale(t, th) * (1 - clamp((t - tr) / 0.3)), 70, '#FFD54A')
    over += tag('राख के ढेर', 540, 330, popscale(t, tr) * (1 - clamp((t - tb) / 0.3)), 70)
    over += tag('कपिल रूप में विष्णु', 540, 330, popscale(t, tb), 58, '#FFD54A')
    return S.frame('ash', t, ''.join(s), over)


def scene_anshu(t):
    a, b = SC['anshu']['start'], SC['anshu']['end']
    tr, tw = when('चाचाओं की राख'), when('पानी', 'anshu')
    if t < tr:
        s = [ayodhya(t, 'g_an')]
        s.append(put(330, 1860, 0.66, sagara(t, 'raise', look=6)))
        u = ease(clamp((t - a - 0.8) / 1.5))
        s.append(put(700 + 300 * u, 1860, 0.62, anshuman(t, 'namaste' if u < 0.05 else 'stand', look=-5, walk=1.0 if u > 0 else 0)))
    else:
        s = [underworld(t, 'g_an')]
        s.append(ash_bed(620, 1820, 1.2, t, 1.0))
        s.append(put(240, 1860, 0.66, anshuman(t, 'namaste', look=6)))
        if t > tw:
            k = popscale(t, tw)
            s.append(f'<g transform="translate(760 1100) scale({k:.2f})"><path d="M0 -90 Q60 0 60 30 A60 60 0 0 1 -60 30 Q-60 0 0 -90Z" fill="#8FD0EA" stroke="{O}" stroke-width="6"/>'
                     f'<path d="M-90 -90 L90 110" stroke="#D0353A" stroke-width="18" stroke-linecap="round"/></g>')
    over = tag('पोते अंशुमान', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tr) / 0.3)), 66, '#FFD54A')
    over += tag('तर्पण को पानी नहीं', 540, 330, popscale(t, tw), 58)
    return S.frame('anshu', t, ''.join(s), over)


def scene_garuda(t):
    a, b = SC['garuda']['start'], SC['garuda']['end']
    tg, ts = when('गंगा जल', 'garuda'), when('स्वर्ग', 'garuda')
    s = [underworld(t, 'g_gr')]
    s.append(ash_bed(620, 1840, 1.1, t, 1.0))
    s.append(put(200, 1860, 0.6, anshuman(t, 'namaste', look=6)))
    u = ease(clamp((t - a) / 1.4))
    s.append(garuda(780, 500 + 600 * u, 1.1, t))
    if t > tg:
        s.append(f'<g opacity="{clamp((t-tg)/0.5):.2f}">' + cloud(540, 640, 1.6, '#E8F6FF') + ganga_fall(540, 700, 900, t, 1.0, 140) + '</g>')
    if t > ts:
        for i in range(8):
            uu = ((t - ts) * 0.5 + i / 8) % 1
            s.append(f'<circle cx="{480+i*24:.0f}" cy="{1760-900*uu:.0f}" r="10" fill="#FFF4C2" opacity="{1-uu:.2f}"/>')
    over = tag('गरुड़ जी', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tg) / 0.3)), 70)
    over += tag('गंगा जल से तर्पण', 540, 330, popscale(t, tg), 60, '#FFD54A')
    return S.frame('garuda', t, ''.join(s), over)


def scene_gen1(t):
    a, b = SC['gen1']['start'], SC['gen1']['end']
    ty, tu = when('यज्ञ पूरा'), when('उपाय', 'gen1')
    s = [ayodhya(t, 'g_g1')]
    s.append(yajna(300, 1640, t, 1.2) + horse(780, 1700, 0.9, t))
    s.append(put(300, 1880, 0.5, sagara(t, 'pray' if t < tu else 'stand', look=6)))
    s.append(put(560, 1880, 0.46, anshuman(t, 'namaste', look=-4)))
    if t > tu:
        k = popscale(t, tu)
        s.append(f'<text x="300" y="1040" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(140*k)}" fill="#FFE7B0" stroke="{O}" stroke-width="7" paint-order="stroke">?</text>')
    over = tag('यज्ञ पूरा हुआ', 540, 330, popscale(t, ty) * (1 - clamp((t - tu) / 0.3)), 66, '#FFD54A')
    over += tag('पहली पीढ़ी: सगर', 540, 330, popscale(t, tu), 60)
    return S.frame('gen1', t, ''.join(s), over)


def scene_gen2(t):
    a, b = SC['gen2']['start'], SC['gen2']['end']
    tb, td, tn = when('बत्तीस हज़ार वर्ष'), when('दिलीप', 'gen2'), when('नहीं ला पाया')
    s = [_rk.mountain_bg(t, 'g_g2', SKY)]
    if t < td:
        s.append(put(540, 1840, 0.7, anshuman(t, 'namaste', glow=0.3 + 0.1 * math.sin(t * 3))))
        s.append(counter_big(540, 860, '32,000', popscale(t, tb), 120))
    else:
        s.append(put(540, 1840, 0.7, dilipa(t, 'stand')))
        k = popscale(t, td + 0.8)
        s.append(f'<text x="760" y="1050" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(140*k)}" fill="#FFE7B0" stroke="{O}" stroke-width="7" paint-order="stroke">?</text>')
    if t > tn:
        s.append(f'<rect width="1080" height="1920" fill="#0E0820" opacity="{0.3*clamp((t-tn)/0.5):.2f}"/>')
    over = tag('अंशुमान का तप', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - td) / 0.3)), 64, '#FFD54A')
    over += tag('दिलीप भी नहीं ला पाए', 540, 330, popscale(t, td), 56)
    return S.frame('gen2', t, ''.join(s), over)


def scene_bhagi(t):
    a, b = SC['bhagi']['start'], SC['bhagi']['end']
    tg, th, tf, to = when('गोकर्ण'), when('हाथ ऊपर'), when('पाँच अग्नियों'), when('एक बार', 'bhagi')
    s = [_rk.mountain_bg(t, 'g_bg', FIRE)]
    if t < tg:
        s.append(ayodhya(t, 'g_bg2'))
        s.append(put(400, 1860, 0.64, bhagiratha(t, 'stand', look=5)))
        s.append(put(760, 1860, 0.56, asura(t, '#C98F62', '#3F6FA8', 'pray', headwear='turban', seed=19, look=-5)))
    else:
        s.append(put(540, 1640, 0.62, bhagiratha(t, 'tapas' if t > th else 'pray', glow=0.3 + 0.1 * math.sin(t * 3))))
        s.append(five_fires(540, 1560, t, clamp((t - tf) / 0.6)))
        if t > to:
            s.append(f'<g transform="translate(880 1000) scale({popscale(t, to):.2f})"><circle r="80" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                     f'<text y="24" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="62" fill="#5A2A10">1/मास</text></g>')
    over = tag('भगीरथ', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tg) / 0.3)), 76, '#FFD54A')
    over += tag('गोकर्ण में तप', 540, 330, popscale(t, tg) * (1 - clamp((t - tf) / 0.3)), 66)
    over += tag('पंचाग्नि तप', 540, 330, popscale(t, tf), 66, '#FFD54A')
    return S.frame('bhagi', t, ''.join(s), over)


def scene_boon(t):
    a, b = SC['boon']['start'], SC['boon']['end']
    tm, ti = when('पुरखों की मुक्ति'), when('इक्ष्वाकु वंश')
    s = [_rk.mountain_bg(t, 'g_bn', DAY)]
    k = ease(clamp((t - a) / 1.0))
    s.append(f'<g opacity="{k:.2f}">' + cloud(720, 1200, 2.0, '#FFF4E0') + put(720, 1260, 0.6, brahma(t, 'raise', glow=0.5)) + '</g>')
    s.append(put(260, 1860, 0.64, bhagiratha(t, 'pray', look=5)))
    for i, (ti_, txt) in enumerate(((tm, 'पुरखों की मुक्ति'), (ti, 'वंश आगे चले'))):
        kk = popscale(t, ti_)
        if kk > 0:
            s.append(f'<g transform="translate(540 {620+i*140}) scale({kk:.2f})"><rect x="-260" y="-56" width="520" height="104" rx="32" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
                     f'<text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#FFE7B0">{i+1}. {txt}</text></g>')
    over = tag('ब्रह्मा जी प्रसन्न', 540, 330, popscale(t, a + 0.3), 64, '#FFD54A')
    return S.frame('boon', t, ''.join(s), over)


def scene_force(t):
    a, b = SC['force']['start'], SC['force']['end']
    tg, ts = when('गिरना'), when('भगवान शिव', 'force')
    s = [sky(*DAY, 'g_fc'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>']
    s.append(cloud(540, 380, 2.6, '#F4EEFF'))
    if t < ts:
        k = clamp((t - tg) / 1.2)
        s.append(ganga_fall(540, 440, 1500, t, k, 300))
        s.append(cracks(540, 1500, clamp((t - tg - 0.9) / 0.6)))
        s.append(put(200, 1880, 0.5, bhagiratha(t, 'pray', look=6)))
    else:
        k = clamp((t - ts) / 0.8)
        s.append(f'<g opacity="{k:.2f}">' + shiva_on(540, 1450, 0.78, t) + '</g>')
        s.append(f'<circle cx="540" cy="1200" r="{380+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{0.6*k:.2f}"/>')
        s.append(put(200, 1880, 0.5, bhagiratha(t, 'pray', look=6)))
    over = tag('धरती नहीं सह पाएगी', 540, 330, popscale(t, tg) * (1 - clamp((t - ts) / 0.3)), 56)
    over += tag('केवल भगवान शिव', 540, 330, popscale(t, ts), 62, '#FFD54A')
    return S.frame('force', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tp, tv, t2 = when('तीन पीढ़ियाँ', 'end'), when('वरदान', 'end'), when('भाग 2')
    s = [_rk.mountain_bg(t, 'g_en', SKY)]
    ks = [clamp((t - a - 0.3 - i * 0.6) / 0.4) for i in range(3)] + [clamp((t - tv) / 0.4)]
    s.append(gen_row(t, ks, hl=3 if t > tv else None))
    s.append(put(540, 1860, 0.6, bhagiratha(t, 'tapas', glow=0.5)))
    over = tag('3 पीढ़ियाँ बीत गईं', 540, 330, popscale(t, tp) * (1 - clamp((t - t2) / 0.3)), 60)
    over += tag('भाग 2: कल', 540, 330, popscale(t, t2), 76, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'sagar': scene_sagar, 'horse': scene_horse, 'dig': scene_dig,
          'kapila': scene_kapila, 'ash': scene_ash, 'anshu': scene_anshu, 'garuda': scene_garuda, 'gen1': scene_gen1,
          'gen2': scene_gen2, 'bhagi': scene_bhagi, 'boon': scene_boon, 'force': scene_force, 'end': scene_end}
