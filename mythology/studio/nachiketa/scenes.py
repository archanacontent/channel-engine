import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_ls = _load('lsscenes', '/home/claude/lakshmi/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
yama, buffalo, hermitage = _mk.yama, _mk.buffalo, _mk.hermitage
fire_pit, prince, gold_palace, tree = _hh.fire_pit, _hn.prince, _ls.gold_palace, _pr.tree

S = Story('/home/claude/nachiketa/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# sages palette (brand.yaml); vishnu was used for the morning video
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
NIGHT = ('#0E1414', '#1E2A2A', '#3E5A5A')
YAMALOK = ('#1A0A0A', '#3A1A1A', '#6A2A2A')


# ---------------- characters ----------------
def nachiketa(t, pose='namaste', **kw):
    """Nachiketa: a young Brahmin boy in bark cloth with matted hair. Feet at 0,0."""
    return prince(t, '#E0AE84', pose=pose, bow=False, seed=7, **kw)


def vajashravas(t, pose='stand', expr='calm', **kw):
    """Sage Vajashravas (Gautama): white beard, saffron dhoti, orange turban. Feet at 0,0."""
    return asura(t, '#E0B088', '#E8802E', pose, beard=True, headwear='turban', expr=expr, seed=11, **kw)


def old_cow(x, y, s, t, walk=0.0, col='#CFC8BC', flip=1):
    """A thin old cow with a drooping head. walk 0..1 moves the legs."""
    a = math.sin(t * 5) * 18 * walk
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*flip:.3f},{s:.3f})">'
    for i, lx in enumerate((-90, -50, 40, 80)):
        sw = a if i % 2 else -a
        g += f'<path d="M{lx} 30 L{lx+sw:.0f} 110" stroke="{O}" stroke-width="26" stroke-linecap="round"/><path d="M{lx} 30 L{lx+sw:.0f} 110" stroke="{col}" stroke-width="16" stroke-linecap="round"/>'
    g += f'<path d="M-130 -10 Q-120 -70 0 -66 Q110 -70 130 -20 Q130 50 0 50 Q-130 50 -130 -10Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
    for k in range(3): g += f'<path d="M{-40+k*30} -50 q10 40 0 80" fill="none" stroke="{O}" stroke-width="3" opacity=".35"/>'
    g += f'<path d="M-130 -10 q-30 20 -24 70" fill="none" stroke="{O}" stroke-width="6"/>'
    g += f'<g transform="translate(150 10) rotate(25)"><ellipse cx="0" cy="0" rx="48" ry="36" fill="{col}" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-20 -30 l-10 -26 M20 -30 l10 -26" stroke="{O}" stroke-width="6"/><path d="M14 -8 q6 -4 12 0" stroke="{O}" stroke-width="4" fill="none"/><ellipse cx="34" cy="16" rx="14" ry="10" fill="#D8A8A0"/></g>'
    return g + '</g>'


def elephant(x, y, s, t):
    sw = 12 * math.sin(t * 2)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    for lx in (-90, -40, 40, 90):
        g += f'<rect x="{lx-22}" y="0" width="44" height="110" rx="12" fill="#8A8A9A" stroke="{O}" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="-20" rx="150" ry="100" fill="#9A9AAA" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-40 -110 Q-10 -60 -60 30" fill="#C8202E" stroke="{O}" stroke-width="4" opacity=".9"/>'
    g += f'<circle cx="140" cy="-70" r="70" fill="#9A9AAA" stroke="{O}" stroke-width="5"/><ellipse cx="110" cy="-70" rx="40" ry="55" fill="#8A8A9A" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M195 -50 Q{230+sw:.0f} 30 {200+sw:.0f} 100" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round"/><path d="M195 -50 Q{230+sw:.0f} 30 {200+sw:.0f} 100" fill="none" stroke="#9A9AAA" stroke-width="24" stroke-linecap="round"/>'
    g += f'<path d="M180 -20 q30 20 50 0" stroke="#FFFBEA" stroke-width="10" fill="none" stroke-linecap="round"/><circle cx="160" cy="-90" r="7" fill="{O}"/>'
    return g + '</g>'


