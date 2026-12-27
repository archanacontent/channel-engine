import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_sk = _load('skscenes', '/home/claude/skanda/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_rk = _load('rkscenes', '/home/claude/ravankailash/scenes.py')
_dh = _load('dhscenes', '/home/claude/dhanush/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_gj = _load('gjscenes', '/home/claude/gajendra/scenes.py')
narada, kamadeva, indra, king = _sv.narada, _sk.kamadeva, _pr.indra, _pr.king
shiva_on, mithila, ocean, lotus, ripples = _rk.shiva_on, _dh.mithila, _nk.ocean, _br.lotus, _gj.ripples

S = Story('/home/claude/naradmoh/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml); the previous video (Rameswaram) used rama
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
DAWN = ('#19376D', '#576CBC', '#E8B8A0')
MILK = ('#2A3A7A', '#7A8ACC', '#DCE2F4')
SPRING = ('#3A5A9A', '#8AB0E0', '#F4D8E0')


# ---------------- characters (reusable) ----------------
def kapi_head(t, fur='#9C7048', face='#EBCB9F', hy=-700, look=0, mouth='wow', seed=0):
    """A monkey head drawn over a human figure's head (asura/prince head centre at 0,hy). Used for Narada's monkey face."""
    s = []
    for ex in (-70, 70):
        s.append(f'<circle cx="{ex}" cy="{hy+4}" r="24" fill="{fur}" stroke="{O}" stroke-width="5"/><circle cx="{ex}" cy="{hy+4}" r="12" fill="{face}"/>')
    s.append(f'<circle cx="0" cy="{hy}" r="74" fill="{fur}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 {hy-30} Q-26 {hy-62} -48 {hy-36} Q-62 {hy+10} -40 {hy+40} Q0 {hy+66} 40 {hy+40} Q62 {hy+10} 48 {hy-36} Q26 {hy-62} 0 {hy-30}Z" fill="{face}"/>')
    s.append(f'<ellipse cx="0" cy="{hy+36}" rx="40" ry="28" fill="{face}" stroke="{O}" stroke-width="4"/>')
    s.append(f'<ellipse cx="-8" cy="{hy+22}" rx="4" ry="3" fill="{O}"/><ellipse cx="8" cy="{hy+22}" rx="4" ry="3" fill="{O}"/>')
    blink = ((t + seed * 1.1) % 3.7) < 0.13
    for ex in (-22, 22):
        if blink:
            s.append(f'<path d="M{ex-10} {hy-6} q10 8 20 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{ex}" cy="{hy-6}" rx="10" ry="10" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy-6}" r="5" fill="{O}"/>')
        s.append(f'<path d="M{ex-12} {hy-24} q12 -6 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    if mouth == 'wow':
        s.append(f'<ellipse cx="0" cy="{hy+44}" rx="9" ry="8" fill="#7A2A2A"/>')
    elif mouth == 'angry':
        s.append(f'<path d="M-16 {hy+48} q16 -10 32 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        s.append(f'<path d="M-34 {hy-30} L-10 {hy-20} M34 {hy-30} L10 {hy-20}" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M-16 {hy+42} q16 10 32 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    # Narada's orange turban stays on top
    s.append(f'<path d="M-68 {hy-30} Q-80 {hy-120} 0 {hy-122} Q80 {hy-120} 68 {hy-30} Q0 {hy-60} -68 {hy-30}Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="0" cy="{hy-72}" r="9" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)


def narada_kapi(t, pose='stand', look=0, mouth='smile', glow=0.0):
    """Narada with the monkey face Vishnu gave him at the swayamvar (Ramcharitmanas, Bala Kand)."""
    return narada(t, pose, look, glow) + kapi_head(t, look=look, mouth=mouth)


def vishnu(t, pose='stand', look=0, **kw): return deity(t, 'vis', pose=pose, **kw)


def vishnu_king(t, pose='stand', look=0):
    """Vishnu in a king's form at the swayamvar: blue skin, yellow silk, crown."""
    return asura(t, '#6F9BD8', '#F2C230', pose, headwear='crown', seed=4, look=look)


def vishwamohini(t, **kw): return woman(t, '#F2D3B0', '#E85A8A', '#E2A93B', crown=True, **kw)
def apsara(t, i=0, **kw): return woman(t, ['#F2D3B0', '#E6B88E', '#F2C79A'][i % 3], ['#8E4AA6', '#2E8B9A', '#E8913A'][i % 3], '#E2A93B', **kw)


def gana(t, i=0, pose='stand', laugh=0.0, look=0):
    """One of Shiva's two ganas in brahmin disguise: white dhoti, turban; laugh shakes the body and opens the mouth."""
    sh = 6 * math.sin(t * 30) * laugh
    g = f'<g transform="translate({sh:.1f} 0)">' + asura(t, ['#C98F62', '#B07A50'][i % 2], '#F4F1EA', pose, headwear='turban', seed=11 + i, look=look)
    if laugh > 0:
        g += f'<ellipse cx="0" cy="-652" rx="22" ry="{8+10*abs(math.sin(t*16)):.0f}" fill="#7A2A2A" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


# ---------------- places and props (reusable) ----------------
def himalaya_cave(t, gid, cols=SKY):
    """Himalayan slope with a cave mouth on the left and the Ganga flowing close by on the right."""
    s = [sky(*cols, gid)]
    s.append('<path d="M-60 1180 L200 600 L380 820 L600 460 L860 820 L1140 620 V1300 H-60Z" fill="#5A6A9A" stroke="#1E2A4A" stroke-width="5"/>')
    s.append('<path d="M600 460 L550 580 L600 560 L650 620 L680 560Z M200 600 L160 700 L210 680 L250 720Z" fill="#F4F8FA"/>')
    s.append(cloud(260 + 30 * math.sin(t * 0.4), 420, 1.0, '#E8ECFF', 0.5))
    s.append(f'<path d="M0 1160 Q540 1100 1080 1160 V1920 H0Z" fill="#4A5A7A"/>')
    s.append('<path d="M-40 1920 L-40 900 Q160 760 420 900 L460 1920Z" fill="#3A4060" stroke="#1E2A4A" stroke-width="6"/>')
    s.append('<path d="M40 1920 L40 1010 Q170 900 360 1010 L380 1920Z" fill="#1C2038"/>')
    s.append('<path d="M700 1160 Q760 1400 680 1600 Q620 1760 760 1920 H1080 V1160Z" fill="url(#river)"/>')
    for k in range(4):
        off = (t * 60 + k * 120) % 480
        s.append(f'<path d="M{760+40*math.sin(k):.0f} {1180+off:.0f} q60 20 120 0 t120 0" fill="none" stroke="#DFF3FA" stroke-width="5" opacity=".6"/>')
    return ''.join(s)


def heaven(t, gid):
    s = [sky('#1E2A5A', '#4A5AA0', '#B8C4F0', gid), stars(t, 5, 40, 700)]
    for i, (x, y, sc) in enumerate(((180, 1250, 2.2), (540, 1330, 2.8), (900, 1250, 2.2), (300, 1520, 2.6), (800, 1540, 2.6))):
        s.append(cloud(x + 20 * math.sin(t * 0.8 + i), y, sc, '#F4EEFF', 0.95))
    return ''.join(s)


def kshirsagar(t, gid):
    """The ocean of milk: pale waves, Vishnu's lotus seat in the middle."""
    s = [sky(*MILK, gid), stars(t, 7, 30, 700)]
    s.append(ocean(t, 1250, '#E8ECF8', '#FFFFFF'))
    s.append('<circle cx="540" cy="1150" r="420" fill="url(#halo)" opacity=".6"/>')
    return ''.join(s)


def spring_bg(t, gid):
    """Kama's spring: blossoming trees and falling petals around the cave."""
    s = [himalaya_cave(t, gid, SPRING)]
    for x, y in ((560, 1260), (960, 1220)):
        s.append(f'<g transform="translate({x},{y})"><rect x="-14" y="-160" width="28" height="170" fill="#7A5232" stroke="{O}" stroke-width="4"/>'
                 f'<circle cx="0" cy="-220" r="110" fill="#F2A8C8" stroke="{O}" stroke-width="5"/><circle cx="-60" cy="-180" r="60" fill="#F7C4DA"/></g>')
    r = random.Random(3)
    for i in range(16):
        u = (t * 0.25 + r.random()) % 1
        x = r.uniform(80, 1000) + 40 * math.sin(t * 2 + i)
        s.append(f'<ellipse cx="{x:.0f}" cy="{300+1300*u:.0f}" rx="10" ry="6" fill="#F7A8C8" opacity="{1-u*0.6:.2f}" transform="rotate({i*40} {x:.0f} {300+1300*u:.0f})"/>')
    return ''.join(s)


def gruha(x, y, s):
    """A pond seen from above-front: water with a rim, for reflections."""
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse rx="300" ry="90" fill="#5A8AC0" stroke="{O}" stroke-width="6"/>'
            f'<ellipse rx="270" ry="70" fill="#7AAAD8"/></g>')


def mala(x, y, s, k=1.0):
    """The wedding garland (jaymala), a loop of flowers."""
    if k <= 0: return ''
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*ease(k):.3f})">'
    for i in range(14):
        a = math.pi * i / 13
        g += f'<circle cx="{110*math.cos(a):.0f}" cy="{160*math.sin(a):.0f}" r="18" fill="{["#F7A01E", "#E8302E"][i % 2]}" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def gtree(x, y, s, k=1.0, uproot=0.0):
    """A small tree of pride growing from a heart; uproot 0..1 pulls it out."""
    if k <= 0: return ''
    dy = -260 * ease(uproot); rot = 40 * ease(uproot)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M0 40 C-60 -10 -40 -70 0 -36 C40 -70 60 -10 0 40Z" fill="#E85A8A" stroke="{O}" stroke-width="5"/>'
    g += f'<g transform="translate(0 {dy:.0f}) rotate({rot:.0f})" opacity="{1-0.6*uproot:.2f}"><rect x="-10" y="{-30-140*k:.0f}" width="20" height="{140*k:.0f}" fill="#7A5232" stroke="{O}" stroke-width="4"/>'
    g += f'<circle cx="0" cy="{-50-170*k:.0f}" r="{80*k:.0f}" fill="#5A8A3A" stroke="{O}" stroke-width="5"/></g>'
    return g + '</g>'


def _two(t, ta, tb, a_txt, b_txt, sa=60, sb=60, ca='#FFE7B0', cb='#FFD54A', tc=None):
    """Two tags in sequence at the top; the first fades when the second pops."""
    o = tag(a_txt, 540, 330, popscale(t, ta) * (1 - clamp((t - tb) / 0.3)), sa, ca)
    o += tag(b_txt, 540, 330, popscale(t, tb) * (1 - (clamp((t - tc) / 0.3) if tc else 0)), sb, cb)
    return o


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tv, ts = when('वानर का मुख', 'hook'), when('राम अवतार', 'hook')
    s = [mithila(t, 'g_hk', SKY)]
    k = clamp((t - tv) / 0.4)
    if t < tv:
        s.append(put(540, 1800, 0.8, narada(t, 'raise', look=0, glow=0.3)))
    else:
        s.append(put(540, 1800, 0.8, narada_kapi(t, 'raise' if t < ts else 'stand', look=-3, mouth='wow')))
        s.append(f'<circle cx="540" cy="1240" r="{260*k:.0f}" fill="url(#halo)" opacity="{0.6*(1-k):.2f}"/>')
    if t > ts:
        s.append(f'<g opacity="{clamp((t-ts)/0.5):.2f}">' + put(200, 1800, 0.5, vishnu(t, 'namaste')) + '</g>')
        s.append(put(900, 1820, 0.4, monkey(t, '#B8804A', '#F0CFA0', '#6E9A4A', 'namaste', look=-6, seed=3)))
    over = tag('वानर का मुख?', 540, 330, popscale(t, tv) * (1 - clamp((t - ts) / 0.3)), 70, '#FFD54A')
    over += tag('श्राप और राम अवतार', 540, 330, popscale(t, ts), 58)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    tn = when('नारद जी का श्राप')
    s = [_rk.mountain_bg(t, 'g_in')]
    s.append(shiva_on(330, 1500, 0.62, t))
    s.append(put(760, 1820, 0.6, gauri(t, pose='namaste', look=-6)))
    if t > tn:
        k = clamp((t - tn) / 0.5)
        s.append(f'<g opacity="{k:.2f}">' + cloud(560, 880, 1.6, '#FFF4E0') + put(560, 1000, 0.26, narada(t, 'raise', look=0, glow=0.4)) + '</g>')
    over = source_card('रामचरितमानस, बालकांड', clamp((t - a - 0.2) / 0.4), 330)
    over += tag('एक कल्प का अवतार', 540, 560, popscale(t, tn), 54, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def gauri(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)


def seated_narada(t, eyes_closed=True, kapi=False, glow=0.0):
    g = narada(t, 'pray', 0, glow)
    if eyes_closed: g += _sv.closed_eyes('#F0C8A0')
    return g


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    tg, ts = when('गंगा', 'tapas'), when('गहरी समाधि')
    s = [himalaya_cave(t, 'g_tp')]
    glow = 0.3 + 0.4 * clamp((t - ts) / 0.8) + 0.08 * math.sin(t * 3)
    s.append(put(200, 1640, 0.5, seated_narada(t, eyes_closed=t > ts, glow=glow)))
    if t > ts:
        for i in range(3):
            u = ((t - ts) * 0.4 + i / 3) % 1
            s.append(f'<text x="{260+60*i}" y="{1000-300*u:.0f}" font-family="{FONT}" font-weight="700" font-size="54" fill="#FFE7B0" opacity="{1-u:.2f}">ॐ</text>')
    over = tag('हिमालय की गुफा', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tg) / 0.3)), 60) + \
        tag('पास में गंगा', 540, 330, popscale(t, tg) * (1 - clamp((t - ts) / 0.3)), 64) + tag('गहरी समाधि', 540, 330, popscale(t, ts), 66, '#FFD54A')
    return S.frame('tapas', t, ''.join(s), over)


def scene_indra(t):
    a, b = SC['indra']['start'], SC['indra']['end']
    tsv, tk = when('स्वर्ग', 'indra'), when('कामदेव', 'indra')
    s = [heaven(t, 'g_id')]
    s.append(put(380, 1700, 0.72, indra(t, 'stand' if t < tk else 'raise', look=5)))
    s.append(f'<g opacity="{1-clamp((t-tk)/0.4):.2f}">' + cloud(820, 900, 1.3, '#FFF4E0') + put(820, 1000, 0.22, narada(t, 'pray')) + '</g>')
    s.append(f'<text x="560" y="1020" font-family="{FONT}" font-weight="700" font-size="110" fill="#FFD54A" stroke="{O}" stroke-width="6" paint-order="stroke" opacity="{clamp((t-a-0.5)/0.4)*(1-clamp((t-tk)/0.4)):.2f}">!</text>')
    if t > tk:
        u = ease(clamp((t - tk) / 1.2))
        s.append(put(1100 - 340 * u, 1700, 0.62, kamadeva(t, look=-5)))
    over = tag('इंद्र का डर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 66) + tag('कामदेव भेजे गए', 540, 330, popscale(t, tk), 60, '#FFD54A')
    return S.frame('indra', t, ''.join(s), over)


def scene_kama(t):
    a, b = SC['kama']['start'], SC['kama']['end']
    tv, tr, tn, th = when('वसंत'), when('रंभा'), when('कोई असर'), when('हारकर')
    s = [spring_bg(t, 'g_km') if t > tv else himalaya_cave(t, 'g_km')]
    s.append(put(200, 1640, 0.5, seated_narada(t, glow=0.5 if t > tn else 0.3)))
    if t > tr and t < th:
        for i in range(3):
            sw = 30 * math.sin(t * 3 + i * 2)
            s.append(put(560 + i * 170 + sw, 1820, 0.42, apsara(t, i, pose='bless', seed=i)))
    if t < th:
        s.append(put(700, 1500, 0.4, kamadeva(t, look=-6)))
        if t > tn:
            u = ((t - tn) * 1.4) % 1
            x = 620 - 300 * u
            s.append(f'<circle cx="{x:.0f}" cy="{1140+40*u:.0f}" r="16" fill="#F06A9A" stroke="{O}" stroke-width="3" opacity="{1-u:.2f}"/>')
    else:
        k = clamp((t - th) / 0.6)
        s.append(put(470, 1660 - 30 * k, 0.4, f'<g transform="rotate({-60*k:.0f} 0 -200)">{kamadeva(t, look=-6)}</g>'))
    over = tag('कामदेव का वसंत', 540, 330, popscale(t, tv) * (1 - clamp((t - tn) / 0.3)), 60, '#FFD54A')
    over += tag('मन नहीं डिगा', 540, 330, popscale(t, tn) * (1 - clamp((t - th) / 0.3)), 66)
    over += tag('कामदेव हार गए', 540, 330, popscale(t, th), 62, '#FFD54A')
    return S.frame('kama', t, ''.join(s), over)


def scene_pride(t):
    a, b = SC['pride']['start'], SC['pride']['end']
    ta, tj = when('अहंकार'), when('काम को जीत')
    s = [himalaya_cave(t, 'g_pd', DAWN)]
    s.append(put(540, 1820, 0.78, narada(t, 'raise' if t > tj else 'stand', look=0, glow=0.2)))
    if t > ta:
        k = clamp((t - ta) / 0.6)
        s.append(gtree(760, 1180, 0.9, k))
        s.append(f'<circle cx="540" cy="1260" r="{300+30*math.sin(t*6):.0f}" fill="url(#cursglow)" opacity="{0.5*k:.2f}"/>')
    over = tag('क्रोध नहीं आया', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ta) / 0.3)), 64)
    over += tag('पर अहंकार आ गया', 540, 330, popscale(t, ta), 62, '#FFD54A')
    return S.frame('pride', t, ''.join(s), over)


