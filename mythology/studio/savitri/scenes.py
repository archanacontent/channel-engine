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
_nk = _load('nkscenes', '/home/claude/nachiketa/scenes.py')
yama, buffalo, hermitage, noose = _mk.yama, _mk.buffalo, _mk.hermitage, _mk.noose
fire_pit, prince, gold_palace, tree, throne = _hh.fire_pit, _hn.prince, _ls.gold_palace, _pr.tree, _pr.throne
horse, boon_card = _nk.horse, _nk.boon_card

S = Story('/home/claude/savitri/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# devi palette (brand.yaml); sages was used for the previous video
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
DUSK = ('#2A0A14', '#6A1A2A', '#C8503E')
NIGHT = ('#12060C', '#2A0A14', '#5A1A2A')
WOOD = '#3E4A2A'


# ---------------- characters (reusable) ----------------
def closed_eyes(skin, xs=(-24, 24), hy=-700):
    """Paints closed eyes over a head drawn by asura() or prince()."""
    g = ''
    for ex in xs:
        g += f'<ellipse cx="{ex}" cy="{hy}" rx="14" ry="12" fill="{skin}"/><path d="M{ex-12} {hy+1} q12 8 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
    return g


SAV_SKIN = '#E6B88E'


def savitri(t, hermit=False, **kw):
    """Savitri: red saree as a princess; bark-brown saree after marriage (hermit=True). Feet at 0,0."""
    if hermit: return woman(t, SAV_SKIN, '#A8743A', '#C8202E', **kw)
    return woman(t, SAV_SKIN, '#C8202E', '#E2A93B', **kw)


def savitri_seated(t, hermit=True, glow=0.0):
    """Savitri sitting on the ground, lap in front at about (60,-60). Feet line at 0,0."""
    body = savitri(t, hermit, pose='stand', glow=glow)
    col = '#A8743A' if hermit else '#C8202E'
    return (f'<defs><clipPath id="sitclip"><rect x="-400" y="-1100" width="800" height="1020"/></clipPath></defs>'
            f'<g clip-path="url(#sitclip)"><g transform="translate(0 220)">{body}</g></g>'
            f'<path d="M-110 -90 Q-120 0 0 0 L200 0 Q230 -60 160 -110 Q40 -120 -110 -90Z" fill="{col}" stroke="{O}" stroke-width="5"/>')


def goddess_savitri(t, **kw):
    """Goddess Savitri: white saree, gold border, crown, halo."""
    return woman(t, '#F2D3B0', '#FAFAF6', '#E2A93B', crown=True, **kw)


def ashvapati(t, pose='stand', **kw): return asura(t, '#E6B88E', '#C8362E', pose, headwear='crown', seed=1, **kw)


def dyumatsena(t, pose='stand', **kw):
    """Blind exiled king of Shalva: white beard, bark cloth, eyes closed."""
    return asura(t, '#E0B088', BARK, pose, beard=True, headwear='crown', seed=4, **kw) + closed_eyes('#E0B088')


def shaibya(t, **kw): return woman(t, '#E0B088', '#7A5A3A', '#E2A93B', old=True, **kw)


def satyavan(t, pose='stand', asleep=False, **kw):
    g = prince(t, '#D9A877', pose=pose, bow=False, seed=5, **kw)
    return g + (closed_eyes('#D9A877', (-23, 23), -698) if asleep else '')


def axe(x, y, ang=0, s=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({s})"><rect x="-9" y="-260" width="18" height="270" rx="6" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
            f'<path d="M6 -260 Q80 -280 90 -210 Q60 -200 6 -200Z" fill="#B8C0C8" stroke="{O}" stroke-width="5"/></g>')


def satyavan_axe(t, swing=0.0, **kw):
    """Satyavan holding an axe in the right hand; swing 0..1 chops down."""
    a = -60 + 110 * swing
    return satyavan(t, **kw) + axe(104, -400, a)


def satyavan_lying(x, y, s, t, asleep=True):
    """Satyavan lying on his back: head at (x, y), body stretching to the right."""
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f}) rotate(-90) translate(0 700)">{satyavan(t, asleep=asleep)}</g>'


