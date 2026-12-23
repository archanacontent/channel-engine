import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sm = _load('smscenes', '/home/claude/somnath/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_sk = _load('skscenes', '/home/claude/skanda/scenes.py')
_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_dh = _load('dhscenes', '/home/claude/dhanush/scenes.py')
daksha, deva, yajna = _sm.daksha, _sm.deva, _br.yajna
vishnu, kamadeva, chakra = _pr.vishnu, _sk.kamadeva, _dr.chakra
koch_king = lambda t, **kw: _dh.king(t, 3, **kw)

S = Story('/home/claude/kamakhya/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# devi palette (brand.yaml): a Shakti pitha; the previous video (24 gurus) used sages
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
DUSK = ('#2A0A1A', '#5A1A3A', '#C8603A')
CAVE = ('#1A0A0E', '#2A1218', '#3A1A20')


# ---------------- characters and props (reusable) ----------------
def sati(t, **kw):
    """Sati: red saree with a gold border, no crown."""
    return woman(t, '#F2C79A', '#C8202E', '#E2A93B', **kw)


def sati_lying(t, s=1.0):
    """Sati's body held horizontally, eyes closed. Centre of the body at 0,0, head to the left."""
    return f'<g transform="scale({s:.2f}) rotate(-90) translate(0 400)">{sati(t, pose="stand", mouth="sad")}</g>'


def nilachal_temple(x, y, s, t, glow=0.0, door=1.0):
    """Kamakhya temple in the Nilachal style: a beehive dome on a square base, ribbed, with a gold finial.
    Base centre at x,y. door 0..1 (0 shut)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if glow: g += f'<ellipse cx="0" cy="-360" rx="{420+20*math.sin(t*2):.0f}" ry="460" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<rect x="-280" y="-200" width="560" height="200" fill="#E8D2A8" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-300" y="-230" width="600" height="40" fill="#C8A070" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-200 -230 Q-230 -520 0 -640 Q230 -520 200 -230Z" fill="#E8D2A8" stroke="{O}" stroke-width="6"/>'
    for k in range(-3, 4):
        g += f'<path d="M{k*52} -230 Q{k*40} -500 0 -636" fill="none" stroke="#B8946A" stroke-width="6"/>'
    for yy in (-300, -380, -460, -540):
        w = 200 * math.sqrt(max(0.05, 1 - ((yy + 230) / -410) ** 2))
        g += f'<path d="M{-w:.0f} {yy} Q0 {yy-18} {w:.0f} {yy}" fill="none" stroke="#B8946A" stroke-width="5"/>'
    g += f'<path d="M0 -640 V-720" stroke="{O}" stroke-width="8"/><circle cx="0" cy="-700" r="22" fill="#F2C230" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M0 -720 l70 16 l-70 16z" fill="#D9363E" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M-70 0 V-130 Q0 -200 70 -130 V0Z" fill="#3A1A1A" stroke="{O}" stroke-width="6"/>'
    if door < 1:
        dw = 70 * (1 - door)
        g += f'<rect x="-70" y="-150" width="{dw:.0f}" height="150" fill="#8A5A2E" stroke="{O}" stroke-width="4"/><rect x="{70-dw:.0f}" y="-150" width="{dw:.0f}" height="150" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    for sx in (-200, 200):
        g += f'<path d="M{sx-50} -200 V-300 Q{sx} -340 {sx+50} -300 V-200Z" fill="#E8D2A8" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def nilachal_bg(t, gid, cols=SKY, river=True):
    s = [sky(*cols, gid)]
    s.append('<path d="M-80 1260 Q160 820 540 780 Q900 800 1160 1260Z" fill="#2E4A2E" stroke="#1A2A1A" stroke-width="5"/>')
    for i, (x, y) in enumerate(((160, 1150), (300, 980), (780, 960), (930, 1120), (420, 900), (660, 880))):
        s.append(f'<circle cx="{x}" cy="{y}" r="{48+10*(i%3)}" fill="#3E6A3A" stroke="#1A2A1A" stroke-width="4"/>')
    s.append(f'<rect x="0" y="1250" width="1080" height="670" fill="{GROUND}"/>')
    if river:
        s.append('<path d="M0 1500 Q300 1440 540 1500 T1080 1480 V1620 Q760 1580 540 1640 T0 1620Z" fill="url(#river)"/>')
        for k in range(4):
            off = (t * 50 + k * 260) % 1200 - 100
            s.append(f'<path d="M{off:.0f} {1550+k*14} q40 -10 80 0" fill="none" stroke="#E6F4FF" stroke-width="4" opacity=".7"/>')
    return ''.join(s)


def yoni_stone(x, y, s, t, wet=1.0, cloth=0.0, glow=0.0):
    """The sanctum stone: a dark cleft rock in a hollow, spring water welling and flowing. cloth 0..1 lays a red cloth."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    if glow: g += f'<ellipse cx="0" cy="-60" rx="360" ry="200" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<ellipse cx="0" cy="20" rx="300" ry="70" fill="#4A5A6A" stroke="{O}" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="20" rx="260" ry="54" fill="url(#river)" opacity="{0.4+0.5*wet:.2f}"/>'
    g += f'<path d="M-200 10 Q-210 -150 -60 -170 Q0 -100 60 -170 Q210 -150 200 10 Q0 40 -200 10Z" fill="#5A3A3A" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M0 -110 Q-24 -40 0 20 Q24 -40 0 -110Z" fill="#2A1218" stroke="{O}" stroke-width="4"/>'
    if wet > 0:
        for i in range(3):
            u = (t * 0.7 + i / 3) % 1
            g += f'<ellipse cx="0" cy="20" rx="{40+200*u:.0f}" ry="{10+40*u:.0f}" fill="none" stroke="#E6F4FF" stroke-width="3" opacity="{wet*(1-u):.2f}"/>'
        g += f'<path d="M0 -100 Q-6 -40 0 10" stroke="#BFEBFF" stroke-width="6" fill="none" opacity="{0.6*wet:.2f}" stroke-dasharray="14 10" stroke-dashoffset="{-t*60:.0f}"/>'
    if cloth > 0:
        g += f'<path d="M-190 {-160+60*(1-cloth):.0f} Q0 {-200+60*(1-cloth):.0f} 190 {-160+60*(1-cloth):.0f} L200 0 Q0 30 -200 0Z" fill="#C8202E" stroke="{O}" stroke-width="5" opacity="{cloth:.2f}"/>'
    g += f'<path d="M-130 -10 l20 -30 l20 30Z M110 -10 l20 -30 l20 30Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def cave_bg(t, gid, light=1.0):
    s = [sky(*CAVE, gid)]
    s.append(f'<path d="M0 0 H1080 V700 Q900 560 540 540 Q180 560 0 700Z" fill="#120608"/>')
    s.append(f'<path d="M0 1920 V1300 Q200 1160 540 1150 Q880 1160 1080 1300 V1920Z" fill="#2A1A1A"/>')
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1240, 1.6, t, seed=i))
    s.append(f'<ellipse cx="540" cy="1100" rx="{520*light:.0f}" ry="{420*light:.0f}" fill="url(#lampglow)" opacity=".7"/>')
    # steps going down
    for k in range(4):
        s.append(f'<rect x="{360-k*30}" y="{700+k*60}" width="{360+k*60}" height="24" fill="#4A2A2A" stroke="#1A0A0E" stroke-width="3" opacity=".8"/>')
    return ''.join(s)


