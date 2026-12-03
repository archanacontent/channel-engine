import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura

_d = importlib.util.spec_from_file_location('dscenes', '/home/claude/draupadi/scenes.py')
ds = importlib.util.module_from_spec(_d); _d.loader.exec_module(ds)
krishna = ds.krishna

S = Story('/home/claude/utpanna/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# ekadashi palette with Vishnu blue
SKY = ('#0E2A1E', '#1E5A3A', '#6FAF6A')
NIGHT = ('#06140E', '#0E2A22', '#1E4A3A')
MURA_SKIN, MURA_DHOTI = '#6A4A8A', '#3A1A2A'


def vis(t, **kw): return deity(t, 'vis', **kw)
def devi(t, **kw): return woman(t, '#F2C9A0', '#E8302E', '#F2C230', crown=True, **kw)
def mura(t, pose='evil', **kw): return asura(t, MURA_SKIN, MURA_DHOTI, pose, beard=True, headwear='crown', expr='evil', **kw)
def deva(t, i, pose='pray'): return asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i % 3], pose, headwear='crown', seed=i)


def sword(x, y, ang, s=1.0, col='#D8E2EA'):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s})"><rect x="-8" y="-230" width="16" height="230" rx="6" fill="{col}" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-34" y="-4" width="68" height="16" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="4"/><rect x="-7" y="10" width="14" height="44" fill="#8A5A2E" stroke="{O}" stroke-width="3"/></g>')


def trishul(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s})"><rect x="-6" y="-40" width="12" height="300" fill="#C9A24A" stroke="{O}" stroke-width="3"/>'
            f'<path d="M-50 -110 Q-50 -40 0 -40 Q50 -40 50 -110 M0 -140 L0 -40" fill="none" stroke="#E8EEF2" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M-50 -110 Q-50 -40 0 -40 Q50 -40 50 -110 M0 -140 L0 -40" fill="none" stroke="{O}" stroke-width="3" opacity=".5"/></g>')


def chakra(x, y, r, t):
    rot = t * 400
    spokes = ''.join(f'<line x1="0" y1="0" x2="{r*math.cos(math.radians(a)):.0f}" y2="{r*math.sin(math.radians(a)):.0f}" stroke="{O}" stroke-width="4"/>' for a in range(0, 360, 30))
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><circle r="{r*1.6:.0f}" fill="url(#sunglow)" opacity=".7"/>'
            f'<circle r="{r}" fill="#F7D060" stroke="{O}" stroke-width="5"/>{spokes}<circle r="{r*0.3:.0f}" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>')


def mountains(snow=True):
    s = '<path d="M0 1150 L180 820 L330 960 L540 640 L760 960 L900 800 L1080 1060 V1400 H0Z" fill="#2E4A5A"/>'
    if snow:
        s += '<path d="M470 740 L540 640 L610 740 L575 725 L540 700 L505 725Z" fill="#EEF4F8"/><path d="M140 890 L180 820 L220 890 L190 880Z" fill="#EEF4F8"/>'
    return s + '<path d="M0 1300 Q540 1220 1080 1300 V1920 H0Z" fill="#3A5A3A"/>'


def cave_inside(t):
    s = [sky('#05100C', '#0E2420', '#18302A', 'g_ci')]
    s.append('<path d="M-40 1920 L-40 300 Q540 -60 1120 300 L1120 1920Z" fill="#1E2E2A"/>')
    s.append('<path d="M60 1920 L60 420 Q540 120 1020 420 L1020 1920Z" fill="#2A3E38"/>')
    r = random.Random(4)
    for i in range(14):
        x, y = r.randint(80, 1000), r.randint(300, 1200)
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{r.randint(30,80)}" ry="{r.randint(14,30)}" fill="#22342F" opacity=".7"/>')
    s.append('<path d="M0 1560 Q540 1500 1080 1560 V1920 H0Z" fill="#3A4A40"/>')
    s.append(f'<rect x="140" y="1470" width="620" height="70" rx="30" fill="#4E5E54" stroke="{O}" stroke-width="5"/>')
    s.append('<circle cx="450" cy="1400" r="380" fill="url(#blueaura)" opacity=".35"/>')
    return ''.join(s)