def narada(t, pose='stand', look=0, glow=0.0):
    """Narada Muni: white robe, orange turban, white beard, veena on the left shoulder."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    g += asura(t, '#F0C8A0', '#F4F1EA', pose, beard=True, headwear='turban', seed=8, look=look)
    g += (f'<g transform="rotate(-24 -120 -500)"><rect x="-132" y="-900" width="22" height="620" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
          f'<circle cx="-121" cy="-300" r="62" fill="#C98A3A" stroke="{O}" stroke-width="5"/><circle cx="-121" cy="-860" r="44" fill="#C98A3A" stroke="{O}" stroke-width="5"/>'
          f'<path d="M-118 -860 L-118 -300 M-126 -860 L-126 -300" stroke="#F3E7C9" stroke-width="2"/></g>')
    return g


def soul(x, y, k, t):
    """The thumb-sized person (angushtha-matra purusha), glowing."""
    if k <= 0: return ''
    b = 8 * math.sin(t * 4)
    return (f'<g opacity="{min(1,k):.2f}"><circle cx="{x:.0f}" cy="{y-40+b:.0f}" r="{70+8*math.sin(t*6):.0f}" fill="url(#halo)"/>'
            f'{put(x, y + b, 0.1 * k, prince(t, "#FFE9B0", pose="namaste", bow=False))}</g>')


def chariot(x, y, s, t, run=1.0):
    """Golden chariot with one horse, moving right. Wheels spin when run > 0."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    g += horse(260, -150, 0.9, t)
    g += f'<path d="M-20 -140 L220 -160" stroke="{O}" stroke-width="12"/>'
    g += f'<path d="M-200 -300 L40 -300 L60 -110 L-220 -110Z" fill="#F2C14E" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-210 -300 Q-80 -420 50 -300" fill="#C8202E" stroke="{O}" stroke-width="6"/>'
    a = (t * 300 * run) % 360
    g += f'<g transform="translate(-80 -80) rotate({a:.0f})"><circle r="90" fill="none" stroke="{O}" stroke-width="22"/><circle r="90" fill="none" stroke="#C98A3A" stroke-width="12"/>'
    g += ''.join(f'<line x1="0" y1="0" x2="{90*math.cos(i*math.pi/4):.0f}" y2="{90*math.sin(i*math.pi/4):.0f}" stroke="#7A4A26" stroke-width="8"/>' for i in range(8))
    g += f'<circle r="18" fill="#7A4A26" stroke="{O}" stroke-width="4"/></g>'
    return g + '</g>'


def putf(x, y, s, inner, flip=1):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s*flip:.3f},{s:.3f})">{inner}</g>'


def palace_bg(t, gid):
    s = [sky(*SKY, gid)]
    s.append(f'<path d="M0 1150 Q540 1110 1080 1150 V1920 H0Z" fill="{GROUND}"/>')
    s.append(gold_palace(540, 1170, 1.1, t))
    return ''.join(s)


def woods(t, gid, cols=DUSK, ground=WOOD):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1150 Q300 1080 600 1130 T1080 1100 V1920 H0Z" fill="{ground}"/>')
    for x, sc in ((80, 1.0), (980, 1.1), (300, 0.7), (790, 0.75)):
        s.append(tree(x, 1180, sc, t, '#3E6A3A'))
    return ''.join(s)


def south_path(t, gid, cols=DUSK):
    """A dark road leading south (to the left), lit by Yama's glow."""
    s = [sky(*cols, gid), stars(t, 31, 50, 700)]
    s.append(f'<path d="M0 1150 Q540 1110 1080 1160 V1920 H0Z" fill="{WOOD}"/>')
    s.append('<path d="M1080 1500 Q600 1380 0 1300 L0 1400 Q600 1500 1080 1700Z" fill="#6A4A3A" opacity=".8"/>')
    s.append(tree(950, 1180, 1.0, t, '#2E4A2A')); s.append(tree(160, 1160, 0.6, t, '#2E4A2A'))
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    s = [south_path(t, 'g_hk')]
    u = t / SC['hook']['end']
    yx = 620 - 160 * u
    s.append(putf(yx, 1700, 0.5, yama(t, 'stand', expr='calm', glow=0.5), -1))
    s.append(soul(yx - 120, 1300, 1, t))
    s.append(put(yx + 330, 1760, 0.48, savitri(t, hermit=True, walk=1.0, look=-6)))
    k = popscale(t, when('पीछे-पीछे'))
    if k > 0:
        for i in range(3):
            s.append(f'<path d="M{yx+230-i*60:.0f} 1560 l-30 -20 l0 40z" fill="{ACCENT}" stroke="{O}" stroke-width="4" opacity="{k*(0.5+0.5*math.sin(t*6-i)):.2f}"/>')
    over = tag('यमराज', 420, 360, popscale(t, when('यमराज')), 64)
    over += tag('सावित्री', 760, 520, popscale(t, when('पीछे-पीछे')), 60)
    return S.frame('hook', t, ''.join(s), over)