def scene_shiva(t):
    a, b = SC['shiva']['start'], SC['shiva']['end']
    tn = when('कभी मत')
    s = [_rk.mountain_bg(t, 'g_sh')]
    s.append(shiva_on(330, 1500, 0.62, t))
    u = ease(clamp((t - a) / 1.4))
    s.append(put(1100 - 300 * u, 1820, 0.6, narada(t, 'raise', look=-6)))
    if t > tn:
        k = popscale(t, tn)
        s.append(f'<g transform="translate(560 960) scale({k:.2f})"><circle r="90" fill="#FFF8E6" stroke="{O}" stroke-width="7"/><path d="M-54 -54 L54 54" stroke="#D0353A" stroke-width="16" stroke-linecap="round"/>'
                 f'<text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="{O}">हरि</text></g>')
    over = tag('शिव जी के पास', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tn) / 0.3)), 64)
    over += tag('हरि को मत सुनाना', 540, 330, popscale(t, tn), 60, '#FFD54A')
    return S.frame('shiva', t, ''.join(s), over)


def scene_vishnu(t):
    a, b = SC['vishnu']['start'], SC['vishnu']['end']
    tk, tg, tu = when('क्षीरसागर'), when('गर्व का पेड़'), when('उखाड़')
    s = [kshirsagar(t, 'g_vs')]
    s.append(lotus(330, 1500, 4.2) + put(330, 1490, 0.68, vishnu(t, 'stand' if t < tg else 'point', look=6)))
    s.append(put(820, 1700, 0.6, narada(t, 'raise', look=-6)))
    if t > tg:
        s.append(gtree(820, 1160, 0.8, clamp((t - tg) / 0.5), clamp((t - tu - 0.2) / 0.9)))
    over = tag('क्षीरसागर', 540, 330, popscale(t, tk) * (1 - clamp((t - tg) / 0.3)), 70, '#FFD54A')
    over += tag('गर्व का पेड़', 540, 330, popscale(t, tg), 66)
    return S.frame('vishnu', t, ''.join(s), over)