def sleeping_vishnu(t, x=450, y=1470, s=0.6):
    breathe = 1 + 0.012 * math.sin(t * 2.2)
    return f'<g transform="translate({x+340*s:.0f},{y:.0f}) rotate(-90) scale({s:.3f} {s*breathe:.3f})">{vis(t, eyes="closed")}</g>'


def palace(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-260" width="400" height="260" fill="#F2D27A" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-230 -260 L0 -420 L230 -260Z" fill="#E8B04A" stroke="{O}" stroke-width="6"/>'
            + ''.join(f'<rect x="{-170+i*90}" y="-220" width="40" height="220" fill="#FFF2C0" stroke="{O}" stroke-width="4"/>' for i in range(4))
            + '</g>')


# ---------------- scenes ----------------

def scene_hook(t):
    s = [sky(*NIGHT, 'g_hk'), stars(t, seed=2, ymax=1000)]
    s.append('<circle cx="540" cy="1000" r="520" fill="url(#sunglow)" opacity=".55"/>')
    s.append(put(540, 1680, 0.92, devi(t, pose='curse', glow=0.8, look=-4)))
    s.append(trishul(540 + 244 * 0.92, 1680 - 766 * 0.92, 0.9))
    tq = when('किस राक्षस')
    k = clamp((t - tq + 0.3) / 0.8)
    if k > 0:
        s.append(f'<g opacity="{k*0.9:.2f}">{put(930, 1760, 0.5, mura(t))}</g>')
    s.append(sparkles(t, seed=7, n=14, area=(200, 880, 500, 1300)))
    over = tag('एकादशी देवी', 540, 330, popscale(t, when('एकादशी देवी')), 64)
    return S.frame('hook', t, ''.join(s), over)


def scene_mura(t):
    a = SC['mura']['start']
    s = [sky('#1A0A2A', '#4A1A4A', '#8A3A5A', 'g_mu')]
    for i, (x, y, sc) in enumerate([(180, 720, 1.2), (880, 640, 1.0), (520, 560, 0.8)]):
        s.append(cloud(x + 20 * math.sin(t * 0.6 + i), y, sc, '#E8D8F0', 0.55))
    s.append(palace(540, 960, 0.9))
    tsw = when('स्वर्ग छीन')
    flee = ease(clamp((t - tsw + 0.6) / 1.4))
    for i in range(3):
        x = 330 + i * 200 + 700 * flee * (1 if i else -1)
        s.append(put(x, 1820, 0.42, deva(t, i, 'pray')))
    rise = ease(clamp((t - a - 0.3) / 1.0))
    s.append('<circle cx="540" cy="1300" r="420" fill="url(#cursglow)" opacity="{:.2f}"/>'.format(0.5 * rise))
    s.append(put(540, 1880 - 80 * rise, 0.8, mura(t, look=0)))
    over = tag('मुर', 540, 330, popscale(t, when('मुर नाम')), 70)
    return S.frame('mura', t, ''.join(s), over)


def scene_battle(t):
    tw, tlong = when('युद्ध किया'), when('बहुत लंबा')
    s = [sky('#0B2447', '#19376D', '#576CBC', 'g_ba')]
    # day and night cycle to show a long war
    if t > tlong - 0.3:
        u = (t - tlong) * 1.6
        sx, sy = 540 + 520 * math.cos(u), 700 - 380 * abs(math.sin(u))
        s.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="70" fill="#FFE07A" stroke="{O}" stroke-width="4"/>')
        s.append(f'<rect width="1080" height="1920" fill="#06102A" opacity="{0.35*(0.5+0.5*math.sin(u*2)):.2f}"/>')
    s.append('<path d="M0 1350 Q540 1280 1080 1350 V1920 H0Z" fill="#4A5A3A"/>')
    pre = t < tw - 0.2
    if pre:
        s.append(put(330, 1760, 0.62, vis(t, pose='namaste' if False else 'point')))
        for i in range(2):
            s.append(put(760 + i * 170, 1820, 0.42, deva(t, i + 1, 'pray')))
    else:
        s.append(put(290, 1760, 0.66, vis(t, pose='point', prop='chakra')))
        s.append(put(820, 1780, 0.66, mura(t, 'raise', look=-6)))
        u = ((t - tw) * 0.9) % 1
        x = 420 + 300 * math.sin(u * math.pi)
        s.append(chakra(x, 1200 - 120 * math.sin(u * math.pi * 2), 46, t))
        for i in range(3):
            k = (t * 3 + i * 0.33) % 1
            s.append(spark(560 + 30 * math.sin(i * 2), 1230 + 30 * math.cos(i), 40 * k, 1 - k))
    over = tag('भगवान विष्णु', 540, 330, popscale(t, when('भगवान विष्णु', 'battle')), 58)
    return S.frame('battle', t, ''.join(s), over)


