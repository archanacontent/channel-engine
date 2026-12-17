import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
_ut = _load('utscenes', '/home/claude/utpanna/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_kd = _load('kdscenes', '/home/claude/kedar/scenes.py')
_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
arjuna, drona, bow, soldier, army, chariot, wheel, flag = _vs.arjuna, _vs.drona, _vs.bow, _vs.soldier, _vs.army, _vs.chariot, _vs.wheel, _vs.flag
white_horse, shake, rays, x_icon = _vs.white_horse, _vs.shake, _vs.rays, _vs.x_icon
sword, trishul, gada, pandava, bhima = _ut.sword, _ut.trishul, _mk.gada, _kd.pandava, _kd.bhima
_human_head = _hn._human_head

S = Story('/home/claude/abhimanyu/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): Mahabharata topic; krishna was used by the morning video, vishnu is the next closest
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
FIELD = '#3A4A3A'
DUSK = ('#0B2447', '#5A3A6A', '#E08A5A')
AB_SKIN, AB_CLOTH = '#E6B88E', '#3E8E5A'


# ---------------- characters and props (reusable) ----------------
def abhimanyu(t, pose='stand', bow_k=1.0, look=0, mouth='smile', prop=None):
    """Abhimanyu, Arjuna and Subhadra's son: a young beardless prince in green with a crown. Feet at 0,0.
    pose: stand / raise / pray like asura(); bow_k shows a bow; prop 'sword' (sword and shield), 'wheel' (chariot wheel overhead),
    'gada' (mace raised)."""
    base = 'raise' if prop in ('sword', 'gada') else ('evil' if prop == 'wheel' else pose)
    g = asura(t, AB_SKIN, AB_CLOTH, base, headwear='crown', seed=14)
    g += _human_head(t, AB_SKIN, hy=-700, hair='none', look=look, seed=14, mouth=mouth)
    hy = -700
    g += f'<path d="M-62 {hy-4} Q-66 {hy-74} 0 {hy-76} Q66 {hy-74} 62 {hy-4} Q50 {hy-44} 0 {hy-48} Q-50 {hy-44} -62 {hy-4}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-56 {hy-46} L-60 {hy-120} L-30 {hy-90} L0 {hy-140} L30 {hy-90} L60 {hy-120} L56 {hy-46}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/><circle cx="0" cy="{hy-86}" r="10" fill="#3E8E5A" stroke="{O}" stroke-width="3"/>'
    if prop == 'sword':
        g += sword(210, -760, -20, 1.0)
        g += f'<g transform="translate(-100 -420)"><circle r="78" fill="#8A5A2E" stroke="{O}" stroke-width="6"/><circle r="50" fill="none" stroke="#E2A93B" stroke-width="6"/><circle r="14" fill="#E2A93B" stroke="{O}" stroke-width="3"/></g>'
    elif prop == 'gada':
        g += gada(210, -740, 0.8, 20)
    elif prop == 'wheel':
        g += wheel(0, -900, 150, t, 0.2)
    elif bow_k > 0 and pose == 'raise':
        g += f'<g opacity="{bow_k:.2f}">{bow(210, -770, 0.95, -100)}</g>'
    elif bow_k > 0 and pose == 'stand':
        g += f'<g opacity="{bow_k:.2f}">{bow(-100, -398, 0.9)}</g>'
    return g


def subhadra(t, pose='stand', glow=0.0, womb=0.0):
    """Subhadra, Krishna's sister and Arjuna's wife: purple saree, crown. womb 0..1 lights a glowing circle with the unborn child."""
    g = woman(t, '#E6B88E', '#8E4AA6', '#E2A93B', pose=pose, crown=True, glow=glow)
    if womb > 0:
        g += (f'<g opacity="{womb:.2f}"><circle cx="0" cy="-380" r="{86+6*math.sin(t*3):.0f}" fill="url(#halo)"/><circle cx="0" cy="-380" r="62" fill="#FFF3C4" opacity=".55" stroke="#FFD54A" stroke-width="4"/>'
              f'<g transform="translate(0 -380) rotate(20)"><circle cx="-10" cy="-18" r="18" fill="#F2C79A" stroke="{O}" stroke-width="3"/><ellipse cx="8" cy="12" rx="22" ry="16" fill="#F2C79A" stroke="{O}" stroke-width="3"/></g></g>')
    return g


def karna(t, pose='raise', look=0): return asura(t, '#C98F62', '#C8362E', pose, headwear='crown', expr='evil', seed=15, look=look)
def kritavarma(t, pose='raise', look=0): return asura(t, '#D9A877', '#5A5A7A', pose, headwear='turban', expr='evil', seed=16, look=look)
def kripa(t, pose='raise', look=0): return asura(t, '#E6B88E', '#E8913A', pose, beard=True, headwear='turban', seed=17, look=look)
def jayadratha(t, pose='evil', look=0): return asura(t, '#C9A27A', '#2A3A6A', pose, headwear='crown', expr='evil', seed=18, look=look)
def dushasana_son(t, pose='raise', look=0):
    """Son of Duhshasana: dark red cloth, crown, mace."""
    g = asura(t, '#D9A877', '#7A1A2A', pose, headwear='crown', expr='evil', seed=19, look=look)
    if pose == 'raise': g += gada(210, -740, 0.8, 20)
    return g
def yudhishthira(t, pose='stand', look=0): return pandava(t, 0, pose, look=look)


def vyuha(t, cx, cy, sx=1.0, rings=4, gap=0.0, k=1.0, glow=0.0, col='#C8362E', seed=2):
    """Chakravyuha seen from above at an angle: concentric rings of soldiers with a spiral way in.
    gap 0..1 opens a breach on the near (bottom) side; k 0..1 builds the rings outward."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k*2):.2f}">'
    if glow > 0: g += f'<ellipse cx="{cx}" cy="{cy}" rx="{460*sx:.0f}" ry="{220*sx:.0f}" fill="url(#cursglow)" opacity="{glow:.2f}"/>'
    for ri in reversed(range(rings)):
        if ri / rings > k: continue
        rx, ry = (110 + ri * 95) * sx, (50 + ri * 44) * sx
        n = 10 + ri * 7
        for i in range(n):
            a = i / n * 2 * math.pi + ri * 0.4 + t * 0.15 * (1 if ri % 2 else -1)
            # breach on the near side
            if gap > 0 and math.cos(a - math.pi / 2) > 1 - 0.5 * gap: continue
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            g += soldier(t, x, y, 0.32 * sx, col if (i + ri) % 2 else '#4A3A3A', seed + i)
    return g + '</g>'


def spiral_path(cx, cy, r, u, col='#FFD54A', back=False, w=12):
    """An arrow tracing a spiral into the centre (u 0..1). back=True draws the way out, dashed."""
    if u <= 0: return ''
    pts = []
    N = 80
    for i in range(int(N * u) + 1):
        f = i / N
        if back: f = 1 - f
        a = -math.pi / 2 + f * 3.2 * math.pi
        rr = r * (1 - 0.85 * f)
        pts.append((cx + rr * math.cos(a), cy + rr * 0.45 * math.sin(a)))
    d = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts)
    dash = ' stroke-dasharray="18 14"' if back else ''
    return f'<path d="{d}" fill="none" stroke="{O}" stroke-width="{w+8}" stroke-linecap="round"{dash}/><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{dash}/>'


def big_x(x, y, k, s=1.0):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k*s:.2f})"><circle r="70" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-36 -36 L36 36 M36 -36 L-36 36" stroke="#E8302E" stroke-width="16" stroke-linecap="round"/></g>')


def tick(x, y, k, s=1.0):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k*s:.2f})"><circle r="70" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-34 2 L-8 30 L38 -30" fill="none" stroke="#2E9A4A" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/></g>')


def field_bg(t, gid, cols=SKY, sun=True):
    s = [sky(*cols, gid)]
    if sun: s.append('<circle cx="840" cy="480" r="240" fill="url(#sunglow)"/><circle cx="840" cy="480" r="70" fill="#FFE8A0" opacity=".9"/>')
    s.append(f'<path d="M0 1080 L260 1010 L520 1080 L800 1000 L1080 1070 V1300 H0Z" fill="{GROUND}" opacity=".8"/>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="{FIELD}"/>')
    return ''.join(s)


def break_bow(x, y, k, s=1.0):
    """A bow snapping in two; k 0..1 spreads the halves."""
    d = 150 * k
    return (f'<g transform="translate({x-d:.0f},{y+d*0.6:.0f}) rotate({-20*k:.0f})"><path d="M0 -170 Q60 -80 40 0" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="M0 -170 Q60 -80 40 0" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/></g>'
            f'<g transform="translate({x+d:.0f},{y+d:.0f}) rotate({25*k:.0f})"><path d="M40 0 Q60 80 0 170" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="M40 0 Q60 80 0 170" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/></g>')


def shards(x, y, t, t0, n=12, seed=4):
    """Wooden fragments flying out from x,y after t0."""
    if t < t0: return ''
    r = random.Random(seed); g = ''; u = t - t0
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); v = r.uniform(250, 520)
        px, py = x + math.cos(a) * v * u, y + math.sin(a) * v * u + 500 * u * u
        g += f'<rect x="{px:.0f}" y="{py:.0f}" width="34" height="12" rx="4" fill="#B8862B" stroke="{O}" stroke-width="3" transform="rotate({a*57+u*400:.0f} {px:.0f} {py:.0f})" opacity="{max(0,1-u/1.5):.2f}"/>'
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [field_bg(t, 'g_hk', sun=False)]
    s.append(vyuha(t, 540, 1240, 1.1, 4, gap=0.6))
    ti, to = when('घुसना', 'hook'), when('निकलना', 'hook')
    s.append(spiral_path(540, 1240, 480, clamp((t - ti) / 1.2)))
    p = ease((t - ti) / 1.2)
    s.append(put(540, 1500 - 260 * p, 0.34, abhimanyu(t, 'raise', look=0)))
    over = tick(220, 520, popscale(t, ti)) + tag('घुसना', 220, 650, popscale(t, ti), 50)
    over += big_x(860, 520, popscale(t, to)) + tag('निकलना?', 860, 650, popscale(t, to), 50)
    return S.frame('hook', t, ''.join(s), over)


def scene_womb(t):
    a, b = SC['womb']['start'], SC['womb']['end']
    tg, tn, tl = when('गर्भ'), when('निकलने'), when('लोक परंपरा')
    s = [sky('#1A1030', '#3C2668', '#6A4A8A', 'g_wb'), stars(t, 4, 60, 900), '<rect x="0" y="1360" width="1080" height="560" fill="#3A2240"/>']
    s.append('<rect x="60" y="560" width="40" height="820" fill="#5A3A6A" stroke="#2B1B3A" stroke-width="5"/><rect x="980" y="560" width="40" height="820" fill="#5A3A6A" stroke="#2B1B3A" stroke-width="5"/>')
    s.append(put(330, 1800, 0.9, subhadra(t, womb=clamp((t - tg) / 0.5))))
    s.append(put(760, 1800, 0.9, arjuna(t, 'stand', bow_k=0, look=-4)))
    ti = when('घुसने')
    over = tag('कथा है', 540, 260, popscale(t, a + 0.2) * (1 - clamp((t - ti) / 0.3)), 52)
    if t > ti - 0.2:
        kc = clamp((t - ti + 0.2) / 0.4)
        over += f'<g opacity="{kc:.2f}"><ellipse cx="540" cy="520" rx="330" ry="200" fill="#1A1030" opacity=".55" stroke="#FFD54A" stroke-width="5"/>'
        over += vyuha(t, 540, 520, 0.62, 4, gap=0.6)
        over += spiral_path(540, 520, 300, clamp((t - ti) / 1.6)) + '</g>'
        over += tick(220, 360, popscale(t, ti + 1.2), 0.8)
        if t > tn:
            over += spiral_path(540, 520, 300, clamp((t - tn) / 1.4) * 0.5, '#E8302E', back=True)
            over += big_x(860, 360, popscale(t, tn + 0.8), 0.8)
    if t > tl:
        over = tag('लोक परंपरा', 540, 360, popscale(t, tl), 60) + source_card('महाभारत ग्रंथ में नहीं', popscale(t, tl + 0.5), y=560)
    return S.frame('womb', t, ''.join(s), over)


def scene_day13(t):
    a, b = SC['day13']['start'], SC['day13']['end']
    tc, ta = when('चक्रव्यूह', 'day13'), when('अर्जुन', 'day13')
    s = [field_bg(t, 'g_d13')]
    if t < ta - 0.2:
        s.append(vyuha(t, 640, 1300, 1.0, 4, k=clamp((t - tc + 0.3) / 1.6)))
        s.append(put(260, 1820, 0.85, drona(t, 'raise' if t > when('द्रोणाचार्य') else 'stand', look=4)))
        over = source_card('महाभारत, द्रोण पर्व', popscale(t, when('द्रोण पर्व')), y=330)
        over += tag('तेरहवाँ दिन', 540, 520, popscale(t, when('तेरहवें दिन')), 58)
        if t > tc: over = tag('चक्रव्यूह', 540, 360, popscale(t, tc), 64)
        return S.frame('day13', t, ''.join(s), over)
    s.append(vyuha(t, 300, 1300, 0.8, 4))
    u = ease((t - ta + 0.2) / 4.0)
    kr = _vs.krishna(t)
    s.append(put(520 + 520 * u, 1640 - 200 * u, 0.62 * (1 - 0.5 * u), _vs.in_chariot(t, arjuna(t, 'raise'), kr, 1.0)))
    s.append(army(t, 880, 1180, 1250, 2, '#7A3A8A', 9, -1, 0.6))
    over = tag('संशप्तक', 860, 900, popscale(t, when('संशप्तकों')), 50) + tag('अर्जुन दूर', 540, 360, popscale(t, when('दूर', 'day13')), 58)
    return S.frame('day13', t, ''.join(s), over)


def scene_ask(t):
    a, b = SC['ask']['start'], SC['ask']['end']
    tt, tb = when('तोड़कर अंदर'), when('बाहर नहीं')
    s = [field_bg(t, 'g_ak', sun=False)]
    s.append(put(300, 1800, 0.88, yudhishthira(t, 'raise' if t < when('अभिमन्यु कहता') else 'stand', look=4)))
    s.append(put(770, 1800, 0.9, abhimanyu(t, 'raise' if t > when('अभिमन्यु कहता') else 'stand', look=-4)))
    over = tag('युधिष्ठिर', 300, 900, popscale(t, a + 0.2) * (1 - clamp((t - tt) / 0.3)), 48)
    if t > tt - 0.3:
        over += f'<g opacity="{clamp((t-tt+0.3)/0.4):.2f}"><ellipse cx="540" cy="520" rx="340" ry="200" fill="#0B2447" opacity=".6" stroke="#FFD54A" stroke-width="5"/>'
        over += vyuha(t, 540, 520, 0.62, 4, gap=0.6) + spiral_path(540, 520, 300, clamp((t - tt) / 1.4)) + '</g>'
        over += tick(220, 340, popscale(t, tt + 1.0), 0.8) + tag('अंदर', 220, 450, popscale(t, tt + 1.0), 44)
    if t > tb:
        over += spiral_path(540, 520, 300, 0.5 * clamp((t - tb) / 1.0), '#E8302E', back=True)
        over += big_x(860, 340, popscale(t, tb + 0.4), 0.8) + tag('बाहर', 860, 450, popscale(t, tb + 0.4), 44)
    return S.frame('ask', t, ''.join(s), over)


def scene_enter(t):
    a, b = SC['enter']['start'], SC['enter']['end']
    te = when('तोड़कर', 'enter')
    s = [field_bg(t, 'g_en')]
    gap = clamp((t - te) / 0.8)
    s.append(vyuha(t, 540, 1150, 1.05, 4, gap=gap))
    if t < te:
        for i in range(4):
            s.append(put(170 + i * 250, 1880, 0.62, bhima(t, 'raise') if i == 0 else pandava(t, i, 'raise' if i == 2 else 'stand')))
        over = tag('हम पीछे आएँगे', 540, 300, popscale(t, when('पीछे-पीछे')), 54)
    else:
        u = ease((t - te) / 1.8)
        s.append(f'<circle cx="540" cy="{1500-330*u:.0f}" r="{150*(1-u)+40:.0f}" fill="url(#sunglow)" opacity="{1-u:.2f}"/>')
        s.append(put(540, 1680 - 480 * u, 0.55 - 0.3 * u, abhimanyu(t, 'raise')))
        s.append(shards(540, 1400, t, te, 14))
        over = tag('व्यूह टूटा', 540, 300, popscale(t, te + 0.2), 58)
    return S.frame('enter', t, ''.join(s), over)


def scene_jayadratha(t):
    a, b = SC['jayadratha']['start'], SC['jayadratha']['end']
    tj, tv, tr, ta = when('जयद्रथ'), when('वरदान'), when('रोक'), when('अकेला')
    if t < ta - 0.2:
        s = [field_bg(t, 'g_jd', sun=False)]
        s.append(vyuha(t, 540, 1100, 0.9, 3, gap=0.6))
        if t > tv: s.append(f'<circle cx="540" cy="1300" r="{380+20*math.sin(t*4):.0f}" fill="url(#blueaura)"/>')
        s.append(put(540, 1760, 0.9, jayadratha(t, 'raise' if t > tr else 'evil')))
        push = ease((t - tr) / 0.8)
        for i in range(4):
            x = [130, 300, 780, 950][i]
            s.append(put(x + (-60 if x < 540 else 60) * push, 1880, 0.55, bhima(t, 'raise') if i == 0 else pandava(t, i, 'raise')))
        over = tag('जयद्रथ', 540, 330, popscale(t, tj), 58)
        if t > tv: over += f'<g transform="translate(860 560) scale({popscale(t, tv):.2f})"><circle r="90" fill="#141238" stroke="#9AD8F0" stroke-width="6"/>{trishul(0, -10, 0.5)}</g>' + tag('शिव जी का वरदान', 540, 460, popscale(t, tv), 44)
        return S.frame('jayadratha', t, ''.join(s), over)
    s = [field_bg(t, 'g_jd2', cols=DUSK, sun=False)]
    s.append(vyuha(t, 540, 1350, 1.3, 4, glow=0.6))
    s.append(put(540, 1500, 0.42, abhimanyu(t, 'raise', look=2 * math.sin(t * 2))))
    over = tag('अकेला', 540, 330, popscale(t, ta), 64)
    return S.frame('jayadratha', t, ''.join(s), over)


def scene_bow(t):
    a, b = SC['bow']['start'], SC['bow']['end']
    tk, tg, ts = when('धनुष', 'bow'), when('घोड़े', 'bow'), when('सारथी', 'bow')
    s = [field_bg(t, 'g_bw', cols=DUSK, sun=False)]
    hk = clamp((t - tg) / 0.6)
    ab = put(-90, -260, 0.62, abhimanyu(t, 'stand', bow_k=0 if t > tk else 1, look=-3))
    s.append(f'<g transform="translate(0 0)">{put(600, 1600, 1.0, chariot(t, ab, "", 0.0, horses=2 if hk < 1 else 0, banner=False))}</g>')
    if 0 < hk < 1:
        s.append(f'<g opacity="{1-hk:.2f}">{put(600, 1600 + 60*hk, 1.0, "".join(put(380 + i*70, -10 - i*34, 0.5, white_horse(t, 0)) for i in reversed(range(2))))}</g>')
    if t > tk: s.append(break_bow(600 - 150, 1600 - 600, ease((t - tk) / 0.6), 0.8))
    for x, y, sc, fn, t0 in ((130, 1500, 0.5, karna, tk), (960, 1500, 0.5, kritavarma, tg), (300, 1190, 0.36, kripa, ts)):
        k = popscale(t, t0 - 0.2)
        if k > 0: s.append(put(x, y, sc * k, fn(t, look=4 if x < 540 else -4)))
    over = ''
    for i, (w, t0) in enumerate((('धनुष कटा', tk), ('घोड़े मारे', tg), ('सारथी मारे', ts))):
        over += tag(w, 540, 300 + i * 130, popscale(t, t0), 50)
    over += _vs.ring_waves(600 - 150, 1000, t, tk, '#E8302E') if t < tk + 1.2 else ''
    return S.frame('bow', t, ''.join(s), over)


def scene_wheel(t):
    a, b = SC['wheel']['start'], SC['wheel']['end']
    tsw, tw, tp = when('तलवार', 'wheel'), when('रथ का पहिया'), when('टुकड़े')
    s = [field_bg(t, 'g_wh', cols=DUSK, sun=False)]
    if t < tw - 0.2:
        cut_s, cut_d = when('द्रोण तलवार') + 0.6, when('ढाल', 'wheel') if when('ढाल', 'wheel') > when('द्रोण तलवार') else when('और कर्ण')
        prop = 'sword'
        s.append(put(540, 1820, 0.95, abhimanyu(t, 'raise', bow_k=0, prop=None, look=0)))
        if t < cut_s: s.append(put(540, 1820, 0.95, sword(210, -760, -20, 1.0)))
        else: s.append(shards(540 + 0.95 * 230, 1820 - 0.95 * 900, t, cut_s, 6, 2))
        if t < when('और कर्ण') + 0.6: s.append(put(540, 1820, 0.95, '<g transform="translate(-100 -420)"><circle r="78" fill="#8A5A2E" stroke="#2B1B3A" stroke-width="6"/><circle r="50" fill="none" stroke="#E2A93B" stroke-width="6"/><circle r="14" fill="#E2A93B"/></g>'))
        else: s.append(shards(540 - 95, 1820 - 400, t, when('और कर्ण') + 0.6, 8, 3))
        over = tag('तलवार और ढाल', 540, 300, popscale(t, tsw), 54)
        return S.frame('wheel', t, ''.join(s), over)
    u = ease((t - tw) / 2.5)
    s.append(put(1000, 1820, 0.75, drona(t, 'raise', look=-4)))
    whole = t < tp + 0.3
    s.append(put(180 + 380 * u, 1820, 0.85, abhimanyu(t, 'stand', bow_k=0, look=4, prop='wheel' if whole else None)))
    if not whole: s.append(shards(180 + 380 * u, 1820 - 0.85 * 900, t, tp + 0.3, 16, 5))
    over = tag('रथ का पहिया', 540, 300, popscale(t, tw), 56)
    return S.frame('wheel', t, ''.join(s), over)


def scene_mace(t):
    a, b = SC['mace']['start'], SC['mace']['end']
    tf, tu, th = when('गिर'), when('पहले उठता'), when('सिर')
    s = [field_bg(t, 'g_mc', cols=DUSK, sun=False)]
    clash = 0.5 + 0.5 * math.sin((t - a) * 5)
    fall = ease((t - tf + 0.2) / 0.7)
    rise = ease((t - tu) / 0.8)
    # Abhimanyu (left) and Duhshasana's son (right)
    ab = abhimanyu(t, 'raise', prop='gada', look=4) if fall < 0.05 else abhimanyu(t, 'stand', bow_k=0, look=4, mouth='sad')
    s.append(f'<g transform="translate({90*fall:.0f} {200*fall:.0f}) rotate({-25*fall:.0f} 330 1840)">{put(330 + 30 * clash * (1 - fall), 1840, 0.85, ab)}</g>')
    dr = fall * (1 - rise)
    s.append(f'<g transform="translate(0 {260*dr:.0f}) rotate({25*dr:.0f} 750 1840)">{put(750 - 30 * clash * (1 - fall), 1840, 0.85, dushasana_son(t, "raise", look=-4))}</g>')
    over = tag('गदा युद्ध', 540, 300, popscale(t, when('गदा युद्ध')), 56)
    if t > tf and t < tu: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.6*(1-clamp((t-tf)/0.3)):.2f}"/>'
    if t > th:
        k = clamp((t - th) / 0.25)
        over += f'<rect width="{W}" height="{H}" fill="#FFFFFF" opacity="{0.8*(1-k):.2f}"/><rect width="{W}" height="{H}" fill="#0E0820" opacity="{0.45*k:.2f}"/>'
    return S.frame('mace', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    t1, t2, tp = when('निकलना', 'answer'), when('पीछे', 'answer'), when('सूर्यास्त से पहले')
    if t < tp - 0.3:
        s = [field_bg(t, 'g_an', sun=False)]
        s.append(vyuha(t, 540, 1300, 1.2, 4, gap=0.6))
        over = spiral_path(540, 1300, 520, 1.0) + spiral_path(540, 1300, 520, 0.5, '#E8302E', back=True) if t > t1 else ''
        over += tag('निकलना नहीं सीखा', 540, 330, popscale(t, t1), 56)
        if t > t2:
            over += put(540, 1080, 0.5, jayadratha(t, 'raise')) + tag('जयद्रथ ने रोका', 540, 480, popscale(t, t2), 56)
        return S.frame('answer', t, ''.join(s), over)
    u = clamp((t - tp) / 5.0)
    s = [sky('#2A0A1C', '#7A2A2A', '#E08A4A', 'g_an2')]
    sy = 900 + 260 * u
    s.append(f'<circle cx="540" cy="{sy:.0f}" r="320" fill="url(#sunglow)"/><circle cx="540" cy="{sy:.0f}" r="100" fill="#FFB050" stroke="{O}" stroke-width="5"/>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="#3A1A2A"/>')
    s.append(put(540, 1860, 1.0, arjuna(t, 'raise', look=0, expr='evil')))
    over = tag('प्रतिज्ञा', 540, 330, popscale(t, when('प्रतिज्ञा')), 64) + tag('सूर्यास्त से पहले', 540, 470, popscale(t, tp), 50)
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'womb': scene_womb, 'day13': scene_day13, 'ask': scene_ask, 'enter': scene_enter,
          'jayadratha': scene_jayadratha, 'bow': scene_bow, 'wheel': scene_wheel, 'mace': scene_mace, 'answer': scene_answer}
