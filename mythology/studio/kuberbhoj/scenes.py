import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, place, shiva_stand, shiva_meditate


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_gs = _load('gscenes', '/home/claude/ganesha/scenes.py')
_rk = _load('rkscenes', '/home/claude/ravankailash/scenes.py')
_ek = _load('ekscenes', '/home/claude/ekadanta/scenes.py')
_an = _load('anscenes', '/home/claude/annapurna/scenes.py')
_su = _load('suscenes', '/home/claude/sudama/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
ganesha, kubera, alaka, kailash_bg = _gs.ganesha, _rk.kubera, _rk.alaka, _ek.kailash_bg
food_plate, big_pot, kitchen_bg, rice_heap, parvati = _an.food_plate, _an.big_pot, _an.kitchen_bg, _su.rice_heap, _mk.parvati

S = Story('/home/claude/kuberbhoj/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ganesha palette (brand.yaml); the previous video (Ganga's descent, Part 2) used shiva
SKY = ('#3A1A0A', '#B8502A', '#F2A65A')
GROUND, ACCENT = '#8A3A1A', '#FFD54A'
SNOW = ('#2A1A3A', '#7A4A5A', '#E8A07A')


# ---------------- characters and props (reusable) ----------------
def cook(t, i=0, pose='stand', look=0):
    """Palace cook: turban, white dhoti. Feet at 0,0."""
    return asura(t, ['#D9A877', '#C98F62', '#B07A50'][i % 3], '#F4F1EA', pose, headwear='turban', seed=20 + i, look=look)


def ganesha_eat(t, chomp=1.0, glow=0.0, pose='stand'):
    """Ganesha eating: a squash-and-stretch chomp on the whole figure. Feet at 0,0."""
    sq = 0.035 * chomp * math.sin(t * 14)
    return f'<g transform="scale({1+sq:.3f} {1-sq:.3f})">' + ganesha(t, pose, glow=glow) + '</g>'


def hall_bg(t, gid, cols=SKY):
    """Kubera's golden banquet hall: pillars, arches, a red carpet floor."""
    s = [sky(*cols, gid)]
    s.append(f'<rect x="0" y="380" width="1080" height="940" fill="#C8902E" stroke="{O}" stroke-width="6"/>')
    for x in (90, 330, 750, 990):
        s.append(f'<rect x="{x-38}" y="380" width="76" height="940" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
                 f'<rect x="{x-52}" y="380" width="104" height="40" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    for x0, x1 in ((90, 330), (330, 750), (750, 990)):
        s.append(f'<path d="M{x0+38} 620 Q{(x0+x1)/2} 440 {x1-38} 620" fill="none" stroke="#8A5A1A" stroke-width="14"/>')
    for i in range(6):
        x = 130 + i * 165
        s.append(f'<circle cx="{x}" cy="{360+8*math.sin(t*2+i):.0f}" r="14" fill="#FFF2C0"/><circle cx="{x}" cy="{360+8*math.sin(t*2+i):.0f}" r="40" fill="url(#lampglow)"/>')
    s.append(f'<rect x="0" y="1320" width="1080" height="600" fill="{GROUND}"/><rect x="240" y="1320" width="600" height="600" fill="#A8202E" opacity=".7"/>')
    return ''.join(s)


def table(x, y, w=760):
    return (f'<rect x="{x-w/2}" y="{y}" width="{w}" height="40" rx="10" fill="#7A4A26" stroke="{O}" stroke-width="6"/>'
            f'<rect x="{x-w/2+30}" y="{y+40}" width="26" height="140" fill="#5A3418" stroke="{O}" stroke-width="5"/><rect x="{x+w/2-56}" y="{y+40}" width="26" height="140" fill="#5A3418" stroke="{O}" stroke-width="5"/>')


def coins(x, y, s, n=7):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    for i in range(n):
        row = 0 if i < 4 else (1 if i < 6 else 2)
        cx = (i - [1.5, 4.5, 6][row]) * 50
        g += f'<ellipse cx="{cx:.0f}" cy="{-row*34}" rx="30" ry="14" fill="#F2C230" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def pot_small(x, y, s, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})"><path d="M-50 -30 Q-70 40 0 46 Q70 40 50 -30Z" fill="#C88A3A" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-30" rx="52" ry="14" fill="#8A5A2A" stroke="{O}" stroke-width="5"/></g>')


def stool(x, y, s, ang=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f}) scale({s:.2f})"><rect x="-60" y="-20" width="120" height="24" rx="6" fill="#B8602A" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-50" y="4" width="16" height="60" fill="#8A4A1A" stroke="{O}" stroke-width="4"/><rect x="34" y="4" width="16" height="60" fill="#8A4A1A" stroke="{O}" stroke-width="4"/></g>')


