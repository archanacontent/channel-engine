import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya, _f, moon


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_kh = _load('khscenes', '/home/claude/khandoba/scenes.py')
_tr = _load('trscenes', '/home/claude/tripura/scenes.py')
_bh = _load('bhscenes', '/home/claude/bhishma/scenes.py')
_am = _load('amscenes', '/home/claude/amavasya/scenes.py')
white_horse, sun_wheel, no_icon, lota = _kh.white_horse, _tr.sun_wheel, _bh.no_icon, _am.lota

S = Story('/home/claude/kharmas/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# hanuman palette (brand.yaml): the closest warm sun palette, since surya was used for the last video
SKY = ('#4A1A0A', '#C8501E', '#F7A04A')
GROUND, ACCENT = '#7A3A1A', '#FFE7B0'
DIM = ('#2A1410', '#6A3A2A', '#A86A4A')
NIGHT = ('#0E0820', '#1E1A48', '#3A2E6A')
GURU_YEL = '#F2C230'


# ---------------- characters (reusable) ----------------
def surya(t, pose='raise', look=0, glow=1.0):
    """Surya Dev: golden skin, saffron dhoti, crown, a rayed sun disc behind the head. Feet at 0,0."""
    hy = -700
    rays = ''.join(f'<path d="M0 {hy} L{230*math.cos(a+t*0.6):.0f} {hy+230*math.sin(a+t*0.6):.0f} L{230*math.cos(a+0.12+t*0.6):.0f} {hy+230*math.sin(a+0.12+t*0.6):.0f}Z" fill="#FFD27A" opacity="{0.8*glow:.2f}"/>'
                   for a in [i * math.pi / 8 for i in range(16)])
    g = f'<ellipse cx="0" cy="{hy}" rx="{260*glow:.0f}" ry="{260*glow:.0f}" fill="url(#sunglow)"/>' + rays
    g += f'<circle cx="0" cy="{hy}" r="150" fill="#FFB840" stroke="{O}" stroke-width="5" opacity="{0.4+0.6*glow:.2f}"/>'
    return g + asura(t, '#F2B880', '#E8702A', pose, headwear='crown', seed=21, look=look)


def brihaspati(t, pose='stand', look=0, glow=1.0):
    """Devguru Brihaspati: yellow robe, white beard, crown, yellow halo. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-640" rx="{240*glow+40:.0f}" ry="{300*glow+40:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + asura(t, '#F0C49A', GURU_YEL, pose, beard=True, headwear='crown', seed=22, look=look)


def donkey(t, run=0.0, flip=1, drink=0.0):
    """Grey donkey, side view facing right (flip=-1 faces left). Feet at 0,0; about 380 long. drink lowers the head."""
    b = 6 * abs(math.sin(t * 7)) * run
    lg = 18 * math.sin(t * 7) * run
    c, c2 = '#9A928A', '#7A726A'
    g = f'<g transform="scale({flip} 1)"><g transform="translate(0 {-b:.1f})">'
    g += f'<path d="M-170 -230 q-40 30 -30 110" fill="none" stroke="{O}" stroke-width="14" stroke-linecap="round"/><circle cx="-200" cy="-116" r="16" fill="#3A322A"/>'
    for x, d, col in ((-120, lg, c2), (-80, -lg, c), (100, -lg, c2), (140, lg, c)):
        g += f'<path d="M{x} -180 L{x+d:.0f} -8" stroke="{O}" stroke-width="30" stroke-linecap="round"/><path d="M{x} -180 L{x+d:.0f} -8" stroke="{col}" stroke-width="20" stroke-linecap="round"/>'
        g += f'<rect x="{x+d-15:.0f}" y="-16" width="30" height="18" rx="5" fill="#3A322A"/>'
    g += f'<ellipse cx="0" cy="-230" rx="200" ry="85" fill="{c}" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="0" cy="-190" rx="150" ry="36" fill="#C8C2BA" opacity=".7"/>'
    hd = 110 * drink
    g += f'<g transform="rotate({40*drink:.1f} 150 -260)">'
    g += f'<path d="M140 -270 L210 -400 L270 -380 L300 -330 L250 -300 L200 -230Z" fill="{c}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M150 -280 Q190 -360 214 -400" fill="none" stroke="#3A322A" stroke-width="12"/>'
    g += f'<ellipse cx="282" cy="-338" rx="26" ry="20" fill="#D8D2CA" stroke="{O}" stroke-width="4"/>'
    g += f'<circle cx="246" cy="-376" r="7" fill="{O}"/>'
    w = 6 * math.sin(t * 3)
    g += f'<path d="M222 -396 L{200+w:.0f} -520 L246 -404Z" fill="{c}" stroke="{O}" stroke-width="5"/><path d="M236 -398 L{252-w:.0f} -516 L258 -400Z" fill="{c}" stroke="{O}" stroke-width="5"/>'
    g += '</g>'
    return g + '</g></g>'


def wheel(x, y, r, t, spin=1.0):
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({t*120*spin:.1f})"><circle r="{r}" fill="none" stroke="{O}" stroke-width="{r*0.22:.0f}"/><circle r="{r}" fill="none" stroke="#E2A93B" stroke-width="{r*0.14:.0f}"/>'
    for i in range(8):
        a = i * math.pi / 4
        g += f'<line x1="0" y1="0" x2="{r*math.cos(a):.0f}" y2="{r*math.sin(a):.0f}" stroke="#B8862B" stroke-width="8"/>'
    return g + f'<circle r="{r*0.18:.0f}" fill="#E2A93B" stroke="{O}" stroke-width="4"/></g>'


def chariot(t, team='horse', run=1.0, n=7, glow=1.0, horses_off=0.0):
    """Surya's chariot facing right with its team. Origin is the wheel's ground point; team runs to the right.
    team: 'horse' (seven white horses) or 'donkey' (two donkeys). horses_off: 0..1 fades the horse team away."""
    g = ''
    if team == 'horse':
        for i in reversed(range(n)):
            row, col = i % 2, i // 2
            hx = 260 + col * 120 + row * 50; hy = -30 - row * 40 - (i % 3) * 6
            g += f'<g opacity="{1-horses_off:.2f}">' + put(hx, hy, 0.42, white_horse(t + i * 0.37, run)) + '</g>'
    else:
        for i in reversed(range(2)):
            g += put(270 + i * 110, -10 - i * 40, 0.62, donkey(t + i * 0.5, run))
    g += f'<path d="M180 -150 L330 -150" stroke="{O}" stroke-width="16"/><path d="M180 -150 L330 -150" stroke="#B8862B" stroke-width="9"/>'
    g += f'<g opacity="1">' + put(-30, -230, 0.7, surya(t, 'raise', look=4, glow=glow)) + '</g>'
    g += f'<path d="M-220 -300 L200 -300 L180 -130 L-200 -130Z" fill="#E2A93B" stroke="{O}" stroke-width="7"/>'
    g += f'<path d="M-200 -260 L190 -260" stroke="#C8202E" stroke-width="12"/>'
    g += wheel(-60, -110, 110, t, run)
    return g


def rashi_wheel(t, cx, cy, r, sun_a=None, hl=(), k=1.0):
    """Zodiac ring: 12 sectors. hl: sector indices (0 = Mesha, 8 = Dhanu, 11 = Meena) lit yellow. sun_a: sun angle in degrees."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}" transform="translate({cx},{cy})">'
    for i in range(12):
        a0, a1 = math.radians(i * 30 - 90), math.radians(i * 30 - 60)
        col = '#FFD54A' if i in hl else '#3C2668'
        g += (f'<path d="M0 0 L{r*math.cos(a0):.0f} {r*math.sin(a0):.0f} A{r} {r} 0 0 1 {r*math.cos(a1):.0f} {r*math.sin(a1):.0f}Z" '
              f'fill="{col}" stroke="#FFE7B0" stroke-width="5" opacity=".92"/>')
    g += f'<circle r="{r*0.38:.0f}" fill="#2B1055" stroke="#FFE7B0" stroke-width="5"/>'
    # Dhanu bow and Meena fish icons
    def at(i, rr): a = math.radians(i * 30 - 75); return rr * math.cos(a), rr * math.sin(a)
    bx, by = at(8, r * 0.7)
    g += (f'<g transform="translate({bx:.0f},{by:.0f}) rotate(-30)"><path d="M-20 -60 Q40 0 -20 60" fill="none" stroke="#7A3A1A" stroke-width="10"/>'
          f'<line x1="-20" y1="-60" x2="-20" y2="60" stroke="{O}" stroke-width="4"/><line x1="-34" y1="0" x2="34" y2="0" stroke="{O}" stroke-width="5"/></g>')
    fx, fy = at(11, r * 0.7)
    g += (f'<g transform="translate({fx:.0f},{fy:.0f})"><path d="M-40 0 Q0 -30 30 0 Q0 30 -40 0Z" fill="#6FA8D8" stroke="{O}" stroke-width="4"/>'
          f'<path d="M30 0 l20 -18 l0 36z" fill="#6FA8D8" stroke="{O}" stroke-width="4"/></g>')
    if sun_a is not None:
        a = math.radians(sun_a - 90)
        g += sun_wheel(r * 0.7 * math.cos(a), r * 0.7 * math.sin(a), 44, t)
    return g + '</g>'


def mandap(x, y, s, t):
    """Wedding mandap with a bride and groom. Feet at x,y."""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for px in (-330, 330):
        g += f'<rect x="{px-16}" y="-820" width="32" height="820" fill="#C8202E" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-380 -820 Q0 -980 380 -820Z" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
    g += ''.join(f'<circle cx="{-320+i*64}" cy="{-800+14*math.sin(t*2+i)}" r="12" fill="#F7901E"/>' for i in range(11))
    g += put(-130, 0, 0.82, asura(t, '#E6B88E', '#F4F1EA', 'pray', headwear='turban', seed=31, look=4))
    g += put(130, 0, 0.8, woman(t, '#E6B88E', '#C8202E', '#E2A93B', pose='namaste', look=-4))
    return g + '</g>'


def house(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-90" y="-120" width="180" height="120" fill="#E8D2A8" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-120 -116 L0 -220 L120 -116Z" fill="#C8502E" stroke="{O}" stroke-width="6"/><rect x="-28" y="-70" width="56" height="70" fill="#6A3A1A" stroke="{O}" stroke-width="4"/></g>')


def icon_card(x, y, k, inner, crossed=0.0):
    """Round card with an icon; crossed 0..1 draws a red slash."""
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="120" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>{inner}'
    if crossed > 0:
        g += f'<line x1="-80" y1="-80" x2="{-80+160*crossed:.0f}" y2="{-80+160*crossed:.0f}" stroke="#D0202E" stroke-width="20" stroke-linecap="round"/>'
    return g + '</g>'


def sky_road(t, gid, cols=SKY, speed=1.0, dim=0.0):
    s = [sky(*cols, gid)]
    for i in range(7):
        x = (i * 210 - t * 160 * speed) % 1400 - 160
        s.append(cloud(x, 380 + 130 * (i % 3), 0.9 + 0.2 * (i % 2), '#FFE8C8', 0.55))
    s.append(f'<path d="M0 1320 Q540 1270 1080 1320 V1920 H0Z" fill="#E8A060" opacity=".5"/>')
    for i in range(9):
        x = (i * 150 - t * 420 * speed) % 1350 - 135
        s.append(cloud(x, 1360 + 30 * (i % 2), 1.2, '#FFF2DA', 0.8))
    if dim > 0: s.append(f'<rect width="1080" height="1920" fill="#1A0E20" opacity="{0.35*dim:.2f}"/>')
    return ''.join(s)


def pond_bg(t, gid):
    s = [sky(*SKY, gid)]
    s.append('<path d="M0 1100 Q300 1040 600 1080 T1080 1060 V1920 H0Z" fill="#6B8F3A"/>')
    s.append('<ellipse cx="300" cy="1420" rx="300" ry="90" fill="#3E7FA8" stroke="#2B4A6A" stroke-width="6"/>')
    for r in range(3):
        rr = (t * 40 + r * 60) % 180
        s.append(f'<ellipse cx="300" cy="1420" rx="{rr+40:.0f}" ry="{(rr+40)*0.3:.0f}" fill="none" stroke="#BFE0F0" stroke-width="4" opacity="{1-rr/180:.2f}"/>')
    for x in (60, 520):
        s.append(f'<path d="M{x} 1400 q10 -80 0 -140 M{x+20} 1400 q14 -70 20 -120" stroke="#3E6B2A" stroke-width="8" fill="none"/>')
    return ''.join(s)


def sweat(x, y, t, k):
    if k <= 0: return ''
    g = ''
    for i in range(3):
        u = ((t * 1.2 + i / 3) % 1)
        g += f'<path d="M{x+i*26} {y+60*u:.0f} q-10 18 0 24 q10 -6 0 -24Z" fill="#9AD8F0" opacity="{k*(1-u):.2f}"/>'
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    td = when('धनु संक्रांति', 'hook')
    s = [sky(*SKY, 'g_hk')]
    s.append(sun_wheel(540 + 200 * math.cos(t * 0.4), 520 - 60 * math.sin(t * 0.4), 90, t))
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#7A3A1A"/>')
    s.append(mandap(540, 1820, 0.95, t))
    k = clamp((t - a - 1.4) / 0.6)
    over = tag('खरमास में शादी क्यों नहीं?', 540, 300, popscale(t, a + 0.3), 60, '#FFD54A')
    over += icon_card(860, 760, popscale(t, a + 1.4), put(0, 70, 0.17, mandap(0, 0, 1, t)), k)
    over += tag('धनु संक्रांति', 540, 450, popscale(t, td), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    ts, td, tm, tk = when('सूर्य देव', 'today'), when('धनु संक्रांति', 'today'), when('मकर संक्रांति', 'today'), when('खरमास', 'today')
    s = [sky(*SKY, 'g_td'), stars(t, 2, 40, 800)]
    u = ease(clamp((t - ts) / max(0.5, td - ts)))
    s.append(rashi_wheel(t, 540, 1080, 420, sun_a=210 + 30 * u + 15, hl=(8,) if t > td - 0.2 else ()))
    over = tag('16 दिसंबर, सुबह 10:29', 540, 300, popscale(t, a + 0.4) * (1 - clamp((t - tm + 0.3) / 0.3)), 56, '#FFD54A')
    over += source_card('द्रिक पंचांग, नई दिल्ली', clamp((t - a - 1.0) / 0.4) * (1 - clamp((t - td) / 0.3)), 470)
    over += tag('धनु राशि में सूर्य', 540, 450, popscale(t, td), 52) if t < tm - 0.3 else ''
    over += tag('16 दिसंबर से 14 जनवरी', 540, 300, popscale(t, tm), 54, '#FFD54A')
    over += tag('खरमास', 540, 450, popscale(t, tk), 72, '#FFD54A')
    return S.frame('today', t, ''.join(s), over)


def scene_guru(t):
    a, b = SC['guru']['start'], SC['guru']['end']
    tdh, tb, tv = when('धनु', 'guru'), when('देवगुरु बृहस्पति'), when('विवाह', 'guru')
    s = [sky(*SKY, 'g_gr'), '<rect x="0" y="1400" width="1080" height="520" fill="#7A3A1A"/>']
    gl = 0.7 + 0.3 * math.sin(t * 3)
    s.append(put(540, 1820, 0.95, brihaspati(t, 'raise' if t > tv else 'stand', glow=gl)))
    over = tag('मान्यता', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tb + 0.3) / 0.3)), 54)
    bob = 14 * math.sin(t * 2.5)
    over += icon_card(200, 620 + bob, popscale(t, tdh) * (1 - clamp((t - tv + 0.3) / 0.3)),
                      f'<path d="M-30 -70 Q50 0 -30 70" fill="none" stroke="#7A3A1A" stroke-width="12"/><line x1="-30" y1="-70" x2="-30" y2="70" stroke="{O}" stroke-width="5"/><line x1="-50" y1="0" x2="50" y2="0" stroke="{O}" stroke-width="6"/>')
    over += icon_card(880, 620 - bob, popscale(t, tdh + 0.6) * (1 - clamp((t - tv + 0.3) / 0.3)),
                      f'<path d="M-60 0 Q0 -40 40 0 Q0 40 -60 0Z" fill="#6FA8D8" stroke="{O}" stroke-width="5"/><path d="M40 0 l26 -24 l0 48z" fill="#6FA8D8" stroke="{O}" stroke-width="5"/>')
    over += tag('धनु और मीन के स्वामी', 540, 300, popscale(t, tb), 52, '#FFD54A') if t < tv - 0.3 else ''
    over += tag('देवगुरु बृहस्पति', 540, 450, popscale(t, tb), 56) if t < tv - 0.3 else ''
    over += tag('विवाह के कारक', 540, 300, popscale(t, tv), 60, '#FFD54A')
    if t > tv:
        for i in range(10):
            u = ((t - tv) * 0.35 + i / 10) % 1
            over += f'<circle cx="{120+i*92+20*math.sin(t+i):.0f}" cy="{1200-700*u:.0f}" r="12" fill="#F7901E" opacity="{1-u:.2f}"/>'
    return S.frame('guru', t, ''.join(s), over)


