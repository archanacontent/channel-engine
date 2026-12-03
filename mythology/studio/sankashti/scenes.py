import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura

_spec = importlib.util.spec_from_file_location('gscenes', '/home/claude/ganesha/scenes.py')
gs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(gs)
ganesha = gs.ganesha
_d = importlib.util.spec_from_file_location('dscenes', '/home/claude/draupadi/scenes.py')
ds = importlib.util.module_from_spec(_d); _d.loader.exec_module(ds)
krishna = ds.krishna

S = Story('/home/claude/sankashti/timing.json')
SC, when, TM = S.SC, S.when, S.TM
NIGHT = ('#0E0A2A', '#24184A', '#4A2E6A')


def night(t, gid, cols=NIGHT, dim=1.0, seed=1):
    s = [sky(*cols, gid)]
    st = stars(t, seed=seed, ymax=1100)
    s.append(f'<g opacity="{dim:.2f}">{st}</g>')
    return ''.join(s)


def kailash(t):
    return ('<path d="M0 1180 L220 880 L360 990 L540 700 L720 990 L860 860 L1080 1120 V1300 H0Z" fill="#3E3A6A"/>'
            '<path d="M470 800 L540 700 L610 800 L580 790 L540 760 L500 790Z" fill="#E8EEF8"/>'
            '<path d="M0 1260 Q540 1180 1080 1260 V1920 H0Z" fill="#4A3A5A"/>')


