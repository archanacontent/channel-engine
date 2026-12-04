import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, shiva_meditate, place


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
kailash_bg, snake = _hh.kailash_bg, _sk.snake

S = Story('/home/claude/neelkanth/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# shiva palette (brand.yaml)
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
POISON = '#3A8A4A'


def bhavani(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def deva(t, i, pose='pray', **kw): return asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i % 3], pose, headwear='crown', seed=i, **kw)
def daitya(t, i, pose='stand', **kw): return asura(t, ['#6A4A8A', '#7A3A3A', '#4A5A8A'][i % 3], '#3A1A2A', pose, beard=True, headwear='crown', expr='evil', seed=i + 3, **kw)


def neel(k):
    """Blue throat overlay for shiva_stand / shiva_meditate (model space, X=270)."""
    if k <= 0: return ''
    return (f'<rect x="251" y="1049" width="38" height="36" rx="8" fill="#1E3AA8" opacity="{k:.2f}"/>'
            f'<ellipse cx="270" cy="1066" rx="70" ry="44" fill="url(#blueaura)" opacity="{0.8*k:.2f}"/>')


def shiva(t, kind='stand', throat=0.0, **kw):
    g = shiva_stand(t, **kw) if kind == 'stand' else shiva_meditate(t, **kw)
    return g + neel(throat)


def ocean(t, y=1300, col1='#2E5A9A', col2='#7FB8E8'):
    s = [f'<rect x="0" y="{y}" width="1080" height="{1920-y}" fill="{col1}"/>']
    for r in range(5):
        yy = y + 30 + r * 110
        ph = t * (1.6 + r * 0.3) + r
        d = f'M-40 {yy} ' + ' '.join(f'Q{x+45} {yy-24*math.sin(ph+x*0.02):.0f} {x+90} {yy}' for x in range(-40, 1120, 90))
        s.append(f'<path d="{d}" fill="none" stroke="{col2}" stroke-width="6" opacity="{0.6-0.08*r:.2f}" stroke-linecap="round"/>')
    return ''.join(s)


def mandara(x, y, t, s=1.0):
    rot = (t * 120) % 60
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-190 0 L-60 -620 Q0 -660 60 -620 L190 0Z" fill="#6A5A4A" stroke="{O}" stroke-width="6"/>'
    for k in range(-2, 4):
        xx = -150 + ((k * 60 + rot) % 360)
        g += f'<path d="M{xx:.0f} -20 L{xx*0.35+20:.0f} -600" stroke="#4E4236" stroke-width="10" opacity=".7"/>'
    g += f'<path d="M-60 -620 Q0 -660 60 -620 L40 -560 Q0 -580 -40 -560Z" fill="#E8EEF8" stroke="{O}" stroke-width="4"/>'
    for i, (tx, ty) in enumerate([(-90, -300), (70, -420), (-30, -480), (110, -200)]):
        g += f'<circle cx="{tx}" cy="{ty}" r="26" fill="#3E7A4A" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def vasuki_band(x, y, t, w=1080):
    """Snake rope wound around the mountain, pulled left to right."""
    sh = 30 * math.sin(t * 2.4)
    body = f'M-60 {y+20} Q{x-260+sh:.0f} {y-30} {x-170} {y} Q{x} {y+70} {x+170} {y} Q{x+260+sh:.0f} {y-30} {w+60} {y+20}'
    s = f'<path d="{body}" fill="none" stroke="{O}" stroke-width="52" stroke-linecap="round"/><path d="{body}" fill="none" stroke="#3E9A4A" stroke-width="40" stroke-linecap="round"/>'
    s += f'<path d="{body}" fill="none" stroke="#9AD86A" stroke-width="8" stroke-dasharray="20 34" stroke-dashoffset="{-t*120:.0f}"/>'
    # second turn behind the mountain
    s += f'<path d="M{x-170} {y-140} Q{x} {y-80} {x+170} {y-140}" fill="none" stroke="{O}" stroke-width="48" stroke-linecap="round"/><path d="M{x-170} {y-140} Q{x} {y-80} {x+170} {y-140}" fill="none" stroke="#3E9A4A" stroke-width="36" stroke-linecap="round"/>'
    return s