def scene_weak(t):
    a, b = SC['weak']['start'], SC['weak']['end']
    tp, tv, tg, tm = when('शुभ प्रभाव'), when('विवाह', 'weak'), when('गृह प्रवेश'), when('मुंडन')
    s = [sky(*SKY, 'g_wk'), '<rect x="0" y="1400" width="1080" height="520" fill="#7A3A1A"/>']
    dim = clamp((t - tp) / 1.2)
    sx = 1000 - 360 * ease(clamp((t - a) / 2.5))
    s.append(sun_wheel(sx, 520, 110, t))
    if t < tv - 0.2:
        s.append(put(420, 1820, 0.9, brihaspati(t, 'stand', look=6, glow=1 - 0.85 * dim)))
        s.append(f'<rect width="1080" height="1920" fill="#1A0E20" opacity="{0.25*dim:.2f}"/>')
    else:
        s.append(f'<rect width="1080" height="1920" fill="#1A0E20" opacity=".25"/>')
    over = tag('मान्यता', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tp + 0.3) / 0.3)), 54)
    over += tag('गुरु का शुभ प्रभाव कम', 540, 300, popscale(t, tp) * (1 - clamp((t - tv + 0.3) / 0.3)), 56, '#FFD54A')
    if t > tv - 0.2:
        over += tag('इस महीने टाले जाते हैं', 540, 300, popscale(t, tv - 0.2), 54, '#FFD54A')
        over += icon_card(220, 900, popscale(t, tv), put(0, 70, 0.17, mandap(0, 0, 1, t)), clamp((t - tv - 0.5) / 0.4))
        over += icon_card(540, 1180, popscale(t, tg), house(0, 60, 0.75), clamp((t - tg - 0.5) / 0.4))
        over += icon_card(860, 900, popscale(t, tm), f'<circle cx="0" cy="0" r="56" fill="#E6B88E" stroke="{O}" stroke-width="5"/><path d="M-56 -10 Q0 -80 56 -10" fill="#2E211B"/>' +
                          f'<path d="M-40 -60 q20 -20 40 0" fill="none" stroke="#2E211B" stroke-width="8"/>', clamp((t - tm - 0.5) / 0.4))
    return S.frame('weak', t, ''.join(s), over)