def flying(t, t0, items, tx, ty, dur=0.9, every=0.45):
    """Items fly one after another from their spots to (tx,ty) and shrink away, as if eaten."""
    g = ''
    for i, (draw_fn, x0, y0) in enumerate(items):
        u = (t - t0 - i * every) / dur
        if u < 0: g += draw_fn(x0, y0, 1.0, 0)
        elif u < 1:
            e = ease(u)
            g += draw_fn(x0 + (tx - x0) * e, y0 + (ty - y0) * e - 160 * math.sin(math.pi * u), 1.0 - 0.8 * e, 360 * u)
    return g


def thought(x, y, k, inner):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle cx="-150" cy="200" r="16" fill="#FFF8EC" stroke="{O}" stroke-width="4"/><circle cx="-110" cy="150" r="26" fill="#FFF8EC" stroke="{O}" stroke-width="4"/>'
            f'<ellipse cx="0" cy="0" rx="220" ry="150" fill="#FFF8EC" stroke="{O}" stroke-width="6"/>{inner}</g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tb = when('भूख', 'hook')
    s = [hall_bg(t, 'g_hk')]
    s.append(table(540, 1500))
    items = [(lambda x, y, k, r: f'<g transform="rotate({r:.0f} {x:.0f} {y:.0f})">' + food_plate(x, y, 0.6 * k) + '</g>', x, 1480) for x in (240, 380, 700, 840)]
    s.append(flying(t, a + 0.6, items, 540, 1150, 0.8, 0.6))
    s.append(put(540, 1500, 0.72, ganesha_eat(t, 1.0 if t < tb else 0.0, glow=0.2)))
    if t > tb:
        k = popscale(t, tb)
        s.append(f'<circle cx="840" cy="1000" r="{140*k:.0f}" fill="url(#halo)"/>' + rice_heap(840, 1020, 2.2 * k))
    over = tag('सब कुछ खा लिया?', 540, 330, popscale(t, a + 0.4) * (1 - clamp((t - tb) / 0.3)), 70, '#FFD54A')
    over += tag('भूख किससे मिटी?', 540, 330, popscale(t, tb), 70, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    s = [alaka(t, 'g_in', SKY)]
    s.append(put(330, 1820, 0.72, kubera(t, 'stand', look=5)))
    s.append(put(760, 1820, 0.6, ganesha(t, 'stand', look=-4)))
    over = source_card('लोक परंपरा की कथा', clamp((t - a - 0.3) / 0.4), 560)
    over += tag('कई रूपों में सुनाई जाती है', 540, 330, popscale(t, when('कई रूपों')), 52)
    return S.frame('intro', t, ''.join(s), over)


def scene_kubera(t):
    a, b = SC['kubera']['start'], SC['kubera']['end']
    ta, tp = when('अलकापुरी'), when('अभिमान', 'kubera')
    s = [alaka(t, 'g_kb', SKY)]
    s.append(f'<circle cx="540" cy="1280" r="{420+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".5"/>')
    s.append(put(540, 1820, 0.82, kubera(t, 'raise' if t > tp else 'stand')))
    r = random.Random(5)
    for i in range(14):
        u = (t * 0.35 + i / 14) % 1
        s.append(f'<ellipse cx="{r.uniform(80,1000):.0f}" cy="{1700-900*u:.0f}" rx="18" ry="9" fill="#F2C230" stroke="{O}" stroke-width="3" opacity="{1-u:.2f}"/>')
    if t > tp:
        k = popscale(t, tp)
        s.append(coins(220, 1840, 1.2 * k, 7) + coins(860, 1840, 1.2 * k, 7))
    over = tag('धन के देवता कुबेर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ta) / 0.3)), 60, '#FFD54A')
    over += tag('अलकापुरी', 540, 330, popscale(t, ta) * (1 - clamp((t - tp) / 0.3)), 70)
    over += tag('धन का अभिमान', 540, 330, popscale(t, tp), 66, '#FFD54A')
    return S.frame('kubera', t, ''.join(s), over)


def scene_invite(t):
    a, b = SC['invite']['start'], SC['invite']['end']
    tk = when('कैलाश', 'invite')
    if t < tk:
        s = [hall_bg(t, 'g_iv')]
        s.append(put(540, 1560, 0.56, kubera(t, 'raise')))
        s.append(table(540, 1540))
        for i, x in enumerate((210, 380, 540, 700, 870)):
            s.append(food_plate(x, 1520, 0.55 * popscale(t, a + 0.5 + i * 0.35)))
        s.append(big_pot(160, 1860, 0.6, t) + big_pot(920, 1860, 0.6, t))
    else:
        s = [kailash_bg(t, 'g_iv2', SNOW, door=False)]
        s.append(place(330, 1640, 0.62, shiva_meditate(t, eyes='open')))
        s.append(put(560, 1700, 0.5, parvati(t, pose='namaste')))
        u = ease(clamp((t - tk) / 1.2))
        s.append(put(1100 - 260 * u, 1800, 0.56, kubera(t, 'pray', look=-5)))
    over = tag('भव्य भोज', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 72, '#FFD54A')
    over += tag('कैलाश पर न्योता', 540, 330, popscale(t, tk), 64)
    return S.frame('invite', t, ''.join(s), over)


def scene_send(t):
    a, b = SC['send']['start'], SC['send']['end']
    tg, tb = when('गणेश', 'send'), when('बालक')
    s = [kailash_bg(t, 'g_sd', SNOW, door=False)]
    if t < tb:
        s.append(place(300, 1640, 0.62, shiva_meditate(t, eyes='open')))
        s.append(put(840, 1800, 0.56, kubera(t, 'pray', look=-5)))
        if t > tg:
            u = ease(clamp((t - tg) / 0.8))
            s.append(f'<g opacity="{u:.2f}">' + put(560, 1800 - 20 * abs(math.sin(t * 6)), 0.48, ganesha(t, 'stand')) + '</g>')
    else:
        s.append(put(320, 1820, 0.66, kubera(t, 'stand', look=6)))
        s.append(thought(720, 1000, popscale(t, tb), put(0, 110, 0.22, ganesha(t, 'stand')) + f'<text x="110" y="20" font-family="{FONT}" font-weight="700" font-size="110" fill="#B8502A">?</text>'))
    over = tag('शिव जी समझ गए', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tg) / 0.3)), 62)
    over += tag('पुत्र गणेश आएँगे', 540, 330, popscale(t, tg) * (1 - clamp((t - tb) / 0.3)), 62, '#FFD54A')
    over += tag('एक बालक कितना खाएगा?', 540, 330, popscale(t, tb), 54)
    return S.frame('send', t, ''.join(s), over)