def scene_birth(t):
    tm, ta, t18, tp, tn = when('महाभारत'), when('अश्वपति'), when('अठारह वर्ष'), when('पुत्री'), when('सावित्री*।'.replace('*', ''), 'birth')
    tn = when('उसका नाम रखा गया')
    s = [palace_bg(t, 'g_bi')]
    s.append(fire_pit(540, 1560, t))
    s.append(f'<circle cx="540" cy="1480" r="{160+15*math.sin(t*5):.0f}" fill="url(#aglow)" opacity=".55"/>')
    s.append(put(280, 1800, 0.55, ashvapati(t, 'pray' if t < tp else 'raise', look=6)))
    if t > t18:
        # the years pass: smoke rises from the fire, a ring fills
        u = clamp((t - t18) / 3.0)
        s.append(f'<circle cx="840" cy="760" r="90" fill="none" stroke="#FFFFFF33" stroke-width="18"/>'
                 f'<circle cx="840" cy="760" r="90" fill="none" stroke="{ACCENT}" stroke-width="18" stroke-dasharray="{565*u:.0f} 600" transform="rotate(-90 840 760)"/>'
                 f'<text x="840" y="785" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="70" fill="#FFF">{int(18*u)}</text>')
    td = when('देवी सावित्री')
    if t > td - 0.2:
        d = ease(clamp((t - td + 0.2) / 1.4))
        s.append(put(780, 1100 + 650 * d, 0.5, goddess_savitri(t, pose='bless', glow=0.7)))
    if t > tp:
        k = popscale(t, tp)
        s.append(f'<circle cx="540" cy="1250" r="{140*k+10*math.sin(t*4):.0f}" fill="url(#halo)"/>')
        s.append(put(540, 1330, 0.16 * k, savitri(t)))
        s.append(sparkles(t, seed=5, n=14, area=(380, 700, 1050, 1400)))
    over = source_card('महाभारत, वन पर्व 3.277', popscale(t, tm) * (1 - clamp((t - ta + 0.3) / 0.3)), 420)
    over += tag('राजा अश्वपति', 540, 420, popscale(t, ta) * (1 - clamp((t - tn + 0.3) / 0.3)), 60)
    over += tag('सावित्री', 540, 420, popscale(t, tn), 72)
    return S.frame('birth', t, ''.join(s), over)


def scene_choose(t):
    ts, tc, tr = when('तेजस्वी'), when('अपना पति'), when('स्वर्ण रथ')
    if t < tr - 0.2:
        s = [palace_bg(t, 'g_ch')]
        s.append(put(540, 1790, 0.55, savitri(t, glow=0.7 + 0.15 * math.sin(t * 3))))
        # suitors step back from her radiance
        back = ease(clamp((t - ts) / 2.5))
        for i, (x, d) in enumerate(((240, -1), (850, 1))):
            s.append(f'<g opacity="{1-0.8*back:.2f}">{put(x + d * 160 * back, 1800, 0.42, prince(t, ["#C9976A", "#E6B88E"][i], pose="stand", bow=False, seed=i + 1, walk=1.0 if 0 < back < 1 else 0))}</g>')
        if t > tc - 0.2:
            s.append(put(230, 1800, 0.55, ashvapati(t, 'raise', look=6)))
    else:
        s = [woods(t, 'g_ch2', SKY, GROUND)]
        u = clamp((t - tr + 0.2) / (SC['choose']['end'] - tr))
        s.append(chariot(-200 + 900 * u, 1720, 0.85, t))
        s.append(put(-200 + 900 * u - 80 * 0.85, 1720 - 330 * 0.85, 0.3, savitri(t)))
        s.append(sparkles(t, seed=7, n=10, area=(100, 1000, 600, 1100)))
    over = tag('कोई साहस नहीं करता', 540, 380, popscale(t, ts) * (1 - clamp((t - tc + 0.3) / 0.3)), 56)
    over += tag('स्वयं चुनो', 540, 380, popscale(t, tc) * (1 - clamp((t - tr + 0.3) / 0.3)), 66)
    over += tag('आश्रम और वन', 540, 380, popscale(t, tr), 62)
    return S.frame('choose', t, ''.join(s), over)


