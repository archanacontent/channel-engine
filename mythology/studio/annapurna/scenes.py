import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
kailash_bg, fire_pit, parvati, ascetic, tree = _hh.kailash_bg, _hh.fire_pit, _vr.parvati, _hn.ascetic, _pr.tree

S = Story('/home/claude/annapurna/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# devi palette (brand.yaml): Annapurna is a form of Parvati; the previous video used sages
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
DRY = ('#6A3A1A', '#B8702E', '#F2C27A')


# ---------------- characters and props (reusable) ----------------
def annapurna(t, pose='serve', look=0, glow=0.0, dip=0.0):
    """Devi Annapurna: red saree, gold crown, a pot of food in one hand and a golden ladle in the other."""
    g = woman(t, '#F2C9A0', '#C8202E', '#F2C230', pose=pose, crown=True, look=look, glow=glow)
    if pose == 'serve':
        # pot at the left hand (110,-480), ladle from the right hand (210,-490)
        g += (f'<g transform="translate(100,-470)"><path d="M-70 -10 Q-80 70 0 80 Q80 70 70 -10Z" fill="#D9A040" stroke="{O}" stroke-width="5"/>'
              f'<ellipse cx="0" cy="-10" rx="72" ry="18" fill="#FFF6E0" stroke="{O}" stroke-width="5"/></g>')
        a = -30 + 60 * dip
        g += (f'<g transform="translate(210,-490) rotate({a:.0f})"><rect x="-6" y="-8" width="150" height="14" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
              f'<path d="M140 -16 Q190 -18 190 10 Q170 34 140 14Z" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
              f'<circle cx="166" cy="0" r="10" fill="#FFF6E0"/></g>')
    return g


def begging_bowl(x, y, s, fill=0.0):
    """A plain begging bowl (bhikshapatra). fill 0..1 heaps rice in it."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if fill > 0:
        g += f'<ellipse cx="0" cy="-8" rx="{64*min(1,fill+0.3):.0f}" ry="{36*fill:.0f}" fill="#FFF6E0" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-80 -8 Q-76 70 0 74 Q76 70 80 -8Z" fill="#7A4A2A" stroke="{O}" stroke-width="6"/><ellipse cx="0" cy="-8" rx="80" ry="14" fill="none" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def shiva_bowl(x, y, s, t, fill=0.0, bowl=True, walk=0.0):
    """Shiva standing (shiva_stand) with a begging bowl in his left hand. walk bobs him."""
    bob = -abs(math.sin(t * 6)) * 14 * walk
    inner = shiva_stand(t)
    if bowl: inner += begging_bowl(182, 1300, 1.0, fill)
    return f'<g transform="translate(0 {bob:.1f})">{place(x, y, s, inner)}</g>'


def food_plate(x, y, s, k=1.0, shimmer=0.0, t=0.0):
    if k <= 0: return ''
    o = k * (1 - shimmer * 0.5 * (1 + math.sin(t * 9)))
    return (f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse rx="150" ry="40" fill="#D9DEE6" stroke="{O}" stroke-width="6"/>'
            f'<ellipse cx="-30" cy="-26" rx="70" ry="36" fill="#FFF8E6" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="60" cy="-20" r="26" fill="#E8913A" stroke="{O}" stroke-width="4"/><circle cx="-90" cy="-12" r="20" fill="#6E9A4A" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-40 -70 q10 -30 0 -60 M0 -70 q10 -30 0 -60" stroke="#FFF" stroke-width="5" fill="none" opacity=".6"/></g>')


def big_pot(x, y, s, t, steam=True, empty=False):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if steam and not empty:
        for i in range(3):
            ph = (t * 0.8 + i * 0.33) % 1
            g += f'<path d="M{-40+i*40} {-130-120*ph:.0f} q20 -30 0 -60 q-20 -30 0 -60" stroke="#FFF" stroke-width="8" fill="none" opacity="{0.6*(1-ph):.2f}"/>'
    g += f'<path d="M-130 -110 Q-160 60 0 70 Q160 60 130 -110Z" fill="#B87A2A" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="0" cy="-110" rx="135" ry="30" fill="{"#3A2A1A" if empty else "#FFF6E0"}" stroke="{O}" stroke-width="6"/>'
    return g + '</g>'


def cracks(t, k=1.0):
    r = random.Random(3); g = ''
    for i in range(14):
        x = r.uniform(40, 1040); y = r.uniform(1300, 1880); d = f'M{x:.0f} {y:.0f}'
        for j in range(4):
            x += r.uniform(-60, 60); y += r.uniform(10, 50); d += f' L{x:.0f} {y:.0f}'
        g += f'<path d="{d}" stroke="#4A2A14" stroke-width="5" fill="none" opacity="{k:.2f}"/>'
    return g


def dead_tree(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})" stroke="#4A2A14" stroke-linecap="round" fill="none">'
            f'<path d="M0 0 L0 -360 M0 -200 L-90 -300 M0 -260 L80 -380 M-90 -300 L-130 -320 M80 -380 L120 -400" stroke-width="22"/></g>')


def dry_bg(t, gid, k=1.0):
    s = [sky(*DRY, gid), f'<circle cx="820" cy="420" r="{110+6*math.sin(t*2):.0f}" fill="#FFE8A0"/><circle cx="820" cy="420" r="220" fill="url(#sunglow)"/>']
    s.append('<rect x="0" y="1240" width="1080" height="680" fill="#B88A50"/>')
    s.append(cracks(t, k) + dead_tree(160, 1320, 1.0) + dead_tree(960, 1300, 0.8))
    return ''.join(s)


def kashi_bg(t, gid, cols=SKY, night=False):
    s = [sky(*cols, gid)]
    if night: s.append(stars(t, 4, 60, 800))
    for i, (x, h) in enumerate(((120, 520), (330, 700), (560, 860), (790, 680), (980, 540))):
        s.append(f'<rect x="{x-80}" y="{1200-h}" width="160" height="{h}" fill="#E8C080" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M{x-90} {1200-h} L{x} {1200-h-140} L{x+90} {1200-h}Z" fill="#E8913A" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M{x} {1200-h-140} L{x} {1200-h-220} L{x+50} {1200-h-196} L{x} {1200-h-176}" fill="#F2C230" stroke="{O}" stroke-width="4"/>')
    s.append('<rect x="0" y="1190" width="1080" height="730" fill="#8A5A3A"/>')
    for i in range(3): s.append(f'<rect x="0" y="{1190+i*36}" width="1080" height="36" fill="{["#A06A44", "#946040", "#8A5A3A"][i]}" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)


def kitchen_bg(t, gid):
    s = [sky('#3A1408', '#7A2E14', '#D9783A', gid)]
    s.append(f'<rect x="60" y="560" width="960" height="760" rx="20" fill="#C9905A" stroke="{O}" stroke-width="7"/>')
    s.append(f'<path d="M20 580 L540 300 L1060 580Z" fill="#8E1B2A" stroke="{O}" stroke-width="7"/>')
    s.append(f'<rect x="300" y="760" width="480" height="560" rx="200" fill="#5A2A14" stroke="{O}" stroke-width="6"/>')
    s.append('<rect x="0" y="1300" width="1080" height="620" fill="#7A3A20"/>')
    return ''.join(s)


def leaf_scroll(x, y, k, text):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><rect x="-400" y="-110" width="800" height="220" rx="30" fill="#E8D49A" stroke="#7A5232" stroke-width="7"/>'
            f'<circle cx="-300" cy="0" r="12" fill="#7A5232"/><circle cx="300" cy="0" r="12" fill="#7A5232"/>'
            f'<text x="0" y="30" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="84" fill="#5A2A10">{text}</text></g>')


def people(t, xs, y, s, pose='stand', mouth='smile', walk=0.0):
    g = ''
    for i, x in enumerate(xs):
        if i % 3 == 2:
            g += put(x, y, s, asura(t, '#C98F62', '#5A6AA8', 'pray' if pose == 'namaste' else 'stand', headwear='crown', seed=i + 3))
        else:
            g += put(x, y, s, maid(t, i, pose=pose, mouth=mouth, walk=walk, seed=i))
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tb, tj = when('भिक्षा', 'hook'), when('अन्नपूर्णा जयंती', 'hook')
    s = [kashi_bg(t, 'g_hk')]
    s.append(f'<circle cx="300" cy="1300" r="{300+14*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(300, 1760, 0.9, annapurna(t, 'serve', look=4, glow=0.4, dip=clamp((t - tb) / 1.0))))
    s.append(shiva_bowl(800, 1740, 0.85, t, fill=clamp((t - tb - 0.8) / 1.2)))
    over = tag('काशी', 540, 300, popscale(t, a + 0.4) * (1 - clamp((t - tj + 0.2) / 0.3)), 60)
    if t > tb: over += tag('शिव जी की भिक्षा?', 540, 440, popscale(t, tb) * (1 - clamp((t - tj + 0.2) / 0.3)), 54, '#FFD54A')
    if t > tj: over += tag('अन्नपूर्णा जयंती', 540, 330, popscale(t, tj), 62, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_folk(t):
    a, b = SC['folk']['start'], SC['folk']['end']
    s = [kashi_bg(t, 'g_fk', SKY)]
    s.append(put(300, 1840, 0.85, woman(t, '#D9A877', '#E8913A', '#C8362E', pose='ask', old=True, look=4, mouth='open' if (t * 3) % 2 < 1 else 'smile')))
    for i, x in enumerate((640, 820)):
        s.append(put(x, 1840, 0.62, maid(t, i, look=-4)))
    over = source_card('लोक परंपरा', popscale(t, a + 0.3), y=320) + tag('कई रूप', 540, 520, popscale(t, when('कई रूप')), 52)
    return S.frame('folk', t, ''.join(s), over)


def scene_maya(t):
    a, b = SC['maya']['start'], SC['maya']['end']
    tm, tb = when('माया', 'maya'), when('भोजन', 'maya')
    s = [kailash_bg(t, 'g_my')]
    s.append(shiva_bowl(330, 1820, 0.85, t, bowl=False))
    s.append(put(760, 1820, 0.85, parvati(t, pose='stand', look=-4)))
    if t > tm: s.append(sparkles(t, seed=2, n=20, area=(80, 1000, 300, 1100)))
    s.append(food_plate(560, 1320, 1.0, clamp((t - tb + 0.4) / 0.4), shimmer=clamp((t - tb) / 0.8), t=t))
    over = tag('कैलाश', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tm + 0.2) / 0.3)), 52)
    if t > tm: over += tag('संसार माया है', 540, 300, popscale(t, tm), 54)
    if t > tb: over += tag('भोजन भी माया?', 540, 440, popscale(t, tb), 52, '#FFD54A')
    return S.frame('maya', t, ''.join(s), over)


def scene_vanish(t):
    a, b = SC['vanish']['start'], SC['vanish']['end']
    tm, tv = when('माया', 'vanish'), when('अदृश्य')
    s = [kailash_bg(t, 'g_vn', 'night')]
    s.append(shiva_bowl(330, 1820, 0.85, t, bowl=False))
    k = 1 - ease(clamp((t - tv) / 1.4))
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{put(760, 1820, 0.85, parvati(t, pose="curse" if t < tv else "stand", look=-4, brows="angry" if t < tv else None))}</g>')
    if t > tv: s.append(sparkles(t, seed=5, n=26, area=(600, 960, 900, 1800)))
    over = tag('मैं भी माया हूँ', 540, 300, popscale(t, tm), 54)
    if t > tv: over += tag('अदृश्य', 540, 440, popscale(t, tv), 60, '#FFD54A')
    return S.frame('vanish', t, ''.join(s), over)


def scene_famine(t):
    a, b = SC['famine']['start'], SC['famine']['end']
    tk, th = when('अकाल'), when('भूख')
    s = [dry_bg(t, 'g_fm', clamp((t - a) / 1.5))]
    s.append(big_pot(540, 1480, 0.9, t, empty=True))
    if t > th - 0.4:
        sway = 6 * math.sin(t * 2)
        s.append(f'<g transform="rotate({sway:.1f} 540 1860)">' + people(t, (170, 380, 700, 910), 1880, 0.62, mouth='sad') + '</g>')
    over = tag('बंजर धरती', 540, 300, popscale(t, a + 0.4) * (1 - clamp((t - tk + 0.2) / 0.3)), 54)
    if t > tk: over += tag('अकाल', 540, 300, popscale(t, tk), 64, '#FF8A6A')
    if t > th: over += tag('भूख', 540, 450, popscale(t, th), 58)
    return S.frame('famine', t, ''.join(s), over)


def scene_kitchen(t):
    a, b = SC['kitchen']['start'], SC['kitchen']['end']
    tk, ta, tr, ts = when('काशी', 'kitchen'), when('अन्नपूर्णा', 'kitchen'), when('रसोई'), when('सिर्फ')
    if t < tr - 0.3:
        s = [kashi_bg(t, 'g_kt')]
        k = ease(clamp((t - ta + 0.2) / 0.8))
        s.append(f'<circle cx="540" cy="1250" r="{420*k:.0f}" fill="url(#halo)"/>')
        if k > 0: s.append(f'<g opacity="{k:.2f}">{put(540, 1860 - 80*(1-k), 0.95, annapurna(t, "serve", glow=0.6))}</g>')
        if t > ta: s.append(sparkles(t, seed=8, n=16, area=(200, 900, 600, 1600)))
        over = tag('काशी', 540, 300, popscale(t, tk), 58) + (tag('देवी अन्नपूर्णा', 540, 440, popscale(t, ta), 56, '#FFD54A') if t > ta else '')
        return S.frame('kitchen', t, ''.join(s), over)
    s = [kitchen_bg(t, 'g_kt2')]
    s.append(fire_pit(540, 1350, t))
    s.append(big_pot(540, 1330, 0.8, t) + big_pot(220, 1380, 0.6, t) + big_pot(860, 1380, 0.6, t))
    dip = 0.5 + 0.5 * math.sin(t * 3)
    s.append(put(330, 1860, 0.85, annapurna(t, 'serve', look=4, glow=0.35, dip=dip)))
    u = ease(clamp((t - tr) / 2.0))
    s.append(f'<g transform="translate({300*(1-u):.0f} 0)">' + people(t, (640, 820, 1000), 1880, 0.6, pose='namaste' if u >= 1 else 'stand', walk=1 - u) + '</g>')
    over = tag('अन्नपूर्णा की रसोई', 540, 300, popscale(t, tr - 0.3), 54)
    if t > ts: over += tag('संसार का सारा भोजन', 540, 440, popscale(t, ts), 50, '#FFD54A')
    return S.frame('kitchen', t, ''.join(s), over)


def scene_beg(t):
    a, b = SC['beg']['start'], SC['beg']['end']
    tp, tk, tb = when('भिक्षापात्र'), when('करछी'), when('भोजन', 'beg')
    s = [kashi_bg(t, 'g_bg')]
    s.append(big_pot(130, 1520, 0.6, t))
    s.append(put(330, 1760, 0.9, annapurna(t, 'serve', look=4, glow=0.4, dip=clamp((t - tk) / 0.8))))
    u = ease(clamp((t - a) / 2.6))
    s.append(shiva_bowl(1100 - 300 * u, 1740, 0.85, t, fill=clamp((t - tb) / 1.2), walk=1 - u))
    over = tag('भिक्षापात्र', 540, 300, popscale(t, tp), 56)
    if t > tk: over += tag('करछी से भोजन', 540, 440, popscale(t, tk), 54, '#FFD54A')
    return S.frame('beg', t, ''.join(s), over)


def scene_lesson(t):
    a, b = SC['lesson']['start'], SC['lesson']['end']
    tn, tsh, ta = when('माया नहीं'), when('शरीर'), when('आत्मा')
    s = [kashi_bg(t, 'g_ls', SKY)]
    s.append(f'<circle cx="540" cy="1250" r="{380+18*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(put(330, 1760, 0.9, annapurna(t, 'bless', look=4, glow=0.4)))
    s.append(shiva_bowl(790, 1740, 0.85, t, fill=1.0))
    over = tag('भोजन माया नहीं', 540, 300, popscale(t, tn), 54)
    if t > tsh:
        k = popscale(t, tsh)
        over += (f'<g transform="translate(540,560) scale({k:.2f})"><rect x="-300" y="-110" width="600" height="220" rx="40" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
                 f'<text x="-130" y="24" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#8E1B2A">भोजन</text>'
                 f'<path d="M-30 0 L40 0 M20 -20 L40 0 L20 20" stroke="{O}" stroke-width="8" fill="none" stroke-linecap="round"/>'
                 f'<text x="160" y="24" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#2E6B4A">शरीर</text></g>')
    if t > ta:
        over += f'<circle cx="780" cy="1420" r="{60+10*math.sin(t*6):.0f}" fill="url(#halo)"/>' + tag('आत्मा', 540, 780, popscale(t, ta), 52, '#FFD54A')
    return S.frame('lesson', t, ''.join(s), over)


def scene_stotra(t):
    a, b = SC['stotra']['start'], SC['stotra']['end']
    tb = when('भिक्षां देहि')
    s = [kashi_bg(t, 'g_st', SKY)]
    s.append(diya(160, 1700, 1.6, t, seed=1) + diya(920, 1700, 1.6, t, seed=2))
    s.append(f'<circle cx="760" cy="1300" r="{300+14*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(760, 1840, 0.8, annapurna(t, 'bless', look=-4, glow=0.4)))
    s.append(put(330, 1860, 0.85, ascetic(t, pose='namaste', look=4)))
    over = source_card('आदि शंकराचार्य, अन्नपूर्णा स्तोत्र', popscale(t, a + 0.3), y=300)
    over += leaf_scroll(540, 560, popscale(t, tb - 0.2), 'भिक्षां देहि')
    return S.frame('stotra', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    tj, tav = when('अन्नपूर्णा जयंती', 'answer'), when('अवतरण')
    s = [kashi_bg(t, 'g_an', ('#14081E', '#3A1A3A', '#8E1B2A'), night=True)]
    s.append(moon(860, 330, 80))
    s.append(f'<circle cx="540" cy="1250" r="{360+16*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1780, 0.85, annapurna(t, 'serve', glow=0.5, dip=0.5 + 0.5 * math.sin(t * 2))))
    for i, x in enumerate((150, 930)): s.append(diya(x, 1720, 1.6, t, seed=i))
    if t > tj:
        for i, x in enumerate((250, 830)):
            s.append(put(x, 1890, 0.5, maid(t, i, pose='namaste', look=(4 if i == 0 else -4))))
    over = tag('मार्गशीर्ष पूर्णिमा', 540, 300, popscale(t, a + 0.3), 52)
    if t > tj: over += tag('अन्नपूर्णा जयंती', 540, 450, popscale(t, tj), 60, '#FFD54A')
    if t > tav: over += sparkles(t, seed=11, n=14, area=(200, 900, 700, 1300))
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'folk': scene_folk, 'maya': scene_maya, 'vanish': scene_vanish, 'famine': scene_famine,
          'kitchen': scene_kitchen, 'beg': scene_beg, 'lesson': scene_lesson, 'stotra': scene_stotra, 'answer': scene_answer}