def poison_cloud(cx, cy, r, t, o=1.0, seed=1):
    rnd = random.Random(seed); s = []
    for i in range(14):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, r * 0.7)
        x = cx + d * math.cos(a + t * 0.4); y = cy + d * math.sin(a + t * 0.4) * 0.7
        rr = r * rnd.uniform(0.25, 0.45) * (1 + 0.08 * math.sin(t * 2 + i))
        col = rnd.choice(['#2E6A3A', '#3A8A4A', '#4A2A6A', '#1E4A2E'])
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{col}" opacity="{0.55*o:.2f}"/>')
    return ''.join(s)


def scorpion(x, y, s, t):
    w = 6 * math.sin(t * 6)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    for k in (-1, 1):
        for i in range(3):
            g += f'<path d="M{-20+i*20} 0 l{k*10} {k*40}" stroke="{O}" stroke-width="7" stroke-linecap="round"/>'
    g += f'<ellipse cx="0" cy="0" rx="60" ry="30" fill="#8A4A2A" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M55 0 Q110 -10 120 -70 Q118 -110 {80+w:.0f} -110" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M55 0 Q110 -10 120 -70 Q118 -110 {80+w:.0f} -110" fill="none" stroke="#8A4A2A" stroke-width="13" stroke-linecap="round"/>'
    g += f'<path d="M{80+w:.0f} -110 l-16 18 l8 -24z" fill="#D9363E" stroke="{O}" stroke-width="3"/>'
    for k in (-1, 1):
        g += f'<path d="M-55 {k*10} Q-100 {k*30} -110 {k*10}" fill="none" stroke="{O}" stroke-width="10" stroke-linecap="round"/><ellipse cx="-118" cy="{k*8}" rx="16" ry="10" fill="#8A4A2A" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def thorn_plant(x, y, s, t):
    sway = 4 * math.sin(t * 1.5 + x)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s}) rotate({sway:.1f})">'
    for a in (-30, -10, 10, 30):
        g += f'<path d="M0 0 Q{a*2} -90 {a*4} -170" fill="none" stroke="#2E6A3A" stroke-width="12" stroke-linecap="round"/><ellipse cx="{a*4}" cy="-175" rx="22" ry="12" fill="#5A9A3A" stroke="{O}" stroke-width="3" transform="rotate({a} {a*4} -175)"/>'
    g += f'<circle cx="0" cy="-60" r="14" fill="#8E4AA6" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def drop(x, y, r=14, col='#3A8A4A'):
    return f'<path d="M{x:.0f} {y-r*1.8:.0f} Q{x+r:.0f} {y-r*0.2:.0f} {x:.0f} {y+r:.0f} Q{x-r:.0f} {y-r*0.2:.0f} {x:.0f} {y-r*1.8:.0f}Z" fill="{col}" stroke="{O}" stroke-width="3"/>'


# ---------------- scenes ----------------

def scene_hook(t):
    s = [kailash_bg(t, 'g_hk', 'night')]
    s.append(poison_cloud(540, 820, 360, t, 0.6))
    tb = when('नीला')
    k = ease(clamp((t - tb + 0.3) / 0.8))
    s.append('<circle cx="540" cy="1150" r="520" fill="url(#blueaura)" opacity="{:.2f}"/>'.format(0.3 + 0.4 * k))
    s.append(place(540, 1830, 0.78, shiva(t, 'stand', throat=k, look=0)))
    over = tag('नीलकंठ', 540, 330, popscale(t, tb), 72)
    return S.frame('hook', t, ''.join(s), over)


def churn_world(t, dark=0.0):
    s = [sky(*SKY, 'g_ch'), stars(t, 4, 60, 700)]
    s.append(ocean(t, 1240))
    s.append(mandara(540, 1330, t, 1.0))
    s.append(vasuki_band(540, 1190, t))
    # Vasuki's head on the left, held by the asuras; tail on the right, held by the devas
    s.append(f'<ellipse cx="40" cy="1210" rx="70" ry="44" fill="#3E9A4A" stroke="{O}" stroke-width="6"/><circle cx="20" cy="1196" r="9" fill="#FFE04A" stroke="{O}" stroke-width="3"/>')
    pull = 14 * math.sin(t * 2.4)
    for i, x in enumerate((110, 250)):
        s.append(put(x - pull, 1700, 0.5, daitya(t, i, 'raise')))
    for i, x in enumerate((830, 970)):
        s.append(put(x + pull, 1700, 0.5, deva(t, i, 'raise')))
    if dark > 0:
        s.append(f'<rect width="1080" height="1920" fill="#0A1A10" opacity="{0.45*dark:.2f}"/>')
    return ''.join(s)