def scene_satyavan(t):
    tsy, tsh, tan, tsh2, tvan = when('सत्यवान', 'satyavan'), when('शाल्व देश'), when('अंधे'), when('शत्रु'), when('वन', 'satyavan')
    tvan = when('अब वे')
    s = [hermitage(t, 'g_sy', DUSK, WOOD)]
    w = ease(clamp((t - tsy) / 1.8))
    s.append(put(1150 - 330 * w, 1800, 0.5, satyavan(t, walk=1.0 if 0 < w < 1 else 0, look=-6)))
    s.append(put(260, 1800, 0.52, dyumatsena(t)))
    if t > tvan - 0.3:
        s.append(put(470, 1800, 0.46, shaibya(t, pose='namaste', look=6)))
    if t > tsh2:
        # the crown falls away from the king
        u = clamp((t - tsh2) / 1.2)
        s.append(f'<g transform="translate({260+260*u:.0f} {1360+300*u*u:.0f}) rotate({200*u:.0f})" opacity="{1-u*0.7:.2f}"><path d="M-40 0 L-44 -60 L-20 -40 L0 -80 L20 -40 L44 -60 L40 0Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/></g>')
    over = tag('सत्यवान', 540, 380, popscale(t, tsy) * (1 - clamp((t - tsh + 0.3) / 0.3)), 66)
    over += tag('राजा द्युमत्सेन', 540, 380, popscale(t, tsh) * (1 - clamp((t - tan + 0.3) / 0.3)), 60)
    over += tag('दृष्टि गई, राज्य गया', 540, 380, popscale(t, tan) * (1 - clamp((t - tvan + 0.3) / 0.3)), 56)
    over += tag('वनवास', 540, 380, popscale(t, tvan), 66)
    return S.frame('satyavan', t, ''.join(s), over)


def scene_narada(t):
    a = SC['narada']['start']
    tg, td, t1 = when('गुणवान'), when('एक ही दोष'), when('एक वर्ष')
    s = [palace_bg(t, 'g_na')]
    d = ease(clamp((t - a) / 1.4))
    s.append(put(760, 900 + 900 * d, 0.55, narada(t, 'raise' if t > tg else 'stand', look=-6, glow=0.5 * (1 - d) + 0.2)))
    if d < 1: s.append(sparkles(t, seed=12, n=10, area=(600, 950, 700 + 800 * d, 1300)))
    s.append(put(260, 1800, 0.5, ashvapati(t, look=6)))
    s.append(put(470, 1790, 0.44, savitri(t, look=8, mouth='sad' if t > t1 else 'smile')))
    if t > t1:
        u = clamp((t - t1) / 2.4)
        s.append(f'<circle cx="540" cy="800" r="120" fill="#1A0A10" stroke="#FFF" stroke-width="6" opacity=".9"/>'
                 f'<circle cx="540" cy="800" r="120" fill="none" stroke="#D9363E" stroke-width="20" stroke-dasharray="{754*u:.0f} 800" transform="rotate(-90 540 800)"/>'
                 f'<text x="540" y="790" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#FFF">1</text>'
                 f'<text x="540" y="850" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#FFE7B0">वर्ष</text>')
    over = tag('नारद मुनि', 540, 380, popscale(t, a + 0.3) * (1 - clamp((t - tg + 0.3) / 0.3)), 66)
    over += tag('गुणवान', 540, 380, popscale(t, tg) * (1 - clamp((t - td + 0.3) / 0.3)), 66)
    over += tag('एक वर्ष बाद मृत्यु', 540, 380, popscale(t, t1 - 0.2), 60, '#FFB0A0')
    return S.frame('narada', t, ''.join(s), over)


