import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_gs = _load('gscenes', '/home/claude/ganesha/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
ganesha = _gs.ganesha
mouse, modak, plate_modaks, durva = _sk.mouse, _sk.modak, _sk.plate_modaks, _sk.durva

S = Story('/home/claude/vinayaka/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# ganesha palette (brand.yaml); krishna was used for the previous video
SKY = ('#3A1A0A', '#B8502A', '#F2A65A')
GROUND, ACCENT = '#8A3A1A', '#FFD54A'
NIGHT = ('#1A0A06', '#3A1A0A', '#7A3A1A')


# ---------------- characters ----------------
def parvati(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def siddhi(t, **kw): return woman(t, '#F2C79A', '#C8202E', '#E2A93B', crown=True, **kw)
def buddhi(t, **kw): return woman(t, '#E6B88E', '#8E4AA6', '#E2A93B', crown=True, **kw)


def vel(x0, y0, y1):
    """Kartikeya's spear: shaft with a leaf-shaped blade on top."""
    return (ln(x0, y0, x0, y1, 12, '#8A5A2E') +
            f'<path d="M{x0} {y1-110} Q{x0+38} {y1-40} {x0} {y1+6} Q{x0-38} {y1-40} {x0} {y1-110}Z" fill="#E8E2D0" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="{x0}" cy="{y1+12}" r="12" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')


def kartikeya(t, pose='stand', look=0, expr='calm', spear=True):
    """Kartikeya: young warrior god, red dhoti, crown, spear (vel) in the right hand. Feet at 0,0."""
    g = asura(t, '#F2C79A', '#D9363E', pose, headwear='crown', seed=6, look=look, expr=expr)
    if spear:
        g = vel(112, -20, -900) + g
    return g


def kartikeya_sad(t, look=0):
    """Kartikeya with lowered brows and a downturned mouth."""
    g = kartikeya(t, look=look)
    hy = -700
    g += (f'<path d="M-40 {hy-22} L-12 {hy-16} M40 {hy-22} L12 {hy-16}" stroke="{O}" stroke-width="7" stroke-linecap="round"/>'
          f'<rect x="-30" y="{hy+46}" width="60" height="16" fill="#F2C79A"/>'
          f'<path d="M-14 {hy+60} q14 -10 28 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    return g


def peacock(t, flap=1.0, rider=None, tail_open=1.0):
    """Peacock seen from the side, facing right; optional rider sitting on its back. Feet at 0,0."""
    g = []
    w = math.sin(t * 9) * flap
    # tail fan behind
    n = 9
    for i in range(n):
        a = math.radians(-160 + (i / (n - 1)) * 120 * tail_open)
        L = 520
        ex, ey = -120 + L * math.cos(a), -300 + L * math.sin(a)
        g.append(f'<path d="M-120 -300 Q{(-120+ex)/2-30:.0f} {(-300+ey)/2:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#1E6B5A" stroke-width="34" stroke-linecap="round"/>')
        g.append(f'<ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="40" ry="32" fill="#2E8B57" stroke="{O}" stroke-width="4"/>'
                 f'<ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="22" ry="18" fill="#1E3AA8"/><circle cx="{ex:.0f}" cy="{ey:.0f}" r="9" fill="#F2C230"/>')
    # legs
    g.append(ln(-20, -120, -30, -6, 10, '#C98A3A') + ln(40, -120, 46, -6, 10, '#C98A3A'))
    # wing back
    g.append(f'<path d="M-160 -300 Q{-60} {-420-90*w:.0f} 120 -300 Q20 -240 -160 -300Z" fill="#1E5AA8" stroke="{O}" stroke-width="5"/>')
    if rider:
        g.append(f'<g transform="translate(-10 -250) scale(0.62)">{rider}</g>')
    # body
    g.append(f'<ellipse cx="0" cy="-200" rx="170" ry="100" fill="#1E5AC8" stroke="{O}" stroke-width="6"/>')
    g.append(f'<path d="M110 -250 Q170 -340 200 -470 L240 -470 Q220 -320 170 -200Z" fill="#1E5AC8" stroke="{O}" stroke-width="6"/>')
    g.append(f'<circle cx="222" cy="-490" r="42" fill="#1E5AC8" stroke="{O}" stroke-width="6"/>')
    g.append(f'<path d="M258 -494 L304 -480 L258 -470Z" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    g.append(f'<circle cx="234" cy="-500" r="9" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="237" cy="-500" r="4.5" fill="{O}"/>')
    for k, dx in enumerate((-20, 0, 20)):
        g.append(f'<path d="M{222+dx*0.4:.0f} -530 L{222+dx:.0f} -580" stroke="{O}" stroke-width="4"/><circle cx="{222+dx}" cy="-584" r="9" fill="#2E8B57" stroke="{O}" stroke-width="3"/>')
    # wing front
    g.append(f'<path d="M-120 -230 Q{-20} {-330-120*w:.0f} 120 -230 Q0 -170 -120 -230Z" fill="#2E7DBA" stroke="{O}" stroke-width="5"/>')
    return ''.join(g)


def globe(x, y, r, t, spin=0.3, k=1.0):
    """The earth: blue disc with drifting land masses."""
    if k <= 0: return ''
    off = (t * spin * 200) % (4 * r)
    g = [f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.3f})">',
         f'<defs><clipPath id="gl{int(r)}"><circle r="{r}"/></clipPath></defs>',
         f'<circle r="{r*1.25:.0f}" fill="url(#halo)" opacity=".5"/>',
         f'<circle r="{r}" fill="#2E7DBA" stroke="{O}" stroke-width="6"/>',
         f'<g clip-path="url(#gl{int(r)})">']
    for base in (-2 * r, 0, 2 * r):
        for dx, dy, rx, ry in ((-0.5, -0.3, 0.45, 0.3), (0.3, 0.2, 0.35, 0.45), (-0.2, 0.55, 0.25, 0.15), (0.7, -0.5, 0.2, 0.18)):
            cx = base + dx * r + off - r
            g.append(f'<ellipse cx="{cx:.0f}" cy="{dy*r:.0f}" rx="{rx*r:.0f}" ry="{ry*r:.0f}" fill="#4E9A4A" stroke="#2E6B3A" stroke-width="3"/>')
    g.append(f'</g><circle r="{r}" fill="none" stroke="#FFFFFF" stroke-opacity=".25" stroke-width="10"/></g>')
    return ''.join(g)


def kailash_day(t, gid, cols=SKY, stars_k=0.0):
    s = [sky(*cols, gid)]
    if stars_k: s.append(f'<g opacity="{stars_k:.2f}">{stars(t, 5, 60, 700)}</g>')
    s.append('<path d="M-60 1180 L260 760 L420 900 L600 600 L820 880 L1140 1180Z" fill="#E8D6C4" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<path d="M600 600 L540 720 L590 700 L630 760 L670 690Z M260 760 L214 850 L262 830 L300 870Z" fill="#FFFFFF"/>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="{GROUND}"/>')
    s.append('<path d="M0 1180 Q540 1130 1080 1180 V1260 Q540 1210 0 1260Z" fill="#A24A22"/>')
    return ''.join(s)


def krauncha(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-420 0 L-160 -520 L-40 -380 L80 -640 L420 0Z" fill="#6A4A3A" stroke="{O}" stroke-width="6"/>'
            f'<path d="M80 -640 L30 -540 L80 -560 L120 -500Z" fill="#E8D6C4"/></g>')


def garland(x, y, w, k=1.0):
    if k <= 0: return ''
    d = f'M{x-w/2:.0f} {y} Q{x:.0f} {y+w*0.9:.0f} {x+w/2:.0f} {y}'
    return (f'<g opacity="{k:.2f}"><path d="{d}" fill="none" stroke="{O}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#F2A230" stroke-width="22" stroke-linecap="round" stroke-dasharray="2 18"/>'
            f'<path d="{d}" fill="none" stroke="#E8402A" stroke-width="12" stroke-linecap="round" stroke-dasharray="2 18" stroke-dashoffset="10"/></g>')


def petals(t, t0, seed=2, n=26):
    if t < t0: return ''
    r = random.Random(seed); out = []
    for _ in range(n):
        x0 = r.uniform(40, 1040); sp = r.uniform(160, 300); ph = r.uniform(0, 6.28)
        y = -60 + ((t - t0) * sp + r.uniform(0, 900)) % 1500
        x = x0 + 30 * math.sin(t * 2 + ph)
        out.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="14" ry="8" transform="rotate({(t*90+ph*50)%360:.0f} {x:.0f} {y:.0f})" fill="{r.choice(["#F2A230","#E8402A","#FFD54A"])}" opacity=".9"/>')
    return ''.join(out)


def bubble(x, y, r, inner, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><circle r="{r}" fill="#FFF8E6" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="{-r*0.75:.0f}" cy="{r*1.05:.0f}" r="{r*0.14:.0f}" fill="#FFF8E6" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="{-r*0.95:.0f}" cy="{r*1.35:.0f}" r="{r*0.08:.0f}" fill="#FFF8E6" stroke="{O}" stroke-width="4"/>{inner}</g>')


def parents(t, x=540, y=1560, s=0.58, look=0, glow=0.0):
    """Shiva and Parvati standing side by side, centred on x."""
    g = ''
    if glow > 0:
        g += f'<ellipse cx="{x}" cy="{y-480*s/0.58:.0f}" rx="{420*s/0.58:.0f}" ry="{520*s/0.58:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += place(x - 150 * s / 0.58, y, s * 1.0, shiva_stand(t, look=look))
    g += put(x + 170 * s / 0.58, y, s * 1.0, parvati(t, look=-look if look else -4))
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a = SC['hook']['start']
    s = [kailash_day(t, 'g_hk', NIGHT, stars_k=1.0)]
    gx, gy, gr = 700, 560, 190
    s.append(globe(gx, gy, gr, t, 0.3))
    # Kartikeya on peacock orbiting the earth
    ang = t * 1.6
    px, py = gx + 330 * math.cos(ang), gy + 120 * math.sin(ang)
    behind = math.sin(ang) < 0
    pk = f'<g transform="translate({px:.0f},{py:.0f}) scale({0.32*(0.85+0.15*math.sin(ang)):.3f} 0.32)">{peacock(t, 1.0, kartikeya(t, spear=False))}</g>'
    if behind: s.insert(1, pk)
    else: s.append(pk)
    s.append('<circle cx="330" cy="1250" r="380" fill="url(#halo)" opacity=".8"/>')
    s.append(put(330, 1560, 0.62, ganesha(t, 'bless', look=6)))
    s.append(mouse(620, 1560, 0.5, t))
    over = tag('?', 540, 1000, popscale(t, a + 1.2), 120, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a = SC['intro']['start']
    tg, tk, tv, tm = when('गणेश', 'intro'), when('कार्तिकेय', 'intro'), when('विवाह', 'intro'), when('मेरा')
    s = [kailash_day(t, 'g_in')]
    s.append(parents(t, 540, 1430, 0.5, look=3))
    # two sons in front
    hop = lambda t0: -40 * abs(math.sin((t - t0) * 6)) * (1 - clamp((t - t0) / 1.0)) if t > t0 else 0
    s.append(put(300, 1640 + hop(tg), 0.42, ganesha(t, 'stand', look=6)))
    s.append(put(800, 1640 + hop(tk), 0.5, kartikeya(t, 'raise' if t > tm + 0.6 else 'stand', look=-6)))
    over = source_card('शिव पुराण, रुद्र संहिता', clamp((t - a - 0.3) / 0.4) * (1 - clamp((t - tg + 0.3) / 0.4)), 320)
    over += tag('गणेश', 300, 760, popscale(t, tg), 50) + tag('कार्तिकेय', 800, 760, popscale(t, tk), 50)
    if t > tv:
        over += f'<g opacity="{clamp((t-tv)/0.4):.2f}">' + garland(540, 420, 260) + '</g>'
    if t > tm:
        for i, x in enumerate((300, 800)):
            k = popscale(t, tm + 0.2 + 0.3 * i)
            over += tag('मैं पहले!', x, 560, k, 46, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_rule(t):
    a, b = SC['rule']['start'], SC['rule']['end']
    tp, tf = when('पृथ्वी', 'rule'), when('पहले', 'rule')
    s = [kailash_day(t, 'g_ru')]
    s.append(parents(t, 540, 1560, 0.56, glow=0.6))
    gk = popscale(t, tp - 0.2)
    s.append(globe(540, 520, 170, t, 0.4, gk))
    if gk > 0:
        L = 2 * math.pi * 250
        u = clamp((t - tp) / 2.0)
        s.append(f'<ellipse cx="540" cy="520" rx="250" ry="250" fill="none" stroke="#FFD54A" stroke-width="10" stroke-dasharray="{L*u:.0f} {L:.0f}" stroke-linecap="round" transform="rotate(-90 540 520)"/>')
        ang = -math.pi / 2 + 2 * math.pi * u
        s.append(f'<circle cx="{540+250*math.cos(ang):.0f}" cy="{520+250*math.sin(ang):.0f}" r="20" fill="#FFD54A" stroke="{O}" stroke-width="5"/>')
    over = tag('पहले लौटे, पहले विवाह', 540, 880, popscale(t, tf + 0.3), 52)
    return S.frame('rule', t, ''.join(s), over)


def scene_kartik(t):
    a, b = SC['kartik']['start'], SC['kartik']['end']
    tm, tgo = when('मोर'), when('तुरंत')
    s = [kailash_day(t, 'g_ka')]
    u = ease(clamp((t - tgo) / 2.2))
    x = 380 + 900 * u; y = 1520 - 1100 * u
    sc = 0.62 * (1 - 0.6 * u)
    if u > 0:
        for i in range(6):
            uu = clamp(u - 0.05 * (i + 1))
            s.append(f'<circle cx="{380+900*uu:.0f}" cy="{1420-1100*uu:.0f}" r="{18-2*i}" fill="#FFD54A" opacity="{0.6-0.08*i:.2f}"/>')
    s.append(put(x, y, sc, peacock(t, 0.3 + 0.7 * clamp((t - tgo + 0.4) / 0.4), kartikeya(t, spear=True), 1.0)))
    s.append(put(860, 1620, 0.42, ganesha(t, 'stand', look=-8)))
    over = tag('मोर', 380, 620, popscale(t, tm) * (1 - clamp((t - tgo) / 0.3)), 52)
    return S.frame('kartik', t, ''.join(s), over)


def scene_think(t):
    a, b = SC['think']['start'], SC['think']['end']
    tmu, tth = when('मूषक'), when('सोचने')
    s = [kailash_day(t, 'g_th')]
    s.append('<circle cx="420" cy="1180" r="420" fill="url(#halo)" opacity=".7"/>')
    s.append(put(420, 1600, 0.7, ganesha(t, 'stand', look=-4 if t < tth else 6)))
    xm = 820 - 60 * ease(clamp((t - tmu) / 2.0))
    s.append(mouse(xm, 1620, 0.7, t, run=clamp((t - tmu) / 0.2) * (1 - clamp((t - tmu - 2.0) / 0.2)), flip=-1))
    # far away, a tiny peacock speck crossing the sky
    s.append(put(100 + 140 * (t - a), 300, 0.08, peacock(t, 1.0)))
    k = popscale(t, tth)
    dots = ''.join(f'<circle cx="{-60+60*i}" cy="0" r="16" fill="{O}" opacity="{0.3+0.7*(0.5+0.5*math.sin(t*6-i)):.2f}"/>' for i in range(3))
    s.append(bubble(720, 520, 150, dots, k))
    over = tag('मूषक', 820, 1200, popscale(t, tmu) * (1 - clamp((t - tth) / 0.3)), 50)
    return S.frame('think', t, ''.join(s), over)


def scene_circle(t):
    a, b = SC['circle']['start'], SC['circle']['end']
    tc, tb = when('सात बार'), when('प्रणाम')
    s = [kailash_day(t, 'g_ci')]
    cx, cy, rx, ry = 540, 1500, 400, 120
    u = clamp((t - tc + 0.6) / max(0.1, (tb - tc + 0.6)))
    rounds = 7 * u
    ang = math.pi / 2 + 2 * math.pi * rounds
    gx, gy = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
    gs = 0.36 * (0.9 + 0.1 * math.sin(ang))
    g = put(gx, gy + 60, gs, ganesha(t, 'stand', look=6 if math.cos(ang + math.pi / 2) > 0 else -6))
    s.append(f'<ellipse cx="{cx}" cy="{cy+60}" rx="{rx}" ry="{ry}" fill="none" stroke="#FFD54A" stroke-width="6" stroke-dasharray="14 20" opacity=".7"/>')
    behind = math.sin(ang) < 0
    if behind: s.append(g)
    s.append(parents(t, 540, 1500, 0.5, glow=0.5))
    if not behind: s.append(g)
    n = min(7, int(rounds) + (1 if u > 0 else 0))
    over = tag(f'परिक्रमा {n} / 7', 540, 420, popscale(t, tc - 0.4), 56) if u > 0 else ''
    over += tag('7 प्रणाम', 540, 580, popscale(t, tb), 50)
    return S.frame('circle', t, ''.join(s), over)


def scene_reason(t):
    a, b = SC['reason']['start'], SC['reason']['end']
    tm, tp, tv = when('माता-पिता', 'reason'), when('पृथ्वी', 'reason'), when('वेद')
    s = [kailash_day(t, 'g_re')]
    s.append('<circle cx="330" cy="1180" r="420" fill="url(#halo)" opacity=".8"/>')
    s.append(put(330, 1640, 0.72, ganesha(t, 'bless', look=6)))
    s.append(put(860, 1600, 0.4, parvati(t, look=-6)))
    s.append(place(720, 1600, 0.4, shiva_stand(t, look=-4)))
    # equation card: parents = earth
    k = clamp((t - tm) / 0.4) * (1 - clamp((t - tv + 0.2) / 0.4))
    if k > 0:
        s.append(f'<g opacity="{k:.2f}"><rect x="140" y="250" width="800" height="380" rx="40" fill="#FFF8E6" stroke="{O}" stroke-width="6"/>')
        s.append(place(260, 600, 0.3, shiva_stand(t)) + put(380, 600, 0.3, parvati(t)))
        ke = popscale(t, tp)
        s.append(f'<text x="560" y="480" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(130*ke)}" fill="#C8362E">=</text>')
        s.append(globe(780, 440, 130, t, 0.4, ke))
        s.append('</g>')
    kv = popscale(t, tv)
    if kv > 0:
        for i, (x, txt) in enumerate(((360, 'वेद'), (720, 'शास्त्र'))):
            kk = popscale(t, tv + 0.4 * i)
            s.append(f'<g transform="translate({x},{420+8*math.sin(t*3+i):.0f}) scale({kk:.3f})"><rect x="-150" y="-90" width="300" height="180" rx="20" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
                     f'<rect x="-170" y="-100" width="40" height="200" rx="16" fill="#C98A3A" stroke="#7A5232" stroke-width="5"/><rect x="130" y="-100" width="40" height="200" rx="16" fill="#C98A3A" stroke="#7A5232" stroke-width="5"/>'
                     f'<text x="0" y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#5A2A10">{txt}</text></g>')
    return S.frame('reason', t, ''.join(s))


def scene_agree(t):
    a = SC['agree']['start']
    tp, ts = when('प्रसन्न'), when('सच')
    s = [kailash_day(t, 'g_ag')]
    s.append(parents(t, 600, 1560, 0.6, look=-4, glow=0.4 + 0.5 * clamp((t - tp) / 0.8)))
    s.append(put(200, 1660, 0.46, ganesha(t, 'stand', look=6)))
    s.append(sparkles(t, seed=9, n=18, area=(300, 1000, 300, 1100)))
    s.append(petals(t, tp))
    over = tag('तुमने सच कहा', 600, 420, popscale(t, ts), 56)
    return S.frame('agree', t, ''.join(s), over)


def scene_wedding(t):
    a = SC['wedding']['start']
    tv, ts, tb, tk, tl = when('विश्वरूप'), when('सिद्धि'), when('बुद्धि'), when('क्षेम'), when('लाभ')
    s = [kailash_day(t, 'g_we')]
    s.append('<circle cx="540" cy="1160" r="480" fill="url(#halo)" opacity=".8"/>')
    # wedding canopy
    s.append(f'<rect x="120" y="560" width="30" height="1060" fill="#C98A3A" stroke="{O}" stroke-width="5"/><rect x="930" y="560" width="30" height="1060" fill="#C98A3A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M80 580 Q540 420 1000 580 L1000 620 Q540 470 80 620Z" fill="#E8402A" stroke="{O}" stroke-width="5"/>')
    for i in range(9):
        x = 140 + i * 100
        s.append(f'<path d="M{x} {600-40*math.sin((x-80)/920*math.pi):.0f} l0 {60+8*math.sin(t*3+i):.0f}" stroke="#F2A230" stroke-width="10" stroke-linecap="round"/>')
    s.append(put(540, 1620, 0.62, ganesha(t, 'bless') + garland(0, -780, 260, clamp((t - ts) / 0.5))))
    ks = clamp((t - ts + 0.2) / 0.5); kb = clamp((t - tb + 0.2) / 0.5)
    s.append(f'<g opacity="{ks:.2f}">{put(260 + 40 * (1 - ks), 1640, 0.56, siddhi(t, look=6))}</g>')
    s.append(f'<g opacity="{kb:.2f}">{put(820 - 40 * (1 - kb), 1640, 0.56, buddhi(t, look=-6))}</g>')
    s.append(petals(t, ts, seed=4, n=20))
    over = tag('सिद्धि', 260, 1100, popscale(t, ts), 50) + tag('बुद्धि', 820, 1100, popscale(t, tb), 50)
    over += tag('पुत्र: क्षेम', 330, 330, popscale(t, tk), 50, '#FFD54A') + tag('लाभ', 740, 330, popscale(t, tl), 50, '#FFD54A')
    over += source_card('प्रजापति विश्वरूप की पुत्रियाँ', popscale(t, tv) * (1 - clamp((t - tk + 0.3) / 0.3)), 330)
    return S.frame('wedding', t, ''.join(s), over)


def scene_back(t):
    a, b = SC['back']['start'], SC['back']['end']
    tl, ts, tk = when('लौटे'), when('दुखी'), when('क्रौंच')
    s = [kailash_day(t, 'g_ba', ('#2A140A', '#7A3A1A', '#C9765A'))]
    kk = clamp((t - tk + 0.4) / 0.8)
    s.append(f'<g opacity="{kk:.2f}">{krauncha(860, 1200, 0.9)}</g>')
    # landing peacock
    u = ease(clamp((t - a) / 1.8))
    if t < ts:
        x = 1100 - 600 * u; y = 400 + 1180 * u
        s.append(put(x, y, 0.55, peacock(t, 1 - u * 0.8, kartikeya(t, spear=True))))
    else:
        w = ease(clamp((t - tk) / 2.5))
        s.append(put(500 + 360 * w, 1620 - 380 * w, 0.62 * (1 - 0.55 * w), kartikeya_sad(t, look=4)))
        s.append(put(240 + 360 * w, 1640 - 380 * w, 0.4 * (1 - 0.55 * w), peacock(t, 0.0)))
    s.append(f'<g opacity="{0.6*(1-kk):.2f}">' + put(160, 1500, 0.3, ganesha(t, 'stand') + garland(0, -780, 260)) + '</g>')
    over = tag('क्रौंच पर्वत', 860, 520, popscale(t, tk), 52)
    return S.frame('back', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tv = when('विनायक चतुर्थी', 'today')
    s = [kailash_day(t, 'g_td')]
    s.append('<circle cx="540" cy="1150" r="500" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1600, 0.72, ganesha(t, 'bless', look=2, glow=0.4)))
    s.append(plate_modaks(860, 1560, 6, 0.8) + durva(180, 1600, 0.8))
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1760, 1.0, t, seed=i))
    s.append(petals(t, a, seed=7, n=18))
    over = tag('मार्गशीर्ष शुक्ल चतुर्थी', 540, 300, popscale(t, a + 0.3), 54)
    over += tag('13 दिसंबर 2026', 540, 440, popscale(t, a + 0.8), 46, '#FFD54A')
    kc = clamp((t - (b - 4.0)) / 0.5)
    over += source_card('शिव पुराण, रुद्र संहिता, कुमार खंड 19-20', kc, 620) if kc > 0 else ''
    return S.frame('today', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'rule': scene_rule, 'kartik': scene_kartik, 'think': scene_think,
          'circle': scene_circle, 'reason': scene_reason, 'agree': scene_agree, 'wedding': scene_wedding,
          'back': scene_back, 'today': scene_today}