def scene_churn(t):
    s = [churn_world(t)]
    over = source_card('भागवत पुराण, स्कंध 8, अध्याय 7', popscale(t, when('भागवत पुराण', 'churn')), 420)
    over += tag('मंदराचल', 540, 600, popscale(t, when('मंदराचल')), 52)
    return S.frame('churn', t, ''.join(s), over)


def scene_poison(t):
    a, b = SC['poison']['start'], SC['poison']['end']
    th, tspread = when('हालाहल'), when('हर दिशा')
    rise = ease(clamp((t - th + 0.4) / 1.4))
    spread = ease(clamp((t - tspread) / 1.8))
    s = [churn_world(t, dark=rise)]
    s.append(poison_cloud(540, 1250 - 350 * rise, 140 + 260 * rise + 400 * spread, t, rise, seed=3))
    if spread > 0:
        for i in range(6):
            ang = i * math.pi / 3 + t * 0.2
            r = 200 + 500 * spread
            s.append(poison_cloud(540 + r * math.cos(ang), 900 + r * 0.7 * math.sin(ang), 120, t, spread, seed=10 + i))
    over = tag('हालाहल विष', 540, 330, popscale(t, th), 64, '#C8F0A0')
    return S.frame('poison', t, ''.join(s), over)


def scene_kailash(t):
    a = SC['kailash']['start']
    tsh, tpr = when('भगवान शिव', 'kailash'), when('प्रार्थना')
    s = [kailash_bg(t, 'g_kl', 'dusk')]
    walk = ease(clamp((t - a) / 2.2))
    s.append(place(560, 1640, 0.62, shiva(t, 'meditate', eyes='closed' if t < tpr else 'open')))
    s.append(put(860, 1700, 0.5, bhavani(t, pose='namaste', look=-6)))
    for i in range(3):
        x = -200 + walk * (360 + i * 0) + i * 120
        s.append(put(x, 1830, 0.42, deva(t, i, 'pray')))
    s.append(poison_cloud(140, 420, 200, t, 0.5, seed=21))
    over = tag('कैलाश', 540, 330, popscale(t, when('कैलाश')), 64)
    return S.frame('kailash', t, ''.join(s), over)


def scene_vow(t):
    tpi, tok = when('विष पी'), when('सहमति')
    s = [kailash_bg(t, 'g_vw', 'dusk')]
    s.append('<circle cx="380" cy="1250" r="420" fill="url(#blueaura)" opacity=".5"/>')
    s.append(place(380, 1800, 0.74, shiva(t, 'stand', look=5)))
    nod = 6 * math.sin((t - tok) * 8) if 0 < t - tok < 1.2 else 0
    s.append(f'<g transform="rotate({nod:.1f} 800 1250)">{put(800, 1800, 0.62, bhavani(t, pose="namaste" if t > tok else "ask", look=-8))}</g>')
    if t > tpi:
        s.append(poison_cloud(540, 560, 160, t, 0.5, seed=31))
    over = tag('रक्षा', 540, 330, popscale(t, when('रक्षा')), 60)
    return S.frame('vow', t, ''.join(s), over)


def scene_drink(t):
    a = SC['drink']['start']
    tpalm, tdr, tblue, tnk = when('हथेली', 'drink'), when('पी', 'drink'), when('नीला निशान'), when('नीलकंठ')
    s = [kailash_bg(t, 'g_dk', 'night')]
    # poison gathers from the sky into the palm (palm near x=150 model, y=1180)
    g = ease(clamp((t - a) / max(0.5, tpalm - a + 0.8)))
    up = ease(clamp((t - tdr) / 0.7))
    px, py = 540 + (420 - 270) * 0.8, 1830 + (1180 - 1662) * 0.8
    mx, my = 540, 1830 + (1040 - 1662) * 0.8
    cx = px + (mx - px) * up; cy = py + (my - py) * up
    if up < 1:
        s.append(poison_cloud(540 + (cx - 540) * g, 500 + (cy - 500) * g, 260 * (1 - g) + 60 * (1 - up), t, 1 - 0.5 * up, seed=41))
    blue = ease(clamp((t - tblue + 0.2) / 0.8))
    s.append('<circle cx="540" cy="1300" r="560" fill="url(#blueaura)" opacity="{:.2f}"/>'.format(0.2 + 0.5 * blue))
    s.append(place(540, 1830, 0.8, shiva(t, 'stand', throat=blue, eyes='closed' if tdr < t < tblue else 'open')))
    if t > tnk: s.append(sparkles(t, seed=5, n=16, area=(200, 880, 500, 1300)))
    over = tag('नीलकंठ', 540, 330, popscale(t, tnk), 80)
    return S.frame('drink', t, ''.join(s), over)