def scene_firm(t):
    tdu, tl, te, tdr = when('कोई दूसरा'), when('लंबी'), when('एक बार'), when('दृढ़ता')
    s = [palace_bg(t, 'g_fm')]
    s.append(put(250, 1800, 0.52, ashvapati(t, 'raise' if t < tl else 'stand', look=6)))
    firm = ease(clamp((t - te + 0.2) / 0.8))
    s.append(f'<circle cx="560" cy="1450" r="{240*firm+20*math.sin(t*4):.0f}" fill="url(#halo)" opacity="{0.7*firm:.2f}"/>')
    s.append(put(560, 1800, 0.5, savitri(t, pose='namaste' if t > te else 'stand', look=-6)))
    if t > tdr - 0.3:
        s.append(put(860, 1800, 0.5, narada(t, 'raise', look=-6)))
    if t > when('विवाह', 'firm'):
        s.append(fire_pit(540, 1300, t))
        s.append(sparkles(t, seed=14, n=16, area=(150, 950, 700, 1300)))
    over = tag('दूसरा पति चुनो', 540, 380, popscale(t, tdu) * (1 - clamp((t - te + 0.3) / 0.3)), 60)
    over += tag('एक बार चुन लिया', 540, 380, popscale(t, te) * (1 - clamp((t - tdr + 0.3) / 0.3)), 62)
    over += tag('विवाह', 540, 380, popscale(t, when('विवाह', 'firm')), 70)
    over += source_card('महाभारत 3.278', popscale(t, te + 0.6), 580) if te < t < tdr else ''
    return S.frame('firm', t, ''.join(s), over)


def scene_hermit(t):
    tg, tv, tse, tdr = when('गहने'), when('वल्कल'), when('सेवा'), when('दिन-रात', 'hermit')
    s = [hermitage(t, 'g_hm', DUSK, WOOD)]
    if t > tdr - 0.2:
        u = ((t - tdr) * 0.6) % 1
        s.append(moon(100 + 880 * u, 520 - 200 * math.sin(u * math.pi), 50))
        s.append(f'<rect width="1080" height="1920" fill="#0A0410" opacity="{0.35*ease(clamp((t-tdr)/0.6)):.2f}"/>')
    hermit = t > tv
    if not hermit and t > tg:
        u = clamp((t - tg) / 1.2)
        for i in range(6):
            s.append(f'<circle cx="{540+(i-2.5)*60*u:.0f}" cy="{1400-260*u-20*i:.0f}" r="16" fill="#F2C14E" stroke="{O}" stroke-width="4" opacity="{1-u:.2f}"/>')
    if hermit and t < tv + 0.6: s.append(f'<circle cx="540" cy="1450" r="{260*(1-(t-tv)/0.6):.0f}" fill="url(#halo)"/>')
    serve = t > tse - 0.2
    s.append(put(540 if not serve else 600, 1800, 0.5, savitri(t, hermit=hermit, pose='serve' if serve else 'stand', look=-6 if serve else 0)))
    if serve:
        s.append(put(220, 1800, 0.5, dyumatsena(t)))
        s.append(put(390, 1800, 0.44, shaibya(t, pose='bless', look=6)))
        s.append(put(870, 1800, 0.48, satyavan(t, look=-6)))
    over = tag('वल्कल वस्त्र', 540, 380, popscale(t, tv) * (1 - clamp((t - tse + 0.3) / 0.3)), 62)
    over += tag('सेवा', 540, 380, popscale(t, tse) * (1 - clamp((t - tdr + 0.3) / 0.3)), 66)
    over += tag('नारद की बात', 540, 380, popscale(t, tdr), 62)
    return S.frame('hermit', t, ''.join(s), over)


