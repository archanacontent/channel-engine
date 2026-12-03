import json, math, random
from draw import *

TM = json.load(open('/home/claude/tripura/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}


def when(scene, word, end=False):
    for c in SC[scene]['caps']:
        if word in c['text'].replace('*', ''):
            return c['end'] if end else c['start']
    raise KeyError(word)


def captions(scene, t):
    caps = SC[scene]['caps']; cur = None
    for c in caps:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start']) if cur else ''


def cam(scene, t, z0=1.0, z1=1.06, cx=540, cy=900):
    a, b = SC[scene]['start'], SC[scene]['end']
    z = z0 + (z1 - z0) * ease((t - a) / (b - a))
    return f'translate({cx} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


def fadein(scene, t, d=0.25):
    k = clamp((t - SC[scene]['start']) / d)
    return f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-k:.2f}"/>' if k < 1 else ''


# ---------------- backgrounds ----------------
def ghats_world(t, extra=0):
    s = [sky('#120B2E', '#2E1B5C', '#5A2E6E', 'g_gh'), stars(t, 11, 110, 900), moon(880, 480, 56)]
    # far bank temples
    s.append('<path d="M0 820 L0 760 L60 760 L80 700 L100 760 L170 760 L170 720 L230 720 L260 640 L290 720 L350 720 L350 770 L430 770 L460 690 '
             'L470 610 L480 690 L510 770 L600 770 L600 730 L660 730 L690 660 L720 730 L800 730 L820 700 L840 730 L930 730 L960 650 L990 730 L1080 730 L1080 820Z" fill="#24164A"/>')
    # main ghat with shikharas
    s.append('<path d="M0 1060 L0 900 L90 900 L90 840 L130 840 Q150 720 170 640 Q190 720 210 840 L250 840 L250 900 L380 900 L380 860 L420 860 '
             'Q450 700 480 600 Q510 700 540 860 L580 860 L580 900 L700 900 L700 850 L740 850 Q760 760 780 700 Q800 760 820 850 L860 850 L860 900 L1080 900 L1080 1060Z" fill="#3A2459" stroke="#2B1B3A" stroke-width="4"/>')
    for fx, fy in [(170, 640), (480, 600), (780, 700)]:
        s.append(f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="{fy-40}" stroke="#2B1B3A" stroke-width="4"/><path d="M{fx} {fy-40} l26 8 l-26 8z" fill="#E8913A"/>')
    for wx, wy in [(150, 860), (190, 860), (460, 820), (500, 820), (760, 880), (800, 880), (300, 940), (640, 940), (960, 940)]:
        s.append(f'<rect x="{wx-9}" y="{wy-16}" width="18" height="26" rx="9" fill="#FFCF6A" opacity=".85"/>')
    # steps
    cols = ['#4A2E68', '#553473', '#5E3A7C', '#684285', '#71488D']
    for i in range(5):
        y = 1060 + i * 46
        s.append(f'<rect x="0" y="{y}" width="{W}" height="46" fill="{cols[i]}"/><rect x="0" y="{y}" width="{W}" height="6" fill="#8A63A8" opacity=".5"/>')
    # river
    s.append('<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2060"/><stop offset="1" stop-color="#140E33"/></linearGradient>')
    s.append(f'<rect x="0" y="1290" width="{W}" height="{H-1290}" fill="url(#riv)"/>')
    s.append(f'<ellipse cx="880" cy="1500" rx="40" ry="180" fill="#FFF4D2" opacity=".12"/>')
    for k in range(9):
        y = 1330 + k * 60; ph = t * 0.8 + k
        s.append(f'<path d="M{(k*137)%900} {y} q30 -6 60 0 t60 0" fill="none" stroke="#8C7BD0" stroke-width="3" opacity="{0.25+0.15*math.sin(ph):.2f}"/>')
    r = random.Random(5)
    lamps = []
    for i in range(5):
        y = 1060 + i * 46 + 30
        n = 7 + i
        for j in range(n):
            x = (j + 0.5) * W / n + r.uniform(-20, 20)
            lamps.append((x, y, 0.55 + 0.05 * i))
    for x, y, sc in lamps:
        s.append(f'<rect x="{x-6:.0f}" y="{y+8:.0f}" width="12" height="{120+r.uniform(0,60):.0f}" fill="#FFC060" opacity=".10"/>')
    for i, (x, y, sc) in enumerate(lamps): s.append(diya(x, y, sc, t, i))
    # floating lamps on river
    nf = 7 + extra
    for i in range(nf):
        x = (r.uniform(0, W) + 18 * t * (0.6 + (i % 3) * 0.3)) % (W + 80) - 40
        y = 1420 + r.uniform(0, 420)
        s.append(f'<rect x="{x-5:.0f}" y="{y+10:.0f}" width="10" height="70" fill="#FFC060" opacity=".14"/>')
        s.append(diya(x, y + 3 * math.sin(t * 2 + i), 0.7, t, 50 + i))
    return ''.join(s)


def scene_ghats(t):
    w = ghats_world(t)
    a = SC['ghats']['start']
    lab = label('Varanasi', 250, clamp((t - a - 0.3) / 0.5) * (1 - clamp((t - 6.5) / 0.5)), 70)
    return svg(f'<g transform="{cam("ghats", t, 1.0, 1.07, 540, 1100)}">{w}</g>{lab}{captions("ghats", t)}{fadein("ghats", t, 0.6)}')


SKIN = ['#8B6BB5', '#4F8C99', '#A65A55']
DHOTI = ['#F2C14E', '#C9D3E0', '#7C808C']


def scene_brothers(t):
    a = SC['brothers']['start']
    s = [sky('#1A1240', '#3E2775', '#6E3F8F', 'g_br'), stars(t, 21, 90, 1000)]
    k = clamp((t - when('brothers', 'boon')) / 0.6)
    # rays from lotus
    s.append(f'<g opacity="{0.35+0.65*k:.2f}">')
    for i in range(9):
        ang = -40 + i * 10 + 2 * math.sin(t + i)
        s.append(f'<g transform="translate(540 330) rotate({ang:.1f})"><path d="M-14 0 L14 0 L70 1500 L-70 1500Z" fill="url(#ray)" opacity=".5"/></g>')
    s.append('</g>')
    s.append(f'<circle cx="540" cy="330" r="{200+30*k:.0f}" fill="url(#lotusglow)"/>')
    # lotus
    lot = ''
    for ang in (-60, -30, 0, 30, 60):
        lot += f'<g transform="rotate({ang})"><path d="M0 0 Q-34 -60 0 -130 Q34 -60 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="5"/><path d="M0 -10 Q-10 -60 0 -110" fill="none" stroke="#E07AA6" stroke-width="4"/></g>'
    lot += f'<ellipse cx="0" cy="6" rx="70" ry="18" fill="#7FBF7A" stroke="{O}" stroke-width="5"/>'
    s.append(f'<g transform="translate(540 {380+8*math.sin(t*1.5):.1f}) scale({0.9+0.1*k:.3f})">{lot}</g>')
    s.append(sparkles(t, 5, 16, (60, 1020, 120, 900)))
    s.append('<path d="M0 1680 Q540 1600 1080 1680 V1920 H0Z" fill="#2A1A4F"/>')
    for i, x in enumerate((250, 540, 830)):
        s.append(put(x, 1700 + (20 if i != 1 else 0), 0.78 if i != 1 else 0.84, asura(t, SKIN[i], DHOTI[i], 'pray', seed=i, look=0)))
    lab = label('Brahma’s boon', 170, k, 60)
    return svg(f'<g transform="{cam("brothers", t, 1.0, 1.05)}">{"".join(s)}</g>{lab}{captions("brothers", t)}')


CITY_POS0 = [(760, 330, 0.75), (310, 760, 0.88), (760, 1150, 1.0)]  # gold, silver, iron


def city_world(t, sc_name):
    s = [sky('#2E2F78', '#86B5E8', '#D8EAF7', 'g_ct')]
    s.append(stars(t, 31, 40, 380))
    for x, y, sc in [(150, 470, 1.2), (480, 500, 1.4), (850, 480, 1.3), (1050, 520, 1.0), (320, 540, 1.1), (700, 545, 1.2)]:
        s.append(cloud(x + 10 * math.sin(t * 0.3 + x), y, sc, '#F4EEFF'))
    s.append(cloud(160, 1040, 0.8, '#FFFFFF', 0.7)); s.append(cloud(980, 880, 0.7, '#FFFFFF', 0.6))
    s.append('<path d="M0 1560 Q270 1500 540 1540 T1080 1520 V1920 H0Z" fill="#7DB36A"/>')
    s.append('<path d="M0 1640 Q300 1600 600 1650 T1080 1630 V1920 H0Z" fill="#5E9A52"/>')
    for x in (90, 980, 880): s.append(f'<rect x="{x-8}" y="1500" width="16" height="70" fill="#7A5232"/><circle cx="{x}" cy="1490" r="44" fill="#4E8F4A" stroke="{O}" stroke-width="4"/>')
    return ''.join(s)


def scene_cities(t):
    s = [city_world(t, 'cities')]
    tb = when('cities', 'three flying')
    tg, tsv, ti = when('cities', 'gold'), when('cities', 'silver'), when('cities', 'iron')
    for (x, y, sc), cols, tn, i in zip(CITY_POS0, (GOLD, SILVER, IRON), (tg, tsv, ti), range(3)):
        k = ease((t - tb - i * 0.25) / 0.7)
        if k <= 0: continue
        glow = clamp(1 - abs(t - tn - 0.3) / 0.6)
        yy = y + 300 * (1 - k) + 8 * math.sin(t * 1.3 + i)
        s.append(city(x, yy, sc * (1 + 0.12 * glow), cols, glow, k))
    # Maya
    s.append(put(200, 1760, 0.72, asura(t, '#9A7AB0', '#F2EEE6', 'raise', beard=True, headwear='turban', seed=4, look=3)))
    if t > tb - 0.3:
        s.append(sparkles(t, 9, 14, (220, 560, 900, 1350)))
    lab = label('Maya', 1840, clamp((t - SC['cities']['start'] - 0.2) / 0.4) * (1 - clamp((t - tb - 1.2) / 0.4)), 46, '#FFFFFF')
    return svg(f'<g transform="{cam("cities", t, 1.0, 1.04)}">{"".join(s)}</g>{lab}{captions("cities", t)}')


LINE_POS = [(along(880)[0], along(880)[1], 0.62), (along(660)[0], along(660)[1], 0.8), (along(420)[0], along(420)[1], 1.0)]


def scene_align(t):
    a, b = SC['align']['start'], SC['align']['end']
    s = [city_world(t, 'align')]
    k = ease((t - when('align', 'single arrow')) / (b - when('align', 'single arrow') - 0.5))
    tl = when('align', 'in a line')
    lk = clamp((t - tl) / 0.5)
    p0, p1 = along(300), along(1000)
    s.append(f'<line x1="{p0[0]:.0f}" y1="{p0[1]:.0f}" x2="{p1[0]:.0f}" y2="{p1[1]:.0f}" stroke="#FFF1B8" stroke-width="6" stroke-dasharray="18 16" opacity="{0.8*lk:.2f}"/>')
    for i, cols in enumerate((GOLD, SILVER, IRON)):
        x0, y0, s0 = CITY_POS0[i]; x1, y1, s1 = LINE_POS[i]
        bx = x0 + (x1 - x0) * k; by = y0 + (y1 - y0) * k + 10 * math.sin(t * 1.3 + i) * (1 - k)
        s.append(city(bx, by, s0 + (s1 - s0) * k, cols, 0.4 * lk))
    tk = when('align', 'thousand')
    s.append(label('1,000 years', 230, clamp((t - tk) / 0.4), 76))
    return svg(f'<g transform="{cam("align", t, 1.0, 1.05)}">{"".join(s)}</g>{captions("align", t)}')


def scene_cruel(t):
    s = [sky('#2A0A1C', '#6E1A2A', '#C2452E', 'g_cr')]
    for i, (x, y, sc) in enumerate(LINE_POS):
        s.append(city(x - 60, y - 40, sc * 0.9, (GOLD, SILVER, IRON)[i], 0.2, 0.55))
    s.append(f'<ellipse cx="540" cy="1800" rx="700" ry="300" fill="url(#redglow)"/>')
    s.append('<path d="M0 1680 Q540 1620 1080 1680 V1920 H0Z" fill="#2A0E18"/>')
    r = random.Random(3)
    for i in range(14):
        x = i * 80 + 20; h = 90 + 40 * math.sin(t * 7 + i * 1.3) + r.uniform(0, 30)
        s.append(f'<path d="M{x-34} 1920 Q{x-30} {1920-h*0.6:.0f} {x} {1920-h-60:.0f} Q{x+30} {1920-h*0.6:.0f} {x+34} 1920Z" fill="#FF7A2A" opacity=".85"/>'
                 f'<path d="M{x-18} 1920 Q{x-14} {1920-h*0.4:.0f} {x} {1920-h:.0f} Q{x+14} {1920-h*0.4:.0f} {x+18} 1920Z" fill="#FFD25A"/>')
    for i, x in enumerate((240, 540, 840)):
        sh = 6 * math.sin(t * 14 + i)
        s.append(put(x + sh, 1720, 0.8 if i != 1 else 0.86, asura(t, SKIN[i], DHOTI[i], 'evil', expr='evil', seed=i)))
    return svg(f'<g transform="{cam("cruel", t, 1.0, 1.06)}">{"".join(s)}</g>{captions("cruel", t)}')


def scene_shiva(t):
    a, b = SC['shiva']['start'], SC['shiva']['end']
    s = [sky('#0E1636', '#23306A', '#4A5A9A', 'g_sh'), stars(t, 41, 120, 1100), moon(860, 260, 54)]
    s.append('<path d="M-100 1920 L180 1300 L330 1420 L540 1080 L760 1400 L900 1260 L1180 1920Z" fill="#C9D6EE" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<path d="M540 1080 L470 1200 L520 1180 L560 1240 L600 1170 L640 1220Z" fill="#FFFFFF"/>')
    s.append('<path d="M180 1300 L130 1410 L190 1380 L230 1420Z M900 1260 L850 1360 L910 1330 L950 1380Z" fill="#FFFFFF"/>')
    s.append('<path d="M-100 1920 L300 1600 L540 1700 L800 1580 L1180 1920Z" fill="#9AABD4"/>')
    open_ = t > a + (b - a) * 0.55
    hk = 0.6 + 0.4 * clamp((t - a - (b - a) * 0.55) / 0.4)
    s.append(f'<circle cx="540" cy="900" r="{330*hk:.0f}" fill="url(#halo)"/>')
    s.append(place(540, 1150, 0.72, shiva_meditate(t, 'open' if open_ else 'closed'), 270, 1365))
    s.append(sparkles(t, 12, 16, (60, 1020, 100, 1000), avoid=(380, 700, 500, 1200)))
    return svg(f'<g transform="{cam("shiva", t, 1.0, 1.08, 540, 900)}">{"".join(s)}</g>{captions("shiva", t)}')


def cosmic_bg(t, gid):
    s = [sky('#07061C', '#1B1450', '#3A1F6A', gid), stars(t, 51, 170, 1920)]
    s.append(f'<circle cx="250" cy="500" r="380" fill="#6A3FB0" opacity=".25" filter="url(#blur2)"/><circle cx="850" cy="1300" r="420" fill="#2A8CA8" opacity=".18" filter="url(#blur2)"/>')
    return ''.join(s)


def sun_wheel(x, y, r, t):
    s = f'<g transform="translate({x},{y}) rotate({t*40:.1f})">'
    s += f'<circle r="{r*1.6:.0f}" fill="#FFB84D" opacity=".25" filter="url(#blur)"/>'
    for i in range(12):
        s += f'<g transform="rotate({i*30})"><path d="M-10 {-r} L0 {-r-34} L10 {-r}Z" fill="#FFB84D" stroke="{O}" stroke-width="4"/></g>'
    s += f'<circle r="{r}" fill="#FFC94A" stroke="{O}" stroke-width="6"/><circle r="{r*0.7:.0f}" fill="none" stroke="#E8913A" stroke-width="6"/>'
    for i in range(8):
        s += f'<line x1="0" y1="0" x2="{r*0.7*math.cos(i*math.pi/4):.0f}" y2="{r*0.7*math.sin(i*math.pi/4):.0f}" stroke="#E8913A" stroke-width="5"/>'
    return s + f'<circle r="12" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>'


def moon_wheel(x, y, r, t):
    s = f'<g transform="translate({x},{y}) rotate({t*40:.1f})">'
    s += f'<circle r="{r*1.6:.0f}" fill="#DDE8FF" opacity=".25" filter="url(#blur)"/>'
    s += f'<circle r="{r}" fill="#EEF2FA" stroke="{O}" stroke-width="6"/><circle r="{r*0.7:.0f}" fill="none" stroke="#B8C4DA" stroke-width="6"/>'
    for i in range(8):
        s += f'<line x1="0" y1="0" x2="{r*0.7*math.cos(i*math.pi/4):.0f}" y2="{r*0.7*math.sin(i*math.pi/4):.0f}" stroke="#B8C4DA" stroke-width="5"/>'
    s += f'<circle cx="{-r*0.3:.0f}" cy="{-r*0.35:.0f}" r="{r*0.12:.0f}" fill="#D4DCEA"/>'
    return s + f'<circle r="12" fill="#B8C4DA" stroke="{O}" stroke-width="4"/></g>'


def scene_weapon(t):
    s = [cosmic_bg(t, 'g_wp')]
    te, tsun, tmoon, tm, tv = when('weapon', 'earth'), when('weapon', 'sun'), when('weapon', 'sun'), when('weapon', 'Meru'), when('weapon', 'Vishnu')
    # moon pops a little after sun within same chunk
    tmoon = tsun + 0.9
    # chariot platform (earth)
    pk = popscale(t, te)
    if pk > 0:
        plat = (f'<path d="M-330 0 Q-330 -40 -290 -40 L290 -40 Q330 -40 330 0 Q330 110 0 130 Q-330 110 -330 0Z" fill="#4E8F4A" stroke="{O}" stroke-width="6"/>'
                f'<path d="M-300 -10 Q-200 40 -60 10 Q60 -20 200 30 Q260 50 300 0" fill="none" stroke="#3B6FA8" stroke-width="18" opacity=".8"/>'
                f'<path d="M-290 -40 L290 -40" stroke="#E2A93B" stroke-width="10"/>'
                f'<circle cx="-150" cy="40" r="26" fill="#7DB36A"/><circle cx="120" cy="60" r="30" fill="#7DB36A"/>')
        s.append(f'<g transform="translate(540 1560) scale({pk:.3f})">{plat}</g>')
    sk = popscale(t, tsun)
    if sk > 0: s.append(f'<g transform="translate(300 1680) scale({sk:.3f})">{sun_wheel(0, 0, 105, t)}</g>')
    mk = popscale(t, tmoon)
    if mk > 0: s.append(f'<g transform="translate(780 1680) scale({mk:.3f})">{moon_wheel(0, 0, 105, t)}</g>')
    archer = t >= tm
    bk = popscale(t, tm)
    if archer:
        glow = 'bglow' if t >= tv else 'aglow'
        inner = shiva_archer(t, bow=True, arrow=t >= tv, arrow_glow=glow)
        s.append(place(470, 1520, 0.78, inner))
        if t >= tv:
            vk = clamp((t - tv) / 0.5)
            ax, ay = along(110)
            wx, wy = 470 + (ax - 270) * 0.78, 1520 + (ay - 1662) * 0.78
            s.append(f'<circle cx="{wx:.0f}" cy="{wy:.0f}" r="{90+40*vk:.0f}" fill="url(#bglow)" opacity="{vk:.2f}"/>')
    else:
        s.append(place(540, 1520, 0.78, shiva_stand(t)))
    s.append(sparkles(t, 61, 20, (40, 1040, 80, 1300)))
    return svg(f'<g transform="{cam("weapon", t, 1.0, 1.05, 540, 1100)}">{"".join(s)}</g>{captions("weapon", t)}')


def frags(cx, cy, sc, cols, k, seed):
    r = random.Random(seed); s = []
    for i in range(16):
        ang = r.uniform(0, 6.28); sp = r.uniform(150, 420)
        x = cx + math.cos(ang) * sp * k; y = cy + math.sin(ang) * sp * k + 300 * k * k
        sz = r.uniform(14, 34) * sc
        rot = r.uniform(0, 360) + 400 * k
        c = r.choice(cols + ('#4A3560',))
        s.append(f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})" opacity="{1-k:.2f}"><polygon points="0,{-sz:.0f} {sz:.0f},{sz*0.6:.0f} {-sz*0.8:.0f},{sz*0.5:.0f}" fill="{c}" stroke="{O}" stroke-width="3"/></g>')
    return ''.join(s)


def scene_strike(t):
    a, b = SC['strike']['start'], SC['strike']['end']
    s = [sky('#140D33', '#3D2370', '#6B3A8C', 'g_st'), stars(t, 7, 140, 1300), moon(170, 250, 72)]
    s.append('<path d="M0 1560 Q200 1440 420 1520 T820 1480 T1080 1500 V1920 H0Z" fill="#3A2266"/>')
    s.append('<path d="M0 1650 Q260 1600 520 1660 T1080 1630 V1920 H0Z" fill="#24163F"/>')
    tal = when('strike', 'aligned', end=True)
    tgo = when('strike', 'let go')
    k = ease((t - a) / (tal - a))
    offs = [(-140, 60), (150, -40), (-120, -80)]
    flight = 0.5
    fk = clamp((t - tgo) / flight)
    arrow_t = 110 + (980 - 110) * (fk ** 1.4)
    hits = [880, 660, 420]
    if t >= tgo:
        p0 = along(110); p1 = along(arrow_t)
        s.append(f'<line x1="{p0[0]:.0f}" y1="{p0[1]:.0f}" x2="{p1[0]:.0f}" y2="{p1[1]:.0f}" stroke="#FFE38A" stroke-width="{18*(1-clamp((t-tgo-0.6)/0.6))+1:.1f}" opacity="{0.7*(1-clamp((t-tgo-0.6)/0.6)):.2f}" filter="url(#blur)"/>')
    for i, cols in enumerate((GOLD, SILVER, IRON)):
        x1, y1, s1 = LINE_POS[i]
        bx = x1 + offs[i][0] * (1 - k); by = y1 + offs[i][1] * (1 - k) + 6 * math.sin(t * 1.4 + i) * (1 - k)
        hit_time = tgo + flight * (((hits[i] - 110) / 870) ** (1 / 1.4))
        if t < hit_time:
            s.append(city(bx, by, s1, cols, 0.25 * k))
        else:
            ek = clamp((t - hit_time) / 1.1)
            s.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{60+260*ek:.0f}" fill="#FFF3C4" opacity="{0.9*(1-ek):.2f}"/>')
            s.append(frags(bx, by, s1, cols, ek, i * 7))
    released = t >= tgo
    s.append(shiva_archer(t, released=released))
    if released and fk < 1:
        s.append(arrow_svg(*along(arrow_t)))
    s.append(sparkles(t, 3, 22, (470, 1040, 80, 1500)))
    last_hit = tgo + flight
    fl = 0
    if t > last_hit: fl = 0.7 * (1 - clamp((t - last_hit) / 0.45))
    flash = f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{fl:.2f}"/>' if fl > 0 else ''
    shake = ''
    if 0 < t - tgo - 0.2 < 0.5:
        shake = f'translate({6*math.sin(t*90):.1f} {5*math.cos(t*77):.1f})'
    return svg(f'<g transform="{shake}"><g transform="{cam("strike", t, 1.0, 1.04, 540, 900)}">{"".join(s)}</g></g>{flash}{captions("strike", t)}')


def scene_lamps(t):
    a, b = SC['lamps']['start'], SC['lamps']['end']
    s = [sky('#1A1040', '#4A2A7A', '#B86A5A', 'g_lp'), stars(t, 71, 110, 1100), moon(880, 420, 60)]
    tl = when('lamps', 'lit lamps')
    r = random.Random(9)
    pts = [(r.uniform(60, 1020), r.uniform(330, 1250), r.uniform(0.45, 0.8)) for _ in range(48)]
    pts.sort(key=lambda p: abs(p[0] - 540) + abs(p[1] - 900) * 0.3)
    for i, (x, y, sc) in enumerate(pts):
        ap = tl + i * 0.07
        k = popscale(t, ap, 0.3)
        if k <= 0: continue
        if 380 < x < 700 and 640 < y < 1250: continue
        s.append(diya(x, y + 6 * math.sin(t * 1.5 + i), sc * k, t, i))
    s.append('<path d="M0 1600 Q270 1540 540 1580 T1080 1560 V1920 H0Z" fill="#3A2266"/>')
    for x, y, sc in [(120, 1640, 1.0), (930, 1630, 1.1), (540, 1700, 1.3)]:
        s.append(cloud(x, y, sc, '#F4D9C8', 0.85))
    s.append(f'<circle cx="540" cy="1050" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(place(540 - 40, 1680, 0.82, shiva_stand(t, 'open', 0)))
    tt = when('lamps', 'Tripurari')
    s.append(sparkles(t, 13, 18, (40, 1040, 300, 1500), avoid=(330, 760, 700, 1700)))
    lab = label('Tripurari', 200, clamp((t - tt) / 0.5), 92)
    return svg(f'<g transform="{cam("lamps", t, 1.0, 1.05, 540, 1100)}">{"".join(s)}</g>{lab}{captions("lamps", t)}')


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    w = ghats_world(t + 20, extra=8)
    k = clamp((t - a - 0.2) / 0.6)
    tk = when('end', 'Happy')
    lab = label('Dev Deepawali', 200, k, 84) + label('Happy Kartik Purnima', 300, clamp((t - tk) / 0.5), 56, '#FFFFFF')
    out = clamp((t - (b - 0.7)) / 0.7)
    fo = f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{out:.2f}"/>' if out > 0 else ''
    return svg(f'<g transform="{cam("end", t, 1.07, 1.0, 540, 1100)}">{w}</g>{lab}{captions("end", t)}{fo}')


SCENES = {'ghats': scene_ghats, 'brothers': scene_brothers, 'cities': scene_cities, 'align': scene_align, 'cruel': scene_cruel,
          'shiva': scene_shiva, 'weapon': scene_weapon, 'strike': scene_strike, 'lamps': scene_lamps, 'end': scene_end}