def scene_drops(t):
    a = SC['drops']['start']
    tsn, tsc, tpl = when('साँप'), when('बिच्छू'), when('विषैले पौधों')
    s = [sky('#1E1A3A', '#3E3A6A', '#6A5A7A', 'g_dr')]
    s.append(f'<path d="M0 1380 Q540 1320 1080 1380 V1920 H0Z" fill="{GROUND}"/>')
    # Shiva's palm at the top
    s.append(f'<g transform="translate(540 620)"><ellipse rx="150" ry="70" fill="#8DB6E3" stroke="{O}" stroke-width="6"/>'
             f'<path d="M-150 0 Q-170 -120 -230 -200" fill="none" stroke="{O}" stroke-width="70" stroke-linecap="round"/><path d="M-150 0 Q-170 -120 -230 -200" fill="none" stroke="#8DB6E3" stroke-width="58" stroke-linecap="round"/></g>')
    for i, (x, tx) in enumerate([(300, tsn), (540, tsc), (780, tpl)]):
        u = clamp((t - tx + 1.0) / 1.0)
        if 0 < u < 1:
            s.append(drop(540 + (x - 540) * u, 690 + 720 * u * u))
    s.append(snake(240, 1500, 0.8, t, popscale(t, tsn), rear=0.6))
    k = popscale(t, tsc)
    if k > 0: s.append(f'<g opacity="{k:.2f}">{scorpion(560, 1480, 0.9, t)}</g>')
    k = popscale(t, tpl)
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{thorn_plant(830, 1500, 1.0, t)}{thorn_plant(950, 1520, 0.7, t)}</g>')
    over = tag('थोड़ी बूँदें', 540, 330, popscale(t, when('थोड़ी बूँदें')), 56)
    return S.frame('drops', t, ''.join(s), over)


def scene_throat(t):
    tlok, tthaam = when('लोक मान्यता'), when('कंठ थाम')
    s = [kailash_bg(t, 'g_th', 'night')]
    s.append('<circle cx="540" cy="900" r="560" fill="url(#blueaura)" opacity=".5"/>')
    # close view of Shiva: scale up so the throat sits near the middle
    s.append(place(470, 2300, 1.45, shiva(t, 'stand', throat=1.0)))
    if t > tlok - 0.2:
        k = ease(clamp((t - tlok + 0.2) / 0.8))
        reach = ease(clamp((t - tthaam) / 0.6))
        dv = bhavani(t, pose='reach' if reach > 0 else 'namaste', look=-8, glow=0.4)
        s.append(f'<g opacity="{k:.2f}">{put(1000 - 60 * reach, 1980, 0.95, dv)}</g>')
        if reach > 0:
            s.append(f'<circle cx="470" cy="{2300 + (1066 - 1662) * 1.45:.0f}" r="{60 + 20 * math.sin(t * 5):.0f}" fill="url(#sunglow)" opacity="{0.7*reach:.2f}"/>')
    over = source_card('भागवत पुराण 8.7.43', popscale(t, SC['throat']['start'] + 0.3) * (1 - clamp((t - tlok + 0.3) / 0.3)), 420)
    over += tag('लोक मान्यता', 540, 330, popscale(t, tlok), 60, '#FFE7B0')
    return S.frame('throat', t, ''.join(s), over)


def scene_end(t):
    tpu, thh = when('सबसे बड़ी पूजा'), when('हर हर महादेव')
    s = [kailash_bg(t, 'g_en', 'gold')]
    s.append('<circle cx="540" cy="1200" r="600" fill="url(#sunglow)" opacity=".55"/>')
    s.append(place(540, 1620, 0.72, shiva(t, 'meditate', throat=1.0)))
    for i, x in enumerate((140, 940)):
        s.append(put(x, 1840, 0.42, deva(t, i, 'pray')))
    if t > tpu: s.append(sparkles(t, seed=12, n=20, area=(100, 980, 400, 1400)))
    over = source_card('भागवत पुराण 8.7.44', popscale(t, SC['end']['start'] + 0.3), 420)
    over += tag('हर हर महादेव', 540, 620, popscale(t, thh), 62)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'churn': scene_churn, 'poison': scene_poison, 'kailash': scene_kailash, 'vow': scene_vow,
          'drink': scene_drink, 'drops': scene_drops, 'throat': scene_throat, 'end': scene_end}