def scene_fast(t):
    a, b = SC['fast']['start'], SC['fast']['end']
    t3, tk = when('तीन रात'), when('खड़ी')
    s = [sky(*NIGHT, 'g_fs'), stars(t, 9, 90, 1000)]
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{WOOD}"/>')
    u = clamp((t - t3) / max(1.0, b - t3 - 0.4))
    night = min(2, int(u * 3)); f = (u * 3) % 1 if u < 1 else 1
    if t > t3: s.append(moon(120 + 840 * f, 560 - 180 * math.sin(f * math.pi), 52))
    s.append(diya(540, 1560, 1.6, t, seed=3))
    s.append(put(540, 1800, 0.52, savitri(t, hermit=True, pose='namaste', glow=0.3 + 0.1 * math.sin(t * 2))))
    s.append(boon_card(4 if t < t3 else 3 - night, 540, 900, popscale(t, a + 0.2), '#FFE7B0'))
    over = tag('चार दिन बचे', 540, 380, popscale(t, a + 0.2) * (1 - clamp((t - t3 + 0.3) / 0.3)), 62)
    over += tag('तीन रात का व्रत', 540, 380, popscale(t, t3) * (1 - clamp((t - tk + 0.3) / 0.3)), 60)
    over += tag('दिन-रात खड़ी', 540, 380, popscale(t, tk), 62)
    return S.frame('fast', t, ''.join(s), over)


def scene_forest(t):
    tax, tsa, thd, tgd = when('कुल्हाड़ी'), when('साथ', 'forest'), when('सिर में दर्द'), when('गोद')
    s = [woods(t, 'g_fr')]
    if t < tgd - 0.3:
        walk_in = ease(clamp((t - tax) / 1.6))
        chop = t > tsa + 0.6 and t < thd
        sw = (math.sin(t * 7) * 0.5 + 0.5) if chop else 0.0
        sway = 6 * math.sin(t * 3) if t > thd else 0
        sx = 1150 - 400 * walk_in
        s.append(f'<g transform="rotate({sway:.1f} {sx:.0f} 1800)">{put(sx, 1800, 0.5, satyavan_axe(t, swing=sw, walk=1.0 if 0 < walk_in < 1 else 0, look=-6))}</g>')
        if t > thd:
            s.append(f'<g opacity="{0.6+0.4*math.sin(t*8):.2f}"><path d="M{sx-60:.0f} 1360 l-30 -30 M{sx:.0f} 1340 l0 -40 M{sx+60:.0f} 1360 l30 -30" stroke="#FFB0A0" stroke-width="10" stroke-linecap="round"/></g>')
        if chop:
            for i in range(4):
                u = ((t * 1.5) + i / 4) % 1
                s.append(f'<rect x="{sx-260+60*i:.0f}" y="{1640-200*u+300*u*u:.0f}" width="26" height="12" fill="#C99A6A" stroke="{O}" stroke-width="3" opacity="{1-u:.2f}"/>')
        s.append(put(330, 1800, 0.48, savitri(t, hermit=True, look=6, walk=1.0 if t < tsa + 0.6 else 0)))
    else:
        s.append(put(420, 1560, 0.5, savitri_seated(t, glow=0.2)))
        s.append(satyavan_lying(500, 1505, 0.42, t))
        s.append(axe(900, 1540, 80, 0.5))
    over = tag('लकड़ी काटने', 540, 380, popscale(t, tax) * (1 - clamp((t - thd + 0.3) / 0.3)), 62)
    over += tag('सिर में दर्द', 540, 380, popscale(t, thd) * (1 - clamp((t - tgd + 0.3) / 0.3)), 62)
    over += tag('सावित्री की गोद', 540, 380, popscale(t, tgd), 62)
    return S.frame('forest', t, ''.join(s), over)