def chandra(x, y, r, t, mood='calm', phase=0.0, bright=1.0, cut=None, mid='m1'):
    """moon with a face. phase 0 = full, 1 = new (shadow slides across)."""
    sh = 6 * math.sin(t * 22) if mood == 'laugh' else 0
    x = x + sh
    g = [f'<g opacity="{0.35+0.65*bright:.2f}">']
    g.append(f'<circle cx="{x:.0f}" cy="{y}" r="{r*2.2*bright:.0f}" fill="url(#moonglow)"/>')
    mask = ''
    if phase > 0:
        off = 2.05 * r * (1 - phase)
        mask = (f'<defs><mask id="{mid}"><rect x="{x-r*3:.0f}" y="{y-r*3:.0f}" width="{r*6:.0f}" height="{r*6:.0f}" fill="#fff"/>'
                f'<circle cx="{x-off:.0f}" cy="{y}" r="{r*1.02:.0f}" fill="#000"/></mask></defs>')
        g.append(mask)
        g.append(f'<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#2A2050" opacity=".55"/>')
        g.append(f'<g mask="url(#{mid})">')
    g.append(f'<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="#FFF4D2" stroke="{O}" stroke-width="5"/>')
    g.append(f'<circle cx="{x-r*0.45:.0f}" cy="{y-r*0.5:.0f}" r="{r*0.12:.0f}" fill="#EFE2BC"/><circle cx="{x+r*0.5:.0f}" cy="{y+r*0.45:.0f}" r="{r*0.09:.0f}" fill="#EFE2BC"/>')
    ey = y - r * 0.12
    for ex in (x - r * 0.3, x + r * 0.3):
        if mood == 'laugh':
            g.append(f'<path d="M{ex-r*0.12:.0f} {ey:.0f} q{r*0.12:.0f} {-r*0.14:.0f} {r*0.24:.0f} 0" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
        elif mood == 'sad':
            g.append(f'<path d="M{ex-r*0.12:.0f} {ey-r*0.04:.0f} q{r*0.12:.0f} {r*0.1:.0f} {r*0.24:.0f} 0" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
            g.append(f'<path d="M{ex-r*0.14:.0f} {ey-r*0.2+(r*0.06 if ex>x else -r*0.0):.0f} L{ex+r*0.14:.0f} {ey-r*0.2+(0 if ex>x else r*0.06):.0f}" stroke="{O}" stroke-width="5" stroke-linecap="round"/>')
        else:
            g.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{r*0.06:.0f}" fill="{O}"/>')
    my = y + r * 0.32
    if mood == 'laugh':
        g.append(f'<path d="M{x-r*0.32:.0f} {my-r*0.06:.0f} Q{x:.0f} {my+r*0.42:.0f} {x+r*0.32:.0f} {my-r*0.06:.0f}Z" fill="#7A2A3A" stroke="{O}" stroke-width="5"/>')
    elif mood == 'sad':
        g.append(f'<path d="M{x-r*0.2:.0f} {my+r*0.08:.0f} Q{x:.0f} {my-r*0.1:.0f} {x+r*0.2:.0f} {my+r*0.08:.0f}" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
    else:
        g.append(f'<path d="M{x-r*0.2:.0f} {my:.0f} Q{x:.0f} {my+r*0.14:.0f} {x+r*0.2:.0f} {my:.0f}" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
    for cx in (x - r * 0.52, x + r * 0.52):
        g.append(f'<circle cx="{cx:.0f}" cy="{my-r*0.08:.0f}" r="{r*0.1:.0f}" fill="#F7B0A0" opacity=".6"/>')
    if phase > 0: g.append('</g>')
    g.append('</g>')
    return ''.join(g)


def mouse(x, y, s, t, scared=0.0, run=0.0, flip=1):
    hop = -abs(math.sin(t * 14)) * 18 * run - 60 * scared
    g = f'<g transform="translate({x:.0f},{y+hop:.0f}) scale({s*flip:.2f} {s:.2f})">'
    g += f'<path d="M-120 -40 Q-220 -60 -240 -150" fill="none" stroke="{O}" stroke-width="12" stroke-linecap="round"/><path d="M-120 -40 Q-220 -60 -240 -150" fill="none" stroke="#B89A8A" stroke-width="6" stroke-linecap="round"/>'
    for lx in (-70, 60):
        g += f'<ellipse cx="{lx}" cy="-6" rx="30" ry="14" fill="#9A7A6A" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="0" cy="-80" rx="140" ry="86" fill="#A88A7A" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="130" cy="-150" r="44" fill="#A88A7A" stroke="{O}" stroke-width="5"/><circle cx="130" cy="-150" r="24" fill="#F2B8B0"/>'
    g += f'<ellipse cx="170" cy="-100" rx="70" ry="52" fill="#A88A7A" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="236" cy="-104" r="12" fill="#E87A8A" stroke="{O}" stroke-width="3"/>'
    er = 14 + 6 * scared
    g += f'<circle cx="184" cy="-118" r="{er:.0f}" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{188+4*scared:.0f}" cy="-118" r="7" fill="{O}"/>'
    g += f'<path d="M-10 -160 Q30 -200 80 -170" fill="none" stroke="#C8362E" stroke-width="16" stroke-linecap="round"/>'
    return g + '</g>'


def snake(x, y, s, t, k=1.0, rear=0.0):
    if k <= 0: return ''
    w = math.sin(t * 5)
    body = f'M-200 0 Q-150 {-40*w:.0f} -100 0 T0 0 T100 0 Q130 {-30-120*rear:.0f} 150 {-60-160*rear:.0f}'
    hx, hy = 150, -60 - 160 * rear
    g = f'<g opacity="{k:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<path d="{body}" fill="none" stroke="{O}" stroke-width="40" stroke-linecap="round"/><path d="{body}" fill="none" stroke="#3E9A4A" stroke-width="30" stroke-linecap="round"/>'
    g += f'<ellipse cx="{hx}" cy="{hy:.0f}" rx="40" ry="28" fill="#3E9A4A" stroke="{O}" stroke-width="5"/><circle cx="{hx+12}" cy="{hy-8:.0f}" r="7" fill="#FFE04A" stroke="{O}" stroke-width="2"/>'
    g += f'<path d="M{hx+38} {hy+4:.0f} l26 -4 m-26 4 l26 10" stroke="#D9363E" stroke-width="4"/>'
    return g + '</g>'


def modak(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})"><path d="M-30 14 Q-34 -10 0 -44 Q34 -10 30 14 Q0 24 -30 14Z" fill="#F8E6C0" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-14 12 Q-12 -14 0 -40 M14 12 Q12 -14 0 -40" fill="none" stroke="#D9B880" stroke-width="3"/></g>')


def tusk(x, y, s, rot):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})"><path d="M-60 0 Q0 -30 70 -6 Q0 14 -60 12Z" fill="#FFF8E6" stroke="{O}" stroke-width="5"/></g>')


def jewel(x, y, s, k, t):
    if k <= 0: return ''
    r = 70 + 10 * math.sin(t * 5)
    return (f'<g transform="translate({x},{y}) scale({s*k:.2f})"><circle r="{r*2.4:.0f}" fill="url(#cursglow)"/>'
            f'<path d="M0 -70 L60 -20 L36 60 L-36 60 L-60 -20Z" fill="#E8304A" stroke="{O}" stroke-width="6"/><path d="M0 -70 L20 -20 L0 60 L-20 -20Z" fill="#FF8A9A" opacity=".7"/>'
            + spark(-40, -60, 22, 0.5 + 0.5 * math.sin(t * 7)) + spark(50, 40, 16, 0.5 + 0.5 * math.cos(t * 6)) + '</g>')


def lota(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-40 -20 Q-56 30 0 44 Q56 30 40 -20 Q20 -34 30 -50 L-30 -50 Q-20 -34 -40 -20Z" fill="#D9A23A" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-36" y="-60" width="72" height="14" rx="6" fill="#E8B84A" stroke="{O}" stroke-width="4"/></g>')


def plate_modaks(x, y, n, s=1.0):
    g = f'<ellipse cx="{x}" cy="{y+20}" rx="{170*s:.0f}" ry="{40*s:.0f}" fill="#D9DEE6" stroke="{O}" stroke-width="5"/>'
    pos = [(-90, 0), (-30, 4), (30, 4), (90, 0), (-60, -40), (0, -40), (60, -40), (-30, -80), (30, -80), (0, -118)]
    for i, (dx, dy) in enumerate(pos[:n]):
        g += modak(x + dx * s, y + dy * s, s)
    return g


def durva(x, y, s):
    return f'<g transform="translate({x},{y}) scale({s})">' + ''.join(
        f'<path d="M0 0 Q{a*0.6:.0f} -60 {a:.0f} -120" fill="none" stroke="#3E9A4A" stroke-width="8" stroke-linecap="round"/>' for a in (-50, -20, 0, 24, 52)) + '</g>'


# ---------------- scenes ----------------

def scene_hook(t):
    s = [night(t, 'g_hk', ('#1A0A1E', '#4A1230', '#7A2A3A')), kailash(t)]
    s.append('<circle cx="760" cy="420" r="300" fill="url(#cursglow)"/>')
    tq = when('चंद्रमा को श्राप')
    k = clamp((t - tq) / 3.0)
    s.append(chandra(760, 420, 150, t, 'sad' if t > tq + 0.4 else 'calm', phase=0.55 * ease(k), mid='mhk'))
    s.append(put(330, 1560, 0.78, ganesha(t, 'curse', mood='angry', look=6)))
    # tusk flying from Ganesha toward moon
    u = clamp((t - tq) / 0.9)
    if 0 < u < 1:
        x = 560 + (700 - 560) * u; y = 1000 - 520 * u + 120 * math.sin(u * math.pi) * -1
        s.append(tusk(x, y, 1.1, -40 + 540 * u))
    if u >= 1:
        s.append(sparkles(t, seed=4, n=10, area=(620, 900, 280, 560)))
    over = ''
    te = when('संकष्टी चतुर्थी')
    over += tag('?', 900, 900, popscale(t, te), 120, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_feast(t):
    a, b = SC['feast']['start'], SC['feast']['end']
    s = [sky('#3A2A6A', '#8A4A7A', '#E89A6A', 'g_fe'), kailash(t)]
    s.append('<circle cx="540" cy="1100" r="420" fill="url(#halo)" opacity=".8"/>')
    s.append(put(420, 1620, 0.78, ganesha(t, 'bless', look=6)))
    tm = when('मोदक', 'feast')
    eaten = int(clamp((t - tm) / 2.4) * 8)
    s.append(plate_modaks(800, 1500, 10 - eaten, 1.0))
    # a modak flying from plate to Ganesha's trunk
    ph = ((t - tm) % 0.3) / 0.3
    if tm < t < tm + 2.4:
        s.append(modak(800 - 330 * ph, 1400 - 280 * ph - 120 * math.sin(ph * math.pi), 0.9, ph * 300))
    tmu = when('मूषक', 'feast')
    xm = -200 + 420 * ease(clamp((t - tmu + 0.3) / 1.2))
    s.append(mouse(xm, 1700, 0.85, t, run=1 - clamp((t - tmu - 0.9) / 0.3)))
    return S.frame('feast', t, ''.join(s))


def scene_fall(t):
    s = [night(t, 'g_fa'), kailash(t)]
    s.append(moon_small := chandra(880, 300, 80, t, 'calm', mid='mfa'))
    ts, tf, tb = when('साँप'), when('गिर पड़े'), when('मोदक बिखर')
    tg, tbelt = when('मोदक समेटे'), when('पेट पर बाँध')
    fall = ease(clamp((t - tf) / 0.5)) * (1 - ease(clamp((t - tg) / 0.6)))
    # snake
    rear = clamp((t - ts) / 0.4)
    belt = t > tbelt
    if not belt:
        s.append(snake(800, 1720, 0.9, t, clamp((t - ts + 0.6) / 0.4), rear))
    # mouse: walking in, scared jump, runs back
    scared = clamp((t - when('डर', 'fall')) / 0.25) * (1 - clamp((t - tf - 1.0) / 0.4))
    xm = 300 + 120 * ease(clamp((t - SC['fall']['start']) / 1.5))
    s.append(mouse(xm, 1820, 0.6, t, scared=scared, run=1 - clamp((t - ts) / 0.3)))
    # Ganesha: tilt and drop
    gx, gy = 470, 1640
    rot = -70 * fall
    g = ganesha(t, 'stand', mood='smile' if fall < 0.5 else 'smile', look=-6 if t > tg else 4)
    if belt:
        bk = clamp((t - tbelt) / 0.5)
        # snake tied around the belly (belly centre at y=-310 for stand pose)
        g += (f'<g opacity="{bk:.2f}"><path d="M-125 -300 Q0 -250 125 -300" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round"/>'
              f'<path d="M-125 -300 Q0 -250 125 -300" fill="none" stroke="#3E9A4A" stroke-width="24" stroke-linecap="round"/>'
              f'<ellipse cx="140" cy="-320" rx="34" ry="24" fill="#3E9A4A" stroke="{O}" stroke-width="5"/><circle cx="150" cy="-328" r="6" fill="#FFE04A"/></g>')
    s.append(f'<g transform="translate({gx},{gy+60*fall:.0f}) rotate({rot:.1f} 0 -40)">{put(0, 0, 0.62, g)}</g>')
    # modaks spill and gather back
    rnd = random.Random(7)
    spill = clamp((t - tb) / 0.7)
    back = clamp((t - tg) / 0.9)
    if spill > 0 and back < 1:
        for i in range(12):
            ang = -math.pi * rnd.random(); dist = 180 + 200 * rnd.random()
            sx, sy = gx - 60, gy - 200
            ex, ey = sx + dist * math.cos(ang) * 1.4, gy + 160 + 40 * rnd.random()
            u = ease(spill) * (1 - ease(back))
            x = sx + (ex - sx) * u; y = sy + (ey - sy) * u - 160 * math.sin(u * math.pi)
            s.append(modak(x, y, 0.8, u * 400 + i * 30))
    over = ''
    if belt:
        over += tag('सर्प-मेखला', 540, 500, popscale(t, tbelt + 0.4), 54)
    return S.frame('fall', t, ''.join(s), over)


def scene_laugh(t):
    s = [night(t, 'g_la'), kailash(t)]
    tl = when('हँस पड़े')
    s.append(chandra(560, 560, 230 + 20 * ease(clamp((t - SC['laugh']['start']) / 2)), t, 'laugh' if t > tl - 0.4 else 'calm', mid='mla'))
    g = ganesha(t, 'stand', look=8)
    g += f'<path d="M-125 -300 Q0 -250 125 -300" fill="none" stroke="{O}" stroke-width="34" stroke-linecap="round"/><path d="M-125 -300 Q0 -250 125 -300" fill="none" stroke="#3E9A4A" stroke-width="24" stroke-linecap="round"/>'
    s.append(put(300, 1700, 0.55, g))
    over = ''
    for i, (x, y) in enumerate([(240, 420), (860, 380), (880, 860), (200, 820)]):
        k = popscale(t, tl + i * 0.35)
        if k > 0:
            over += f'<text x="{x}" y="{y + 10*math.sin(t*6+i):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{int(84*k)}" fill="#FFE7B0" stroke="{O}" stroke-width="8" paint-order="stroke">हा हा</text>'
    return S.frame('laugh', t, ''.join(s), over)


def scene_curse(t):
    ttooth, tthrow = when('एक दाँत'), when('फेंका')
    twane, tglow, tdev = when('घटते'), when('चमक चली'), when('घबरा')
    dim = 1 - 0.75 * clamp((t - tglow) / 1.2)
    s = [night(t, 'g_cu', ('#1A0A1E', '#3A1030', '#6A2234'), dim=dim), kailash(t)]
    phase = 0.82 * ease(clamp((t - twane) / 3.2))
    s.append(chandra(770, 430, 150, t, 'sad' if t > tthrow + 0.6 else 'laugh', phase=phase, bright=dim, mid='mcu'))
    s.append('<circle cx="330" cy="1100" r="380" fill="url(#cursglow)"/>')
    s.append(put(330, 1680, 0.72, ganesha(t, 'curse', mood='angry', look=6)))
    u = clamp((t - tthrow) / 0.8)
    if t > ttooth and u < 1:
        if u <= 0:
            s.append(tusk(560, 1060, 1.0, -30))
        else:
            x = 560 + 210 * u; y = 1060 - 630 * u
            s.append(tusk(x, y, 1.0, -30 + 720 * u))
    if 1 <= u and t < tthrow + 1.5:
        s.append(sparkles(t, seed=5, n=12, area=(620, 920, 280, 580)))
    if t > tdev - 0.3:
        k = clamp((t - tdev + 0.3) / 0.5)
        for i, x in enumerate((700, 920)):
            s.append(f'<g opacity="{k:.2f}">{put(x, 1760, 0.42, asura(t, "#E8B88A", "#E2A93B" if i else "#3E6FB5", "pray", headwear="crown", seed=i))}</g>')
    return S.frame('curse', t, ''.join(s))


def scene_mercy(t):
    tsorry, tsoft, twax = when('क्षमा'), when('हल्का'), when('बढ़ेंगे')
    tnight = when('गणेश चतुर्थी की रात')
    s = [night(t, 'g_me', ('#141238', '#2E2260', '#5A3A7A')), kailash(t)]
    s.append('<circle cx="330" cy="1120" r="420" fill="url(#halo)" opacity="{:.2f}"/>'.format(0.2 + 0.7 * clamp((t - tsoft) / 0.8)))
    s.append(put(330, 1680, 0.72, ganesha(t, 'bless' if t > tsoft - 0.2 else 'stand', look=6)))
    bow = clamp((t - tsorry) / 0.6)
    br = 0.4 + 0.6 * clamp((t - tsoft) / 1.0)
    s.append(chandra(780, 700 + 120 * bow, 150, t, 'sad' if t < tsoft + 0.5 else 'calm', phase=0.6 * (1 - clamp((t - tsoft) / 1.2)), bright=br, mid='mme'))
    over = ''
    # moon cycle strip: waning then waxing
    kc = clamp((t - when('घटेंगे', 'mercy')) / 0.4) * (1 - clamp((t - tnight + 0.2) / 0.4))
    if kc > 0:
        cyc = (t - when('घटेंगे', 'mercy')) * 1.4
        over += f'<g opacity="{kc:.2f}"><rect x="90" y="300" width="900" height="200" rx="30" fill="#1A1238" opacity=".75" stroke="#FFD54A" stroke-width="4"/>'
        for i in range(5):
            ph = (math.sin(cyc + i * 0.9) * 0.5 + 0.5) * 0.9
            over += chandra(190 + i * 175, 400, 62, t, 'calm', phase=ph, mid=f'mc{i}')
        over += '</g>'
    over += tag('भाद्रपद शुक्ल चतुर्थी', 540, 420, popscale(t, tnight), 58)
    return S.frame('mercy', t, ''.join(s), over)


def scene_krishna(t):
    tk, tsee, tmani, tacc = when('श्रीकृष्ण'), when('चाँद देख'), when('स्यमंतक मणि'), when('झूठा आरोप')
    s = [night(t, 'g_kr', ('#0E1438', '#1E2E6A', '#3A4A8A'))]
    s.append('<rect x="0" y="1080" width="1080" height="840" fill="#5A4A7A"/>')
    for x in (120, 960):
        s.append(f'<rect x="{x-36}" y="380" width="72" height="720" fill="#E8D8B0" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M50 380 L1030 380 L1030 330 Q540 250 50 330Z" fill="#E8C060" stroke="{O}" stroke-width="5"/>')
    s.append(chandra(760, 560, 90, t, 'calm', bright=1.0, mid='mkr'))
    s.append(put(380, 1720, 0.72, krishna(t, pose='point' if t > tsee else 'stand', mood='smile')))
    s.append(jewel(540, 900, 1.0, popscale(t, tmani), t))
    if t > tacc - 0.2:
        k = clamp((t - tacc + 0.2) / 0.4)
        for i, x in enumerate((780, 960)):
            s.append(f'<g opacity="{k:.2f}">{put(x, 1800, 0.5, asura(t, "#D9A877", "#8E4AA6" if i else "#B0174A", "raise", seed=i+3, look=-6))}</g>')
    over = source_card('मणि प्रसंग: भागवत पुराण 10.56', popscale(t, tmani + 0.3), 300)
    return S.frame('krishna', t, ''.join(s), over)


def scene_sankashti(t):
    a = SC['sankashti']['start']
    tul, tvrat, tdar, targh = when('उल्टा'), when('व्रत', 'sankashti'), when('दर्शन'), when('पूरा')
    s = [night(t, 'g_sa', ('#101848', '#3A2A6A', '#8A4A6A'))]
    rise = ease(clamp((t - tdar + 0.8) / 1.6))
    s.append(chandra(760, 900 - 480 * rise, 110, t, 'calm', mid='msa'))
    s.append('<path d="M0 1000 Q540 940 1080 1000 V1920 H0Z" fill="#3A2A4A"/>')
    s.append('<path d="M0 1240 L1080 1240 V1920 H0Z" fill="#5A3A3A"/>')
    # small altar with Ganesha, durva, modak
    s.append(f'<rect x="640" y="1500" width="340" height="40" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>')
    s.append(put(810, 1500, 0.28, ganesha(t, 'bless')))
    s.append(durva(700, 1500, 0.6) + modak(930, 1490, 0.8))
    w = woman(t, '#C98F62', '#D9363E', '#E2A93B', pose='serve', look=6, seed=3)
    w += lota(170, -520, 1.0)
    st = clamp((t - targh + 0.3) / 0.5)
    if st > 0:
        L = 600
        w += (f'<path d="M200 -530 Q300 -500 320 -300 Q330 -150 320 0" fill="none" stroke="#9AD8F0" stroke-width="16" stroke-linecap="round" '
              f'stroke-dasharray="{L}" stroke-dashoffset="{L*(1-st):.0f}" opacity=".9"/>')
    s.append(put(330, 1700, 0.78, w))
    over = tag('कृष्ण पक्ष चतुर्थी', 540, 300, popscale(t, a + 0.3), 58)
    over += tag('चंद्र दर्शन + अर्घ्य', 540, 470, popscale(t, tdar), 52)
    return S.frame('sankashti', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    tr = when('चंद्रोदय')
    s = [night(t, 'g_td', ('#141238', '#3A2A6A', '#C9765A'))]
    rise = ease(clamp((t - tr + 0.5) / 2.0))
    s.append(chandra(800, 820 - 420 * rise, 110, t, 'calm', mid='mtd'))
    s.append('<path d="M0 1100 Q540 1040 1080 1100 V1920 H0Z" fill="#B8603A"/>')
    s.append('<circle cx="430" cy="1240" r="440" fill="url(#halo)" opacity=".8"/>')
    s.append(put(430, 1720, 0.78, ganesha(t, 'bless', look=4)))
    s.append(plate_modaks(850, 1600, 6, 0.8) + durva(160, 1690, 0.8))
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1830, 1.0, t, seed=i))
    over = tag('चंद्रोदय लगभग 7:57 PM', 540, 300, popscale(t, tr), 58)
    over += tag('उत्तर भारत · शहर के अनुसार समय बदलेगा', 540, 440, popscale(t, tr + 0.6), 38)
    kc = clamp((t - (b - 4.0)) / 0.5)
    over += source_card('मूल कथा: मुद्गल पुराण, स्कंद पुराण आधारित परंपरा', kc, 600) if kc > 0 else ''
    return S.frame('today', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'feast': scene_feast, 'fall': scene_fall, 'laugh': scene_laugh, 'curse': scene_curse,
          'mercy': scene_mercy, 'krishna': scene_krishna, 'sankashti': scene_sankashti, 'today': scene_today}
