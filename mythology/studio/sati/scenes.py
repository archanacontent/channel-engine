import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, shiva_meditate, place, poly, _f, stars


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_km = _load('kmscenes', '/home/claude/kamakhya/scenes.py')
_sm = _load('smscenes', '/home/claude/somnath/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_sr = _load('srscenes', '/home/claude/shivaratri/scenes.py')
_rk = _load('rkscenes', '/home/claude/ravankailash/scenes.py')
sati, daksha, deva, wife, uma = _km.sati, _sm.daksha, _sm.deva, _sm.wife, _sm.uma
yajna, brahma, bull, narada, vimana = _br.yajna, _br.brahma, _kd.bull, _sv.narada, _sr.vimana
nandishvara, peak = _rk.nandishvara, _rk.peak

S = Story('/home/claude/sati/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# shiva palette (brand.yaml): a Shiva and Sati story; the previous video (Ayyappa, Part 3) used ekadashi
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
FIRE_SKY = ('#1A0E2A', '#4A2250', '#B8503A')


# ---------------- characters and props (reusable) ----------------
def mena_mother(t, **kw):
    """Daksha's wife (Sati's mother): older, saffron saree. Feet at 0,0."""
    return woman(t, '#E6B88E', '#E8913A', '#8E1B2A', old=True, **kw)


def virabhadra(t, rage=1.0):
    """Virabhadra: huge, dark, many-armed, matted hair, red eyes of rage. Feet at 0,0 (~900 tall at s=1)."""
    g = f'<ellipse cx="0" cy="-460" rx="{420+20*math.sin(t*8):.0f}" ry="560" fill="url(#cursglow)" opacity="{0.8*rage:.2f}"/>'
    sk = '#2A2A48'
    for i, (ex, ey) in enumerate(((-260, -820), (260, -820), (-300, -640), (300, -640), (-250, -470), (250, -470))):
        w = 10 * math.sin(t * 7 + i)
        sx = -70 if ex < 0 else 70
        g += poly([(sx, -570), ((sx + ex) / 2, (ey - 600) / 2 - 20), (ex + w, ey)], 30, sk)
        g += f'<circle cx="{ex+w:.0f}" cy="{ey}" r="20" fill="{sk}" stroke="{O}" stroke-width="5"/>'
        if i < 2:
            g += f'<path d="M{ex+w:.0f} {ey} l0 -150" stroke="#C8CCD8" stroke-width="12" stroke-linecap="round"/><path d="M{ex+w-30:.0f} {ey-150} h60 l-30 -60z" fill="#C8CCD8" stroke="{O}" stroke-width="4"/>'
    g += asura(t, sk, '#8E1B2A', 'evil', headwear='none', expr='evil', seed=9)
    g += '<path d="M-74 -690 Q-110 -880 0 -880 Q110 -880 74 -690 Q40 -760 0 -770 Q-40 -760 -74 -690Z" fill="#14101E" stroke="#2B1B3A" stroke-width="5"/>'
    g += '<path d="M-10 -840 q10 -60 30 -80 M20 -850 q20 -40 50 -50" stroke="#14101E" stroke-width="22" stroke-linecap="round" fill="none"/>'
    g += '<circle cx="-24" cy="-700" r="6" fill="#FF3A2A"/><circle cx="24" cy="-700" r="6" fill="#FF3A2A"/>'
    return g


def goat_head(hy=-700):
    """A goat's head to sit on a figure's neck (asura head centre at 0,hy)."""
    return (f'<path d="M-40 {hy-60} Q-140 {hy-140} -150 {hy-40} Q-120 {hy-100} -50 {hy-40}Z M40 {hy-60} Q140 {hy-140} 150 {hy-40} Q120 {hy-100} 50 {hy-40}Z" fill="#B8A890" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-60 {hy-30} Q-130 {hy} -120 {hy+30} Q-80 {hy+10} -56 {hy}Z M60 {hy-30} Q130 {hy} 120 {hy+30} Q80 {hy+10} 56 {hy}Z" fill="#E8DCC8" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-62 {hy-50} Q-70 {hy+80} -30 {hy+130} Q0 {hy+150} 30 {hy+130} Q70 {hy+80} 62 {hy-50} Q0 {hy-100} -62 {hy-50}Z" fill="#F2ECE0" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="{hy+118}" rx="32" ry="20" fill="#C8A8A0" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="-12" cy="{hy+116}" r="5" fill="{O}"/><circle cx="12" cy="{hy+116}" r="5" fill="{O}"/>'
            f'<ellipse cx="-28" cy="{hy-4}" rx="12" ry="9" fill="#FFF" stroke="{O}" stroke-width="3"/><ellipse cx="28" cy="{hy-4}" rx="12" ry="9" fill="#FFF" stroke="{O}" stroke-width="3"/>'
            f'<rect x="-34" y="{hy-7}" width="12" height="6" fill="{O}"/><rect x="22" y="{hy-7}" width="12" height="6" fill="{O}"/>'
            f'<path d="M-14 {hy+150} Q0 {hy+200} 14 {hy+150}" fill="#E8DCC8" stroke="{O}" stroke-width="4"/>')


def daksha_goat(t, pose='pray', look=0):
    """Daksha after the yagna: his own body with a goat's head. Feet at 0,0."""
    body = asura(t, '#E6B88E', '#8E1B2A', pose, beard=False, headwear='none', expr='calm', seed=6, look=look)
    return body + f'<ellipse cx="0" cy="-700" rx="80" ry="120" fill="#E6B88E"/>' + goat_head()


def sati_on_bull(t, x, y, s, walk=0.0):
    """Sati seated on a decorated bull (facing left), a saddle cloth over her legs."""
    bob = 8 * abs(math.sin(walk * 6))
    g = bull(t, x, y - bob, s, glow=0.0)
    g += put(x + 20 * s, y - bob - 300 * s, 0.5 * s, sati(t, pose='stand', look=-4, mouth='sad'))
    g += f'<g transform="translate({x+20*s:.0f} {y-bob-330*s:.0f}) scale({s:.2f})"><path d="M-150 -40 H150 L130 90 H-130Z" fill="#C8202E" stroke="{O}" stroke-width="6"/>'
    g += '<path d="M-140 60 H140" stroke="#E2A93B" stroke-width="10"/>' + ''.join(f'<circle cx="{k*50}" cy="90" r="10" fill="#E2A93B" stroke="{O}" stroke-width="3"/>' for k in range(-2, 3)) + '</g>'
    return g


def yagna_hall(t, gid, cols=FIRE_SKY, fire_s=1.5, fx=540):
    s = [sky(*cols, gid), stars(t, 4, 50, 700)]
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="#5A3A3A"/>')
    for px in (80, 1000):
        s.append(f'<rect x="{px-24}" y="700" width="48" height="560" fill="#C8A070" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M20 720 L540 560 L1060 720Z" fill="#8E1B2A" stroke="{O}" stroke-width="6"/>')
    for k in range(8):
        s.append(f'<path d="M{70+k*125} 720 q30 40 60 0" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    if fire_s: s.append(yajna(fx, 1420, t, fire_s))
    return ''.join(s)


def kailash_sky(t, gid, cols=SKY):
    s = [sky(*cols, gid), stars(t, 7, 90, 900)]
    s.append(peak(540, 1250, 1.5))
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="{GROUND}"/>')
    return ''.join(s)


def share_bowls(t, k, cross_k):
    """A row of offering bowls for the gods, and one empty place for Shiva that gets a red cross."""
    if k <= 0: return ''
    g = ''
    names = ['इंद्र', 'अग्नि', 'वरुण', 'शिव']
    for i, n in enumerate(names):
        x = 190 + i * 235
        kk = clamp(k * 4 - i)
        if kk <= 0: continue
        full = n != 'शिव'
        g += f'<g transform="translate({x} 860) scale({ease(kk):.2f})"><path d="M-80 0 Q0 80 80 0Z" fill="#C98A3A" stroke="{O}" stroke-width="5"/>'
        if full: g += '<ellipse cy="0" rx="70" ry="22" fill="#F7D060" stroke="#2B1B3A" stroke-width="4"/>'
        else: g += '<ellipse cy="0" rx="70" ry="22" fill="#2A1A1A" stroke="#2B1B3A" stroke-width="4"/>'
        g += f'<text y="120" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="48" fill="#FFE7B0" stroke="#1A1030" stroke-width="8" paint-order="stroke">{n}</text></g>'
        if not full and cross_k > 0:
            g += f'<g transform="translate({x} 870)" opacity="{cross_k:.2f}"><path d="M-70 -70 L70 70 M70 -70 L-70 70" stroke="#E8323C" stroke-width="18" stroke-linecap="round"/></g>'
    return g


def invite_card(x, y, k, name, crossed=0.0):
    if k <= 0: return ''
    g = (f'<g transform="translate({x} {y}) scale({ease(k):.2f})"><rect x="-130" y="-90" width="260" height="180" rx="18" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
         f'<path d="M-130 -90 L0 10 L130 -90" fill="none" stroke="#7A5232" stroke-width="6"/>'
         f'<text y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="48" fill="#5A2A10">{name}</text></g>')
    if crossed > 0:
        g += f'<g transform="translate({x} {y})" opacity="{crossed:.2f}"><path d="M-110 -110 L110 110 M110 -110 L-110 110" stroke="#E8323C" stroke-width="18" stroke-linecap="round"/></g>'
    return g


def arrow_fly(t, t0, y, k=1.0):
    if t < t0: return ''
    u = ((t - t0) * 0.9) % 1
    x = -100 + 1300 * u
    return f'<g transform="translate({x:.0f} {y})"><path d="M-120 0 H60" stroke="#8A5A2E" stroke-width="10"/><path d="M60 -22 L110 0 L60 22Z" fill="#C8CCD8" stroke="{O}" stroke-width="4"/><path d="M-120 0 l-30 -20 M-120 0 l-30 20" stroke="#E8323C" stroke-width="8"/></g>'


def blue_feet(x, y, k, t):
    """Shiva's feet in a glowing circle, as seen in Sati's meditation."""
    if k <= 0: return ''
    g = f'<g transform="translate({x} {y}) scale({ease(k):.2f})" opacity="{clamp(k*1.5):.2f}"><circle r="{190+10*math.sin(t*3):.0f}" fill="url(#halo)"/><circle r="150" fill="#2E2260" stroke="#9AD8F0" stroke-width="6" opacity=".7"/>'
    for sx in (-50, 50):
        g += f'<path d="M{sx-34} 60 Q{sx-40} -40 {sx} -70 Q{sx+40} -40 {sx+34} 60 Q{sx} 80 {sx-34} 60Z" fill="#7FA8D8" stroke="{O}" stroke-width="5"/>'
        for k2 in range(5): g += f'<circle cx="{sx-24+k2*12}" cy="-74" r="8" fill="#7FA8D8" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def flames(x, y, s, t, k):
    if k <= 0: return ''
    g = f'<g transform="translate({x} {y}) scale({s*k:.2f})">'
    for i in range(9):
        xx = -200 + i * 50; h = 260 + 140 * abs(math.sin(t * 7 + i * 1.3))
        g += f'<path d="M{xx-34} 0 Q{xx-28} {-h*0.6:.0f} {xx} {-h:.0f} Q{xx+28} {-h*0.6:.0f} {xx+34} 0Z" fill="{"#FFB040" if i % 2 else "#FF6A2A"}" opacity=".9"/>'
    return g + f'<circle cy="-260" r="330" fill="url(#fireglow)" opacity=".7"/></g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [yagna_hall(t, 'g_hk', fire_s=2.2)]
    s.append(put(540, 1880, 0.9, sati(t, pose='namaste', mouth='sad', glow=0.4 + 0.2 * math.sin(t * 3))))
    s.append(flames(540, 1880, 1.0, t, 0.35 + 0.1 * math.sin(t * 2)))
    s.append(qmark(t, 1.6))
    over = tag('सती', 540, 330, popscale(t, 0.3), 90, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def qmark(t, t0, y=820):
    if t < t0: return ''
    k = popscale(t, t0)
    return f'<text x="860" y="{y-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>'


def scene_intro(t):
    a, b = SC['intro']['start'], SC['intro']['end']
    ts = when('सती,', 'intro')
    s = [kailash_sky(t, 'g_in')]
    if t < ts:
        k = popscale(t, a + 0.5, 0.6)
        s.append(f'<g transform="translate(540 1000) scale({k:.2f})"><rect x="-230" y="-170" width="460" height="340" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="8"/>'
                 f'<path d="M0 -150 V150" stroke="#7A5232" stroke-width="6"/><path d="M-190 -100 H-30 M-190 -40 H-30 M-190 20 H-30 M30 -100 H190 M30 -40 H190 M30 20 H190" stroke="#B8946A" stroke-width="10"/></g>')
        over = source_card('भागवत पुराण, स्कंध 4', popscale(t, a + 0.6), 560)
        over += source_card('शिव पुराण, रुद्र संहिता, सती खंड', popscale(t, a + 3.5), 1380)
    else:
        s.append(put(200, 1880, 0.7, daksha(t, 'stand', look=4)))
        s.append(put(540, 1880, 0.74, sati(t, pose='namaste', look=0)))
        s.append(place(850, 1880, 0.62, shiva_stand(t, look=-4)))
        over = tag('दक्ष', 200, 1000, popscale(t, ts + 0.5), 56) + tag('सती', 540, 960, popscale(t, ts + 0.2), 60, '#FFD54A') + tag('शिव', 880, 960, popscale(t, ts + 2.0), 56)
        over += tag('सती और दक्ष यज्ञ', 540, 330, popscale(t, ts), 70, '#FFD54A')
    return S.frame('intro', t, ''.join(s), over)


def scene_pride(t):
    a, b = SC['pride']['start'], SC['pride']['end']
    tb, tbr, tn = when('ब्रह्मा', 'pride'), when('बृहस्पतिसव', 'pride'), when('नहीं बुलाया', 'pride')
    if t < tb:
        s = [kailash_sky(t, 'g_pr')]
        s.append(put(260, 1880, 0.78, daksha(t, 'stand', expr='evil', look=4)))
        s.append(place(820, 1880, 0.66, shiva_meditate(t)))
        z = 12 * math.sin(t * 8)
        s.append(f'<path d="M420 {1250+z:.0f} L500 1180 L560 1290 L640 1200" fill="none" stroke="#E8323C" stroke-width="14" stroke-linecap="round"/>')
        over = tag('पुराना बैर', 540, 330, popscale(t, a + 0.3), 80, '#FFD54A')
    elif t < tbr:
        s = [kailash_sky(t, 'g_pr2')]
        s.append(put(760, 1880, 0.78, brahma(t, 'raise', look=-4, glow=0.3)))
        up = ease(clamp((t - tb - 1.0) / 1.5))
        s.append(put(300, 1880, 0.82, daksha(t, 'stand', expr='evil' if up > 0.9 else 'calm', look=4, glow=0.5 * up)))
        s.append(f'<g transform="translate(300 {1880-0.82*900 - 160*(1-up):.0f}) scale(1.2)" opacity="{up:.2f}"><path d="M-50 0 L-56 -70 L-26 -44 L0 -90 L26 -44 L56 -70 L50 0Z" fill="#F7D060" stroke="{O}" stroke-width="5"/></g>')
        over = tag('प्रजापतियों के प्रमुख', 540, 330, popscale(t, tb + 0.8), 70, '#FFD54A')
        over += tag('अहंकार', 300, 800, popscale(t, when('अहंकार', 'pride')), 64, '#FF8A6A')
    else:
        s = [yagna_hall(t, 'g_pr3', fire_s=1.6)]
        for i, x in enumerate((200, 880)):
            s.append(put(x, 1880, 0.6, deva(t, i, 'pray', look=4 if x < 540 else -4)))
        s.append(put(540, 1900, 0.5, daksha(t, 'raise', expr='evil')))
        over = tag('बृहस्पतिसव यज्ञ', 540, 330, popscale(t, tbr), 72, '#FFD54A')
        over += invite_card(540, 720, popscale(t, tn), 'शिव', clamp((t - tn - 0.8) / 0.3))
    return S.frame('pride', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tsay = when('उन्होंने शिव से', 'ask')
    s = [kailash_sky(t, 'g_as')]
    for i in range(3):
        u = ((t - a) * 0.12 + i * 0.33) % 1
        x = 1250 - 1500 * u; y = 520 + i * 150 + 30 * math.sin(t * 2 + i)
        s.append(vimana(x, y, 0.5, t))
        s.append(put(x - 40, y - 10, 0.22, wife(t, i, pose='namaste')))
        s.append(put(x + 50, y - 10, 0.22, deva(t, i, 'stand')))
    if t < tsay:
        s.append(put(540, 1880, 0.84, sati(t, pose='stand', look=3)))
        over = tag('विमानों में देवता', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A')
    else:
        s.append(put(330, 1880, 0.82, sati(t, pose='ask', look=4)))
        s.append(place(800, 1880, 0.64, shiva_stand(t, look=-4)))
        over = tag('माँ और बहनें', 540, 330, popscale(t, tsay + 1.5), 76, '#FFD54A')
    return S.frame('ask', t, ''.join(s), over)


def scene_warn(t):
    a, b = SC['warn']['start'], SC['warn']['end']
    tk, tg = when('कड़वे', 'warn'), when('पर सती', 'warn')
    if t < tg:
        s = [kailash_sky(t, 'g_wn')]
        s.append(place(700, 1880, 0.7, shiva_stand(t, look=-4)))
        s.append(put(260, 1880, 0.78, sati(t, pose='stand', look=4, mouth='sad')))
        if t < tk:
            over = tag('बिना बुलाए नहीं', 540, 330, popscale(t, a + 0.6), 76, '#FFD54A')
            over += invite_card(540, 760, popscale(t, a + 1.2), 'नहीं', 0.0)
        else:
            s.append(arrow_fly(t, tk + 0.3, 760) + arrow_fly(t, tk + 0.8, 900))
            over = tag('कड़वे वचन > बाण', 540, 330, popscale(t, tk), 76, '#FFD54A')
            over += source_card('भागवत पुराण 4.3', clamp((t - tk - 2.0) / 0.4), 560)
    else:
        s = [kailash_sky(t, 'g_wn2')]
        u = clamp((t - tg - 0.5) / 5.0)
        x = 1000 - 700 * ease(u)
        s.append(sati_on_bull(t, x, 1860, 0.95, walk=t))
        for i, dx in enumerate((-300, 330)):
            s.append(put(x + dx, 1880 - 20 * abs(math.sin(t * 6 + i)), 0.55, nandishvara(t, 'stand')))
        over = tag('शिव के गण साथ चले', 540, 330, popscale(t, tg + 1.0), 70, '#FFD54A')
    return S.frame('warn', t, ''.join(s), over)


def scene_arrive(t):
    a, b = SC['arrive']['start'], SC['arrive']['end']
    tm, tf, ts = when('केवल', 'arrive'), when('पिता ने', 'arrive'), when('कोई भाग', 'arrive')
    s = [yagna_hall(t, 'g_ar', fire_s=1.2, fx=760)]
    if t < tf:
        for i, x in enumerate((760, 960)):
            s.append(put(x, 1880, 0.55, deva(t, i, 'stand', look=4)))
        hug = ease(clamp((t - tm) / 0.8))
        s.append(put(330, 1880, 0.8, sati(t, pose='stand' if hug < 0.5 else 'namaste', mouth='sad', look=4)))
        s.append(put(560 - 80 * hug, 1880, 0.74, mena_mother(t, pose='namaste' if hug > 0.5 else 'stand', look=-4)))
        s.append(put(120 + 60 * hug, 1880, 0.7, wife(t, 1, pose='namaste', look=4)) if hug > 0 else '')
        over = tag('दक्ष का डर', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A') if t < tm else tag('माँ और बहनें', 540, 330, popscale(t, tm), 76, '#FFD54A')
    elif t < ts:
        s.append(put(300, 1880, 0.8, sati(t, pose='ask', mouth='sad', look=4)))
        s.append(f'<g transform="translate(780 1880) scale(-1 1)">{put(0, 0, 0.82, daksha(t, "stand", expr="evil"))}</g>')
        over = tag('पिता ने मुँह फेरा', 540, 330, popscale(t, tf), 72, '#FF8A6A')
    else:
        s.append(put(540, 1900, 0.7, sati(t, pose='stand', mouth='sad', glow=0.3 * clamp((t - ts - 1.5) / 1.0))))
        over = share_bowls(t, clamp((t - ts) / 1.2), clamp((t - ts - 1.6) / 0.3))
        over += tag('शिव का भाग नहीं', 540, 330, popscale(t, ts), 76, '#FF8A6A')
        over += source_card('भागवत पुराण 4.4', clamp((t - ts - 2.2) / 0.4), 1120)
    return S.frame('arrive', t, ''.join(s), over)


def scene_speech(t):
    a, b = SC['speech']['start'], SC['speech']['end']
    tn = when('जिसने', 'speech')
    s = [yagna_hall(t, 'g_sp', cols=('#2A0A14', '#6A1A2A', '#C8403A'), fire_s=1.0, fx=900)]
    rage = 0.4 + 0.2 * math.sin(t * 5)
    s.append(put(380, 1880, 0.92, sati(t, pose='curse', look=4, mouth='open' if (t * 3) % 1 < 0.5 else 'sad', glow=rage, brows='angry')))
    shrink = ease(clamp((t - a) / 6))
    s.append(put(860, 1880, 0.72 - 0.12 * shrink, daksha(t, 'stand', expr='evil', look=-4)))
    if t > tn:
        s.append(f'<circle cx="380" cy="1400" r="{300+20*math.sin(t*6):.0f}" fill="url(#cursglow)" opacity=".7"/>')
    over = tag('शिव का कोई शत्रु नहीं', 540, 330, popscale(t, a + 1.5), 70, '#FFD54A') if t < tn else tag('यह देह नहीं रखूँगी', 540, 330, popscale(t, tn), 72, '#FF8A6A')
    over += source_card('भागवत पुराण 4.4.11 से 4.4.23', clamp((t - tn - 2.0) / 0.4), 560)
    return S.frame('speech', t, ''.join(s), over)


def scene_yoga(t):
    a, b = SC['yoga']['start'], SC['yoga']['end']
    tj, tp, tc, tf = when('जल', 'yoga'), when('प्राण', 'yoga'), when('शिव के चरण', 'yoga'), when('योग की अग्नि', 'yoga')
    s = [yagna_hall(t, 'g_yg', cols=SKY, fire_s=0)]
    fade = 1 - clamp((t - tf - 2.5) / 1.5)
    x, sc = 540, 0.9
    s.append(f'<ellipse cx="{x}" cy="1880" rx="260" ry="50" fill="#8A5A3A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<g opacity="{fade:.2f}">' + put(x, 1880, sc, sati(t, pose='namaste', mouth='smile', glow=0.3 + 0.4 * clamp((t - tp) / 3))) + '</g>')
    over = tag('उत्तर की ओर', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
    if t >= tj: over = tag('योग', 540, 330, popscale(t, tj + 1.0), 86, '#FFD54A')
    if tj <= t < tp:
        for i in range(5):
            u = ((t - tj) * 0.8 + i * 0.2) % 1
            s.append(f'<ellipse cx="{x-140+60*i*0.3:.0f}" cy="{1640-200*u:.0f}" rx="10" ry="16" fill="#8FD0F0" opacity="{1-u:.2f}"/>')
    if tp <= t < tc + 1.0:
        pts = [(x, 1880 - sc * 330), (x, 1880 - sc * 470), (x, 1880 - sc * 610), (x, 1880 - sc * 725)]
        labels = ['नाभि', 'हृदय', 'कंठ', 'भौंहें']
        u = clamp((t - tp - 0.4) / 3.4) * 3
        i0 = min(3, int(u)); f = u - i0
        px = pts[i0][1] + (pts[min(3, i0 + 1)][1] - pts[i0][1]) * (f if i0 < 3 else 0)
        s.append(f'<circle cx="{x}" cy="{px:.0f}" r="{22+4*math.sin(t*10):.0f}" fill="#FFF3C4" fill-opacity=".35" stroke="#FFD54A" stroke-width="5"/>')
        for k in range(i0 + 1):
            side = 1 if k % 2 == 0 else -1
            over += tag(labels[k], x + side * 260, pts[k][1] - 100 if k == 3 else pts[k][1] - 150, popscale(t, tp + 0.4 + k * 1.1), 48)
    if tc <= t < tf:
        s.append(blue_feet(540, 760, popscale(t, tc, 0.6), t))
        over += tag('शिव के चरण', 540, 1000, popscale(t, tc + 0.4), 56, '#9AD8F0')
    if t >= tf:
        s.append(flames(x, 1880, 1.25, t, ease(clamp((t - tf) / 1.0))))
        over = tag('योग की अग्नि', 540, 330, popscale(t, tf), 80, '#FFD54A')
        over += source_card('भागवत पुराण 4.4.24 से 27', clamp((t - tf - 1.0) / 0.4), 560)
    return S.frame('yoga', t, ''.join(s), over)


def scene_veera(t):
    a, b = SC['veera']['start'], SC['veera']['end']
    tv, td = when('वीरभद्र', 'veera'), when('उन्होंने दक्ष', 'veera')
    if t < tv:
        s = [kailash_sky(t, 'g_vr', cols=('#1A0A1E', '#3A1A3A', '#8A2A3A'))]
        s.append(put(240, 1880, 0.7, narada(t, 'stand', look=4)))
        thrown = clamp((t - a - 3.5) / 0.6)
        s.append(place(760, 1880, 0.7, shiva_stand(t, look=-4)))
        if thrown > 0:
            hx, hy = 860 - 200 * thrown, 1120 + 700 * ease(thrown)
            s.append(f'<path d="M{hx} {hy-80} q30 40 0 80 q-30 40 0 80" fill="none" stroke="#1A1030" stroke-width="14" stroke-linecap="round"/>')
            if thrown >= 1:
                s.append(f'<circle cx="660" cy="1860" r="{100+300*clamp((t-a-4.1)/0.5):.0f}" fill="url(#cursglow)" opacity=".8"/>')
        over = tag('नारद जी से समाचार', 540, 330, popscale(t, a + 0.3), 70, '#FFD54A') if t < a + 3.5 else tag('जटा धरती पर', 540, 330, popscale(t, a + 3.5), 76, '#FF8A6A')
    elif t < td:
        s = [kailash_sky(t, 'g_vr2', cols=('#1A0A1E', '#3A1A3A', '#8A2A3A'))]
        r = ease(clamp((t - tv) / 1.5))
        s.append(put(540, 1900 + 300 * (1 - r), 0.95, virabhadra(t)))
        over = tag('वीरभद्र', 540, 330, popscale(t, tv), 90, '#FF8A6A')
    else:
        s = [yagna_hall(t, 'g_vr3', fire_s=0)]
        u = clamp((t - td) / 1.0)
        for i in range(10):
            ang = i * 0.63; d = 500 * ease(u)
            s.append(f'<circle cx="{540+d*math.cos(ang):.0f}" cy="{1380-200*math.sin(ang)*ease(u):.0f}" r="{30-10*u:.0f}" fill="#FFB040" opacity="{1-u*0.5:.2f}"/>')
        s.append(f'<g transform="translate(540 1430) rotate({40*ease(u):.0f})">' + yajna(0, 0, t, 1.3) + '</g>')
        s.append(put(760, 1900, 0.8, virabhadra(t)))
        fall = ease(clamp((t - td - 2.5) / 0.8))
        s.append(f'<g transform="translate(230 1880) rotate({-80*fall:.0f})">{put(0, 0, 0.7, daksha(t, "raise", expr="evil", look=4))}</g>')
        if fall > 0:
            s.append(f'<rect width="1080" height="1920" fill="#C8202E" opacity="{0.35*(1-clamp((t-td-3.3)/0.6)):.2f}"/>')
        over = tag('यज्ञ नष्ट', 540, 330, popscale(t, td), 86, '#FF8A6A')
        over += source_card('भागवत पुराण 4.5', clamp((t - td - 3.5) / 0.4), 560)
    return S.frame('veera', t, ''.join(s), over)


def scene_peace(t):
    a, b = SC['peace']['start'], SC['peace']['end']
    tg = when('दक्ष को', 'peace')
    if t < tg:
        s = [kailash_sky(t, 'g_pc')]
        s.append(place(540, 1700, 0.62, shiva_meditate(t, eyes='open')))
        s.append(f'<circle cx="540" cy="1300" r="{300+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".5"/>')
        s.append(put(170, 1890, 0.62, brahma(t, 'pray', look=4)))
        s.append(put(910, 1890, 0.6, deva(t, 0, 'pray', look=-4)))
        over = tag('शिव शांत हुए', 540, 330, popscale(t, a + 1.5), 76, '#FFD54A')
    else:
        s = [yagna_hall(t, 'g_pc2', cols=SKY, fire_s=1.4, fx=760)]
        g = ease(clamp((t - tg - 0.3) / 1.2))
        s.append(f'<circle cx="330" cy="1300" r="{320*g:.0f}" fill="url(#halo)" opacity=".6"/>')
        s.append(put(330, 1880, 0.8, daksha_goat(t, 'pray', look=4)))
        over = tag('बकरे का सिर', 540, 330, popscale(t, tg), 80, '#FFD54A')
        over += tag('यज्ञ पूरा', 760, 900, popscale(t, when('पूरा', 'peace')), 64)
        over += source_card('भागवत पुराण 4.6 और 4.7', clamp((t - tg - 3.0) / 0.4), 560)
    return S.frame('peace', t, ''.join(s), over)


def scene_reborn(t):
    a, b = SC['reborn']['start'], SC['reborn']['end']
    tam = when('अंबिका', 'reborn')
    s = [sky('#1E2A4A', '#4A6A9A', '#C8D8EE', 'g_rb'), peak(300, 1260, 1.3), peak(820, 1260, 1.1)]
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="#6A7A9A"/>')
    if t < tam:
        s.append(put(540, 1880, 0.86, woman(t, '#E6B88E', '#3E6FB5', '#E2A93B', pose='hold', crown=True, look=0)))
        glow = 0.5 + 0.2 * math.sin(t * 3)
        s.append(f'<circle cx="540" cy="{1880-0.86*430:.0f}" r="{90+10*math.sin(t*4):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
        over = tag('हिमालय, मेना की बेटी', 540, 330, popscale(t, a + 0.5), 70, '#FFD54A')
    else:
        u = ease(clamp((t - tam) / 2.0))
        s.append(put(700 - 160 * u, 1880, 0.82, uma(t, pose='namaste', look=4)))
        s.append(place(860, 1880, 0.66, shiva_stand(t, look=-4)))
        s.append(f'<circle cx="700" cy="1400" r="{380*u:.0f}" fill="url(#halo)" opacity="{0.5*u:.2f}"/>')
        over = tag('अंबिका और शिव', 540, 330, popscale(t, tam), 80, '#FFD54A')
        over += source_card('भागवत पुराण 4.7.58 और 59', clamp((t - tam - 2.0) / 0.4), 560)
    return S.frame('reborn', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'pride': scene_pride, 'ask': scene_ask, 'warn': scene_warn,
          'arrive': scene_arrive, 'speech': scene_speech, 'yoga': scene_yoga, 'veera': scene_veera, 'peace': scene_peace,
          'reborn': scene_reborn}