def scene_yama(t):
    a = SC['yama']['start']
    tl, ts, ty, tan, td = when('लाल वस्त्र'), when('साँवला'), when('वे थे'), when('अँगूठे भर'), when('दक्षिण दिशा')
    s = [woods(t, 'g_ym', NIGHT)]
    s.append(f'<rect width="1080" height="1920" fill="#8E1B2A" opacity="{0.12+0.05*math.sin(t*3):.2f}"/>')
    k = ease(clamp((t - tl + 0.2) / 1.0))
    walk = ease(clamp((t - td) / 2.5))
    yx = 820 - 900 * walk
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{buffalo(t, yx + 120, 1720, 0.4, flip=-1)}{put(yx, 1800, 0.56, yama(t, "raise" if tan - 0.3 < t < td else "stand", expr="calm", glow=0.6))}</g>')
    s.append(put(240, 1560, 0.5, savitri_seated(t, glow=0.2)))
    s.append(satyavan_lying(320, 1505, 0.42, t))
    hx, hy = yx + 210 * 0.56, 1800 - 770 * 0.56
    if t > tan - 0.3:
        u = ease(clamp((t - tan) / 1.6))
        if t < td: s.append(noose(hx, hy, 360, 1500, t, min(1, (t - tan + 0.3) / 0.5)))
        sx, sy = 360 + (hx - 360) * u, 1490 + (hy + 40 - 1490) * u
        if t > td: sx, sy = hx - 40, hy + 60
        s.append(soul(sx, sy, popscale(t, tan), t))
    if t > ts:
        s.append(f'<circle cx="{yx-12:.0f}" cy="{1800-700*0.56:.0f}" r="{18+4*math.sin(t*6):.0f}" fill="url(#cursglow)"/><circle cx="{yx+14:.0f}" cy="{1800-700*0.56:.0f}" r="{18+4*math.sin(t*6):.0f}" fill="url(#cursglow)"/>')
    if t > td:
        s.append(f'<g opacity="{popscale(t, td):.2f}"><path d="M700 900 L420 900 L420 860 L330 930 L420 1000 L420 960 L700 960Z" fill="{ACCENT}" stroke="{O}" stroke-width="6"/></g>')
    over = tag('तेजस्वी पुरुष', 540, 380, popscale(t, tl) * (1 - clamp((t - ty + 0.3) / 0.3)), 62)
    over += tag('यमराज', 540, 380, popscale(t, ty) * (1 - clamp((t - tan + 0.3) / 0.3)), 76)
    over += tag('अँगूठे भर का पुरुष', 540, 380, popscale(t, tan) * (1 - clamp((t - td + 0.3) / 0.3)), 58)
    over += tag('दक्षिण दिशा', 540, 380, popscale(t, td), 64)
    over += source_card('महाभारत, वन पर्व 3.281', popscale(t, ty + 0.4), 580) if ty < t < tan else ''
    return S.frame('yama', t, ''.join(s), over)


def scene_follow(t):
    a, b = SC['follow']['start'], SC['follow']['end']
    tl, tj, tb = when('लौट जाओ'), when('जहाँ मेरे'), when('भाग 2')
    s = [south_path(t, 'g_fl', NIGHT)]
    u = (t - a) / (b - a)
    stop = tl - 0.2 < t < tj + 1.5
    yx = 520 - 120 * u
    s.append(putf(yx, 1720, 0.5, yama(t, 'raise' if stop else 'stand', expr='calm', glow=0.5), 1 if stop else -1))
    s.append(soul(yx - 100, 1330, 1, t))
    s.append(put(yx + 330, 1770, 0.48, savitri(t, hermit=True, walk=0 if stop else 1.0, pose='namaste' if t > tj else 'stand', look=-6)))
    if t > tj:
        firm = ease(clamp((t - tj) / 0.8))
        s.append(f'<circle cx="{yx+330:.0f}" cy="1500" r="{200*firm:.0f}" fill="url(#halo)" opacity="{0.6*firm:.2f}"/>')
    over = tag('लौट जाओ', 540, 380, popscale(t, tl) * (1 - clamp((t - tj + 0.3) / 0.3)), 66)
    over += tag('जहाँ पति, वहीं मैं', 540, 380, popscale(t, tj) * (1 - clamp((t - tb + 0.3) / 0.3)), 62)
    over += tag('भाग 2: आज शाम', 540, 380, popscale(t, tb), 72, '#FFD54A')
    return S.frame('follow', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'birth': scene_birth, 'choose': scene_choose, 'satyavan': scene_satyavan,
          'narada': scene_narada, 'firm': scene_firm, 'hermit': scene_hermit, 'fast': scene_fast,
          'forest': scene_forest, 'yama': scene_yama, 'follow': scene_follow}