def scene_city(t):
    a, b = SC['city']['start'], SC['city']['end']
    tm, tsn, tv = when('भगवान की माया'), when('शीलनिधि'), when('स्वयंवर', 'city')
    s = []
    if t < tsn:
        k = ease(clamp((t - a) / 1.6))
        s.append(mithila(t, 'g_ct', SKY, mandap=False))
        s.append(f'<rect width="1080" height="1920" fill="#0B2447" opacity="{0.8*(1-k):.2f}"/>')
        if t > tm: s.append(sparkles(t, seed=5, n=22, area=(40, 1040, 200, 1150)))
        s.append(put(200 + 200 * k, 1820, 0.5, narada(t, 'stand', look=5)))
    else:
        s.append(mithila(t, 'g_ct', SKY))
        s.append(put(330, 1820, 0.7, king(t, 'raise' if t > tv else 'stand', look=5)))
        s.append(put(760, 1820, 0.66, vishwamohini(t, pose='namaste', look=-5)))
        if t > tv: s.append(mala(760, 1000, 0.7, clamp((t - tv) / 0.5)))
    over = tag('माया का नगर', 540, 330, popscale(t, tm) * (1 - clamp((t - tsn) / 0.3)), 66, '#FFD54A')
    over += tag('राजा शीलनिधि', 540, 330, popscale(t, tsn) * (1 - clamp((t - tv) / 0.3)), 62)
    over += tag('विश्वमोहिनी का स्वयंवर', 540, 330, popscale(t, tv), 54, '#FFD54A')
    return S.frame('city', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tr, th = when('अपना रूप'), when('परम हित')
    s = [kshirsagar(t, 'g_ak') if t > tr - 1.0 else mithila(t, 'g_ak', SKY)]
    if t < tr - 1.0:
        s.append(put(760, 1820, 0.62, vishwamohini(t, pose='stand', look=-5)))
        s.append(put(300, 1820, 0.68, narada(t, 'stand', look=6)))
        for i in range(3):
            u = ((t - a) * 0.6 + i / 3) % 1
            s.append(f'<path transform="translate({380+260*u:.0f},{1100-120*u:.0f}) scale({1-0.4*u:.2f})" d="M0 30 C-60 -20 -30 -70 0 -36 C30 -70 60 -20 0 30Z" fill="#E85A8A" stroke="{O}" stroke-width="4" opacity="{1-u:.2f}"/>')
    else:
        s.append(cloud(330, 1500, 2.0, '#FFF4E0') + put(330, 1480, 0.66, vishnu(t, 'namaste' if t > th else 'stand', look=6)))
        s.append(put(800, 1760, 0.62, narada(t, 'pray', look=-6)))
    over = tag('वैराग्य भूल गए', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tr) / 0.3)), 64)
    over += tag('मुझे अपना रूप दीजिए', 540, 330, popscale(t, tr) * (1 - clamp((t - th) / 0.3)), 56, '#FFD54A')
    over += tag('आपका परम हित', 540, 330, popscale(t, th), 64)
    return S.frame('ask', t, ''.join(s), over)