def scene_cave(t):
    a, b = SC['cave']['start'], SC['cave']['end']
    tin = when('विश्राम')
    if t < tin + 0.5:
        s = [sky('#2A4A6A', '#6A8AAA', '#C8D8E8', 'g_cv'), mountains()]
        s.append(f'<path d="M640 1400 Q700 1150 840 1150 Q980 1150 1000 1400Z" fill="#0E1A16" stroke="{O}" stroke-width="6"/>')
        u = ease(clamp((t - a) / (tin + 0.5 - a)))
        x = 200 + 560 * u
        sc = 0.55 - 0.25 * u
        s.append(f'<g opacity="{1 - clamp((u - 0.85) / 0.15):.2f}">{put(x, 1500 - 60 * u, sc, vis(t, walk=1.0))}</g>')
        over = tag('बद्रिकाश्रम', 540, 330, popscale(t, when('बद्रिकाश्रम')), 60)
    else:
        s = [cave_inside(t), sleeping_vishnu(t)]
        z = ['Z', 'z', 'Z']
        over = ''
        for i in range(3):
            k = ((t * 0.7) + i / 3) % 1
            over += (f'<text x="{300 + 80 * k:.0f}" y="{1200 - 260 * k:.0f}" font-family="{FONT}" font-weight="700" font-size="{int(50 + 40 * k)}" '
                     f'fill="#CFE8FF" opacity="{1 - k:.2f}">{z[i]}</text>')
        over += tag('हेमवती गुफा', 540, 330, 1.0, 60)
        over += tag('एक ही द्वार', 540, 470, popscale(t, when('एक ही द्वार')), 50)
    return S.frame('cave', t, ''.join(s), over)


def scene_attack(t):
    a = SC['attack']['start']
    tsw = when('तलवार')
    s = [cave_inside(t), sleeping_vishnu(t)]
    walk = ease(clamp((t - a) / 3.0))
    mx = 1200 - 330 * walk
    raise_k = ease(clamp((t - tsw + 0.2) / 0.5))
    g = mura(t, 'raise' if raise_k > 0 else 'stand', look=-8)
    g += sword(210, -770, -20 - 30 * raise_k, 1.0) if raise_k > 0 else ''
    s.append(put(mx, 1780, 0.72, g))
    s.append('<rect width="1080" height="1920" fill="#3A0010" opacity="{:.2f}"/>'.format(0.18 * raise_k))
    return S.frame('attack', t, ''.join(s))


def scene_devi(t):
    a = SC['devi']['start']
    tbirth, tlal, tcut = when('तेजस्वी कन्या'), when('ललकारा'), when('सिर काट')
    s = [cave_inside(t), sleeping_vishnu(t)]
    born = ease(clamp((t - tbirth + 0.3) / 1.0))
    if born > 0:
        s.append(f'<circle cx="420" cy="1250" r="{200 + 360 * born:.0f}" fill="url(#sunglow)" opacity="{0.8 * born:.2f}"/>')
    # Mura: stands, then falls after the strike
    fall = ease(clamp((t - tcut - 0.3) / 0.7))
    mg = mura(t, 'raise', look=-8) + sword(210, -770, -50, 1.0)
    s.append(f'<g opacity="{1 - 0.8 * fall:.2f}" transform="translate({870 + 80 * fall:.0f},{1780:.0f}) rotate({70 * fall:.0f} 0 -40) scale(0.72)">{mg}</g>')
    if born > 0:
        adv = ease(clamp((t - tlal) / 0.8))
        dx = 330 + 250 * adv
        dg = devi(t, pose='curse', glow=0.6 + 0.4 * born, look=6)
        dg += sword(244, -766, 30 + 90 * ease(clamp((t - tcut) / 0.25)), 1.0, '#FFF4C2')
        s.append(f'<g opacity="{born:.2f}">{put(dx, 1800 - 60 * (1 - born), 0.78, dg)}</g>')
        if tcut <= t < tcut + 0.4:
            s.append(f'<rect width="1080" height="1920" fill="#FFFFFF" opacity="{0.7 * (1 - (t - tcut) / 0.4):.2f}"/>')
    over = tag('दिव्य अस्त्र', 540, 330, popscale(t, when('दिव्य अस्त्र')), 54)
    return S.frame('devi', t, ''.join(s), over)