def scene_feast(t):
    a, b = SC['feast']['start'], SC['feast']['end']
    t1, t2, tr, tn = when('पहला थाल'), when('दूसरा'), when('पूरी रसोई'), when('नया भोजन')
    if t < tr:
        s = [hall_bg(t, 'g_fs')]
        s.append(table(540, 1500))
        items = [(lambda x, y, k, r: f'<g transform="rotate({r:.0f} {x:.0f} {y:.0f})">' + food_plate(x, y, 0.6 * k) + '</g>', x, 1480) for x in (250, 830)]
        s.append(flying(t, t1, items, 540, 1150, 0.8, t2 - t1))
        s.append(put(540, 1500, 0.72, ganesha_eat(t, 1.0 if t > t1 else 0.0)))
        s.append(put(960, 1880, 0.42, kubera(t, 'stand', look=-5)))
    else:
        s = [kitchen_bg(t, 'g_fs2')]
        n_empty = int(clamp((t - tr) / 2.5) * 3)
        for i, x in enumerate((240, 540, 840)):
            s.append(big_pot(x, 1320, 0.7, t, empty=i < n_empty))
        if t > tn:
            for i, x in enumerate((160, 920)):
                bob = 16 * abs(math.sin(t * 8 + i))
                s.append(put(x, 1880 - bob, 0.5, cook(t, i, 'raise', look=5 if i == 0 else -5)))
        s.append(put(540, 1600, 0.52, ganesha_eat(t, 1.0)))
    over = tag('पहला थाल', 540, 330, popscale(t, t1) * (1 - clamp((t - t2) / 0.3)), 70, '#FFD54A')
    over += tag('दूसरा थाल', 540, 330, popscale(t, t2) * (1 - clamp((t - tr) / 0.3)), 70, '#FFD54A')
    over += tag('पूरी रसोई!', 540, 330, popscale(t, tr), 72)
    return S.frame('feast', t, ''.join(s), over)