def scene_sabha(t):
    a, b = SC['sabha']['start'], SC['sabha']['end']
    tv, tk, tg = when('वानर का मुख', 'sabha'), when('राजकुमारी', 'sabha'), when('दो गण')
    s = [mithila(t, 'g_sb', SKY)]
    kp = t > tv
    s.append(put(540, 1820, 0.68, narada_kapi(t, 'stand', mouth='smile') if kp else narada(t, 'stand')))
    if kp and t < tv + 0.4:
        s.append(f'<circle cx="540" cy="1340" r="{200+300*clamp((t-tv)/0.4):.0f}" fill="url(#halo)" opacity="{0.7*(1-clamp((t-tv)/0.4)):.2f}"/>')
    if t > tk:
        s.append(put(900, 1820, 0.56, vishwamohini(t, pose='stand', look=-7)))
    if t > tg:
        lg = clamp((t - tg - 1.0) / 0.4)
        s.append(put(170, 1820, 0.5, gana(t, 0, 'raise' if lg > 0 else 'stand', laugh=lg, look=5)) + put(320, 1840, 0.46, gana(t, 1, 'stand', laugh=lg, look=5)))
    over = tag('स्वयंवर में नारद जी', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tv) / 0.3)), 58)
    over += tag('वानर का मुख!', 540, 330, popscale(t, tv) * (1 - clamp((t - tg) / 0.3)), 70, '#FFD54A')
    over += tag('शिव जी के दो गण', 540, 330, popscale(t, tg), 62)
    return S.frame('sabha', t, ''.join(s), over)


