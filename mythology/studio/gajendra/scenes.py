import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dh = _load('dhscenes', '/home/claude/dhruva/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
garuda, conch, vis = _dh.garuda, _dh.conch, _dh.vis
crocodile, water, tree, gandharva, rishi, king = _pr.crocodile, _pr.water, _pr.tree, _pr.gandharva, _pr.rishi, _pr.king
lotus = _br.lotus

S = Story('/home/claude/gajendra/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml); krishna was used for the previous video
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
NIGHT = ('#050B1E', '#0B2447', '#19376D')
DAY = ('#19376D', '#576CBC', '#BFD3F2')
LAKE = ('#2E5A9A', '#9AC8F0')
EL, EL2 = '#9A9AAE', '#7E7E92'
VIS_SKIN = '#3A6FB8'


# ---------------- characters (reusable) ----------------
def gajendra(t, trunk='down', strain=0.0, ear=1.0, lotus_k=0.0, crown=True, glow=0.0, look_up=0.0):
    """Gajendra, the elephant king, side view facing right. Feet at 0,0; about 560 tall at scale 1.
    trunk: 'down', 'spray' (raised, water), 'up' (raised high), 'lotus' (raised with a lotus)."""
    sh = strain * 6 * math.sin(t * 22)
    tilt = -6 * strain
    g = ''
    if glow > 0:
        g += f'<ellipse cx="40" cy="-280" rx="{360*glow+60:.0f}" ry="{300*glow+60:.0f}" fill="url(#halo)" opacity="{min(1,glow):.2f}"/>'
    g += f'<g transform="translate({sh:.1f} 0) rotate({tilt:.1f} 0 -100)">'
    for lx in (-150, -80):
        g += f'<rect x="{lx-30}" y="-200" width="60" height="200" rx="18" fill="{EL2}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-230 -270 q-40 40 -30 120" fill="none" stroke="{O}" stroke-width="10" stroke-linecap="round"/>'
    g += f'<ellipse cx="0" cy="-280" rx="240" ry="160" fill="{EL}" stroke="{O}" stroke-width="6"/>'
    for lx in (80, 150):
        g += f'<rect x="{lx-30}" y="-200" width="60" height="200" rx="18" fill="{EL}" stroke="{O}" stroke-width="6"/>'
        g += ''.join(f'<circle cx="{lx-16+i*16}" cy="-8" r="6" fill="#E8E8F0"/>' for i in range(3))
    if crown:  # royal cloth on the back
        g += f'<path d="M-120 -420 Q20 -450 120 -410 L100 -250 Q0 -230 -100 -250Z" fill="#C8202E" stroke="{O}" stroke-width="5"/>'
        g += f'<path d="M-100 -250 Q0 -230 100 -250" fill="none" stroke="#E2A93B" stroke-width="12"/>'
    hx, hy = 230 + 30 * look_up, -360 - 40 * look_up
    # trunk
    if trunk == 'down':
        sw = 14 * math.sin(t * 2)
        d = f'M{hx+70} {hy+30} Q{hx+130+sw:.0f} {hy+160} {hx+100+sw:.0f} {hy+290}'
        tip = (hx + 100 + sw, hy + 290)
    elif trunk == 'spray':
        sw = 10 * math.sin(t * 4)
        d = f'M{hx+70} {hy+20} Q{hx+190} {hy-20} {hx+180+sw:.0f} {hy-170}'
        tip = (hx + 180 + sw, hy - 170)
    else:
        sw = 8 * math.sin(t * 3)
        d = f'M{hx+60} {hy+10} Q{hx+170} {hy-120} {hx+120+sw:.0f} {hy-300}'
        tip = (hx + 120 + sw, hy - 300)
    g += f'<path d="{d}" fill="none" stroke="{O}" stroke-width="56" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{EL}" stroke-width="44" stroke-linecap="round"/>'
    g += f'<circle cx="{hx}" cy="{hy}" r="120" fill="{EL}" stroke="{O}" stroke-width="6"/>'
    fl = 10 * math.sin(t * 3) * ear
    g += f'<path d="M{hx-40} {hy-90} Q{hx-170-fl:.0f} {hy-60} {hx-150-fl:.0f} {hy+60} Q{hx-110} {hy+130} {hx-30} {hy+70}Z" fill="{EL2}" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M{hx+60} {hy+60} q50 30 80 0" fill="none" stroke="#FFFBEA" stroke-width="16" stroke-linecap="round"/>'
    g += f'<path d="M{hx+60} {hy+60} q50 30 80 0" fill="none" stroke="{O}" stroke-width="3"/>'
    eye_y = hy - 20
    if strain > 0.3:
        g += f'<path d="M{hx+30} {eye_y-6} q14 10 28 0" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="{hx+44}" cy="{eye_y}" r="10" fill="{O}"/>'
    if crown:
        g += f'<path d="M{hx-50} {hy-110} L{hx-30} {hy-170} L{hx} {hy-130} L{hx+30} {hy-175} L{hx+50} {hy-108}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
        g += f'<circle cx="{hx+20}" cy="{hy-60}" r="14" fill="#C8202E" stroke="{O}" stroke-width="4"/>'
    if trunk == 'spray':
        for i in range(6):
            u = ((t * 1.5 + i / 6) % 1)
            g += f'<circle cx="{tip[0]+(i-3)*30*u:.0f}" cy="{tip[1]-120*u+200*u*u:.0f}" r="{10-5*u:.1f}" fill="#DFF3FA" opacity="{1-u:.2f}"/>'
    if trunk == 'lotus' and lotus_k > 0:
        g += lotus(tip[0], tip[1] - 10, 1.6 * lotus_k)
    g += '</g>'
    return g


def she_elephant(t, seed=0):
    """A she-elephant of the herd, facing right, smaller and plain. Feet at 0,0."""
    return gajendra(t + seed, 'down', crown=False)


def four_armed(t, glow=0.8):
    """A liberated soul in a four-armed form like the Lord's, yellow cloth (Bhagavata 8.4.6). Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-440" rx="{280*glow+60:.0f}" ry="{500*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    w = 8 * math.sin(t * 3)
    for sx in (-1, 1):
        g += poly([(sx * 84, -560), (sx * 190, -620), (sx * 210, -720 + w)], 30, VIS_SKIN)
        g += f'<circle cx="{sx*212}" cy="{-724+w:.0f}" r="20" fill="{VIS_SKIN}" stroke="{O}" stroke-width="5"/>'
    g += lotus(-212, -760 + w, 1.0) + conch(212, -760 + w, 0.6, -30)
    return g + vis(t, pose='namaste')


def chakra_disc(x, y, r, t, glow=1.0):
    g = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*2.2:.0f}" fill="url(#aglow)" opacity="{glow:.2f}"/>'
    g += f'<g transform="translate({x:.0f},{y:.0f}) rotate({t*720%360:.0f})"><circle r="{r}" fill="#FFE08A" stroke="{O}" stroke-width="5"/>'
    g += ''.join(f'<path d="M0 {-r} L{r*0.22:.0f} {-r*1.4:.0f} L{-r*0.22:.0f} {-r*1.4:.0f}Z" fill="#FFE08A" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return g + f'<circle r="{r*0.35:.0f}" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>'


def trikuta(x, y, s, col='#5A6A8A', snow='#E8EEF8'):
    """The three-peaked mountain Trikuta."""
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-520 0 L-300 -380 L-180 -230 L0 -560 L180 -230 L300 -380 L520 0Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M0 -560 L-60 -450 L0 -470 L60 -450Z M-300 -380 L-340 -310 L-300 -320 L-260 -300Z M300 -380 L260 -300 L300 -320 L340 -310Z" fill="{snow}"/></g>')


def lake_bg(t, gid, cols=DAY, wy=1280, mountain=True):
    s = [sky(*cols, gid)]
    if mountain: s.append(trikuta(540, 1080, 1.1))
    s.append(f'<path d="M0 1080 Q300 1020 600 1060 T1080 1040 V1300 H0Z" fill="#2E6B4A"/>')
    for x, sc in ((70, 0.8), (1010, 0.9), (250, 0.55), (840, 0.6)):
        s.append(tree(x, 1120, sc, t, '#3E8A5A'))
    s.append(water(t, wy, LAKE))
    for i, (lx, ly) in enumerate(((140, wy + 160), (930, wy + 120))):
        s.append(lotus(lx, ly + 6 * math.sin(t * 2 + i), 1.2))
    return ''.join(s)


def ripples(x, y, t, k=1.0, n=3):
    g = ''
    for i in range(n):
        u = (t * 0.8 + i / n) % 1
        g += f'<ellipse cx="{x}" cy="{y}" rx="{80+260*u:.0f}" ry="{20+50*u:.0f}" fill="none" stroke="#DFF3FA" stroke-width="5" opacity="{(1-u)*k:.2f}"/>'
    return g


def waterline(t, y, x0=0, x1=1080):
    """Front water band that hides legs below y."""
    return f'<g>{water(t, y, LAKE, x0, x1)}</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    s = [lake_bg(t, 'g_hk', NIGHT)]
    s.append(put(620, 1560, 0.8, gajendra(t, 'up', strain=0.8)))
    s.append(waterline(t, 1440))
    s.append(f'<g transform="translate(0 {8*math.sin(t*8):.1f})">{crocodile(270, 1450, 1.05, t, snap=0.6, flip=-1)}</g>')
    over = tag('कौन बचाएगा?', 540, 520, popscale(t, when('किसने')), 70, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_lake(t):
    a = SC['lake']['start']
    tt, tr, ts = when('त्रिकूट'), when('ऋतुमत'), when('सरोवर', 'lake')
    s = [sky(*DAY, 'g_lk')]
    s.append(water(t, 1300, ('#E8F4FA', '#FFFFFF')))  # milk ocean
    rise = ease(clamp((t - a) / 2.5))
    s.append(trikuta(540, 1340 + 200 * (1 - rise), 1.3, '#5A6A8A'))
    if t > tr:
        k = ease(clamp((t - tr) / 1.2))
        s.append(f'<g opacity="{k:.2f}"><ellipse cx="540" cy="1180" rx="{300*k:.0f}" ry="{90*k:.0f}" fill="#3E8A5A" stroke="{O}" stroke-width="5"/>')
        s.append(tree(400, 1170, 0.45 * k, t, '#4E9A5A') + tree(690, 1170, 0.5 * k, t, '#4E9A5A'))
        if t > ts: s.append(f'<ellipse cx="545" cy="1190" rx="{140*ease(clamp((t-ts)/0.8)):.0f}" ry="34" fill="#6FB8D8" stroke="{O}" stroke-width="4"/>')
        s.append('</g>')
        s.append(sparkles(t, seed=5, n=8, area=(260, 820, 1000, 1200)))
    over = source_card('भागवत पुराण, स्कंध 8', popscale(t, a + 0.2) * (1 - clamp((t - tt + 0.3) / 0.3)), 420)
    over += tag('क्षीरसागर में त्रिकूट पर्वत', 540, 420, popscale(t, tt) * (1 - clamp((t - tr + 0.3) / 0.3)), 54)
    over += tag('वरुण देव का ऋतुमत उद्यान', 540, 420, popscale(t, tr), 54)
    return S.frame('lake', t, ''.join(s), over)


def scene_bathe(t):
    a = SC['bathe']['start']
    tg, tn, tu = when('गजेंद्र', 'bathe'), when('नहाने'), when('उथल')
    s = [lake_bg(t, 'g_bt', DAY, mountain=True)]
    w = ease(clamp((t - a) / 3.0))
    gx = -200 + 640 * w
    gy = 1500 + 60 * ease(clamp((t - tn) / 1.0))
    for i, (ox, sc) in enumerate(((-300, 0.42), (-480, 0.38))):
        s.append(put(gx + ox, gy - 20, sc, she_elephant(t, i + 1)))
    s.append(put(gx, gy, 0.7, gajendra(t, 'spray' if t > tn else 'down')))
    s.append(waterline(t, 1440))
    if t > tu:
        s.append(ripples(gx + 60, 1480, t, 1.0))
        for i in range(3):
            fx = 820 + 60 * math.sin(t * 3 + i)
            s.append(f'<path d="M{fx-40+i*50:.0f} {1560+i*60} q20 -16 40 0 q-20 16 -40 0Z" fill="#E8913A" stroke="{O}" stroke-width="3" opacity=".8"/>')
    over = tag('गजेंद्र, हाथियों का राजा', 540, 420, popscale(t, tg) * (1 - clamp((t - tu + 0.3) / 0.3)), 56)
    over += tag('सरोवर का जल हिल उठा', 540, 420, popscale(t, tu), 58)
    return S.frame('bathe', t, ''.join(s), over)


def scene_grab(t):
    a = SC['grab']['start']
    tm, tp, tc = when('मगरमच्छ', 'grab'), when('पैर', 'grab'), when('छुड़ा')
    s = [lake_bg(t, 'g_gr', DAY)]
    st = clamp((t - tp) / 0.5)
    s.append(put(620, 1560, 0.75, gajendra(t, 'up' if t > tp else 'spray', strain=st)))
    if t > tc:
        for i, ox in enumerate((-80, 200)):
            s.append(put(ox + 30 * math.sin(t * 2 + i), 1480, 0.36, she_elephant(t, i + 3)))
    if t > tm - 0.3:
        r = ease(clamp((t - tm + 0.3) / 1.0))
        s.append(waterline(t, 1460))
        s.append(crocodile(60 + 220 * r, 1640 - 170 * r, 1.0, t, snap=1.0 if t < tp else 0.2, flip=-1))
    else:
        s.append(waterline(t, 1460))
    if t > tp:
        s.append(f'<circle cx="430" cy="1500" r="{60+20*math.sin(t*10):.0f}" fill="url(#cursglow)"/>')
    over = tag('मगरमच्छ ने पैर पकड़ा', 540, 420, popscale(t, tp) * (1 - clamp((t - tc + 0.3) / 0.3)), 58, '#FFB0A0')
    over += tag('कोई छुड़ा न सका', 540, 420, popscale(t, tc), 60)
    return S.frame('grab', t, ''.join(s), over)


def scene_fight(t):
    a = SC['fight']['start']
    th, tb = when('हज़ार'), when('बढ़ती')
    weak = ease(clamp((t - tb) / 3.0))
    dusk = (('#19376D', '#576CBC', '#BFD3F2'), ('#0B2447', '#19376D', '#576CBC'), NIGHT)[min(2, int((t - a) * 0.4) % 3)]
    s = [lake_bg(t, 'g_fg', dusk, mountain=False)]
    # seasons and years passing: sun and moon arcs
    ph = (t - a) * 2.2
    s.append(f'<circle cx="{540+500*math.cos(ph):.0f}" cy="{700-320*abs(math.sin(ph)):.0f}" r="46" fill="#FFE38A" stroke="{O}" stroke-width="4"/>')
    pull = 40 * math.sin(t * 2.5)
    s.append(put(640 + pull, 1580 + 50 * weak, 0.75 * (1 - 0.06 * weak), gajendra(t, 'up', strain=0.6 + 0.4 * weak, ear=1 - weak)))
    cs = 1.0 + 0.2 * weak
    s.append(waterline(t, 1460))
    s.append(crocodile(300 + pull - 30 * weak, 1475, cs, t, snap=0.3, flip=-1))
    if t > th:
        n = int(min(1000, 1000 * ease(clamp((t - th) / 2.5))))
        over = counter_card(f'{n} वर्ष', popscale(t, th))
    else:
        over = ''
    over += tag('मगरमच्छ की ताकत बढ़ी', 540, 760, popscale(t, tb), 52, '#FFB0A0')
    return S.frame('fight', t, ''.join(s), over)


def counter_card(text, k, x=540, y=420):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><rect x="-260" y="-80" width="520" height="150" rx="30" fill="#0B2447" stroke="{ACCENT}" stroke-width="7"/>'
            f'<text x="0" y="26" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="84" fill="{ACCENT}">{text}</text></g>')


def scene_pray(t):
    a = SC['pray']['start']
    ts, tom, td = when('स्तुति'), when('ॐ'), when('देवता', 'pray')
    s = [lake_bg(t, 'g_py', NIGHT, mountain=False), stars(t, 9, 60, 900)]
    s.append(put(620, 1600, 0.75, gajendra(t, 'up', strain=0.5, look_up=1.0, glow=0.5 * ease(clamp((t - ts) / 1.0)))))
    s.append(waterline(t, 1500))
    s.append(crocodile(290, 1515, 1.0, t, snap=0.2, flip=-1))
    if t > tom:
        u = ease(clamp((t - tom) / 1.5))
        s.append(f'<path d="M760 1000 L760 {1000-600*u:.0f}" stroke="url(#beam)" stroke-width="120"/>')
    if t > td:
        for i in range(3):
            k = popscale(t, td + 0.2 * i)
            s.append(f'<g opacity="{0.35*k:.2f}">' + put(220 + i * 320, 900, 0.22 * k, asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i], 'stand', headwear='crown', seed=i)) + '</g>')
    over = tag('पिछले जन्म की स्तुति', 540, 420, popscale(t, ts) * (1 - clamp((t - tom + 0.3) / 0.3)), 56)
    over += tag('ॐ नमो भगवते तस्मै', 540, 420, popscale(t, tom) * (1 - clamp((t - td + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('किसी एक देवता का नाम नहीं', 540, 420, popscale(t, td), 52)
    return S.frame('pray', t, ''.join(s), over)


def scene_arrive(t):
    a = SC['arrive']['start']
    tv, tk, tl = when('विष्णु', 'arrive'), when('कमल'), when('प्रणाम')
    s = [lake_bg(t, 'g_ar', SKY, mountain=False)]
    s.append(f'<circle cx="760" cy="600" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".6"/>')
    d = ease(clamp((t - a) / 3.5))
    gx, gy = 1250 - 450 * d, 150 + 450 * d
    s.append(garuda(gx, gy + 60, 0.5, t, 1.0))
    s.append(put(gx, gy, 0.38, vis(t, prop='chakra', pose='point')))
    s.append(put(440, 1600, 0.72, gajendra(t, 'lotus' if t > tk else 'up', strain=0.4, look_up=1.0, lotus_k=ease(clamp((t - tk) / 0.6)))))
    s.append(waterline(t, 1500))
    s.append(crocodile(130, 1515, 1.0, t, snap=0.2, flip=-1))
    if t > tl: s.append(sparkles(t, seed=21, n=12, area=(420, 900, 700, 1200)))
    over = tag('विष्णु, गरुड़ पर', 540, 420, popscale(t, a + 0.4) * (1 - clamp((t - tk + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('कमल से प्रणाम', 540, 420, popscale(t, tk), 60)
    return S.frame('arrive', t, ''.join(s), over)


def scene_rescue(t):
    a = SC['rescue']['start']
    tb, tsu, tm = when('बाहर'), when('सुदर्शन'), when('मुख', 'rescue')
    s = [lake_bg(t, 'g_rs', SKY, mountain=False)]
    up = ease(clamp((t - tb) / 1.5))
    s.append(garuda(930, 760 + 20 * math.sin(t * 2), 0.32, t, 0.4))
    s.append(put(820, 1500, 0.44, vis(t, prop='chakra' if t < tsu else None, pose='reach' if t < tsu else 'point')))
    gy = 1600 - 160 * up
    s.append(put(380, gy, 0.62, gajendra(t, 'lotus', strain=0.3 * (1 - up), lotus_k=1.0)))
    if t < tm + 0.3:
        s.append(crocodile(110, gy - 80, 0.9, t, snap=0.2, flip=-1))
    else:
        u = ease(clamp((t - tm - 0.3) / 1.2))
        s.append(f'<g opacity="{1-u:.2f}" transform="translate(0 {300*u:.0f}) rotate({-20*u:.0f} 140 {gy})">' + crocodile(110, gy - 80, 0.9, t, flip=-1) + '</g>')
    s.append(waterline(t, 1560 + 120 * up))
    if t > tsu:
        u = clamp((t - tsu) / max(0.2, tm - tsu))
        cx, cy = 900 - 680 * ease(u), 1100 + 300 * ease(u)
        s.append(chakra_disc(cx, cy, 48, t))
        if t > tm:
            s.append(f'<path d="M180 {gy-140} L330 {gy}" stroke="#FFF8E0" stroke-width="{18*(1-clamp((t-tm)/0.4)):.1f}" stroke-linecap="round"/>')
    over = tag('जल से बाहर खींचा', 540, 420, popscale(t, tb) * (1 - clamp((t - tsu + 0.3) / 0.3)), 60)
    over += tag('सुदर्शन चक्र', 540, 420, popscale(t, tsu), 66, '#FFD54A')
    return S.frame('rescue', t, ''.join(s), over)


def scene_huhu(t):
    a = SC['huhu']['start']
    th, td, tmu = when('हूहू'), when('देवल'), when('मुक्त')
    s = [lake_bg(t, 'g_hh', SKY, mountain=False)]
    trans = ease(clamp((t - th + 0.4) / 1.2))
    if trans < 1:
        s.append(f'<g opacity="{1-trans:.2f}">' + crocodile(420, 1520, 0.8, t, flip=-1) + '</g>')
    s.append(f'<circle cx="540" cy="1250" r="{300*trans:.0f}" fill="url(#halo)" opacity="{0.8*trans:.2f}"/>')
    lift = 60 * ease(clamp((t - tmu) / 1.5))
    if trans > 0:
        s.append(f'<g opacity="{trans:.2f}">' + put(540, 1560 - lift, 0.46, gandharva(t, 1, 'pray' if t > tmu else 'stand')) + '</g>')
    if td < t < tmu:
        k = popscale(t, td)
        s.append(f'<g opacity="{0.9*k:.2f}">' + put(860, 1560, 0.42, rishi(t, 'raise', look=-6, glow=0.3)) + '</g>')
    s.append(waterline(t, 1580))
    if t > tmu: s.append(sparkles(t, seed=31, n=14, area=(320, 760, 800, 1300)))
    over = tag('गंधर्व हूहू', 540, 420, popscale(t, th) * (1 - clamp((t - td + 0.3) / 0.3)), 62)
    over += tag('देवल ऋषि का श्राप', 540, 420, popscale(t, td) * (1 - clamp((t - tmu + 0.3) / 0.3)), 58, '#FFB0A0')
    over += tag('श्राप से मुक्त', 540, 420, popscale(t, tmu), 62, '#FFD54A')
    return S.frame('huhu', t, ''.join(s), over)


def hermitage(t, gid):
    s = [sky(*DAY, gid), f'<path d="M0 1150 Q300 1090 600 1130 T1080 1110 V1920 H0Z" fill="#3E7A4A"/>']
    s.append(f'<path d="M640 1150 L760 1020 L880 1150Z" fill="#B88A5A" stroke="{O}" stroke-width="5"/><rect x="660" y="1150" width="200" height="120" fill="#D9B07A" stroke="{O}" stroke-width="5"/>')
    for x, sc in ((90, 0.9), (1000, 0.8)): s.append(tree(x, 1160, sc, t, '#2E6B4A'))
    return ''.join(s)


def scene_king(t):
    a = SC['king']['start']
    ti, ta, tsp, tdh = when('इंद्रद्युम्न'), when('अगस्त्य'), when('स्पर्श'), when('धाम')
    if t < tsp - 0.2:
        s = [hermitage(t, 'g_kg')]
        s.append(put(420, 1620, 0.46, king(t, 'pray')))
        if t > ta - 0.3:
            w = ease(clamp((t - ta + 0.3) / 1.4))
            s.append(put(1100 - 260 * w, 1620, 0.46, rishi(t, 'raise' if w >= 1 else 'stand', look=-6)))
            if w >= 1:
                sk = 0.6 + 0.4 * abs(math.sin(t * 4))
                s.append(f'<circle cx="840" cy="1300" r="{150*sk:.0f}" fill="url(#cursglow)" opacity=".8"/>')
                ct = when('हाथी', 'king')
                if t > ct:
                    u = ease(clamp((t - ct) / 1.0))
                    s.append(f'<g opacity="{u:.2f}">' + put(300, 1620, 0.36 * u, gajendra(t, 'down')) + '</g>')
        over = tag('राजा इंद्रद्युम्न', 540, 420, popscale(t, ti) * (1 - clamp((t - ta + 0.3) / 0.3)), 62)
        over += tag('अगस्त्य ऋषि का श्राप', 540, 420, popscale(t, ta), 58, '#FFB0A0')
    else:
        s = [sky(*SKY, 'g_kg2'), stars(t, 12, 60, 1200)]
        u = ease(clamp((t - tsp) / 1.5))
        s.append(f'<circle cx="540" cy="1100" r="{460*u:.0f}" fill="url(#halo)" opacity=".7"/>')
        if u < 1: s.append(f'<g opacity="{1-u:.2f}">' + put(440, 1620, 0.5, gajendra(t, 'lotus', lotus_k=1.0)) + '</g>')
        up = 300 * ease(clamp((t - tdh) / 2.5))
        s.append(f'<g opacity="{u:.2f}">' + put(400, 1600 - up, 0.42, four_armed(t)) + '</g>')
        s.append(garuda(760, 1080 - up, 0.34, t, 0.6) + put(760, 1020 - up, 0.3, vis(t, prop='chakra')))
        over = tag('चार भुजाओं वाला रूप', 540, 420, popscale(t, when('चार भुजाओं')) * (1 - clamp((t - tdh + 0.3) / 0.3)), 58, '#FFD54A')
        over += tag('भगवान के धाम', 540, 420, popscale(t, tdh), 62, '#FFD54A')
    return S.frame('king', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    ts = when('सुनता')
    s = [lake_bg(t, 'g_en', SKY)]
    s.append(f'<circle cx="540" cy="900" r="{360+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".5"/>')
    s.append(put(470, 1580, 0.75, gajendra(t, 'lotus', lotus_k=1.0, look_up=0.6, glow=0.6)))
    s.append(waterline(t, 1480))
    s.append(sparkles(t, seed=41, n=12, area=(200, 880, 500, 1100)))
    over = source_card('भागवत पुराण 8.2 से 8.4', popscale(t, a + 0.2) * (1 - clamp((t - ts + 0.3) / 0.3)), 420)
    over += tag('गजेंद्र मोक्ष', 540, 420, popscale(t, ts), 72, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'lake': scene_lake, 'bathe': scene_bathe, 'grab': scene_grab, 'fight': scene_fight,
          'pray': scene_pray, 'arrive': scene_arrive, 'rescue': scene_rescue, 'huhu': scene_huhu, 'king': scene_king,
          'end': scene_end}