def scene_more(t):
    a, b = SC['more']['start'], SC['more']['end']
    tbr, th = when('बर्तन'), when('अभी भी भूख')
    s = [hall_bg(t, 'g_mr')]
    things = [(lambda x, y, k, r: pot_small(x, y, 1.2 * k, r), 180, 1500), (lambda x, y, k, r: stool(x, y, 1.2 * k, r), 900, 1600),
              (lambda x, y, k, r: pot_small(x, y, 1.2 * k, r), 860, 1350), (lambda x, y, k, r: stool(x, y, 1.2 * k, r), 200, 1700),
              (lambda x, y, k, r: coins(x, y, 1.2 * k, 7), 260, 1250)]
    s.append(flying(t, tbr, things, 540, 1150, 0.8, 0.7))
    s.append(put(540, 1600, 0.74, ganesha_eat(t, 1.0 if t < th else 0.4, pose='stand')))
    if t > th:
        k = clamp((t - th) / 0.4)
        for i in range(3):
            s.append(f'<path d="M{430+i*110} {1080-20*math.sin(t*10+i):.0f} q20 -30 0 -60" stroke="#FFE7B0" stroke-width="8" fill="none" opacity="{k:.2f}" stroke-linecap="round"/>')
    over = tag('कुछ कथाओं में', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tbr) / 0.3)), 62)
    over += tag('बर्तन और सामान भी!', 540, 330, popscale(t, tbr) * (1 - clamp((t - th) / 0.3)), 60, '#FFD54A')
    over += tag('अभी भी भूख!', 540, 330, popscale(t, th), 72, '#FFD54A')
    return S.frame('more', t, ''.join(s), over)


def scene_run(t):
    a, b = SC['run']['start'], SC['run']['end']
    th = when('सहायता')
    s = [kailash_bg(t, 'g_rn', SNOW, door=False)]
    s.append(place(300, 1640, 0.62, shiva_meditate(t, eyes='open')))
    u = ease(clamp((t - a) / 1.8))
    bob = 18 * abs(math.sin(t * 9)) * (1 - u)
    s.append(put(1100 - 340 * u, 1820 - bob, 0.6, kubera(t, 'pray' if t > th else 'raise', look=-6)))
    for i in range(3):
        if u < 1: s.append(f'<path d="M{1180-340*u+i*30:.0f} {1500+i*60} h80" stroke="#FFF" stroke-width="6" opacity="{0.7*(1-u):.2f}" stroke-linecap="round"/>')
    over = tag('घबराए कुबेर', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - th) / 0.3)), 68)
    over += tag('शिव जी, सहायता!', 540, 330, popscale(t, th), 64, '#FFD54A')
    return S.frame('run', t, ''.join(s), over)


