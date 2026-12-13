import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dn = _load('dnscenes', '/home/claude/dhanush/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_hc = _load('hchars', '/home/claude/hanuman/chars.py')
rama, sita, lakshmana, mithila, petals = _dn.rama, _dn.sita, _dn.lakshmana, _dn.mithila, _dn.petals
forest, rishi, boy, tree = _pr.forest, _pr.rishi, _pr.boy, _pr.tree
prince, RAMA, LAKSH = _hc.prince, _hc.RAMA, _hc.LAKSH

S = Story('/home/claude/panchami/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# devi palette (brand.yaml); rama was used for the morning video
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
NIGHT = ('#14060A', '#3A0A14', '#5A1A2A')
FOREST = ('#140A0E', '#3A1A1E', '#6A2A2A')


# ---------------- characters (reusable) ----------------
def sita_van(t, **kw):
    """Sita in the forest years: plain ochre saree, no crown."""
    return woman(t, '#F2C79A', '#C8802E', '#7A4A26', **kw)


def ravana(t, pose='evil', look=0):
    """Ravana: dark skin, black and red, tall crown, moustache. Feet at 0,0."""
    g = asura(t, '#5A4A6A', '#2A1A2A', pose, headwear='crown', expr='evil', seed=4, look=look)
    return g


def parent(t, mother=True, pose='stand', look=0, mouth='smile'):
    if mother:
        return woman(t, '#D9A877', '#2E7D4F', '#E2A93B', pose=pose, look=look, mouth=mouth, seed=2)
    return asura(t, '#C98F62', '#F4F1EA', pose, headwear='turban', seed=6, look=look)


def daughter(t, **kw): return woman(t, '#E6B88E', '#E8913A', '#D9363E', seed=5, **kw)


def calendar(x, y, s, k, cross=0.0, day='पंचमी'):
    if k <= 0: return ''
    g = (f'<g transform="translate({x:.0f},{y:.0f}) scale({s*k:.2f})"><rect x="-170" y="-200" width="340" height="380" rx="20" fill="#FFF8E8" stroke="{O}" stroke-width="7"/>'
         f'<rect x="-170" y="-200" width="340" height="90" rx="20" fill="#D9363E" stroke="{O}" stroke-width="7"/>'
         f'<text x="0" y="-136" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#FFF">मार्गशीर्ष</text>'
         f'<text x="0" y="40" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{80 if len(day) < 7 else 58}" fill="#5A1A2A">{day}</text>')
    if cross > 0:
        L = 200 * ease(cross)
        g += (f'<line x1="-120" y1="-60" x2="{-120+L*1.2:.0f}" y2="{-60+L:.0f}" stroke="#D0353A" stroke-width="22" stroke-linecap="round"/>'
              f'<line x1="120" y1="-60" x2="{120-L*1.2:.0f}" y2="{-60+L:.0f}" stroke="#D0353A" stroke-width="22" stroke-linecap="round"/>')
    return g + '</g>'


def temple(x, y, s, t):
    """A white domed temple with saffron flags (generic, after the Mithila style)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += '<rect x="-420" y="-360" width="840" height="360" fill="#FAF4EA" stroke="#2B1B3A" stroke-width="6"/>'
    for i in range(7):
        g += f'<path d="M{-360+i*120} 0 V-200 Q{-330+i*120} -260 {-300+i*120} -200 V0Z" fill="#E8D8C0" stroke="#2B1B3A" stroke-width="4"/>'
    for x0, r in ((-300, 90), (0, 150), (300, 90)):
        g += f'<path d="M{x0-r} -360 Q{x0} {-360-2.2*r:.0f} {x0+r} -360Z" fill="#FAF4EA" stroke="#2B1B3A" stroke-width="6"/>'
        fl = 12 * math.sin(t * 4 + x0)
        top = -360 - 1.1 * r
        g += f'<line x1="{x0}" y1="{top:.0f}" x2="{x0}" y2="{top-110:.0f}" stroke="#2B1B3A" stroke-width="5"/><path d="M{x0} {top-110:.0f} l{70+fl:.0f} 18 l{-70-fl:.0f} 20Z" fill="#F7901E" stroke="#2B1B3A" stroke-width="3"/>'
    return g + '</g>'


def ashoka_tree(x, y, s, t):
    sw = 2 * math.sin(t * 1.2)
    g = f'<g transform="translate({x},{y}) scale({s}) rotate({sw:.1f})"><rect x="-26" y="-420" width="52" height="420" fill="#5A3A26" stroke="{O}" stroke-width="5"/>'
    for cx, cy, r in ((0, -520, 170), (-150, -430, 120), (150, -430, 120)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2E5A3A" stroke="{O}" stroke-width="5"/>'
    for i in range(9):
        a = i * 0.7
        g += f'<circle cx="{150*math.cos(a):.0f}" cy="{-480+90*math.sin(a):.0f}" r="16" fill="#F7901E"/>'
    return g + '</g>'


def hut(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-170 0 V-170 H170 V0Z" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-210 -160 L0 -330 L210 -160Z" fill="#8A6A3A" stroke="{O}" stroke-width="5"/><rect x="-40" y="-110" width="80" height="110" fill="#4A3A2A"/></g>')


def home_bg(t, gid):
    s = [sky(*SKY, gid)]
    s.append('<rect x="0" y="420" width="1080" height="760" fill="#E8C99A"/>')
    s.append('<path d="M0 420 H1080 V470 H0Z" fill="#8A3A2A"/>')
    # Madhubani-style border band on the wall
    for i in range(12):
        x = 45 + i * 90
        s.append(f'<circle cx="{x}" cy="560" r="26" fill="none" stroke="#D9363E" stroke-width="6"/><path d="M{x-30} 610 Q{x} 580 {x+30} 610" fill="none" stroke="#2E7D4F" stroke-width="6"/>')
    s.append('<path d="M360 1160 V760 Q540 640 720 760 V1160Z" fill="#7A4A26" stroke="#2B1B3A" stroke-width="6"/>')
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="{GROUND}"/>')
    s.append('<path d="M0 1160 H1080 V1200 H0Z" fill="#3A0A14"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tq = when('क्यों नहीं')
    s = [mithila(t, 'g_hk', SKY)]
    s.append('<circle cx="540" cy="1200" r="540" fill="url(#halo)" opacity=".9"/>')
    s.append(put(400, 1780, 0.8, rama(t, pose='namaste', look=4)))
    s.append(put(690, 1780, 0.78, sita(t, pose='namaste', look=-4)))
    s.append(petals(t, seed=2, n=20))
    s.append(calendar(540, 700, 0.9, popscale(t, tq - 0.2), cross=clamp((t - tq - 0.4) / 0.6)))
    over = tag('राम सीता विवाह', 540, 330, popscale(t, a + 0.5) * (1 - clamp((t - tq + 0.4) / 0.3)), 60, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tv, tj, tu = when('विवाह पंचमी', 'today'), when('जनकपुर'), when('उत्सव', 'today')
    s = [sky('#1E0A14', '#5A1A2A', '#D9363E', 'g_td'), stars(t, 4, 50, 700)]
    s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="#3A1A1E"/>')
    s.append(temple(540, 1160, 1.0, t))
    for i in range(9):
        s.append(diya(80 + i * 115, 1260, 0.9, t, seed=i))
    if t > tu - 0.8:
        u = clamp((t - tu + 0.8) / 4)
        s.append(_tl.palki(1300 - 1000 * u, 1640, t) if _tl else '')
    over = tag('विवाह पंचमी', 540, 300, popscale(t, tv), 66, '#FFD54A')
    over += tag('जनकपुर, नेपाल', 540, 440, popscale(t, tj) * (1 - clamp((t - tu) / 0.3)), 52)
    return S.frame('today', t, ''.join(s), over)


try:
    _tl = _load('tlscenes', '/home/claude/tulsi/scenes.py')
except Exception:
    _tl = None


def scene_custom(t):
    a, b = SC['custom']['start'], SC['custom']['end']
    tb, tl = when('बेटी का विवाह'), when('लोक मान्यता')
    s = [home_bg(t, 'g_cu')]
    s.append(put(220, 1780, 0.66, parent(t, False, 'stand', look=6)))
    s.append(put(860, 1780, 0.64, parent(t, True, 'stand', look=-6)))
    s.append(put(540, 1790, 0.6, daughter(t, pose='namaste')))
    s.append(calendar(540, 820, 0.8, popscale(t, tb - 0.2), cross=clamp((t - tb - 0.3) / 0.6)))
    over = tag('मिथिला और नेपाल', 540, 300, popscale(t, a + 0.5) * (1 - clamp((t - tl + 0.3) / 0.3)), 56)
    over += tag('लोक मान्यता', 540, 300, popscale(t, tl), 64, '#FFD54A')
    return S.frame('custom', t, ''.join(s), over)


def scene_why(t):
    a, b = SC['why']['start'], SC['why']['end']
    tk = when('कष्टों')
    s = [mithila(t, 'g_wy', NIGHT, mandap=False)]
    dim = clamp((t - tk) / 1.0)
    s.append('<circle cx="540" cy="1250" r="420" fill="url(#halo)" opacity=".7"/>')
    s.append(put(540, 1780, 0.84, sita(t, pose='stand', mouth='sad' if t > tk else 'smile', look=0)))
    s.append(f'<rect width="1080" height="1920" fill="#14060A" opacity="{0.35*dim:.2f}"/>')
    for i in range(6):
        u = ((t * 0.3 + i / 6) % 1)
        s.append(f'<circle cx="{200+i*130}" cy="{300+900*u:.0f}" r="6" fill="#9AB8D8" opacity="{0.6*dim*math.sin(u*math.pi):.2f}"/>')
    over = tag('मान्यता', 540, 300, popscale(t, a + 0.3), 56)
    over += tag('कष्ट भरा जीवन', 540, 440, popscale(t, tk), 60, '#FFD54A')
    return S.frame('why', t, ''.join(s), over)


def scene_forest(t):
    a, b = SC['forest']['start'], SC['forest']['end']
    tc, tm = when('चौदह वर्ष'), when('महल', 'forest')
    s = [forest(t, 'g_fo', FOREST, '#2E3A2A')]
    u = clamp((t - tm) / (b - tm))
    x0 = 120 + 520 * ease(u)
    w = 1.0 if 0 < u < 1 else 0.0
    s.append(put(x0 + 300, 1780, 0.66, prince(t, RAMA, walk=w, look=-4)))
    s.append(put(x0 + 120, 1790, 0.64, sita_van(t, walk=w, look=-4)))
    s.append(put(x0 - 60, 1780, 0.62, prince(t + 0.3, LAKSH, walk=w, look=-4, seed=2)))
    over = source_card('वाल्मीकि रामायण, अयोध्याकांड', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tc + 0.3) / 0.4)), 330)
    over += tag('14 वर्ष वनवास', 540, 330, popscale(t, tc), 62, '#FFD54A')
    over += tag('सीता जी ने साथ चुना', 540, 470, popscale(t, tm + 0.6), 50)
    return S.frame('forest', t, ''.join(s), over)


def scene_ravana(t):
    a, b = SC['ravana']['start'], SC['ravana']['end']
    tr, ta = when('रावण'), when('अशोक वाटिका')
    s = []
    if t < ta + 0.8:
        s.append(forest(t, 'g_r1', FOREST, '#2E3A2A'))
        k = clamp((t - tr + 0.6) / 0.5)
        s.append(f'<g opacity="{k:.2f}">' + put(760 - 60 * k, 1780, 0.78, ravana(t, 'evil', look=-6)) + '</g>')
        s.append(put(330, 1790, 0.66, sita_van(t, pose='namaste', mouth='sad', look=6)))
        over = tag('रावण', 760, 330, popscale(t, tr), 62, '#FF8A6A')
    else:
        s.append(sky(*NIGHT, 'g_r2')); s.append(stars(t, 7, 60, 900))
        s.append(f'<rect x="0" y="1160" width="1080" height="760" fill="#2E3A2A"/>')
        s.append(ashoka_tree(540, 1300, 1.2, t))
        s.append(put(540, 1800, 0.72, sita_van(t, pose='stand', mouth='sad', look=0)))
        over = tag('अशोक वाटिका', 540, 330, popscale(t, ta), 62, '#FFD54A')
    return S.frame('ravana', t, ''.join(s), over)


def scene_exile(t):
    a, b = SC['exile']['start'], SC['exile']['end']
    tu, tv, tl, tw = when('उत्तरकांड'), when('वन', 'exile'), when('लव और कुश'), when('वाल्मीकि', 'exile')
    s = [forest(t, 'g_ex', ('#2A1418', '#5A2A2A', '#9A5A4A'), '#3E4A2A')]
    s.append(hut(820, 1220, 1.0))
    if t < tl - 0.3:
        u = clamp((t - tv) / 2.5)
        s.append(put(200 + 300 * ease(u), 1790, 0.7, sita_van(t, walk=1.0 if 0 < u < 1 else 0.0, mouth='sad', look=4)))
    else:
        k = clamp((t - tl + 0.3) / 0.6)
        s.append(put(330, 1790, 0.7, sita_van(t, pose='bless', look=4)))
        s.append(f'<g opacity="{k:.2f}">' + put(560, 1800, 0.44, boy(t, 0)) + put(700, 1800, 0.44, boy(t + 0.5, 1)) + '</g>')
        kw = clamp((t - tw + 0.3) / 0.6)
        s.append(f'<g opacity="{kw:.2f}">' + put(900, 1780, 0.62, rishi(t, 'raise', look=-6)) + '</g>')
    over = source_card('वाल्मीकि रामायण, उत्तरकांड', popscale(t, tu) * (1 - clamp((t - tl + 0.3) / 0.3)), 330)
    over += tag('लव और कुश', 540, 330, popscale(t, tl), 64, '#FFD54A')
    over += tag('वाल्मीकि आश्रम', 540, 470, popscale(t, tw), 50)
    return S.frame('exile', t, ''.join(s), over)


def scene_parents(t):
    a, b = SC['parents']['start'], SC['parents']['end']
    tk, tb = when('कष्ट भरा'), when('बचते')
    s = [home_bg(t, 'g_pa')]
    s.append(put(240, 1780, 0.7, parent(t, True, 'stand', look=6, mouth='sad' if t > tk else 'smile')))
    s.append(put(560, 1790, 0.62, daughter(t, pose='stand', look=-4)))
    s.append(put(860, 1780, 0.7, parent(t, False, 'pray', look=-6)))
    k = popscale(t, tb - 0.3)
    s.append(calendar(400, 820, 0.62, k, cross=clamp((t - tb) / 0.6)))
    s.append(calendar(700, 820, 0.62, popscale(t, tb + 0.6), day='दूसरा दिन'))
    over = tag('दूसरा दिन चुनते हैं', 540, 300, popscale(t, tb + 0.8), 56, '#FFD54A')
    return S.frame('parents', t, ''.join(s), over)


def scene_not_all(t):
    a, b = SC['not_all']['start'], SC['not_all']['end']
    tn, tp = when('नहीं मानते'), when('पूजा', 'not_all')
    s = [mithila(t, 'g_na', SKY)]
    s.append('<circle cx="540" cy="1150" r="460" fill="url(#halo)" opacity=".9"/>')
    s.append(put(440, 1640, 0.62, rama(t, pose='namaste', look=4)))
    s.append(put(650, 1640, 0.6, sita(t, pose='namaste', look=-4)))
    for i, x in enumerate((130, 950)):
        s.append(put(x, 1860, 0.56, parent(t, i == 0, 'pray' if i else 'namaste', look=6 if x < 540 else -6)))
    s.append(diya(300, 1860, 1.1, t, seed=1) + diya(780, 1860, 1.1, t, seed=2))
    if t > tp - 0.5:
        s.append(petals(t, seed=5, n=18))
    over = tag('हर जगह नियम नहीं', 540, 300, popscale(t, tn), 58, '#FFD54A')
    over += tag('पूजा और उत्सव', 540, 440, popscale(t, tp), 54)
    return S.frame('not_all', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [mithila(t, 'g_en', SKY)]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".9"/>')
    s.append(put(400, 1780, 0.8, rama(t, pose='namaste', look=4)))
    s.append(put(690, 1780, 0.78, sita(t, pose='namaste', look=-4)))
    s.append(diya(140, 1820, 1.1, t, seed=1) + diya(940, 1820, 1.1, t, seed=2))
    s.append(petals(t, seed=8, n=24))
    over = tag('विवाह पंचमी', 540, 320, popscale(t, a + 0.2), 72, '#FFD54A')
    over += source_card('लोक मान्यता, मिथिला और नेपाल', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'custom': scene_custom, 'why': scene_why, 'forest': scene_forest,
          'ravana': scene_ravana, 'exile': scene_exile, 'parents': scene_parents, 'not_all': scene_not_all, 'end': scene_end}