def scene_mala(t):
    a, b = SC['mala']['start'], SC['mala']['end']
    tj = when('जयमाला')
    s = [mithila(t, 'g_ml', SKY)]
    u = ease(clamp((t - a - 0.3) / 1.4))
    s.append(put(1180 - 420 * u, 1820, 0.66, vishnu_king(t, 'stand', look=-5)))
    s.append(put(460, 1820, 0.6, vishwamohini(t, pose='give' if t > tj else 'hold', look=6)))
    s.append(put(170, 1860, 0.46, narada_kapi(t, 'stand', look=6, mouth='wow')))
    if t > tj:
        k = clamp((t - tj) / 0.7)
        x = 560 + (760 - 560) * ease(k); y = 1500 - (1500 - 1310) * ease(k)
        s.append(mala(x, y, 0.62, 1.0))
        if k >= 1: s.append(sparkles(t, seed=7, n=12, area=(600, 1000, 900, 1500)))
    else:
        s.append(mala(560, 1500, 0.5, 1.0))
    over = tag('राजा के रूप में भगवान', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tj) / 0.3)), 54)
    over += tag('जयमाला', 540, 330, popscale(t, tj), 76, '#FFD54A')
    return S.frame('mala', t, ''.join(s), over)


def scene_water(t):
    a, b = SC['water']['start'], SC['water']['end']
    tp, tc = when('पानी'), when('वानर का चेहरा')
    s = [himalaya_cave(t, 'g_wt', DAWN)]
    if t < tp:
        s.append(put(330, 1820, 0.6, gana(t, 0, 'raise', laugh=1.0, look=5)) + put(540, 1840, 0.56, gana(t, 1, 'stand', laugh=1.0, look=5)))
        s.append(put(840, 1820, 0.62, narada_kapi(t, 'stand', look=-5)))
    else:
        s.append(gruha(540, 1500, 1.3))
        s.append(ripples(540, 1500, t, 1.0))
        s.append(put(300, 1820, 0.6, narada_kapi(t, 'pray', look=4, mouth='wow' if t > tc else 'smile')))
        if t > tc:
            k = clamp((t - tc) / 0.4)
            s.append(f'<g opacity="{0.85*k:.2f}" transform="translate(620 1500) scale(0.9 -0.9) translate(0 -40)">{kapi_head(t, hy=0, mouth="wow")}</g>')
            s.append(ripples(620, 1500, t, k))
    over = tag('अपना मुँह देखिए', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 64)
    over += tag('पानी में वानर का चेहरा', 540, 330, popscale(t, tc), 54, '#FFD54A')
    return S.frame('water', t, ''.join(s), over)