def scene_rice(t):
    a, b = SC['rice']['start'], SC['rice']['end']
    tm, tp, tv = when('मुट्ठी भर', 'rice'), when('प्रेम', 'rice'), when('विनम्रता')
    s = [kailash_bg(t, 'g_rc', SNOW, door=False)]
    s.append(f'<circle cx="330" cy="1100" r="{360+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".7"/>')
    s.append(place(330, 1840, 0.74, shiva_stand(t, look=4)))
    s.append(put(820, 1840, 0.6, kubera(t, 'pray', look=-6)))
    if t > tm:
        u = ease(clamp((t - tm) / 1.2))
        x, y = 460 + 300 * u, 1080 + 100 * u
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="90" fill="url(#halo)"/>' + rice_heap(x, y + 30, 1.6))
    if t > tp:
        for i, (ti, txt) in enumerate(((tp, 'प्रेम'), (tv, 'विनम्रता'))):
            k = popscale(t, ti)
            if k > 0:
                s.append(f'<g transform="translate({300+i*480} 760) scale({k:.2f})"><rect x="-170" y="-56" width="340" height="104" rx="32" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
                         f'<text y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#FFE7B0">{txt}</text></g>')
    tab = when('अभिमान', 'rice')
    over = tag('मुट्ठी भर भुने चावल', 540, 330, popscale(t, tm) * (1 - clamp((t - tab) / 0.3)), 58, '#FFD54A')
    over += tag('अभिमान से नहीं', 540, 330, popscale(t, tab), 62)
    return S.frame('rice', t, ''.join(s), over)


def scene_full(t):
    a, b = SC['full']['start'], SC['full']['end']
    ts = when('शांत')
    s = [hall_bg(t, 'g_fl')]
    s.append(put(320, 1820, 0.66, kubera(t, 'pray', look=6)))
    u = ease(clamp((t - a - 0.5) / 2.0))
    if t < ts:
        s.append(f'<circle cx="{420+150*u:.0f}" cy="1300" r="80" fill="url(#halo)"/>' + rice_heap(420 + 150 * u, 1330, 1.6 * (1 - 0.7 * u)))
    k = clamp((t - ts) / 0.6)
    s.append(put(760, 1820, 0.7, ganesha_eat(t, 1.0 if t < ts else 0.0, glow=0.2 + 0.5 * k, pose='stand' if t < ts else 'bless')))
    if k > 0:
        r = random.Random(7)
        for i in range(12):
            uu = ((t - ts) * 0.5 + i / 12) % 1
            s.append(f'<circle cx="{r.uniform(560,960):.0f}" cy="{1700-800*uu:.0f}" r="8" fill="#FFF4C2" opacity="{(1-uu)*k:.2f}"/>')
    over = tag('प्रेम से खिलाए चावल', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ts) / 0.3)), 58)
    over += tag('भूख शांत', 540, 330, popscale(t, ts), 76, '#FFD54A')
    return S.frame('full', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tk, tbh = when('क्षमा'), when('भाव')
    s = [hall_bg(t, 'g_en')]
    s.append(f'<circle cx="680" cy="1200" r="{420+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".6"/>')
    s.append(put(700, 1840, 0.74, ganesha(t, 'bless', glow=0.4)))
    bow = clamp((t - tk) / 0.6)
    s.append(f'<g transform="rotate({12*bow:.1f} 280 1840)">' + put(280, 1840, 0.62, kubera(t, 'pray', look=6)) + '</g>')
    if t > tk + 1.2:
        k = clamp((t - tk - 1.2) / 0.6)
        s.append(f'<g opacity="{1-k:.2f}">' + coins(280, 1880, 1.0, 7) + '</g>')
    over = tag('कुबेर ने क्षमा माँगी', 540, 330, popscale(t, tk) * (1 - clamp((t - tbh) / 0.3)), 58)
    over += tag('भाव से मिटती है भूख', 540, 330, popscale(t, tbh), 58, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'kubera': scene_kubera, 'invite': scene_invite, 'send': scene_send,
          'feast': scene_feast, 'more': scene_more, 'run': scene_run, 'rice': scene_rice, 'full': scene_full, 'end': scene_end}