def horse(x, y, s, t):
    b = 6 * math.sin(t * 4)
    g = f'<g transform="translate({x:.0f},{y + b:.0f}) scale({s})">'
    for lx in (-80, -50, 50, 80):
        g += f'<rect x="{lx-12}" y="10" width="24" height="120" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="0" cy="0" rx="120" ry="55" fill="#A86A3A" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M90 -20 L140 -120 L190 -110 L200 -80 L150 -60 L120 10Z" fill="#A86A3A" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M140 -120 Q110 -90 100 -30" stroke="#3A2A1A" stroke-width="14" fill="none"/><circle cx="170" cy="-100" r="6" fill="{O}"/>'
    g += f'<path d="M-120 -10 q-50 30 -40 90" stroke="#3A2A1A" stroke-width="16" fill="none" stroke-linecap="round"/>'
    return g + '</g>'


def gold_heap(x, y, s, t):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for i, (cx, cy) in enumerate([(-80, 0), (-30, 0), (20, 0), (70, 0), (-55, -30), (-5, -30), (45, -30), (-30, -60), (20, -60), (-5, -90)]):
        g += f'<ellipse cx="{cx}" cy="{cy}" rx="34" ry="16" fill="#F2C14E" stroke="{O}" stroke-width="4"/>'
    g += spark(30, -110, 18 + 6 * math.sin(t * 5), 0.9)
    return g + '</g>'


def boon_card(n, x, y, k, col='#FFD54A', done=False):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="80" fill="#1E2A2A" stroke="{col}" stroke-width="8"/>'
            f'<text y="32" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="92" fill="{col}">{n}</text>'
            + (f'<circle cx="56" cy="-56" r="28" fill="#3E8E4A" stroke="{O}" stroke-width="4"/><path d="M42 -56 l10 10 l18 -22" stroke="#FFF" stroke-width="7" fill="none"/>' if done else '') + '</g>')


def yama_gate(t, gid):
    s = [sky(*YAMALOK, gid), stars(t, 13, 40, 700)]
    s.append('<path d="M0 1180 Q540 1130 1080 1180 V1920 H0Z" fill="#3A2A2A"/>')
    s.append(f'<g transform="translate(540 1260)"><rect x="-330" y="-620" width="660" height="620" fill="#4A2A2A" stroke="{O}" stroke-width="6"/>'
             f'<path d="M-380 -620 L0 -800 L380 -620Z" fill="#6A2A2A" stroke="{O}" stroke-width="6"/>'
             f'<path d="M-150 0 L-150 -320 Q0 -440 150 -320 L150 0Z" fill="#1A0A0A" stroke="{O}" stroke-width="6"/>'
             f'<circle cx="0" cy="-700" r="34" fill="#C9A24A" stroke="{O}" stroke-width="5"/></g>')
    return ''.join(s)


def path_sign(x, y, text, col, k=1.0, glow=0.0):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})">'
    if glow: g += f'<circle cx="0" cy="-120" r="160" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<rect x="-12" y="-200" width="24" height="200" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<rect x="-130" y="-260" width="260" height="100" rx="16" fill="{col}" stroke="{O}" stroke-width="5"/>'
    g += f'<text y="-190" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="60" fill="#1A1030">{text}</text>'
    return g + '</g>'


def riches(t, kp=1, kc=1, ke=1, kg=1, kh=1):
    """What Yama offers instead of the third boon: a palace, a cow, an elephant, gold and a horse."""
    g = ''
    if kp > 0: g += f'<g opacity="{min(1,kp):.2f}">{gold_palace(540, 1080, 0.7*kp, t)}</g>'
    if kg > 0: g += gold_heap(170, 1300, 1.1 * kg, t)
    if kh > 0: g += horse(880, 1260, 0.6 * kh, t)
    if kc > 0: g += old_cow(330, 1400, 0.45 * kc, t, col='#F4F1EA')
    if ke > 0: g += elephant(560, 1390, 0.55 * ke, t)
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    s = [yama_gate(t, 'g_hk')]
    s.append(put(760, 1800, 0.62, yama(t, 'stand', expr='calm', glow=0.5)))
    s.append(put(300, 1800, 0.46, nachiketa(t, 'namaste', look=6)))
    tv = when('तीन वर')
    for i, x in enumerate((300, 540, 780)):
        s.append(boon_card(i + 1, x, 760, popscale(t, tv + 0.25 * i)))
    over = tag('नचिकेता', 300, 1150, popscale(t, 0.5), 56)
    over += tag('यमराज', 540, 330, popscale(t, when('मृत्यु के देवता')), 70)
    return S.frame('hook', t, ''.join(s), over)