def scene_curse(t):
    a, b = SC['curse']['start'], SC['curse']['end']
    tr, tm, tv, tb = when('राक्षस', 'curse'), when('मनुष्य'), [c['start'] for c in SC['curse']['caps'] if 'वानर' in c['text']][0], when('पत्नी के बिरह')
    s = [himalaya_cave(t, 'g_cs', DAWN)]
    s.append(f'<rect width="1080" height="1920" fill="#3A0A14" opacity=".25"/>')
    s.append(put(300, 1820, 0.7, narada_kapi(t, 'raise', look=6, mouth='angry')))
    s.append(f'<circle cx="460" cy="1280" r="{120+20*math.sin(t*12):.0f}" fill="url(#cursglow)"/>')
    if t < tm:
        k = clamp((t - tr) / 0.6)
        for i in range(2):
            s.append(put(720 + i * 200, 1820, 0.5, gana(t, i, 'stand', look=-5)))
            if k > 0:
                s.append(f'<g opacity="{k:.2f}">' + put(720 + i * 200, 1820, 0.5, asura(t, '#5A6A3A', '#3A1A2A', 'evil', headwear='crown', expr='evil', seed=20 + i)) + '</g>')
    else:
        s.append(cloud(780, 1500, 1.8, '#E8ECFF') + put(780, 1480, 0.6, vishnu(t, 'namaste', look=-5)))
        icons = [(tm, 'मनुष्य रूप'), (tv, 'वानर सहायक'), (tb, 'पत्नी का बिरह')]
        for i, (ti, txt) in enumerate(icons):
            k = popscale(t, ti)
            if k > 0:
                s.append(f'<g transform="translate(780 {560+i*125}) scale({k:.2f})"><rect x="-200" y="-50" width="400" height="96" rx="30" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
                         f'<text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="46" fill="#FFE7B0">{txt}</text></g>')
    over = tag('गणों को श्राप', 540, 330, popscale(t, tr) * (1 - clamp((t - tm) / 0.3)), 66, '#FFD54A')
    over += tag('भगवान को श्राप', 540, 330, popscale(t, tm), 64)
    return S.frame('curse', t, ''.join(s), over)


