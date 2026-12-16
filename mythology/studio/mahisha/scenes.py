import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_gj = _load('gjscenes', '/home/claude/gajendra/scenes.py')
durga, durga_on_lion, lion, mahisha, buffalo = _dg.durga, _dg.durga_on_lion, _dg.lion, _dg.mahisha, _dg.buffalo
brahma, deva, trishul, sword, spear = _dg.brahma, _dg.deva, _dg.trishul, _dg.sword, _dg.spear
ground, rays, shake, arrows, weapon_at = _dg.ground, _dg.rays, _dg.shake, _dg.arrows, _dg.weapon_at
gajendra = _gj.gajendra

S = Story('/home/claude/mahisha/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# hanuman palette (brand.yaml): the closest to devi, which the morning video used
SKY = ('#4A1A0A', '#C8501E', '#F7A04A')
GROUND, ACCENT = '#7A3A1A', '#FFE7B0'
DUSK = ('#2A0A0A', '#6A1E14', '#B8502A')
SVARGA = ('#2A1A4A', '#6A3A7A', '#E8A07A')


# ---------------- characters (reusable) ----------------
def chikshura(t, pose='raise'):
    """Chikshura, Mahishasura's general: grey-green asura in a turban, spear in the raised right hand. Feet at 0,0."""
    g = asura(t, '#5A6A5A', '#3A1A1A', pose, headwear='turban', expr='evil', seed=11)
    if pose == 'raise': g += spear(210, -770, 0.9)
    return g


def chamara(t, pose='raise'):
    """Chamara, another general: purple asura with a crown. Feet at 0,0."""
    return asura(t, '#6A4A7A', '#2A1A2A', pose, headwear='crown', expr='evil', seed=12)


def elephant(t, x, y, s, flip=1, trunk='down', rider=''):
    """War elephant (gajendra drawing without the crown), facing right; flip=-1 faces left. rider is drawn on its back."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*flip:.3f} {s:.3f})">{gajendra(t, trunk, crown=False)}'
    if rider: g += f'<g transform="translate(-20 -440) scale({flip:.0f} 1)">{rider}</g>'
    return g + '</g>'


def noose(x, y, r, t, k=1.0):
    if k <= 0: return ''
    return (f'<g opacity="{k:.2f}"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r*k:.0f}" ry="{r*0.45*k:.0f}" fill="none" stroke="{O}" stroke-width="18"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r*k:.0f}" ry="{r*0.45*k:.0f}" fill="none" stroke="#F2C230" stroke-width="9" stroke-dasharray="26 10"/></g>')


def smoke(x, y, k, seed=0):
    if k <= 0 or k >= 1: return ''
    r = random.Random(seed); g = ''
    for i in range(9):
        a = r.uniform(0, 2 * math.pi); d = 60 + 220 * k
        g += f'<circle cx="{x+d*math.cos(a):.0f}" cy="{y+d*0.7*math.sin(a):.0f}" r="{90*(1-k)+30:.0f}" fill="#E8E0F0" opacity="{0.85*(1-k):.2f}"/>'
    return g


def rocks(t, x, y, seed=3, n=5):
    r = random.Random(seed); g = ''
    for i in range(n):
        ph = (t * 0.7 + i / n) % 1
        vx = r.uniform(-1, 1) * 420
        px, py = x + vx * ph, y - 900 * ph + 900 * ph * ph
        g += f'<g transform="translate({px:.0f},{py:.0f}) rotate({ph*400+i*60:.0f})"><path d="M-60 30 L-40 -40 L30 -54 L66 0 L40 46 L-20 54Z" fill="#6A5A5A" stroke="{O}" stroke-width="5"/></g>'
    return g


def cracks(x, y, k):
    if k <= 0: return ''
    g = ''
    for i, a in enumerate((-160, -120, -60, -20, 20, 70, 130, 170)):
        L = 260 * k * (0.7 + 0.3 * (i % 3) / 2)
        ex, ey = x + L * math.cos(math.radians(a)), y + L * 0.3 * math.sin(math.radians(a)) + 30
        g += f'<path d="M{x} {y} L{(x+ex)/2+12:.0f} {(y+ey)/2-8:.0f} L{ex:.0f} {ey:.0f}" fill="none" stroke="#1A0A0A" stroke-width="8" stroke-linecap="round"/>'
    return g


def waves(t, y, amp, col='#2E5A7A'):
    d = f'M0 {y} ' + ' '.join(f'Q{x+45} {y - amp*math.sin(t*5+x/80):.0f} {x+90} {y}' for x in range(0, 1080, 90)) + ' V1920 H0Z'
    return f'<path d="{d}" fill="{col}" stroke="{O}" stroke-width="4"/>'


def x_card(text, x, y, k, crossed=0.0):
    if k <= 0: return ''
    w = _f(46).getlength(text) + 60
    g = (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="-50" width="{w:.0f}" height="100" rx="24" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
         f'<text x="0" y="16" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="46" fill="#FFE7B0">{text}</text>')
    if crossed > 0:
        c = crossed
        g += f'<line x1="{-w/2*c:.0f}" y1="{-40*c:.0f}" x2="{w/2*c:.0f}" y2="{40*c:.0f}" stroke="#E8302E" stroke-width="12" stroke-linecap="round"/>'
    return g + '</g>'


def throne_clouds(t):
    s = ''.join(cloud(cx, cy, 2.2, '#F4E4F4', 0.95) for cx, cy in ((180, 1500), (540, 1560), (900, 1500)))
    s += f'<rect x="400" y="1180" width="280" height="300" rx="20" fill="#E2A93B" stroke="{O}" stroke-width="6"/><rect x="380" y="1450" width="320" height="50" rx="14" fill="#C98A2A" stroke="{O}" stroke-width="5"/>'
    return s


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    td = when('देवता', 'hook')
    u = clamp((t - a) / (b - a))
    s = [sky(*SKY, 'g_hk'), ground(1520)]
    s.append(f'<g transform="{shake(t, 0.5)}">')
    s.append(buffalo(t, 1150 - 650 * ease(u), 1760, 0.95, run=1.0, glow=0.3))
    s.append('</g>')
    for i in range(2):
        fall = ease(clamp((t - td) / 0.8))
        s.append(f'<g transform="translate({150+170*i} 1860) rotate({-35*fall:.0f})">{put(0, 0, 0.5, deva(t, i, "raise"))}</g>')
    over = tag('एक भैंसा-राक्षस', 540, 300, popscale(t, a + 0.3), 64, '#FFD54A')
    over += tag('देवता क्यों हारे?', 540, 450, popscale(t, td), 58)
    return S.frame('hook', t, ''.join(s), over)


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    tb, ta, tm = when('ब्रह्मा', 'tapas'), when('अमरता'), when('मृत्यु', 'tapas')
    s = [sky(*DUSK, 'g_tp'), stars(t, 5, 60, 800)]
    s.append('<path d="M-60 1600 L300 820 L420 980 L540 700 L700 1000 L820 860 L1140 1600Z" fill="#C8902A" stroke="#2B1B3A" stroke-width="6"/>'
             '<path d="M470 820 L540 700 L610 820Z" fill="#FFE7A0"/>')
    s.append(ground(1560, '#5A2A1A'))
    for i in range(10):
        ang = i / 10 * 2 * math.pi + t
        r = 230 + 12 * math.sin(t * 7 + i)
        s.append(f'<ellipse cx="{380+r*math.cos(ang):.0f}" cy="{1450+0.35*r*math.sin(ang):.0f}" rx="18" ry="34" fill="url(#flame)"/>')
    s.append(put(380, 1880, 0.62, mahisha(t, 'pray', glow=0.3, expr='calm')))
    k = clamp((t - tb) / 0.8)
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{put(820, 1880 - 40 * math.sin(t * 2), 0.56, brahma(t, "stand", look=-6, glow=0.6))}</g>')
    over = source_card('देवी भागवत पुराण, स्कंध 5', clamp((t - a - 0.1) / 0.4) * (1 - clamp((t - ta + 0.3) / 0.3)), 330)
    over += tag('वर: अमरता?', 540, 330, popscale(t, ta) * (1 - clamp((t - tm + 0.3) / 0.3)), 64, '#FFD54A')
    over += tag('जन्म है, तो मृत्यु भी', 540, 330, popscale(t, tm), 58, '#FFD54A')
    return S.frame('tapas', t, ''.join(s), over)


def scene_boon(t):
    a, b = SC['boon']['start'], SC['boon']['end']
    tdv, tdn, tmn, tp = when('देवता', 'boon'), when('दानव'), when('मनुष्य'), when('पुरुष')
    tw = when('स्त्री', 'boon')
    tb = when('तुम्हारी')
    s = [sky(*DUSK, 'g_bn'), stars(t, 7, 60, 800), ground(1560, '#5A2A1A')]
    laugh = t > tw
    s.append(put(330, 1880, 0.66, mahisha(t, 'evil' if laugh else 'raise', glow=0.3)))
    kb = clamp((t - tb) / 0.6)
    s.append(put(820, 1880, 0.56, brahma(t, 'raise' if t > tb else 'stand', look=-6, glow=0.4 + 0.4 * kb)))
    if kb > 0:
        s.append(rays(820, 1480, t, 10, 60, 380, 0.25 * kb))
    over = ''
    if t < tw - 0.2:
        for i, (st, txt) in enumerate(((tdv, 'देवता'), (tdn, 'दानव'), (tmn, 'मनुष्य'))):
            over += x_card(txt, 220 + 320 * i, 330, popscale(t, st), clamp((t - tp) / 0.4))
        over += tag('कोई पुरुष न मार सके', 540, 500, popscale(t, tp), 54, '#FFD54A')
    elif t < tb - 0.3:
        over += tag('एक स्त्री? कैसे मारेगी!', 540, 330, popscale(t, tw), 56, '#FF8A6A')
    else:
        over += tag('मृत्यु: स्त्री के हाथों', 540, 330, popscale(t, tb), 60, '#FFD54A')
    return S.frame('boon', t, ''.join(s), over)


def scene_heaven(t):
    a, b = SC['heaven']['start'], SC['heaven']['end']
    ti, td = when('इंद्र', 'heaven'), when('देवी', 'heaven')
    if t < td - 0.2:
        s = [sky(*SVARGA, 'g_hv'), stars(t, 9, 40, 700), throne_clouds(t)]
        k = clamp((t - ti) / 0.6)
        s.append(put(540, 1560 - 0 * k, 0.78, mahisha(t, 'raise' if k > 0 else 'evil', glow=0.3 + 0.4 * k)))
        s.append(arrows(t, 4, 6, 700, 1000, 1))
        over = source_card('दुर्गा सप्तशती, अध्याय 2 और 3', clamp((t - a - 0.1) / 0.4) * (1 - clamp((t - ti + 0.3) / 0.3)), 330)
        over += tag('इंद्र के आसन पर महिषासुर', 540, 330, popscale(t, ti), 54, '#FFD54A')
    else:
        s = [sky(*SKY, 'g_hv2'), ground(1560)]
        k = ease(clamp((t - td) / 1.4))
        s.append(rays(540, 1100, t, o=0.2 * k))
        s.append(f'<circle cx="540" cy="1150" r="{500*k:.0f}" fill="url(#halo)"/>')
        s.append(durga_on_lion(t, -300 + 820 * k, 1760, 0.9, run=1 - k, roar=0.5 * k, glow=0.5))
        over = tag('देवी प्रकट हुईं', 540, 330, popscale(t, td), 64, '#FFD54A')
    return S.frame('heaven', t, ''.join(s), over)


def scene_generals(t):
    a, b = SC['generals']['start'], SC['generals']['end']
    tc, tt, tch, tl, tp = when('चिक्षुर'), when('सौ टुकड़े'), when('चामर'), when('सिंह', 'generals'), when('पंजे')
    s = [sky(*SKY, 'g_gn'), ground(1560)]
    if t < tch - 0.2:
        s.append(put(260, 1880, 0.62, durga(t, glow=0.3, look=6)))
        s.append(put(820, 1880, 0.62, chikshura(t, 'raise')))
        u = clamp((t - tc - 1.0) / (tt - tc - 1.0))
        if 0 < u < 1:
            x, y = 860 - 420 * u, 1400 - 80 * math.sin(math.pi * u)
            s.append(f'<g transform="translate({x:.0f},{y:.0f}) rotate(-90)">{spear(0, 0, 0.9)}</g>')
        k = clamp((t - tt) / 0.8)
        if 0 < k < 1:
            r = random.Random(2)
            for i in range(14):
                ang = r.uniform(0, 2 * math.pi)
                d = 40 + 360 * k
                s.append(f'<rect x="{440+d*math.cos(ang):.0f}" y="{1400+d*math.sin(ang):.0f}" width="34" height="10" fill="#8A5A2E" stroke="{O}" stroke-width="2" transform="rotate({ang*57:.0f} {440+d*math.cos(ang):.0f} {1400+d*math.sin(ang):.0f})" opacity="{1-k:.2f}"/>')
            s.append(f'<circle cx="440" cy="1400" r="{80+200*k:.0f}" fill="url(#fireglow)" opacity="{1-k:.2f}"/>')
        over = tag('सेनापति चिक्षुर', 540, 300, popscale(t, tc) * (1 - clamp((t - tt + 0.3) / 0.3)), 60, '#FFD54A')
        over += tag('भाले के सौ टुकड़े', 540, 300, popscale(t, tt), 60, '#FFD54A')
    else:
        fallen = ease(clamp((t - tp) / 0.8))
        rider = f'<g transform="rotate({70*fallen:.0f}) translate({120*fallen:.0f} {300*fallen:.0f})" opacity="{1-0.8*fallen:.2f}">{put(0, 0, 0.5, chamara(t))}</g>'
        s.append(elephant(t, 700, 1620, 0.85, flip=-1, trunk='up', rider=rider))
        u = clamp((t - tl) / (tp - tl + 0.01))
        lx = 140 + 420 * ease(u)
        ly = 1620 - 420 * math.sin(math.pi * clamp(u, 0, 1)) - 300 * ease(u)
        s.append(lion(t, lx, ly, 0.6, flip=-1, run=1 - u if u < 1 else 0, roar=1.0 if t > tl else 0.2))
        if 0 < t - tp < 0.4:
            s.append(f'<rect width="1080" height="1920" fill="#FFF8E0" opacity="{0.6*(1-(t-tp)/0.4):.2f}"/>')
        over = tag('हाथी पर चामर', 540, 300, popscale(t, tch) * (1 - clamp((t - tl + 0.3) / 0.3)), 60, '#FFD54A')
        over += tag('सिंह का पंजा', 540, 300, popscale(t, tl), 62, '#FFD54A')
    return S.frame('generals', t, ''.join(s), over)


def scene_buffalo(t):
    a, b = SC['buffalo']['start'], SC['buffalo']['end']
    tk, tp, ts = when('खुरों'), when('पूँछ'), when('सींगों')
    s = [sky(*DUSK, 'g_bf')]
    s.append(waves(t, 1380, 30 + 90 * clamp((t - tp) / 0.6) * (0.6 + 0.4 * math.sin(t * 4)), '#2E4A6A'))
    s.append(f'<path d="M0 1520 Q540 1480 1080 1520 V1920 H0Z" fill="{GROUND}"/>')
    s.append(cracks(540, 1760, clamp((t - tk) / 1.0)))
    stomp = abs(math.sin(t * 6)) if t > tk else 0
    s.append(f'<g transform="{shake(t, 0.7 * stomp)}">{buffalo(t, 560, 1780 - 30 * stomp, 1.1, glow=0.4)}</g>')
    if t > ts:
        s.append(rocks(t - ts, 330, 1400))
    over = tag('महिष रूप', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tk + 0.3) / 0.3)), 70, '#FFD54A')
    over += tag('धरती टूटी', 540, 300, popscale(t, tk) * (1 - clamp((t - tp + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('समुद्र उफना', 540, 300, popscale(t, tp) * (1 - clamp((t - ts + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('पहाड़ उछले', 540, 300, popscale(t, ts), 62, '#FFD54A')
    return S.frame('buffalo', t, ''.join(s), over)


def scene_forms(t):
    a, b = SC['forms']['start'], SC['forms']['end']
    tn = when('पाश')
    tl, tm, te, tb = when('सिंह', 'forms'), when('पुरुष', 'forms'), when('हाथी', 'forms'), when('भैंसा', 'forms')
    s = [sky(*SKY, 'g_fm'), ground(1560)]
    s.append(put(230, 1700, 0.6, durga(t, glow=0.3, look=6)))
    x, y = 720, 1600
    if t < tl:
        s.append(buffalo(t, x, y, 0.8))
        s.append(noose(x - 40, 1360, 300, t, clamp((t - tn) / 0.5)))
        cur = 'भैंसा'
    elif t < tm:
        s.append(lion(t, x, y, 0.8, flip=1, roar=0.6 + 0.4 * math.sin(t * 5))); cur = 'सिंह'
    elif t < te:
        s.append(put(x, y + 40, 0.66, mahisha(t, 'raise')) + sword(x + 140, y + 40 - 510, 20, 0.7)); cur = 'तलवार वाला पुरुष'
    elif t < tb:
        s.append(elephant(t, x - 50, y + 20, 0.78, flip=-1, trunk='up')); cur = 'हाथी'
    else:
        s.append(buffalo(t, x, y, 0.8, glow=0.3)); cur = 'फिर से भैंसा'
    for i, st in enumerate((tl, tm, te, tb)):
        s.append(smoke(x, 1360, clamp((t - st + 0.15) / 0.7), seed=i))
    over = tag('देवी का पाश', 540, 300, popscale(t, tn) * (1 - clamp((t - tl + 0.3) / 0.3)), 62, '#FFD54A')
    if t > tl - 0.1:
        st = max(v for v in (tl, tm, te, tb) if v <= t + 0.1)
        over += tag(cur, 540, 300, popscale(t, st), 64, '#FFD54A')
    return S.frame('forms', t, ''.join(s), over)


def scene_slay(t):
    a, b = SC['slay']['start'], SC['slay']['end']
    tf, tt, th, ts = when('पैर'), when('त्रिशूल', 'slay'), when('आधा'), when('तलवार', 'slay')
    s = [sky(*DUSK, 'g_sl'), stars(t, 13, 40, 700), ground(1560)]
    bx, by = 640, 1580
    s.append(buffalo(t, bx, by, 1.0))
    # leap from the left onto the buffalo's neck
    u = ease(clamp((t - a) / (tf - a + 0.3)))
    dx, dy = 140 + (bx - 160 - 140) * u, 1640 - (1640 - (by - 290)) * u - 380 * math.sin(math.pi * u)
    if th > t:
        pass
    # half form out of the mouth (drawn before Durga so she stays in front)
    hk = clamp((t - th) / 0.8)
    gone = clamp((t - ts - 0.4) / 0.8)
    if hk > 0:
        mx, my = bx - 400, by - 200
        clip = '<clipPath id="halfclip"><rect x="-400" y="-1100" width="800" height="700"/></clipPath>'
        s.append(f'<g opacity="{1-gone:.2f}" transform="translate(0 {120*gone:.0f})">{clip}<g transform="translate({mx},{my + 240*(1-hk):.0f}) scale(0.55)"><g clip-path="url(#halfclip)" transform="translate(0 400)">{mahisha(t, "raise")}</g></g></g>')
    s.append(put(dx, dy, 0.58, durga(t, pose='stand', glow=0.4, brows='angry' if t > tf else None)))
    if t > tt:
        k = clamp((t - tt) / 0.4)
        s.append(f'<g transform="translate({bx-240},{by-360-200*(1-k):.0f}) rotate(180)">{trishul(0, 0, 0.9)}</g>')
        if t - tt < 0.4:
            s.append(f'<circle cx="{bx-240}" cy="{by-300}" r="{60+200*(t-tt):.0f}" fill="url(#fireglow)"/>')
    if 0 < t - ts < 0.6:
        k = (t - ts) / 0.6
        s.append(f'<path d="M{bx-600} {by-620} Q{bx-380} {by-380} {bx-160} {by-620}" fill="none" stroke="#FFFFFF" stroke-width="{26*(1-k):.0f}" stroke-linecap="round" opacity="{1-k:.2f}"/>')
        s.append(f'<rect width="1080" height="1920" fill="#FFF8E0" opacity="{0.5*(1-k):.2f}"/>')
    over = tag('गर्दन पर पैर', 540, 300, popscale(t, tf) * (1 - clamp((t - tt + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('त्रिशूल का प्रहार', 540, 300, popscale(t, tt) * (1 - clamp((t - th + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('आधा ही बाहर', 540, 300, popscale(t, th) * (1 - clamp((t - ts + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('तलवार का वार', 540, 300, popscale(t, ts), 62, '#FFD54A')
    return S.frame('slay', t, ''.join(s), over)


def scene_name(t):
    a, b = SC['name']['start'], SC['name']['end']
    tm, ts = when('महिषासुरमर्दिनी'), when('चौथे अध्याय')
    s = [sky(*SKY, 'g_nm'), stars(t, 15, 40, 700), ground(1560)]
    s.append('<circle cx="540" cy="1200" r="560" fill="url(#halo)"/>')
    s.append(rays(540, 1150, t, o=0.15))
    s.append(durga_on_lion(t, 560, 1740, 0.92, glow=0.5))
    if t > ts - 0.3:
        k = clamp((t - ts + 0.3) / 0.6)
        for i, x in enumerate((90, 990)):
            s.append(f'<g opacity="{k:.2f}">{put(x, 1900, 0.42, deva(t, i, "pray"))}</g>')
    for i in range(10):
        z = ((t * 0.4 + i / 10) % 1)
        s.append(f'<circle cx="{60+i*105:.0f}" cy="{200+1000*z:.0f}" r="12" fill="{["#F7A01E","#FFFFFF","#E8302E","#F2C230"][i%4]}" opacity="{1-z:.2f}"/>')
    over = tag('महिषासुरमर्दिनी', 540, 300, popscale(t, tm) * (1 - clamp((t - ts + 0.3) / 0.3)), 72, '#FFD54A')
    over += tag('अध्याय 4: देवताओं की स्तुति', 540, 300, popscale(t, ts), 52, '#FFD54A')
    return S.frame('name', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky(*DUSK, 'g_en'), stars(t, 17, 80, 1000), ground(1500, '#4A1A10')]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)"/>')
    s.append(durga_on_lion(t, 520, 1720, 0.9, glow=0.4))
    for i, x in enumerate((110, 970)):
        s.append(diya(x, 1600, 1.3, t, seed=i))
    over = tag('मासिक दुर्गाष्टमी', 540, 300, popscale(t, a + 0.2), 70, '#FFD54A')
    over += source_card('देवी भागवत पुराण 5 · दुर्गा सप्तशती 2 से 4', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'tapas': scene_tapas, 'boon': scene_boon, 'heaven': scene_heaven, 'generals': scene_generals,
          'buffalo': scene_buffalo, 'forms': scene_forms, 'slay': scene_slay, 'name': scene_name, 'end': scene_end}