def scene_gift(t):
    a = SC['gift']['start']
    tk, tg, tdan, told = when('कठ उपनिषद'), when('वाजश्रवस'), when('सब कुछ'), when('गायें')
    s = [hermitage(t, 'g_gf', SKY, GROUND)]
    s.append(fire_pit(540, 1500, t))
    s.append(f'<circle cx="540" cy="1420" r="{170+12*math.sin(t*5):.0f}" fill="url(#aglow)" opacity=".5"/>')
    s.append(put(270, 1780, 0.56, vajashravas(t, 'raise' if t > tdan else 'pray', look=6)))
    # old cows walk slowly across
    if t > told - 0.4:
        for i in range(3):
            x = 1180 - (t - told + 0.4) * 70 - i * 230
            s.append(old_cow(x, 1700 + 30 * (i % 2), 0.75, t + i, walk=1.0, flip=-1))
    over = source_card('कठ उपनिषद 1.1', popscale(t, tk), 420)
    over += tag('वाजश्रवस', 540, 600, popscale(t, tg) * (1 - clamp((t - told + 0.3) / 0.3)), 60)
    over += tag('बूढ़ी गायें', 540, 600, popscale(t, told), 62)
    return S.frame('gift', t, ''.join(s), over)


def scene_ask(t):
    a = SC['ask']['start']
    tn, tq, t2, tkr, tm = when('नचिकेता', 'ask'), when('मुझे किसे'), when('दो बार'), when('क्रोध'), when('मैं तुम्हें मृत्यु')
    s = [hermitage(t, 'g_ak', SKY, GROUND)]
    angry = t > tkr - 0.2
    s.append(put(300, 1780, 0.58, vajashravas(t, 'raise' if angry else 'stand', expr='evil' if angry else 'calm', look=6)))
    s.append(put(760, 1790, 0.44, nachiketa(t, 'talk' if tq - 0.2 < t < tkr else 'namaste', look=-6, mouth='smile')))
    n = 1 if t < t2 else (2 if t < t2 + 0.9 else 3)
    if tq < t < tkr:
        for i in range(n):
            s.append(f'<text x="{740+i*80}" y="1000" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFE7B0" stroke="{O}" stroke-width="8" paint-order="stroke">?</text>')
    if t > tm - 0.3:
        k = ease(clamp((t - tm + 0.3) / 0.4))
        s.append(f'<rect width="1080" height="1920" fill="#8E1B2A" opacity="{0.25*k*(0.6+0.4*math.sin(t*8)):.2f}"/>')
    over = tag('नचिकेता', 540, 330, popscale(t, tn) * (1 - clamp((t - tm + 0.3) / 0.3)), 66)
    over += tag('मृत्यु को!', 540, 330, popscale(t, tm), 76, '#FFB0A0')
    return S.frame('ask', t, ''.join(s), over)


