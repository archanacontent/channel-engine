import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_mb = _load('mbscenes', '/home/claude/manabasa/scenes.py')
_up = _load('upscenes', '/home/claude/utpanna/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
brahma, lotus, gopuram, palm_book, chakra, rays, shake = _br.brahma, _br.lotus, _mk.gopuram, _mb.palm_book, _up.chakra, _dg.rays, _dg.shake

S = Story('/home/claude/vaikuntha/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ekadashi palette (brand.yaml): Vaikuntha Ekadashi; the previous video used vishnu
SKY = ('#0E2A1E', '#1E5A3A', '#6FAF6A')
GROUND, ACCENT = '#2E6B3A', '#F7E07A'
NIGHT = ('#06140E', '#0E2A22', '#1E4A3A')
DAWN = ('#0E2A1E', '#3E6A5A', '#F2C27A')
MADHU, KAITABHA = ('#5A3A7A', '#2A1A3A'), ('#3A5A4A', '#5A1A2A')


def vis(t, **kw): return deity(t, 'vis', **kw)
def madhu(t, pose='evil', **kw): return asura(t, MADHU[0], MADHU[1], pose, beard=True, headwear='crown', expr='evil', seed=21, **kw)
def kaitabha(t, pose='evil', **kw): return asura(t, KAITABHA[0], KAITABHA[1], pose, beard=False, headwear='crown', expr='evil', seed=22, **kw)


def devotee(t, i, pose='pray'):
    """Temple devotees, men and women in turn."""
    skin = ['#D9A877', '#C98F62', '#E6B88E', '#B07A50'][i % 4]
    if i % 2:
        return woman(t, skin, ['#2E8B57', '#8E4AA6', '#C8362E', '#E8913A'][i % 4], '#E2A93B', pose='namaste', seed=i)
    return asura(t, skin, ['#F4F1EA', '#E8913A', '#F2C230', '#F4F1EA'][i % 4], pose, headwear='none', seed=i)


def vaikuntha_gate(x, y, s, t, open_k=0.0, light=0.0, label_txt=''):
    """Golden northern gate of Vaikuntha with two leaves that swing open (open_k 0..1). Ground centre at x,y."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    g += f'<rect x="-300" y="-760" width="600" height="760" fill="#E8C070" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-340 -760 L340 -760 L280 -900 L-280 -900Z" fill="#D9A85A" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-120 -900 Q0 -1020 120 -900Z" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
    for k in (-200, 0, 200): g += f'<circle cx="{k}" cy="-830" r="18" fill="#FFF3C4" stroke="{O}" stroke-width="4"/>'
    # doorway
    g += f'<path d="M-200 0 L-200 -480 Q0 -640 200 -480 L200 0Z" fill="#FFF3C4"/>'
    if light > 0:
        g += f'<path d="M-200 0 L-200 -480 Q0 -640 200 -480 L200 0Z" fill="url(#halo)" opacity="{light:.2f}"/>'
        g += f'<circle cx="0" cy="-300" r="{260+20*math.sin(t*3):.0f}" fill="url(#sunglow)" opacity="{light:.2f}"/>'
    w = 200 * (1 - open_k)
    for sx in (-1, 1):
        g += (f'<path d="M{sx*200} 0 L{sx*200} -480 Q{sx*200 - sx*w*0.5:.0f} {-480-60*(1-open_k):.0f} {sx*200 - sx*w:.0f} {-560+20*open_k:.0f} L{sx*200 - sx*w:.0f} 0Z" fill="#B8622A" stroke="{O}" stroke-width="6"/>')
        if w > 40:
            for j in range(3):
                g += f'<circle cx="{sx*200 - sx*w*0.5:.0f}" cy="{-120-j*140}" r="14" fill="#FFD54A" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M-200 0 L-200 -480 Q0 -640 200 -480 L200 0" fill="none" stroke="{O}" stroke-width="8"/>'
    if label_txt:
        g += f'<text x="0" y="-686" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#5A2A10">{label_txt}</text>'
    return g + '</g>'


def vedas(x, y, s, t, k=1.0):
    """Four palm-leaf bundles for the four Vedas."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle r="260" fill="url(#halo)"/>'
    for i in range(4):
        g += f'<g transform="translate({-120 + (i%2)*240},{-70 + (i//2)*140}) rotate({4*math.sin(t*2+i):.1f})">{palm_book(0, 0, 0.5, t)}</g>'
    return g + '</g>'


def arrow_n(x, y, k):
    """Compass mark pointing north (up)."""
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="70" fill="#1E2A2A" stroke="#FFD54A" stroke-width="6"/>'
            f'<path d="M0 -52 L22 10 L0 0 L-22 10Z" fill="#FFD54A" stroke="{O}" stroke-width="3"/>'
            f'<text y="48" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="34" fill="#FFE7B0">उत्तर</text></g>')


def palanquin(x, y, s, t):
    """Namperumal's utsava murti on a golden palanquin carried on poles."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<rect x="-360" y="-20" width="720" height="24" rx="10" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<rect x="-150" y="-260" width="300" height="240" rx="16" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-180 -260 Q0 -400 180 -260Z" fill="#F2C230" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-110" y="-230" width="220" height="190" rx="12" fill="#FFF3C4"/>'
    g += put(0, -40, 0.22, vis(t))
    g += ''.join(f'<circle cx="{-140+i*35}" cy="-20" r="10" fill="#F2A33A" stroke="{O}" stroke-width="2"/>' for i in range(9))
    for px in (-300, 300):
        g += f'<g transform="translate({px},{4*math.sin(t*6+px):.0f})">{put(0, 150, 0.3, asura(t, "#C98F62", "#F4F1EA", "raise", headwear="none", seed=abs(px)))}</g>'
    return g + '</g>'


def temple_court(t, gid, cols=DAWN):
    s = [sky(*cols, gid), '<rect x="0" y="1380" width="1080" height="540" fill="#C9A878"/>']
    s.append('<rect x="0" y="1380" width="1080" height="18" fill="#A8885A"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [sky(*NIGHT, 'g_hk'), stars(t, 2, 120, 1000)]
    op = ease((t - a - 0.6) / 2.2)
    s.append(vaikuntha_gate(540, 1560, 1.15, t, open_k=op, light=op))
    s.append(f'<rect x="0" y="1560" width="1080" height="360" fill="{GROUND}"/>')
    for i, x in enumerate((110, 230, 850, 970)):
        s.append(put(x, 1600, 0.36, devotee(t, i)))
    over = tag('वैकुंठ द्वार', 540, 300, popscale(t, a + 0.3), 60)
    over += (f'<g transform="translate(880 500) scale({popscale(t, when("क्यों", "hook")):.2f})"><circle r="80" fill="#FFD54A" stroke="{O}" stroke-width="7"/>'
             f'<text y="38" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="110" fill="#2B1055">?</text></g>')
    return S.frame('hook', t, ''.join(s), over)


def moon_phase(x, y, r, lit=0.8):
    return (f'<g transform="translate({x},{y})"><circle r="{r*1.8:.0f}" fill="url(#moonglow)"/><circle r="{r}" fill="#2A3A40"/>'
            f'<path d="M0 {-r} A{r} {r} 0 0 1 0 {r} A{r*(2*lit-1):.0f} {r} 0 0 1 0 {-r}Z" fill="#FFF6D8"/></g>')


def scene_day(t):
    a, b = SC['day']['start'], SC['day']['end']
    tm = when('मुक्कोटि')
    s = [sky(*NIGHT, 'g_dy'), stars(t, 4, 110, 1000), moon_phase(820, 560 + 15 * math.sin(t * 0.7), 85, 0.86)]
    s.append(f'<rect x="0" y="1460" width="1080" height="460" fill="{GROUND}"/>')
    s.append(f'<circle cx="540" cy="1150" r="{430+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".8"/>')
    s.append(put(540, 1840, 0.95, vis(t, pose='namaste' if t < tm else 'point')))
    for i, x in enumerate((220, 860)): s.append(diya(x, 1760, 1.2, t, seed=i))
    over = tag('धनु मास, शुक्ल एकादशी', 540, 300, popscale(t, when('धनु मास')), 54)
    if t < tm:
        over += tag('वैकुंठ एकादशी', 540, 460, popscale(t, when('वैकुंठ एकादशी')), 58)
    else:
        over += tag('मुक्कोटि एकादशी', 540, 460, popscale(t, tm), 58)
        over += tag('आंध्र, तेलंगाना', 540, 600, popscale(t, tm + 0.3), 46)
    return S.frame('day', t, ''.join(s), over)


def scene_theft(t):
    a, b = SC['theft']['start'], SC['theft']['end']
    tg = when('छीनकर')
    s = [sky('#0E1A2A', '#1E3A5A', '#3E6A8A', 'g_th'), '<path d="M0 1500 Q270 1460 540 1500 T1080 1500 V1920 H0Z" fill="#1E4A6A"/>']
    s.append(lotus(400, 1560, 3.2))
    s.append(put(400, 1560, 0.82, brahma(t, 'pray' if t < tg else 'stand', expr='calm' if t < tg else 'sad', look=6)))
    run = ease((t - tg) / 2.2)
    ax = 1260 - 520 * ease((t - when('मधु')) / 1.0) + 520 * run
    s.append(put(ax, 1720, 0.62, madhu(t, 'evil' if run < 0.05 else 'raise', look=-6)))
    s.append(put(ax + 190, 1760, 0.58, kaitabha(t, 'evil', look=-6)))
    vx = 400 + (ax - 220 - 400) * clamp((t - tg) / 0.6)
    s.append(vedas(vx if t > tg else 400, 720, 1.0, t, 1.0))
    over = tag('कथा है', 540, 300, popscale(t, a + 0.3), 56)
    over += tag('मधु', 740, 820, popscale(t, when('मधु')), 48) + tag('कैटभ', 940, 880, popscale(t, when('कैटभ')), 48)
    if t > tg: over += tag('वेद', 540, 460, popscale(t, tg), 52)
    return S.frame('theft', t, ''.join(s), over)


def scene_battle(t):
    a, b = SC['battle']['start'], SC['battle']['end']
    th = when('हराया'); tv = when('वापस')
    s = [sky('#1A1030', '#3C2668', '#8A4A6A', 'g_bt'), f'<rect x="0" y="1500" width="1080" height="420" fill="#2A3A3A"/>']
    tr = clamp((t - a) / 0.4)
    s.append(f'<g transform="{shake(t, 0.4 * tr * (1 - clamp((t - th) / 0.6)))}">')
    s.append(put(300, 1860, 0.9, vis(t, pose='point')))
    fall = ease((t - th) / 0.8)
    s.append(f'<g transform="translate({820+80*fall:.0f},1860) rotate({70*fall:.0f}) translate(0 0)">{put(0, 0, 0.75, madhu(t, "evil", look=-6))}</g>')
    s.append(f'<g transform="translate({960+80*fall:.0f},1880) rotate({70*fall:.0f})">{put(0, 0, 0.7, kaitabha(t, "evil", look=-6))}</g>')
    s.append('</g>')
    cx = 300 + 0.9 * 286 + (820 - 300 - 0.9 * 286) * ((t - a) * 1.4 % 1) if t < th else 300 + 0.9 * 286
    over = chakra(cx, 1860 - 0.9 * 604, 60, t)
    if t > tv:
        over += vedas(540, 700 - 60 * ease((t - tv) / 0.8), 1.1, t, clamp((t - tv) / 0.4))
        over += tag('वेद वापस', 540, 330, popscale(t, tv), 56)
    else:
        over += tag('विष्णु', 300, 820, popscale(t, a + 0.3), 52)
    return S.frame('battle', t, ''.join(s), over)


def scene_gate(t):
    a, b = SC['gate']['start'], SC['gate']['end']
    tm = when('मान्यता', 'gate')
    s = [sky('#0E2A1E', '#3E6A5A', '#BFE8C8', 'g_gt'), stars(t, 6, 60, 600)]
    s.append('<path d="M0 1500 Q540 1420 1080 1500 V1920 H0Z" fill="#F4F1EA" opacity=".9"/>')
    op = ease((t - when('उत्तरी द्वार') + 0.2) / 1.4)
    s.append(vaikuntha_gate(540, 1500, 1.0, t, open_k=op, light=op, label_txt='वैकुंठ'))
    if t < tm:
        walk = ease((t - when('उत्तरी द्वार') - 0.8) / 2.6)
        for i, (fn, x0) in enumerate(((madhu, 160), (kaitabha, 920))):
            x = x0 + (540 - x0) * walk
            sc = 0.55 - 0.25 * walk
            s.append(f'<g opacity="{1-0.8*clamp(walk*1.3-0.3):.2f}">{put(x, 1700 - 200 * walk, sc, fn(t, "pray", look=0))}</g>')
        over = arrow_n(900, 520, popscale(t, when('उत्तरी द्वार')))
        over += tag('कथा', 180, 300, popscale(t, a + 0.3), 50)
    else:
        s.append(put(540, 1500 - 10, 0.5 * op, vis(t, pose='bless' if False else 'namaste')))
        for i, x in enumerate((110, 230, 850, 970)):
            s.append(put(x, 1560, 0.36, devotee(t, i + 1)))
        over = tag('मान्यता', 540, 300, popscale(t, tm), 56)
        over += arrow_n(900, 520, 1.0)
    return S.frame('gate', t, ''.join(s), over)


def scene_srirangam(t):
    a, b = SC['srirangam']['start'], SC['srirangam']['end']
    tn = when('नम्पेरुमाल'); tf = when('बीस दिन')
    s = [temple_court(t, 'g_sr')]
    if t < tf:
        s.append(gopuram(540, 1380, 1.1, glow=0.4))
        gx = 540
        s.append(vaikuntha_gate(gx, 1400, 0.55, t, open_k=ease((t - when('इसी दिन', 'srirangam')) / 1.0), light=0.8, label_txt=''))
        if t > tn:
            u = ease((t - tn) / 3.0)
            s.append(palanquin(540, 1480 + 60 * u, 0.55 + 0.25 * u, t))
            k = clamp((t - when('लाखों')) / 0.6)
            for i in range(10):
                ph = ((t - tn) * 0.25 + i / 10) % 1
                x = 540 + (-1 if i % 2 else 1) * (80 + 380 * ph)
                s.append(f'<g opacity="{k:.2f}">{put(x, 1480 + 110 * ph, 0.2 + 0.14 * ph, devotee(t, i))}</g>')
        over = tag('श्रीरंगम, तमिलनाडु', 540, 260, popscale(t, a + 0.3), 52)
        over += tag('परमपद वासल', 540, 400, popscale(t, when('परमपद')), 56)
        if a + 1 < t < tn: over += tag('साल में एक बार', 540, 540, popscale(t, when('साल में')), 50)
        if t > tn: over += tag('नम्पेरुमाल', 540, 540, popscale(t, tn), 50)
    else:
        s.append(gopuram(540, 1380, 0.9, glow=0.3))
        for i in range(6): s.append(diya(140 + i * 160, 1640, 1.2, t, seed=i))
        over = tag('20 दिन का उत्सव', 540, 300, popscale(t, tf), 58)
        tp = when('पगल पत्तु'); ti = when('इरा पत्तु')
        # sun for the day festival, moon for the night festival
        if t > tp:
            over += (f'<g transform="translate(300 560) scale({popscale(t, tp):.2f})"><circle r="70" fill="#FFD54A" stroke="{O}" stroke-width="5"/></g>' + tag('पगल पत्तु: 10 दिन', 300, 700, popscale(t, tp), 42))
        if t > ti:
            over += (f'<g transform="translate(780 560) scale({popscale(t, ti):.2f})"><circle r="70" fill="#E8EEF8" stroke="{O}" stroke-width="5"/><circle cx="26" cy="-14" r="60" fill="#3E5A7A"/></g>' + tag('इरा पत्तु: 10 दिन', 780, 700, popscale(t, ti), 42))
    return S.frame('srirangam', t, ''.join(s), over)


def scene_tirumala(t):
    a, b = SC['tirumala']['start'], SC['tirumala']['end']
    td = when('20 से 29')
    s = [sky('#1A3A2A', '#4A7A5A', '#F2D28A', 'g_tm'), '<path d="M0 1100 Q300 900 540 1000 Q780 900 1080 1060 V1400 H0Z" fill="#3E6A4A"/>']
    s.append('<rect x="0" y="1380" width="1080" height="540" fill="#C9A878"/>')
    # sanctum with golden vimana and the passage that runs round it
    s.append('<rect x="340" y="1060" width="400" height="360" fill="#E8C070" stroke="#2B1B3A" stroke-width="6"/>')
    s.append(f'<path d="M320 1060 L540 820 L760 1060Z" fill="#F2C230" stroke="{O}" stroke-width="6"/><circle cx="540" cy="800" r="26" fill="#FFD54A" stroke="{O}" stroke-width="4"/>')
    s.append(f'<path d="M490 1420 L490 1260 Q540 1210 590 1260 L590 1420Z" fill="#FFF3C4" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="540" cy="1300" r="120" fill="url(#halo)" opacity=".8"/>')
    k = clamp((t - when('वैकुंठ द्वारम')) / 0.5)
    s.append(f'<ellipse cx="540" cy="1330" rx="330" ry="170" fill="none" stroke="#FFD54A" stroke-width="14" stroke-dasharray="40 26" stroke-dashoffset="{-t*80:.0f}" opacity="{k:.2f}"/>')
    for i in range(8):
        ang = (t * 0.35 + i / 8) * 2 * math.pi
        x = 540 + 330 * math.cos(ang); y = 1330 + 170 * math.sin(ang)
        if math.sin(ang) > -0.2:
            s.append(f'<g opacity="{k:.2f}">{put(x, y, 0.2, devotee(t, i))}</g>')
    over = tag('तिरुमला', 540, 260, popscale(t, a + 0.3), 58)
    over += tag('वैकुंठ द्वारम', 540, 400, popscale(t, when('वैकुंठ द्वारम')), 54)
    if t > td: over += tag('20 से 29 दिसंबर, 10 दिन', 540, 540, popscale(t, td), 48)
    return S.frame('tirumala', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tb = when('बनाया')
    s = [temple_court(t, 'g_en', cols=('#0E2A1E', '#2E6A4A', '#F2C27A'))]
    s.append(gopuram(540, 1380, 0.8, glow=0.3))
    build = ease((t - tb + 0.4) / 1.4)
    if build > 0:
        s.append(f'<g opacity="{build:.2f}" transform="translate(0 {60*(1-build):.0f})">{vaikuntha_gate(540, 1560, 0.6, t, open_k=clamp((t-tb-1.2)/1.0), light=0.9)}</g>')
    for i, x in enumerate((100, 220, 860, 980)):
        s.append(put(x, 1560, 0.34, devotee(t, i + 2)))
    for i, x in enumerate((340, 740)): s.append(diya(x, 1560, 1.3, t, seed=i + 3))
    over = arrow_n(900, 560, popscale(t, a + 0.3))
    over += tag('उत्तर द्वार', 540, 300, popscale(t, tb), 58)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'day': scene_day, 'theft': scene_theft, 'battle': scene_battle, 'gate': scene_gate,
          'srirangam': scene_srirangam, 'tirumala': scene_tirumala, 'end': scene_end}