def scene_repent(t):
    a, b = SC['repent']['start'], SC['repent']['end']
    tz, ti, tsh = when('झूठा'), when('मेरी इच्छा'), when('शंकर के सौ नाम')
    s = [kshirsagar(t, 'g_rp')]
    m = clamp((t - a - 0.4) / 1.0)
    s.append(cloud(330, 1500, 2.0, '#FFF4E0') + put(330, 1480, 0.66, vishnu(t, 'namaste' if t < ti else 'point', look=6)))
    if m < 1:
        s.append(f'<g opacity="{1-m:.2f}">' + put(800, 1760, 0.62, narada_kapi(t, 'pray', look=-6)) + '</g>')
    s.append(f'<g opacity="{m:.2f}">' + put(800, 1760, 0.62, narada(t, 'pray', look=-6, glow=0.3)) + '</g>')
    if 0 < m < 1: s.append(sparkles(t, seed=9, n=14, area=(650, 950, 900, 1500)))
    if t > tsh:
        for i in range(10):
            ang = -math.pi / 2 + i * 2 * math.pi / 10 + t * 0.6
            k = popscale(t, tsh + 0.4 + i * 0.1)
            s.append(f'<circle cx="{800+200*math.cos(ang):.0f}" cy="{1140+120*math.sin(ang):.0f}" r="{16*k:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    over = tag('माया हटी', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tz) / 0.3)), 70, '#FFD54A')
    over += tag('श्राप झूठा हो जाए', 540, 330, popscale(t, tz) * (1 - clamp((t - ti) / 0.3)), 60)
    over += tag('मेरी इच्छा', 540, 330, popscale(t, ti) * (1 - clamp((t - tsh) / 0.3)), 70, '#FFD54A')
    over += tag('शंकर के सौ नाम', 540, 330, popscale(t, tsh), 64)
    return S.frame('repent', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tv, ts, tm = when('वानरों'), when('सीता जी का बिरह'), when('रामचरितमानस कथा')
    s = [sky(*DAWN, 'g_en'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>']
    s.append(put(540, 1840, 0.74, _dh.rama(t, pose='stand' if t < ts else 'namaste', look=0)))
    if t > tv:
        for i in range(4):
            k = clamp((t - tv - i * 0.2) / 0.4)
            x = [170, 320, 760, 910][i]
            s.append(f'<g opacity="{k:.2f}">' + put(x, 1840 - 10 * abs(math.sin(t * 4 + i)), 0.36, monkey(t, *(('#D9772B', '#F3C58F', '#E9B23A') if i == 1 else ('#B8804A', '#F0CFA0', '#6E9A4A')), 'namaste', look=3 if i < 2 else -3, seed=i)) + '</g>')
    if t > ts:
        k = clamp((t - ts) / 0.6)
        s.append(f'<g opacity="{0.7*k:.2f}">' + cloud(540, 800, 1.4, '#E8ECFF') + put(540, 900, 0.2, woman(t, '#F2C79A', '#D9363E', '#E2A93B', crown=True, pose='namaste')) + '</g>')
    over = tag('वानरों का साथ', 540, 330, popscale(t, tv) * (1 - clamp((t - ts) / 0.3)), 64, '#FFD54A')
    over += tag('सीता जी का बिरह', 540, 330, popscale(t, ts) * (1 - clamp((t - tm) / 0.3)), 62)
    over += source_card('रामचरितमानस, बालकांड', clamp((t - tm) / 0.4), 330)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'tapas': scene_tapas, 'indra': scene_indra, 'kama': scene_kama,
          'pride': scene_pride, 'shiva': scene_shiva, 'vishnu': scene_vishnu, 'city': scene_city, 'ask': scene_ask,
          'sabha': scene_sabha, 'mala': scene_mala, 'water': scene_water, 'curse': scene_curse, 'repent': scene_repent,
          'end': scene_end}