def scene_wait(t):
    a = SC['wait']['start']
    ty, t3, tret, tvar = when('यमराज के घर'), when('तीन रात'), when('यमराज ने लौटकर'), when('तीन वर', 'wait')
    s = [yama_gate(t, 'g_wt')]
    if t < tret - 0.3:
        # three nights pass: the moon crosses the sky three times
        u = clamp((t - t3) / max(1.0, tret - t3 - 0.3))
        night = min(2, int(u * 3)); f = (u * 3) % 1 if u < 1 else 1
        s.append(moon(120 + 840 * f, 520 - 160 * math.sin(f * math.pi), 56))
        s.append(put(540, 1820, 0.4, nachiketa(t, 'namaste')))
        s.append(boon_card(night + 1 if t > t3 else 1, 860, 900, popscale(t, t3), '#FFE7B0'))
    else:
        k = ease(clamp((t - tret + 0.3) / 0.8))
        s.append(f'<g opacity="{k:.2f}">{buffalo(t, 860, 1720, 0.42, flip=-1)}{put(760, 1800, 0.6, yama(t, "stand", expr="calm", glow=0.4))}</g>')
        s.append(put(300, 1800, 0.42, nachiketa(t, 'namaste', look=6)))
        for i, x in enumerate((300, 540, 780)):
            s.append(boon_card(i + 1, x, 760, popscale(t, tvar + 0.2 * i)))
    over = tag('यमलोक', 540, 330, popscale(t, ty) * (1 - clamp((t - t3 + 0.3) / 0.3)), 66)
    over += tag('3 रातें, बिना भोजन', 540, 330, popscale(t, t3) * (1 - clamp((t - tret + 0.3) / 0.3)), 56)
    over += tag('तीन वर', 540, 330, popscale(t, tvar), 70)
    return S.frame('wait', t, ''.join(s), over)


def scene_boon1(t):
    a = SC['boon1']['start']
    tk, tp, ty = when('पिता का क्रोध'), when('पहचानकर'), when('ऐसा ही होगा')
    s = [hermitage(t, 'g_b1', SKY, GROUND)]
    calm = t > tk + 1.0
    s.append(put(320, 1780, 0.58, vajashravas(t, 'stand', expr='calm' if calm else 'evil', look=6)))
    walk = ease(clamp((t - tp + 0.5) / 1.6))
    s.append(put(900 - 360 * walk, 1790, 0.44, nachiketa(t, 'stand' if walk < 1 else 'namaste', walk=1.0 if 0 < walk < 1 else 0, look=-6)))
    if t > tp + 1.0: s.append(f'<circle cx="430" cy="1450" r="{260+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".45"/>')
    if t > ty: s.append(sparkles(t, seed=4, n=14, area=(150, 900, 1000, 1600)))
    over = boon_card(1, 540, 420, popscale(t, a + 0.1), done=t > ty)
    over += tag('पिता का क्रोध शांत हो', 540, 620, popscale(t, tk), 54)
    return S.frame('boon1', t, ''.join(s), over)


def scene_boon2(t):
    a = SC['boon2']['start']
    ts, tsk, tn = when('स्वर्ग'), when('यह विद्या सिखाई'), when('नाम दे दिया')
    s = [sky(*NIGHT, 'g_b2'), stars(t, 5, 80, 900)]
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    rise = ease(clamp((t - tsk) / 2.0))
    s.append(f'<circle cx="540" cy="1330" r="{160+200*rise+15*math.sin(t*5):.0f}" fill="url(#aglow)" opacity="{0.5+0.3*rise:.2f}"/>')
    s.append(f'<g transform="translate(540 1520) scale({1.6+0.8*rise:.2f}) translate(-540 -1520)">{fire_pit(540, 1520, t)}</g>')
    if t > ts:
        for i in range(8):
            u = (t * 0.4 + i / 8) % 1
            s.append(spark(540 + 160 * math.sin(i * 2.4 + t), 1300 - 700 * u, 14, 1 - u))
    s.append(put(820, 1800, 0.56, yama(t, 'raise', expr='calm', glow=0.3)))
    s.append(put(250, 1800, 0.42, nachiketa(t, 'namaste', look=6)))
    over = boon_card(2, 540, 420, popscale(t, a + 0.1), done=t > tn)
    over += tag('अग्नि विद्या', 540, 620, popscale(t, when('अग्नि विद्या')) * (1 - clamp((t - tn + 0.3) / 0.3)), 62)
    over += tag('नचिकेत अग्नि', 540, 620, popscale(t, tn), 66)
    return S.frame('boon2', t, ''.join(s), over)