def pieces(t, t0, n=8, seed=3):
    """Glowing pieces falling from the sky onto distant hills after t0."""
    if t < t0: return ''
    r = random.Random(seed); g = ''
    for i in range(n):
        d = r.uniform(0, 1.6); u = clamp((t - t0 - d) / 1.4)
        if u <= 0: continue
        x0 = 540 + r.uniform(-100, 100); x1 = r.uniform(90, 990); y1 = r.uniform(1150, 1400)
        x = x0 + (x1 - x0) * u; y = 500 + (y1 - 500) * ease(u)
        g += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{30 if u<1 else 22+4*math.sin(t*5+i):.0f}" fill="url(#halo)"/><circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#FFF3C4"/>'
    return g


def calendar_card(x, y, k, month='जून', sub='अंबुबाची'):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><rect x="-150" y="-150" width="300" height="300" rx="24" fill="#FFF8E6" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-150" y="-150" width="300" height="90" rx="24" fill="#C8202E" stroke="{O}" stroke-width="6"/>'
            f'<text y="-88" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="50" fill="#FFF">{month}</text>'
            f'<text y="40" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="52" fill="#5A1A2A">{sub}</text></g>')


def day_dots(n_closed, k=1.0, y=640):
    """Four day tiles: the first three shut (lock), the fourth open."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    for i in range(4):
        x = 240 + i * 200; on = i < n_closed
        col = '#5A1A2A' if i < 3 else '#2E7D4F'
        g += f'<rect x="{x-80}" y="{y-80}" width="160" height="160" rx="20" fill="{col if on else "#3A2A3A"}" stroke="#FFD54A" stroke-width="5"/>'
        g += f'<text x="{x}" y="{y+22}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#FFE7B0">{i+1}</text>'
    return g + '</g>'


def ash(x, y, t, k):
    if k <= 0: return ''
    r = random.Random(5); g = ''
    for i in range(18):
        dx = r.uniform(-120, 120); u = (t * 0.4 + r.random()) % 1
        g += f'<circle cx="{x+dx+20*math.sin(t*2+i):.0f}" cy="{y-500*u:.0f}" r="{6+r.random()*8:.0f}" fill="#8A8A8A" opacity="{k*(1-u)*0.8:.2f}"/>'
    return g


def third_eye_beam(x0, y0, x1, y1, k, t):
    if k <= 0: return ''
    w = 18 + 6 * math.sin(t * 30)
    return (f'<line x1="{x0}" y1="{y0}" x2="{x0+(x1-x0)*k:.0f}" y2="{y0+(y1-y0)*k:.0f}" stroke="#FF8A3D" stroke-width="{w+16:.0f}" opacity=".4" stroke-linecap="round"/>'
            f'<line x1="{x0}" y1="{y0}" x2="{x0+(x1-x0)*k:.0f}" y2="{y0+(y1-y0)*k:.0f}" stroke="#FFF3C4" stroke-width="{w:.0f}" stroke-linecap="round"/>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tm, tk = when('मूर्ति', 'hook'), when('किस रूप')
    s = [nilachal_bg(t, 'g_hk')]
    s.append(nilachal_temple(540, 1300, 0.9, t, glow=0.5))
    if t > tm:
        k = popscale(t, tm + 0.2)
        if k > 0: s.append(f'<g transform="translate(540,560) scale({k:.2f})"><circle r="120" fill="#3C2668" stroke="#FFD54A" stroke-width="8"/>'
                            f'<text y="50" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="150" fill="#FFD54A">?</text></g>')
    over = tag('मूर्ति नहीं?', 540, 330, popscale(t, tm) * (1 - clamp((t - tk + 0.2) / 0.3)), 64, '#FFD54A')
    if t > tk: over += tag('किस रूप में पूजा?', 540, 330, popscale(t, tk), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_place(t):
    a, b = SC['place']['start'], SC['place']['end']
    tg, tn, tk, ts = when('गुवाहाटी'), when('नीलाचल', 'place'), when('कामाख्या', 'place'), when('शक्तिपीठों')
    s = [nilachal_bg(t, 'g_pl')]
    s.append(nilachal_temple(540, 1000 + 40 * (1 - ease(clamp((t - a) / 1.5))), 0.55, t, glow=0.3))
    for i in range(3):
        u = ((t - a) * 0.12 + i / 3) % 1
        s.append(f'<path d="M{-100+1300*u:.0f} {1560+i*8} q30 -14 60 0 q-30 14 -60 0Z" fill="#8A5A2E" stroke="{O}" stroke-width="3"/>')
    over = tag('गुवाहाटी, असम', 540, 300, popscale(t, tg), 52) if t < tn else tag('नीलाचल पहाड़ी', 540, 300, popscale(t, tn), 52)
    if t > tk and t < ts: over += tag('कामाख्या मंदिर', 540, 440, popscale(t, tk), 56, '#FFD54A')
    if t > ts: over += tag('51 शक्तिपीठ', 540, 440, popscale(t, ts), 60, '#FFD54A')
    return S.frame('place', t, ''.join(s), over)


def scene_daksha(t):
    a, b = SC['daksha']['start'], SC['daksha']['end']
    ty, ti, tsat = when('यज्ञ', 'daksha'), when('अपमान'), when('सती', 'daksha')
    s = [sky(*DUSK, 'g_dk'), f'<rect x="0" y="1250" width="1080" height="670" fill="#6A3A2A"/>']
    s.append(yajna(540, 1450, t, 1.6))
    s.append(put(220, 1860, 0.78, daksha(t, 'raise' if t > ti else 'stand', expr='evil' if t > ti else 'calm', look=4)))
    for i, x in enumerate((420, 660)):
        s.append(put(x, 1900, 0.5, deva(t, i, 'stand')))
    if t > tsat - 0.5:
        k = ease(clamp((t - tsat + 0.5) / 0.6))
        fade = 1 - ease(clamp((t - tsat - 2.2) / 1.0))
        s.append(f'<g opacity="{k*fade:.2f}">{put(820, 1860, 0.78, sati(t, pose="namaste", look=-4, mouth="sad", glow=0.3))}</g>')
        if t > tsat + 1.6:
            s.append(f'<circle cx="820" cy="1500" r="{300*clamp((t-tsat-1.6)/0.8):.0f}" fill="url(#fireglow)" opacity=".7"/>')
    over = source_card('कथा', popscale(t, a + 0.3), y=300) if t < ti else ''
    if t > ti and t < tsat: over += tag('शिव का अपमान', 540, 320, popscale(t, ti), 56, '#FF8A6A')
    if t > tsat: over += tag('सती ने देह त्यागी', 540, 320, popscale(t, tsat), 54)
    return S.frame('daksha', t, ''.join(s), over)


def scene_tandav(t):
    a, b = SC['tandav']['start'], SC['tandav']['end']
    tv, tc, tp = when('विष्णु', 'tandav'), when('अंश', 'tandav') - 1.0, when('शक्तिपीठ', 'tandav')
    s = [sky(*SKY, 'g_td'), stars(t, 3, 60, 800)]
    if t < tp - 0.3:
        sway = 14 * math.sin(t * 3.2)
        sh = f'<g transform="rotate({sway:.1f} 540 1800)">{place(540, 1860, 1.25, shiva_stand(t))}' \
             f'<g transform="translate(540,1180)">{sati_lying(t, 0.7)}</g></g>' if t < tc + 1.0 else place(540, 1860, 1.25, shiva_stand(t))
        s.append(sh)
        if t > tv - 0.3:
            s.append(f'<g opacity="{ease(clamp((t-tv+0.3)/0.6)):.2f}">{put(170, 1100, 0.5, vishnu(t))}</g>')
        if t > tc:
            u = ease(clamp((t - tc) / 1.0))
            s.append(chakra(180 + 150 * u, 560 + 520 * u, 50, t))
            if t > tc + 1.0:
                s.append(f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.6*(1-clamp((t-tc-1.0)/0.4)):.2f}"/>')
        over = tag('शिव का तांडव', 540, 320, popscale(t, a + 0.3), 56) if t < tv else tag('सुदर्शन चक्र', 540, 320, popscale(t, tv), 56, '#FFD54A')
        return S.frame('tandav', t, ''.join(s), over)
    s = [nilachal_bg(t, 'g_td2', river=False)]
    s.append(pieces(t, tp - 0.3, n=10))
    over = tag('शक्तिपीठ', 540, 320, popscale(t, tp), 64, '#FFD54A')
    return S.frame('tandav', t, ''.join(s), over)


def scene_fell(t):
    a, b = SC['fell']['start'], SC['fell']['end']
    tn, tm = when('नीलाचल', 'fell'), when('मूर्ति', 'fell')
    s = [nilachal_bg(t, 'g_fl')]
    u = ease(clamp((t - a - 0.4) / 1.6))
    y = 300 + 600 * u
    s.append(f'<circle cx="540" cy="{y:.0f}" r="{90+30*u:.0f}" fill="url(#halo)"/><circle cx="540" cy="{y:.0f}" r="16" fill="#FFF3C4"/>')
    if u >= 1:
        s.append(f'<circle cx="540" cy="900" r="{260+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".8"/>')
        s.append(nilachal_temple(540, 1000, 0.5, t, glow=0.5 * ease(clamp((t - tm + 0.5) / 0.8))))
    over = source_card('कालिका पुराण', popscale(t, a + 0.3), y=300)
    if t > tm: over += tag('यहाँ मूर्ति नहीं', 540, 480, popscale(t, tm), 56, '#FFD54A')
    return S.frame('fell', t, ''.join(s), over)


def scene_sanctum(t):
    a, b = SC['sanctum']['start'], SC['sanctum']['end']
    tgu, ts, tj = when('गुफा'), when('शिला', 'sanctum'), when('भूमिगत')
    s = [cave_bg(t, 'g_sn', light=0.6 + 0.4 * ease(clamp((t - a) / 1.5)))]
    s.append(yoni_stone(540, 1420, 1.3, t, wet=ease(clamp((t - tj) / 0.8)), glow=0.5 if t > ts else 0.0))
    if t > tj:
        for i in range(5):
            u = ((t - tj) * 0.8 + i / 5) % 1
            s.append(f'<ellipse cx="{540+(i-2)*30}" cy="{1700-260*u:.0f}" rx="8" ry="12" fill="#9AD8F0" opacity="{1-u:.2f}"/>')
    over = tag('गर्भगृह: गुफा जैसा', 540, 300, popscale(t, a + 0.3), 50) if t < ts else ''
    if t > ts and t < tj: over += tag('योनि के आकार की शिला', 540, 300, popscale(t, ts), 48, '#FFD54A')
    if t > tj: over += tag('भूमिगत झरने का जल', 540, 300, popscale(t, tj), 50, '#9AD8F0')
    return S.frame('sanctum', t, ''.join(s), over)


def scene_kama(t):
    a, b = SC['kama']['start'], SC['kama']['end']
    tn, tk, tr, tkr = when('तीसरे नेत्र'), when('कामदेव'), when('रूप', 'kama'), when('कामरूप')
    s = [nilachal_bg(t, 'g_km', DUSK)]
    if t < tr - 0.4:
        s.append(place(260, 1860, 0.95, shiva_stand(t)))
        burn = ease(clamp((t - tk - 0.6) / 1.2))
        if burn < 1: s.append(f'<g opacity="{1-burn:.2f}">{put(800, 1860, 0.7, kamadeva(t, look=-4))}</g>')
        s.append(ash(800, 1700, t, burn))
        if t > tn: s.append(third_eye_beam(300, 900, 780, 1300, ease(clamp((t - tn) / 0.4)) * (1 - clamp((t - tk - 1.6) / 0.4)), t))
        over = source_card('मान्यता', popscale(t, a + 0.3), y=300) + (tag('कामदेव भस्म', 540, 460, popscale(t, tk + 0.6), 52, '#FF8A6A') if t > tk + 0.6 else '')
        return S.frame('kama', t, ''.join(s), over)
    s.append(nilachal_temple(540, 1300, 0.6, t, glow=0.5))
    k = ease(clamp((t - tr + 0.4) / 0.8))
    s.append(f'<g opacity="{k:.2f}">{put(820, 1860, 0.7, kamadeva(t, look=-4))}</g>')
    s.append(sparkles(t, seed=4, n=14, area=(600, 1040, 900, 1500)))
    over = tag('फिर से रूप', 540, 320, popscale(t, tr), 56, '#FFD54A') if t < tkr else tag('कामरूप', 540, 320, popscale(t, tkr), 66, '#FFD54A')
    return S.frame('kama', t, ''.join(s), over)


def scene_ambubachi(t):
    a, b = SC['ambubachi']['start'], SC['ambubachi']['end']
    tr, td, tc, tp = when('रजस्वला'), when('द्वार बंद'), when('चौथे दिन'), when('लाल वस्त्र')
    if t < td - 0.3:
        s = [nilachal_bg(t, 'g_ab')]
        s.append(nilachal_temple(540, 1300, 0.7, t, glow=0.3))
        for i in range(6):
            x = 120 + i * 170 + 20 * math.sin(t + i)
            s.append(put(x, 1900, 0.38, woman(t, '#D9A877', ['#C8202E', '#E8913A', '#8E4AA6'][i % 3], '#E2A93B', pose='namaste', seed=i)))
        over = calendar_card(540, 560, popscale(t, a + 0.3)) if t < tr else tag('मान्यता: देवी रजस्वला', 540, 320, popscale(t, tr), 52)
        return S.frame('ambubachi', t, ''.join(s), over)
    if t < tp - 0.3:
        s = [nilachal_bg(t, 'g_ab2')]
        opened = ease(clamp((t - tc - 0.6) / 0.8))
        s.append(nilachal_temple(540, 1450, 0.95, t, door=opened, glow=0.4 * opened))
        n = 4 if t > tc else min(3, 1 + int((t - td) / 0.8))
        over = day_dots(n, popscale(t, td - 0.3))
        over += tag('तीन दिन द्वार बंद', 540, 320, popscale(t, td), 52) if t < tc else tag('चौथे दिन खुलते हैं', 540, 320, popscale(t, tc), 52, '#FFD54A')
        return S.frame('ambubachi', t, ''.join(s), over)
    s = [cave_bg(t, 'g_ab3')]
    s.append(yoni_stone(540, 1420, 1.3, t, wet=1.0, cloth=ease(clamp((t - tp + 0.3) / 0.8)), glow=0.4))
    k = popscale(t, tp + 0.6)
    if k > 0:
        s.append(f'<g transform="translate(330,960) scale({k:.2f})"><path d="M-90 -60 Q0 -90 90 -60 L100 60 Q0 80 -100 60Z" fill="#C8202E" stroke="{O}" stroke-width="5"/></g>')
        s.append(f'<g transform="translate(750,960) scale({k:.2f})"><path d="M-50 60 Q-80 -10 -40 -60 H40 Q80 -10 50 60Z" fill="#C98A3A" stroke="{O}" stroke-width="5"/><ellipse cx="0" cy="-60" rx="40" ry="12" fill="#9AD8F0" stroke="{O}" stroke-width="3"/></g>')
    over = tag('प्रसाद: लाल वस्त्र, जल', 540, 300, popscale(t, tp), 50, '#FFD54A')
    return S.frame('ambubachi', t, ''.join(s), over)


def scene_history(t):
    a, b = SC['history']['start'], SC['history']['end']
    tk, ty = when('नरनारायण'), when('1565')
    s = [nilachal_bg(t, 'g_hs')]
    build = ease(clamp((t - ty + 0.3) / 2.0))
    s.append(f'<defs><clipPath id="bld"><rect x="0" y="{1350-760*build:.0f}" width="1080" height="{760*build+20:.0f}"/></clipPath></defs>')
    s.append(f'<g clip-path="url(#bld)">{nilachal_temple(620, 1350, 0.8, t)}</g>')
    if build < 1:
        s.append(f'<path d="M300 1350 V{1350-760*build-20:.0f} M940 1350 V{1350-760*build-20:.0f}" stroke="#8A5A2E" stroke-width="12"/>')
    s.append(put(200, 1860, 0.75, koch_king(t, pose='raise' if t > ty else 'stand', look=4)))
    over = tag('कोच राजा नरनारायण', 540, 300, popscale(t, tk), 50)
    if t > ty:
        k = popscale(t, ty)
        over += f'<g transform="translate(830,520) scale({k:.2f})"><circle r="110" fill="#3C2668" stroke="#FFD54A" stroke-width="6"/><text y="24" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="66" fill="#FFD54A">1565</text></g>'
    return S.frame('history', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    ts, tj = when('शिला', 'answer'), when('जल', 'answer')
    s = [cave_bg(t, 'g_an')]
    s.append(yoni_stone(540, 1420, 1.3, t, wet=1.0, cloth=0.0, glow=0.5 + 0.1 * math.sin(t * 3)))
    for i, x in enumerate((180, 900)):
        s.append(put(x, 1880, 0.5, woman(t, '#D9A877', ['#C8202E', '#E8913A'][i], '#E2A93B', pose='namaste', look=(4 if i == 0 else -4), seed=i)))
    s.append(sparkles(t, seed=8, n=14, area=(200, 880, 900, 1350)))
    over = tag('शिला', 380, 320, popscale(t, ts), 64, '#FFD54A') + (tag('जल', 700, 320, popscale(t, tj), 64, '#9AD8F0') if t > tj else '')
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'place': scene_place, 'daksha': scene_daksha, 'tandav': scene_tandav, 'fell': scene_fell,
          'sanctum': scene_sanctum, 'kama': scene_kama, 'ambubachi': scene_ambubachi, 'history': scene_history,
          'answer': scene_answer}