def scene_naming(t):
    tname, tboon = when('एकादशी।'), when('वरदान')
    s = [cave_inside(t)]
    s.append('<circle cx="540" cy="1250" r="600" fill="url(#sunglow)" opacity=".45"/>')
    s.append(put(300, 1800, 0.72, vis(t, pose='point' if t > tname - 0.2 else 'namaste')))
    s.append(put(780, 1800, 0.72, devi(t, pose='namaste', glow=0.5, look=-6)))
    if t > tboon:
        s.append(sparkles(t, seed=9, n=18, area=(100, 980, 500, 1400)))
    over = ''
    k = popscale(t, tname)
    if k > 0:
        over += (f'<g transform="translate(540 420) scale({k:.2f})"><circle r="150" fill="url(#sunglow)" opacity=".8"/>'
                 f'<text y="40" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFF4C2" stroke="{O}" stroke-width="10" paint-order="stroke">११</text></g>')
        over += tag('एकादशी', 540, 640, k, 66)
    return S.frame('naming', t, ''.join(s), over)


def scene_source(t):
    s = [sky('#3A2A1A', '#8A5A2E', '#E8B06A', 'g_so')]
    s.append('<path d="M0 1350 Q540 1290 1080 1350 V1920 H0Z" fill="#6B7A3A"/>')
    s.append(put(330, 1800, 0.74, krishna(t, pose='point', mood='smile')))
    s.append(put(780, 1820, 0.68, asura(t, '#E0B080', '#F2F2F2', 'pray', headwear='crown', seed=5)))
    over = source_card('भविष्योत्तर पुराण · पद्म पुराण (उत्तर खंड)', popscale(t, when('भविष्योत्तर पुराण')), 420)
    over += tag('श्रीकृष्ण · अर्जुन', 540, 640, popscale(t, SC['source']['start'] + 0.4), 50)
    return S.frame('source', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tdate, tparan = when('4 दिसंबर, शुक्रवार'), when('पारण')
    s = [sky(*SKY, 'g_td')]
    s.append('<circle cx="540" cy="900" r="520" fill="url(#sunglow)" opacity=".6"/>')
    s.append('<path d="M0 1380 Q540 1320 1080 1380 V1920 H0Z" fill="#2E6B3A"/>')
    s.append(put(540, 1500, 0.55, vis(t, pose='namaste')))
    s.append(put(240, 1880, 0.5, devi(t, pose='bless', glow=0.4)))
    s.append(put(860, 1880, 0.5, woman(t, '#C98F62', '#E8913A', '#2E8B57', pose='namaste', seed=4)))
    for i, x in enumerate((420, 660)):
        s.append(diya(x, 1700, 1.0, t, seed=i))
    over = tag('उत्पन्ना एकादशी', 540, 300, popscale(t, a + 0.3), 62)
    over += tag('4 दिसंबर, शुक्रवार', 540, 450, popscale(t, tdate), 52)
    over += tag('पारण: 5 दिसंबर, सुबह 6:59 से 9:04 (दिल्ली)', 540, 580, popscale(t, tparan), 38)
    return S.frame('today', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'mura': scene_mura, 'battle': scene_battle, 'cave': scene_cave, 'attack': scene_attack,
          'devi': scene_devi, 'naming': scene_naming, 'source': scene_source, 'today': scene_today}
