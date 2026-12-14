import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_ek = _load('ekscenes', '/home/claude/ekalavya/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
rishi, forest, dog, brahma, kailash_bg = _pr.rishi, _pr.forest, _ek.dog, _br.brahma, _hh.kailash_bg

S = Story('/home/claude/khandoba/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# surya palette (brand.yaml): Martanda is the sun; shiva was used for the morning video
SKY = ('#7A2A0A', '#E8702A', '#FFD27A')
GROUND, ACCENT = '#B8602A', '#FFF2C0'
DUSK = ('#2A0E0A', '#7A2A0A', '#C8601E')
HALDI = '#F2C230'


# ---------------- characters (reusable) ----------------
def sword(x, y, ang=-30, s=1.0):
    """Khadga: broad curved sword, hilt at x,y."""
    return (f'<g transform="translate({x},{y}) rotate({ang}) scale({s})"><rect x="-10" y="-10" width="20" height="60" rx="6" fill="#7A4A26" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-40" y="-22" width="80" height="16" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-14 -22 L-20 -300 Q0 -360 26 -300 L14 -22Z" fill="#E8EEF4" stroke="{O}" stroke-width="5"/></g>')


def khandoba(t, pose='raise', look=0, sword_up=True):
    """Khandoba (Martanda Bhairava): golden-yellow robe, crown, moustache, khadga in the raised right hand. Feet at 0,0."""
    g = asura(t, '#F2C79A', '#E8A020', pose, headwear='crown', seed=11, look=look)
    hy = -700
    g = (f'<ellipse cx="0" cy="{hy}" rx="150" ry="150" fill="url(#halo)"/>' + g +
         f'<path d="M0 {hy+30} Q-34 {hy+18} -56 {hy+40} Q-30 {hy+34} 0 {hy+40} Q30 {hy+34} 56 {hy+40} Q34 {hy+18} 0 {hy+30}Z" fill="#2B1B3A"/>'
         f'<rect x="-30" y="{hy-48}" width="60" height="10" rx="5" fill="{HALDI}"/>')
    if pose == 'raise' and sword_up:
        g += sword(210, -770, 20)
    return g


def mhalsa(t, **kw): return woman(t, '#F2C79A', '#2E8B57', '#E2A93B', crown=True, **kw)


def mani(t, pose='evil', look=0): return asura(t, '#6A4A8A', '#3A1A2A', pose, headwear='crown', expr='evil', seed=12, look=look)
def malla(t, pose='evil', look=0): return asura(t, '#7A3A3A', '#2A1A2A', pose, beard=True, headwear='crown', expr='evil', seed=13, look=look)


def white_horse(t, run=0.0, rider=None, flip=1):
    """White horse, side view facing right (flip=-1 faces left). Feet at 0,0; about 520 long. rider sits on the back."""
    b = 10 * abs(math.sin(t * 10)) * run
    lg = 26 * math.sin(t * 10) * run
    c, c2 = '#F4F1EA', '#D8D2C4'
    g = f'<g transform="scale({flip} 1)"><g transform="translate(0 {-b:.1f})">'
    g += f'<path d="M-230 -300 q-90 20 -80 170" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round"/><path d="M-230 -300 q-90 20 -80 170" fill="none" stroke="#D8D2C4" stroke-width="22" stroke-linecap="round"/>'
    for x, d, col in ((-170, lg, c2), (-120, -lg, c), (150, -lg, c2), (200, lg, c)):
        g += f'<path d="M{x} -230 L{x+d:.0f} -8" stroke="{O}" stroke-width="38" stroke-linecap="round"/><path d="M{x} -230 L{x+d:.0f} -8" stroke="{col}" stroke-width="26" stroke-linecap="round"/>'
        g += f'<rect x="{x+d-20:.0f}" y="-20" width="40" height="22" rx="6" fill="#4A3A2A"/>'
    g += f'<ellipse cx="0" cy="-300" rx="270" ry="110" fill="{c}" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M190 -350 L280 -560 L360 -540 L400 -470 L330 -440 L270 -300Z" fill="{c}" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M280 -560 Q220 -480 200 -360" fill="none" stroke="#B8A890" stroke-width="22"/>'
    g += f'<circle cx="330" cy="-520" r="9" fill="{O}"/><path d="M300 -580 l10 -40 l20 36Z" fill="{c}" stroke="{O}" stroke-width="5"/>'
    # saddle cloth
    g += f'<path d="M-110 -410 Q0 -440 110 -410 L120 -280 Q0 -250 -120 -280Z" fill="#C8202E" stroke="{O}" stroke-width="6"/><path d="M-120 -290 Q0 -262 120 -290" fill="none" stroke="{HALDI}" stroke-width="10"/>'
    if rider:
        g += (f'<clipPath id="rclip"><rect x="-400" y="-1400" width="800" height="1060"/></clipPath>'
              f'<g clip-path="url(#rclip)"><g transform="translate(0 -84) scale({flip} 1) scale(0.78)">{rider}</g></g>')
        g += f'<path d="M-110 -410 Q0 -440 110 -410 L120 -280 Q0 -250 -120 -280Z" fill="#C8202E" stroke="{O}" stroke-width="6"/><path d="M-120 -290 Q0 -262 120 -290" fill="none" stroke="{HALDI}" stroke-width="10"/>'
    g += '</g>'
    return g + '</g>'


def rider_khandoba(t, look=0):
    """Khandoba seated: upper body only (legs hidden by the saddle)."""
    return khandoba(t, "raise", look)


def deepmal(x, y, s, t, lit=1.0):
    """Stone lamp pillar (deepmal) with rows of lamps."""
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-40 0 L-28 -520 L28 -520 L40 0Z" fill="#8A7A6A" stroke="{O}" stroke-width="5"/>'
    for i in range(7):
        yy = -60 - i * 66
        g += f'<path d="M-62 {yy} L62 {yy} L50 {yy+14} L-50 {yy+14}Z" fill="#6A5A4A" stroke="{O}" stroke-width="3"/>'
        if lit > 0:
            for dx in (-48, 48):
                h = 18 + 6 * math.sin(t * 8 + i + dx)
                g += f'<path d="M{dx-7} {yy} Q{dx} {yy-h:.0f} {dx+7} {yy}Z" fill="#FFB040" opacity="{lit:.2f}"/>'
    return g + '</g>'


def jejuri(t, gid, cols=SKY, haldi=0.0):
    """Jejuri hill: hilltop temple with a shikhara, steps and lamp pillars."""
    s = [sky(*cols, gid)]
    s.append('<path d="M-60 1300 Q240 760 540 700 Q840 760 1140 1300Z" fill="#9A6A3A" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<path d="M540 1300 L470 760 L610 760Z" fill="#C89A5A" opacity=".6"/>')
    for i in range(12):
        y = 1290 - i * 45; w = 60 + 4 * (12 - i)
        s.append(f'<rect x="{540-w/2:.0f}" y="{y-10}" width="{w:.0f}" height="10" fill="#E8C99A" stroke="#2B1B3A" stroke-width="2"/>')
    s.append('<g transform="translate(540 720)"><rect x="-200" y="-200" width="400" height="200" fill="#E8D2A8" stroke="#2B1B3A" stroke-width="6"/>'
             '<path d="M-110 -200 Q-110 -420 0 -470 Q110 -420 110 -200Z" fill="#F2DDB0" stroke="#2B1B3A" stroke-width="6"/>'
             '<path d="M-60 -200 V-300 M0 -200 V-320 M60 -200 V-300" stroke="#C8A070" stroke-width="5"/>'
             '<rect x="-50" y="-120" width="100" height="120" fill="#6A3A1A" stroke="#2B1B3A" stroke-width="5"/>'
             f'<line x1="0" y1="-470" x2="0" y2="-560" stroke="#2B1B3A" stroke-width="5"/><path d="M0 -560 l{80+10*math.sin(t*4):.0f} 20 l{-80-10*math.sin(t*4):.0f} 22Z" fill="#F7901E" stroke="#2B1B3A" stroke-width="3"/></g>')
    s.append(deepmal(330, 1000, 0.55, t) + deepmal(750, 1000, 0.55, t))
    s.append(f'<rect x="0" y="1300" width="1080" height="620" fill="{GROUND}"/>')
    if haldi > 0:
        s.append(f'<rect x="0" y="0" width="1080" height="1920" fill="{HALDI}" opacity="{0.28*haldi:.2f}"/>')
    return ''.join(s)


def haldi_cloud(t, t0, seed=3, n=60, k=1.0):
    """Turmeric thrown in the air: yellow puffs rising and drifting."""
    if t < t0 or k <= 0: return ''
    r = random.Random(seed); out = []
    for i in range(n):
        x0 = r.uniform(60, 1020); sp = r.uniform(180, 420); ph = r.uniform(0, 3)
        u = ((t - t0) * sp / 1400 + ph) % 1
        y = 1700 - 1300 * u; x = x0 + 40 * math.sin(t * 1.5 + i)
        rr = 14 + 50 * u
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{HALDI}" opacity="{k*0.75*(1-u):.2f}"/>')
    return ''.join(out)


def day_tiles(n_on, k=1.0, cur=None):
    """Six day tiles, प्रतिपदा to षष्ठी; tiles up to n_on are lit."""
    if k <= 0: return ''
    names = ['1', '2', '3', '4', '5', '6']
    g = f'<g opacity="{k:.2f}">'
    for i in range(6):
        x = 135 + i * 162
        on = i < n_on
        g += (f'<rect x="{x-66}" y="420" width="132" height="132" rx="24" fill="{"#FFD54A" if on else "#3C2668"}" stroke="#2B1B3A" stroke-width="5"/>'
              f'<text x="{x}" y="512" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="76" fill="{"#2B1055" if on else "#FFE7B0"}">{names[i]}</text>')
    return g + '</g>'


def battlefield(t, gid):
    s = [sky(*DUSK, gid)]
    for i in range(8):
        x = (i * 160 - t * 50) % 1240 - 80
        s.append(f'<circle cx="{x:.0f}" cy="{1080-50*math.sin(i):.0f}" r="{90+20*math.sin(t+i):.0f}" fill="#5A2A14" opacity=".55"/>')
    s.append('<path d="M0 1180 Q540 1120 1080 1180 V1920 H0Z" fill="#7A4A2A"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tc = when('चंपा षष्ठी', 'hook')
    s = [jejuri(t, 'g_hk')]
    s.append(put(540, 1760, 0.95, white_horse(t, 0.3, rider_khandoba(t, look=4))))
    s.append(haldi_cloud(t, a, n=30, k=0.6))
    over = tag('खंडोबा कौन हैं?', 540, 300, popscale(t, a + 0.3), 66, '#FFD54A')
    over += tag('चंपा षष्ठी', 540, 450, popscale(t, tc), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tc, tj, ts = when('चंपा षष्ठी', 'today'), when('जेजुरी', 'today'), when('छह दिन', 'today')
    s = [jejuri(t, 'g_td', DUSK)]
    for i in range(8):
        s.append(diya(80 + i * 131, 1500, 1.0, t, seed=i))
    over = tag('चंपा षष्ठी', 540, 300, popscale(t, tc) * (1 - clamp((t - tj + 0.3) / 0.3)), 70, '#FFD54A')
    over += tag('जेजुरी, पुणे के पास', 540, 300, popscale(t, tj) * (1 - clamp((t - ts + 0.3) / 0.3)), 56)
    if t > ts:
        n = 1 + int(clamp((t - ts) / 1.6) * 5)
        over += tag('छह दिन का उत्सव', 540, 300, popscale(t, ts), 58, '#FFD54A') + day_tiles(n, clamp((t - ts) / 0.4))
    return S.frame('today', t, ''.join(s), over)


def scene_who(t):
    a, b = SC['who']['start'], SC['who']['end']
    tsh, tm, tk = when('शिव', 'who'), when('मार्तंड भैरव', 'who'), when('कुलदेवता')
    s = [kailash_bg(t, 'g_wh', 'gold')]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".9"/>')
    if t < tm:
        s.append(place(540, 1800, 0.95, shiva_stand(t)))
    else:
        k = clamp((t - tm) / 0.6)
        s.append(f'<g opacity="{1-k:.2f}">' + place(540, 1800, 0.95, shiva_stand(t)) + '</g>')
        s.append(f'<g opacity="{k:.2f}">' + put(540, 1840, 0.82, khandoba(t, 'raise')) + '</g>')
    if t > tk - 0.3:
        for i, x in enumerate((140, 940)):
            s.append(put(x, 1880, 0.46, woman(t, '#D9A877', ['#2E7D4F', '#8E4AA6'][i], '#E2A93B', pose='namaste', look=6 if i == 0 else -6, seed=i)))
    over = tag('भगवान शिव का रूप', 540, 300, popscale(t, tsh) * (1 - clamp((t - tm + 0.3) / 0.3)), 58)
    over += tag('मार्तंड भैरव, मल्हारी', 540, 300, popscale(t, tm) * (1 - clamp((t - tk + 0.3) / 0.3)), 58, '#FFD54A')
    over += tag('कुलदेवता', 540, 300, popscale(t, tk), 66, '#FFD54A')
    return S.frame('who', t, ''.join(s), over)


def scene_demons(t):
    a, b = SC['demons']['start'], SC['demons']['end']
    tmn, tv, ts = when('मणि', 'demons'), when('वरदान'), when('सताने')
    s = [forest(t, 'g_dm', DUSK, '#5A3A1A')]
    if t < ts - 0.3:
        k = clamp((t - tv) / 0.6)
        if k > 0: s.append(f'<g opacity="{k:.2f}">' + put(540, 1300, 0.5, brahma(t, 'raise', glow=0.8)) + '</g>')
        s.append(put(300, 1820, 0.78, mani(t, 'pray' if t > tv else 'stand', look=6)))
        s.append(put(780, 1820, 0.82, malla(t, 'pray' if t > tv else 'stand', look=-6)))
    else:
        u = clamp((t - ts + 0.3) / 2.5)
        for i, x in enumerate((180, 340)):
            s.append(put(x - 120 * ease(u), 1840, 0.56, rishi(t + i, 'pray', look=6)))
        s.append(put(640 - 80 * ease(u), 1820, 0.8, mani(t, 'evil', look=-6)))
        s.append(put(900 - 80 * ease(u), 1820, 0.84, malla(t, 'evil', look=-6)))
    over = source_card('मल्हारी माहात्म्य (कथा)', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tmn + 0.2) / 0.3)), 330)
    over += tag('मणि और मल्ल', 540, 330, popscale(t, tmn) * (1 - clamp((t - ts + 0.3) / 0.3)), 62, '#FF8A6A')
    over += tag('ब्रह्मा जी का वरदान', 540, 470, popscale(t, tv) * (1 - clamp((t - ts + 0.3) / 0.3)), 50)
    over += tag('ऋषियों पर अत्याचार', 540, 330, popscale(t, ts), 58, '#FF8A6A')
    return S.frame('demons', t, ''.join(s), over)


def scene_sages(t):
    a, b = SC['sages']['start'], SC['sages']['end']
    tr, tm, ty = when('रक्षा'), when('मार्तंड भैरव', 'sages'), when('युद्ध', 'sages')
    s = [kailash_bg(t, 'g_sg', 'dusk')]
    if t < tm - 0.2:
        s.append(place(700, 1760, 0.82, shiva_stand(t, look=-4)))
        for i, x in enumerate((140, 300)):
            s.append(put(x, 1840, 0.56, rishi(t + i, 'pray', look=6)))
    else:
        k = clamp((t - tm + 0.2) / 0.6)
        s.append(f'<circle cx="540" cy="1250" r="{560*k:.0f}" fill="url(#fireglow)" opacity=".8"/>')
        s.append(put(540, 1780, 0.9 * (0.8 + 0.2 * k), white_horse(t, 0.6 if t > ty else 0.2, rider_khandoba(t))))
    over = tag('रक्षा की विनती', 540, 330, popscale(t, tr) * (1 - clamp((t - tm + 0.4) / 0.3)), 58)
    over += tag('मार्तंड भैरव', 540, 330, popscale(t, tm), 70, '#FFD54A')
    return S.frame('sages', t, ''.join(s), over)


def scene_battle(t):
    a, b = SC['battle']['start'], SC['battle']['end']
    tsx, td = when('छह दिन', 'battle'), when('मारे गए')
    s = [battlefield(t, 'g_bt')]
    clash = math.sin(t * 6) * 24
    fall = clamp((t - td) / 0.8)
    s.append(put(260 + clash, 1800, 0.7, white_horse(t, 0.8, rider_khandoba(t, look=6))))
    for i, (fn, x) in enumerate(((mani, 720), (malla, 920))):
        s.append(f'<g transform="rotate({70*ease(fall):.1f} {x} 1840)" opacity="{1-0.5*fall:.2f}">' + put(x - clash, 1840, 0.62, fn(t, 'evil', look=-6)) + '</g>')
    n = 0 if t < tsx else 1 + int(clamp((t - tsx) / (td - tsx)) * 5.99)
    over = tag('मान्यता', 540, 300, popscale(t, a + 0.3), 54)
    over += day_tiles(min(n, 6), clamp((t - tsx + 0.4) / 0.4))
    over += tag('षष्ठी: असुरों का अंत', 540, 300, popscale(t, td), 58, '#FFD54A') if t > td else ''
    return S.frame('battle', t, ''.join(s), over)


def scene_mani(t):
    a, b = SC['mani']['start'], SC['mani']['end']
    th, tv = when('सफेद घोड़ा'), when('स्थान', 'mani')
    s = [jejuri(t, 'g_mn', DUSK)]
    s.append(put(260, 1860, 0.74, khandoba(t, 'stand', look=6)))
    s.append(put(520, 1860, 0.6, mani(t, 'pray', look=6)))
    k = clamp((t - th) / 1.4)
    s.append(put(1250 - 400 * ease(k), 1880, 0.55, white_horse(t + 1, 0.6 if 0 < k < 1 else 0.0, flip=-1)))
    over = tag('मणि', 540, 300, popscale(t, a + 0.3), 60, '#FF8A6A')
    over += tag('सफेद घोड़ा', 540, 440, popscale(t, th) * (1 - clamp((t - tv + 0.3) / 0.3)), 56)
    over += tag('हर मंदिर में स्थान', 540, 440, popscale(t, tv), 56, '#FFD54A')
    return S.frame('mani', t, ''.join(s), over)


def scene_malla(t):
    a, b = SC['malla']['start'], SC['malla']['end']
    tv, ts, tst = when('विनाश'), when('सिर', 'malla'), when('सीढ़ियों')
    if t < tst - 0.3:
        s = [battlefield(t, 'g_ml')]
        s.append(put(300, 1860, 0.78, khandoba(t, 'raise', look=6)))
        k = clamp((t - ts) / 0.4)
        s.append(f'<g opacity="{1-k:.2f}">' + put(760, 1860, 0.8, malla(t, 'evil', look=-6)) + '</g>')
        if k > 0:
            s.append(f'<circle cx="760" cy="1300" r="{200*k:.0f}" fill="url(#fireglow)" opacity="{1-k*0.5:.2f}"/>')
    else:
        s = [jejuri(t, 'g_m2', DUSK)]
        for i in range(5):
            s.append(f'<rect x="{240+i*30}" y="{1500+i*60}" width="{600-i*60}" height="60" fill="#C8A87A" stroke="{O}" stroke-width="4"/>')
        u = ease(clamp((t - tst + 0.3) / 0.8))
        s.append(f'<g transform="translate(540 {1380+380*u:.0f}) scale(0.7)"><ellipse cx="0" cy="0" rx="64" ry="72" fill="#7A3A3A" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-58 -40 L-62 -110 L-30 -80 L0 -130 L30 -80 L62 -110 L58 -40Z" fill="#8A8A8A" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-34 -6 l20 6 M34 -6 l-20 6" stroke="{O}" stroke-width="6"/></g>')
    over = tag('मल्ल', 540, 300, popscale(t, a + 0.3), 60, '#FF8A6A')
    over += tag('विनाश का वर', 540, 440, popscale(t, tv) * (1 - clamp((t - tst + 0.5) / 0.3)), 56)
    over += tag('मंदिर की सीढ़ियाँ', 540, 440, popscale(t, tst), 56, '#FFD54A')
    return S.frame('malla', t, ''.join(s), over)


def scene_names(t):
    a, b = SC['names']['start'], SC['names']['end']
    tmh, tkh, tkb = when('मल्हारी', 'names'), when('खड्ग'), when('खंडोबा', 'names')
    s = [jejuri(t, 'g_nm')]
    s.append('<circle cx="540" cy="1250" r="500" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1860, 0.84, khandoba(t, 'raise')))
    if t > tkh:
        k = clamp((t - tkh) / 0.4)
        s.append(f'<circle cx="{540+0.84*210:.0f}" cy="{1860-0.84*900:.0f}" r="{120*k:.0f}" fill="url(#fireglow)"/>')
    over = tag('मल्हारी = मल्ल + अरि (शत्रु)', 540, 300, popscale(t, tmh) * (1 - clamp((t - tkh + 0.3) / 0.3)), 52, '#FFD54A')
    over += tag('खड्ग = तलवार', 540, 300, popscale(t, tkh), 58)
    over += tag('खंडोबा', 540, 450, popscale(t, tkb), 70, '#FFD54A')
    return S.frame('names', t, ''.join(s), over)


def scene_haldi(t):
    a, b = SC['haldi']['start'], SC['haldi']['end']
    th, tb, ts = when('हल्दी', 'haldi'), when('भंडारा'), when('सोन्याची जेजुरी')
    gold = clamp((t - ts) / 1.5)
    s = [jejuri(t, 'g_hd', SKY, haldi=gold)]
    for i, x in enumerate((140, 330, 750, 940)):
        s.append(put(x, 1880, 0.5, woman(t, '#D9A877', ['#2E7D4F', '#C8202E', '#8E4AA6', '#2E7DBA'][i], '#E2A93B', pose='bless' if t > tb else 'namaste', look=4 if x < 540 else -4, seed=i)))
    s.append(haldi_cloud(t, th, n=70, k=1.0))
    over = tag('हल्दी (भंडारा)', 540, 300, popscale(t, tb) * (1 - clamp((t - ts + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('सोन्याची जेजुरी', 540, 300, popscale(t, ts), 66, '#FFD54A')
    over += tag('सोने की जेजुरी', 540, 450, popscale(t, ts + 1.2), 52)
    return S.frame('haldi', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [jejuri(t, 'g_en', SKY, haldi=0.6)]
    s.append('<circle cx="540" cy="1300" r="560" fill="url(#halo)" opacity=".9"/>')
    s.append(put(520, 1780, 0.9, white_horse(t, 0.2, rider_khandoba(t, look=4))))
    s.append(put(860, 1880, 0.5, dog(t, flip=-1)))
    s.append(haldi_cloud(t, a - 2, n=40, k=0.8))
    over = tag('चंपा षष्ठी', 540, 320, popscale(t, a + 0.2), 72, '#FFD54A')
    over += source_card('मल्हारी माहात्म्य, लोक परंपरा', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'who': scene_who, 'demons': scene_demons, 'sages': scene_sages,
          'battle': scene_battle, 'mani': scene_mani, 'malla': scene_malla, 'names': scene_names, 'haldi': scene_haldi,
          'end': scene_end}