def scene_chariot(t):
    a, b = SC['chariot']['start'], SC['chariot']['end']
    th, tr = when('सात घोड़े'), when('रुकता')
    s = [sky_road(t, 'g_ch')]
    s.append(put(300, 1560, 0.82, chariot(t, 'horse', 1.0)))
    over = tag('लोक कथा', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - th + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('सूर्य देव के सात घोड़े', 540, 300, popscale(t, th) * (1 - clamp((t - tr + 0.3) / 0.3)), 56, '#FFD54A')
    over += tag('रथ कभी नहीं रुकता', 540, 300, popscale(t, tr), 56, '#FFD54A')
    return S.frame('chariot', t, ''.join(s), over)


def scene_tired(t):
    a, b = SC['tired']['start'], SC['tired']['end']
    tt, tp, td = when('थक'), when('प्यास'), when('दिन और रात')
    slow = 1 - 0.6 * clamp((t - tt) / 1.0)
    s = [sky_road(t, 'g_tr', speed=slow)]
    s.append(put(300, 1560, 0.82, chariot(t, 'horse', slow)))
    s.append(sweat(700, 1300, t, clamp((t - tt) / 0.5)))
    over = tag('घोड़े थक गए', 540, 300, popscale(t, tt) * (1 - clamp((t - tp + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('प्यास', 540, 300, popscale(t, tp) * (1 - clamp((t - td + 0.3) / 0.3)), 66, '#9AD8F0')
    if t > td - 0.3:
        k = popscale(t, td)
        ang = (t - td) * 90
        over += (f'<g transform="translate(540 640) scale({k:.2f})"><circle r="150" fill="#2B1055" stroke="#FFE7B0" stroke-width="6"/>'
                 f'<g transform="rotate({ang:.0f})">{sun_wheel(0, -80, 36, t)}<g transform="translate(0 80)"><circle r="34" fill="#F4EEFF"/><circle cx="14" cy="-8" r="30" fill="#2B1055"/></g></g></g>')
        over += tag('दिन और रात का चक्र', 540, 300, k, 56, '#FFD54A')
    return S.frame('tired', t, ''.join(s), over)


def scene_donkeys(t):
    a, b = SC['donkeys']['start'], SC['donkeys']['end']
    tt, tg, tj = when('तालाब'), when('दो गधे'), when('गधों', 'donkeys')
    s = [pond_bg(t, 'g_dk')]
    tu = when('पानी पीने')
    u = ease(clamp((t - tu) / 1.6))
    # unhitched horses walk to the pond and drink
    for i in range(3):
        hx = 820 - 380 * u + i * 90
        s.append(put(hx, 1500 + i * 30, 0.4, white_horse(t + i, 0.6 if 0 < u < 1 else 0.0, flip=-1)))
    # donkeys walk from the pond bank to the chariot
    v = ease(clamp((t - tj) / 1.6))
    for i in range(2):
        s.append(put(160 + 430 * v + i * 130, 1720 - i * 30, 0.6, donkey(t + i, 0.7 if 0 < v < 1 else 0.0, drink=0.0 if t > tg else 0.8)))
    over = tag('तालाब', 540, 300, popscale(t, tt) * (1 - clamp((t - tg + 0.3) / 0.3)), 60)
    over += tag('दो गधे', 540, 300, popscale(t, tg) * (1 - clamp((t - tu + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('घोड़ों को आराम', 540, 300, popscale(t, tu) * (1 - clamp((t - tj + 0.3) / 0.3)), 58)
    over += tag('रथ में गधे', 540, 300, popscale(t, tj), 62, '#FFD54A')
    return S.frame('donkeys', t, ''.join(s), over)


def scene_slow(t):
    a, b = SC['slow']['start'], SC['slow']['end']
    tj, tk, tm = when('तेज'), when('खर', 'slow'), when('खरमास', 'slow')
    dim = clamp((t - tj) / 1.0)
    s = [sky_road(t, 'g_sl', speed=0.3, dim=dim)]
    s.append(put(300, 1560, 0.82, chariot(t, 'donkey', 0.4, glow=1 - 0.6 * dim)))
    over = tag('धीमी चाल', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tj + 0.3) / 0.3)), 60)
    over += tag('मान्यता: सूर्य का तेज कम', 540, 300, popscale(t, tj) * (1 - clamp((t - tk + 0.3) / 0.3)), 54, '#FFD54A')
    over += tag('खर = गधा', 540, 300, popscale(t, tk), 66, '#FFD54A')
    over += tag('खर + मास = खरमास', 540, 450, popscale(t, tm), 58)
    return S.frame('slow', t, ''.join(s), over)


def scene_return(t):
    a, b = SC['return']['start'], SC['return']['end']
    tm, th = when('मकर संक्रांति', 'return'), when('सात घोड़ों')
    br = ease(clamp((t - th) / 1.2))
    s = [sky_road(t, 'g_rt', speed=0.3 + 0.7 * br, dim=1 - br)]
    s.append(f'<circle cx="540" cy="1100" r="{700*br:.0f}" fill="url(#sunglow)" opacity="{0.6*br:.2f}"/>')
    s.append(put(300, 1560, 0.82, chariot(t, 'horse', 0.3 + 0.7 * br, glow=0.4 + 0.6 * br)))
    over = tag('कथा है', 540, 300, popscale(t, a + 0.2) * (1 - clamp((t - tm + 0.3) / 0.3)), 56)
    over += tag('मकर संक्रांति', 540, 300, popscale(t, tm), 66, '#FFD54A')
    over += tag('फिर सात घोड़े', 540, 450, popscale(t, th), 56)
    return S.frame('return', t, ''.join(s), over)


def scene_do(t):
    a, b = SC['do']['start'], SC['do']['end']
    tj, tv, td = when('सूर्य देव को जल'), when('भगवान विष्णु', 'do'), when('दान', 'do')
    s = [sky(*SKY, 'g_do'), '<rect x="0" y="1400" width="1080" height="520" fill="#7A3A1A"/>']
    s.append(sun_wheel(820, 420, 110, t))
    if t < tv - 0.2:
        s.append(put(380, 1820, 0.9, woman(t, '#D9A877', '#2E7D4F', '#E2A93B', pose='bless', look=6)))
        s.append(lota(545, 1200, 1.1, 50))
        for i in range(14):
            u = ((t * 1.5 + i / 14) % 1)
            s.append(f'<circle cx="{580+40*u:.0f}" cy="{1220+330*u:.0f}" r="10" fill="#9AD8F0" opacity="{0.9*(1-u*0.5):.2f}"/>')
    elif t < td - 0.2:
        s.append('<circle cx="540" cy="1250" r="480" fill="url(#halo)" opacity=".9"/>')
        s.append(put(540, 1820, 0.85, deity(t, 'vis')))
        s.append(put(140, 1860, 0.5, woman(t, '#D9A877', '#2E7D4F', '#E2A93B', pose='namaste', look=6)))
        s.append(diya(900, 1760, 1.4, t))
    else:
        s.append(put(330, 1820, 0.85, woman(t, '#D9A877', '#2E7D4F', '#E2A93B', pose='bless', look=6)))
        s.append(put(760, 1820, 0.8, asura(t, '#C98F62', '#F4F1EA', 'pray', headwear='turban', seed=33, look=-6)))
        u = ease(clamp((t - td) / 1.0))
        s.append(f'<g transform="translate({460+160*u:.0f} {1260+40*u:.0f})"><ellipse rx="90" ry="26" fill="#C8743A" stroke="{O}" stroke-width="5"/>'
                 f'<ellipse cy="-14" rx="70" ry="30" fill="#F4E4C1" stroke="{O}" stroke-width="4"/></g>')
    over = tag('सूर्य को जल', 540, 300, popscale(t, tj) * (1 - clamp((t - tv + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('भगवान विष्णु की पूजा', 540, 300, popscale(t, tv) * (1 - clamp((t - td + 0.3) / 0.3)), 56, '#FFD54A')
    over += tag('दान', 540, 300, popscale(t, td), 72, '#FFD54A')
    return S.frame('do', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky_road(t, 'g_en', speed=0.8)]
    s.append('<circle cx="540" cy="1100" r="620" fill="url(#sunglow)" opacity=".6"/>')
    s.append(put(300, 1560, 0.82, chariot(t, 'horse', 0.8)))
    over = tag('धनु संक्रांति', 540, 300, popscale(t, a + 0.2), 72, '#FFD54A')
    over += source_card('मान्यता, लोक कथा, द्रिक पंचांग', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'guru': scene_guru, 'weak': scene_weak, 'chariot': scene_chariot,
          'tired': scene_tired, 'donkeys': scene_donkeys, 'slow': scene_slow, 'return': scene_return, 'do': scene_do,
          'end': scene_end}