def scene_boon3(t):
    a = SC['boon3']['start']
    tm, tsat = when('मरने के बाद'), when('सत्य')
    s = [sky(*NIGHT, 'g_b3'), stars(t, 8, 90, 1000)]
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    # a lamp whose flame rises away: what remains after death?
    s.append(diya(540, 1480, 2.0, t, seed=2))
    if t > tm:
        u = ((t - tm) * 0.35) % 1
        s.append(f'<circle cx="540" cy="{1400-500*u:.0f}" r="{40+10*math.sin(t*6):.0f}" fill="url(#halo)" opacity="{1-u:.2f}"/>')
    k = popscale(t, tm)
    if k > 0:
        s.append(f'<text x="540" y="1000" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{220*k:.0f}" fill="{ACCENT}" stroke="{O}" stroke-width="10" paint-order="stroke">?</text>')
    s.append(put(220, 1800, 0.44, nachiketa(t, 'talk', look=6)))
    s.append(put(860, 1800, 0.56, yama(t, 'stand', expr='calm')))
    over = boon_card(3, 540, 420, popscale(t, a + 0.1))
    over += tag('सत्य', 540, 620, popscale(t, tsat), 66)
    return S.frame('boon3', t, ''.join(s), over)


def scene_tempt(t):
    a = SC['tempt']['start']
    td, tpu, tpa, tha, tso, tgh, tpr = (when('देवताओं'), when('पुत्र और पौत्र'), when('पशु'), when('हाथी'),
                                         when('सोना'), when('घोड़े'), when('पृथ्वी'))
    s = [yama_gate(t, 'g_tt')]
    s.append(riches(t, popscale(t, tpr), popscale(t, tpa), popscale(t, tha), popscale(t, tso), popscale(t, tgh)))
    if t > tpu:
        for i, x in enumerate((400, 480)):
            s.append(put(x, 1600, 0.26 * popscale(t, tpu + 0.2 * i), prince(t, ['#E6B88E', '#C9976A'][i], pose='stand', bow=False, seed=i)))
    s.append(put(820, 1820, 0.5, yama(t, 'raise', expr='calm')))
    s.append(put(220, 1820, 0.42, nachiketa(t, 'namaste', look=8)))
    over = tag('देवताओं को भी संदेह', 540, 330, popscale(t, td) * (1 - clamp((t - tpu + 0.3) / 0.3)), 54)
    over += tag('100 वर्ष की आयु', 540, 330, popscale(t, tpu), 58)
    return S.frame('tempt', t, ''.join(s), over)


def scene_refuse(t):
    a = SC['refuse']['start']
    tk, td, tv = when('कल तक'), when('धन'), when('वही वर')
    s = [yama_gate(t, 'g_rf')]
    fade = ease(clamp((t - tk) / 2.0))
    if fade < 1:
        o = 1 - fade
        s.append(f'<g opacity="{o:.2f}" transform="translate(0 {60*fade:.0f})">{riches(t)}</g>')
        if fade > 0: s.append(sparkles(t, seed=21, n=int(20 * fade) + 1, area=(100, 1000, 900, 1500)))
    s.append(put(820, 1820, 0.5, yama(t, 'stand', expr='calm')))
    firm = ease(clamp((t - tv + 0.2) / 0.6))
    s.append(f'<circle cx="300" cy="1500" r="{200*firm+20*math.sin(t*4):.0f}" fill="url(#halo)" opacity="{0.6*firm:.2f}"/>')
    s.append(put(300, 1820, 0.48, nachiketa(t, 'talk' if t < tv else 'namaste', look=8)))
    over = tag('कल तक ही', 540, 330, popscale(t, tk) * (1 - clamp((t - tv + 0.3) / 0.3)), 66)
    over += tag('वही वर चाहिए', 540, 330, popscale(t, tv), 66)
    return S.frame('refuse', t, ''.join(s), over)


def scene_teach(t):
    a = SC['teach']['start']
    ta, tsh, tpr, tch, tnj = when('आत्मा', 'teach'), when('श्रेय', 'teach'), when('प्रेय'), when('चुनता है'), when('न जन्म लेती है')
    s = [sky(*SKY, 'g_tc'), stars(t, 3, 40, 600)]
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    if t < tnj - 0.3:
        # two paths: an uphill path of light and a garden path of flowers
        s.append('<path d="M540 1920 L300 1200 L380 1200 L600 1920Z" fill="#E8D2A0" stroke="#2B1B3A" stroke-width="4"/>')
        s.append('<path d="M600 1920 L820 1200 L900 1200 L680 1920Z" fill="#D9A8C8" stroke="#2B1B3A" stroke-width="4"/>')
        for i in range(6):
            s.append(f'<circle cx="{960-i*30+20*math.sin(i)}" cy="{1260+i*100}" r="18" fill="#FF8AB8" stroke="#2B1B3A" stroke-width="3"/>')
        pick = ease(clamp((t - tch) / 1.0))
        s.append(path_sign(260, 1300, 'श्रेय', '#F7E07A', popscale(t, tsh), glow=0.6 * pick))
        s.append(path_sign(860, 1300, 'प्रेय', '#F2B8D0', popscale(t, tpr)))
        s.append(put(570 - 140 * pick, 1820 - 160 * pick, 0.4 - 0.08 * pick, nachiketa(t, 'stand', walk=1.0 if 0 < pick < 1 else 0)))
        s.append(put(940, 1840, 0.44, yama(t, 'raise', expr='calm')))
    else:
        k = ease(clamp((t - tnj + 0.3) / 1.0))
        s.append(f'<circle cx="540" cy="1150" r="{320+30*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{0.8*k:.2f}"/>')
        s.append(f'<circle cx="540" cy="1150" r="{70+8*math.sin(t*5):.0f}" fill="#FFF3C4" opacity="{k:.2f}"/>')
        s.append(sparkles(t, seed=17, n=20, area=(200, 880, 800, 1500)))
        s.append(put(260, 1820, 0.42, nachiketa(t, 'namaste', look=8)))
        s.append(put(840, 1820, 0.5, yama(t, 'stand', expr='calm', glow=0.4)))
    over = tag('आत्मा का ज्ञान', 540, 330, popscale(t, ta) * (1 - clamp((t - tnj + 0.3) / 0.3)), 62)
    over += tag('न जायते म्रियते वा', 540, 330, popscale(t, tnj), 64)
    over += source_card('कठ उपनिषद 1.2.2, 1.2.18', popscale(t, tnj + 0.5), 560) if t > tnj else ''
    return S.frame('teach', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tk, tu, tut = when('कृष्ण यजुर्वेद'), when('उत्तिष्ठत'), when('उठो')
    s = [sky('#1E2A2A', '#9AB8A8', '#F2D3A0', 'g_en')]
    rise = ease(clamp((t - a) / 6))
    s.append(f'<circle cx="540" cy="{1250-200*rise:.0f}" r="{120}" fill="url(#aglow)"/><circle cx="540" cy="{1250-200*rise:.0f}" r="60" fill="#FFE38A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    s.append(tree(90, 1220, 1.0, t)); s.append(tree(990, 1220, 1.1, t))
    s.append(put(540, 1820, 0.5, nachiketa(t, 'namaste' if t < tut else 'stand')))
    if t > tu: s.append(sparkles(t, seed=9, n=16, area=(200, 880, 900, 1500)))
    over = source_card('कठ उपनिषद, कृष्ण यजुर्वेद', popscale(t, tk) * (1 - clamp((t - tu + 0.3) / 0.3)), 420)
    over += tag('उत्तिष्ठत जाग्रत', 540, 420, popscale(t, tu), 72)
    over += source_card('कठ उपनिषद 1.3.14', popscale(t, tu + 0.6), 620) if t > tu else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'gift': scene_gift, 'ask': scene_ask, 'wait': scene_wait, 'boon1': scene_boon1,
          'boon2': scene_boon2, 'boon3': scene_boon3, 'tempt': scene_tempt, 'refuse': scene_refuse,
          'teach': scene_teach, 'end': scene_end}
