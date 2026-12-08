import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
savitri, savitri_seated, satyavan, satyavan_lying, dyumatsena, shaibya, ashvapati, soul, putf, axe = (
    _sv.savitri, _sv.savitri_seated, _sv.satyavan, _sv.satyavan_lying, _sv.dyumatsena, _sv.shaibya, _sv.ashvapati,
    _sv.soul, _sv.putf, _sv.axe)
yama, buffalo, hermitage, noose, tree, boon_card, prince = (_sv.yama, _sv.buffalo, _sv.hermitage, _sv.noose, _sv.tree,
                                                            _sv.boon_card, _sv.prince)

S = Story('/home/claude/savitri2/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# sages palette (brand.yaml); devi was used for the morning video (Part 1)
SKY = ('#1E2A2A', '#3E5A5A', '#9AB8A8')
GROUND, ACCENT = '#4A5A3A', '#F2E2B0'
NIGHT = ('#0E1414', '#1E2A2A', '#3E5A5A')
DAWN = ('#1E2A2A', '#9AB8A8', '#F2D3A0')


def path_bg(t, gid, cols=NIGHT):
    """The road south: dark sky, a winding path to the left."""
    s = [sky(*cols, gid), stars(t, 41, 60, 750)]
    s.append(f'<path d="M0 1150 Q540 1110 1080 1160 V1920 H0Z" fill="{GROUND}"/>')
    s.append('<path d="M1080 1520 Q600 1400 0 1310 L0 1410 Q600 1520 1080 1720Z" fill="#6A6A4A" opacity=".7"/>')
    s.append(tree(960, 1180, 1.0, t, '#2E4A3A')); s.append(tree(140, 1160, 0.6, t, '#2E4A3A'))
    return ''.join(s)


def pair(t, yx, walking=True, ypose='stand', spose='stand', yflip=-1, glow=0.0, sx=None):
    """Yama (with the soul) and Savitri behind him on the road."""
    sx = yx + 330 if sx is None else sx
    g = putf(yx, 1720, 0.5, yama(t, ypose, expr='calm', glow=0.5), yflip)
    g += soul(yx - 100 * (-yflip), 1330, 1, t)
    if glow: g += f'<circle cx="{sx:.0f}" cy="1500" r="{200*glow+15*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{0.6*glow:.2f}"/>'
    g += put(sx, 1770, 0.48, savitri(t, hermit=True, walk=1.0 if walking else 0, pose=spose, look=-6))
    return g


def cond_tag(k, crossed=0.0, y=560):
    """The condition 'other than his life', struck through when crossed > 0."""
    if k <= 0: return ''
    g = tag('प्राणों के सिवा', 540, y, k, 56, '#FFB0A0')
    if crossed > 0:
        g += f'<path d="M330 {y-10} L{330+420*crossed:.0f} {y-10}" stroke="#D9363E" stroke-width="14" stroke-linecap="round"/>'
    return g


def eye_icon(x, y, open_k, s=1.0):
    h = 60 * open_k
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-120 0 Q0 {-h-20:.0f} 120 0 Q0 {h+20:.0f} -120 0Z" fill="#FFF8E0" stroke="{O}" stroke-width="8"/>'
            + (f'<circle r="{38*open_k:.0f}" fill="#4A6A8A" stroke="{O}" stroke-width="5"/><circle r="{16*open_k:.0f}" fill="{O}"/>' if open_k > 0.05 else '') + '</g>')


def crown_icon(x, y, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({1.6*k:.2f})"><path d="M-60 0 L-66 -90 L-30 -60 L0 -120 L30 -60 L66 -90 L60 0Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="0" cy="-60" r="12" fill="#D0353A" stroke="{O}" stroke-width="3"/></g>')


def hundred(x, y, k, t, seed=1):
    """A crowd of small glowing figures and the number 100."""
    if k <= 0: return ''
    r = random.Random(seed); g = ''
    n = int(24 * k)
    for i in range(n):
        px, py = x + r.uniform(-300, 300), y + r.uniform(-120, 120)
        g += f'<circle cx="{px:.0f}" cy="{py+6*math.sin(t*4+i):.0f}" r="16" fill="#FFE7B0" stroke="{O}" stroke-width="3"/>'
    g += f'<text x="{x}" y="{y+40}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{150*k:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="10" paint-order="stroke">100</text>'
    return g


def boon_row(t, n_done, y=780):
    g = ''
    for i in range(5):
        if i < n_done: g += boon_card(i + 1, 220 + i * 160, y, 0.8, done=True)
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    s = [path_bg(t, 'g_hk')]
    u = t / SC['hook']['end']
    s.append(pair(t, 600 - 120 * u))
    tv = when('वचन')
    if t > tv:
        for i in range(5): s.append(boon_card(i + 1, 220 + i * 160, 800, popscale(t, tv + 0.15 * i)))
    over = tag('सावित्री', 760, 1060, popscale(t, 0.4), 56)
    over += tag('यमराज', 540, 380, popscale(t, when('यमराज')), 70)
    return S.frame('hook', t, ''.join(s), over)


def scene_recap(t):
    a, b = SC['recap']['start'], SC['recap']['end']
    tm, tn, ts = when('महाभारत'), when('नारद'), when('उनकी पत्नी')
    s = [path_bg(t, 'g_rc')]
    u = (t - a) / (b - a)
    s.append(pair(t, 640 - 220 * u, sx=(640 - 220 * u) + 330 if t > ts - 0.3 else 1300))
    if tn < t < ts:
        k = clamp((t - tn) / 1.5)
        s.append(f'<circle cx="540" cy="800" r="110" fill="#0E1414" stroke="#FFF" stroke-width="6"/>'
                 f'<circle cx="540" cy="800" r="110" fill="none" stroke="#D9363E" stroke-width="20" stroke-dasharray="{691*k:.0f} 700" transform="rotate(-90 540 800)"/>'
                 f'<text x="540" y="822" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="60" fill="#FFF">आज</text>')
    over = source_card('महाभारत, वन पर्व 3.281', popscale(t, tm) * (1 - clamp((t - tn + 0.3) / 0.3)), 420)
    over += tag('एक वर्ष पूरा', 540, 420, popscale(t, tn) * (1 - clamp((t - ts + 0.3) / 0.3)), 60, '#FFB0A0')
    over += tag('सावित्री', 540, 420, popscale(t, ts), 70)
    return S.frame('recap', t, ''.join(s), over)


def scene_words(t):
    a, b = SC['words']['start'], SC['words']['end']
    td, t7, tsj = when('धर्म'), when('सात कदम'), when('सज्जनों')
    s = [path_bg(t, 'g_wd')]
    u = (t - a) / (b - a)
    yx = 420 - 80 * u
    s.append(pair(t, yx, spose='ask' if t > td else 'stand', glow=0.4 if t > tsj else 0))
    if t > t7:
        for i in range(7):
            k = popscale(t, t7 + 0.22 * i)
            if k > 0:
                fx, fy = 1000 - i * 70, 1660 - i * 14 + (20 if i % 2 else -20)
                s.append(f'<g transform="translate({fx} {fy}) scale({k:.2f})"><ellipse rx="20" ry="30" fill="{ACCENT}" stroke="{O}" stroke-width="4"/></g>')
    if t > tsj: s.append(sparkles(t, seed=23, n=14, area=(150, 950, 900, 1400)))
    over = tag('धर्म की बातें', 540, 380, popscale(t, td) * (1 - clamp((t - t7 + 0.3) / 0.3)), 62)
    over += tag('सात कदम = मित्रता', 540, 380, popscale(t, t7) * (1 - clamp((t - tsj + 0.3) / 0.3)), 60)
    over += tag('सज्जनों का साथ', 540, 380, popscale(t, tsj), 62)
    return S.frame('words', t, ''.join(s), over)


def boon_scene(name, t, n, ask_word, ok_word, prop, label, cond=True):
    a = SC[name]['start']
    ta, tok = when(ask_word, name), when(ok_word, name)
    s = [path_bg(t, 'g_' + name)]
    turned = True
    s.append(pair(t, 380, walking=False, ypose='raise' if t < ta else 'stand', yflip=1 if turned else -1, spose='namaste' if t > ta else 'ask'))
    s.append(boon_row(t, n - 1))
    s.append(prop(t, ta, tok))
    if t > tok: s.append(sparkles(t, seed=30 + n, n=12, area=(200, 900, 700, 1200)))
    over = boon_card(n, 540, 440, popscale(t, a + 0.1), done=t > tok)
    over += tag(label, 540, 640, popscale(t, ta), 56)
    if cond: over += cond_tag(popscale(t, a + 0.4) * (1 - clamp((t - ta + 0.3) / 0.3)), 0, 640)
    return S.frame(name, t, ''.join(s), over)


def scene_boon1(t):
    def prop(t, ta, tok):
        return eye_icon(540, 1050, ease(clamp((t - ta - 0.6) / 1.2)), 1.2) if t > ta else ''
    return boon_scene('boon1', t, 1, 'ससुर', 'ऐसा ही होगा', prop, 'ससुर की आँखें')


def scene_boon2(t):
    def prop(t, ta, tok):
        if t < ta: return ''
        u = ease(clamp((t - ta) / 1.4))
        return crown_icon(540, 1200 - 150 * u, u)
    return boon_scene('boon2', t, 2, 'दूसरा वर', 'यह वर भी', prop, 'ससुर का राज्य', cond=False)


def scene_boon3(t):
    def prop(t, ta, tok):
        return hundred(540, 1080, ease(clamp((t - ta - 0.5) / 1.5)), t, 3) if t > ta else ''
    return boon_scene('boon3', t, 3, 'तीसरा वर', 'यह भी', prop, 'पिता के सौ पुत्र', cond=False)


def scene_boon4(t):
    def prop(t, ta, tok):
        return hundred(540, 1080, ease(clamp((t - ta - 0.8) / 1.5)), t, 4) if t > ta else ''
    return boon_scene('boon4', t, 4, 'सावित्री ने माँगा', 'ऐसा ही होगा', prop, 'सत्यवान से सौ पुत्र')


def scene_boon5(t):
    a = SC['boon5']['start']
    tsl, tan, tns, tsau, tpati, tjv = (when('अब भी'), when('अनुपम वर'), when('नहीं कहा'), when('सौ पुत्रों'),
                                       when('ले जा रहे हैं'), when('सत्यवान का जीवन'))
    s = [path_bg(t, 'g_b5')]
    walking = t < tan - 0.2
    yx = 380 - (60 * (t - a) if walking else 60 * (tan - 0.2 - a))
    s.append(pair(t, yx, walking=walking, ypose='raise' if tan - 0.2 < t < tsau else 'stand', yflip=1 if not walking else -1,
                  spose='ask' if tsau - 0.2 < t < tjv else ('namaste' if t > tjv else 'stand'), glow=ease(clamp((t - tjv) / 0.8))))
    s.append(boon_row(t, 4))
    if t > tsau - 0.2 and t < tjv:
        s.append(hundred(540, 1080, 0.7, t, 4))
    over = boon_card(5, 540, 440, popscale(t, tan))
    over += tag('अनुपम वर', 540, 640, popscale(t, tan) * (1 - clamp((t - tns + 0.3) / 0.3)), 62)
    over += cond_tag(popscale(t, tns), ease(clamp((t - tns - 0.6) / 0.6)), 640) if t < tsau else ''
    over += tag('पति के बिना कैसे?', 540, 640, popscale(t, tpati) * (1 - clamp((t - tjv + 0.3) / 0.3)), 58)
    over += tag('सत्यवान का जीवन', 540, 640, popscale(t, tjv), 62, '#FFD54A')
    over += source_card('महाभारत 3.281.50', popscale(t, tns + 0.4), 900) if tns < t < tsau else ''
    return S.frame('boon5', t, ''.join(s), over)


def scene_release(t):
    a, b = SC['release']['start'], SC['release']['end']
    t4 = when('चार सौ')
    s = [path_bg(t, 'g_rl')]
    yx = 380
    s.append(putf(yx, 1720, 0.5, yama(t, 'raise', expr='calm', glow=0.6), 1))
    hx, hy = yx + 210 * 0.5, 1720 - 770 * 0.5
    u = ease(clamp((t - a - 0.4) / 2.2))
    sx = 520 + 500 * u; sy = 1330 - 300 * math.sin(u * math.pi)
    if u < 0.2: s.append(noose(hx, hy, 520, 1330, t, 1 - u * 5, loop=60 + 200 * u))
    s.append(soul(sx, sy, 1 - 0.4 * u, t))
    s.append(put(760, 1770, 0.48, savitri(t, hermit=True, pose='namaste', glow=0.5)))
    s.append(sparkles(t, seed=41, n=16, area=(400, 1050, 800, 1500)))
    over = tag('पाश खुला', 540, 380, popscale(t, a + 0.2) * (1 - clamp((t - t4 + 0.3) / 0.3)), 66)
    over += tag('400 वर्ष की आयु', 540, 380, popscale(t, t4), 64, '#FFD54A')
    return S.frame('release', t, ''.join(s), over)


def scene_wake(t):
    a = SC['wake']['start']
    tlo, tj, tr, tdy, tsu, trj = (when('उसी वन'), when('नींद से जागे'), when('रात', 'wake'), when('द्युमत्सेन', 'wake'),
                                  when('अगली सुबह'), when('राज्य', 'wake'))
    if t < tr - 0.2:
        s = [_sv.woods(t, 'g_wk1', NIGHT, '#3E4A2A')]
        rise = ease(clamp((t - tj) / 1.6))
        s.append(put(420, 1560, 0.5, savitri_seated(t, glow=0.3 + 0.3 * rise)))
        if rise <= 0:
            s.append(satyavan_lying(500, 1505, 0.42, t))
            k = ease(clamp((t - tlo) / 1.5))
            s.append(soul(1000 - 500 * k, 1300 + 200 * k, 1 - k, t))
        else:
            # Satyavan sits up and stands
            ang = -90 * (1 - rise)
            s.append(f'<g transform="translate({760-100*rise:.0f} 1560) rotate({ang:.1f}) scale(0.48)">{satyavan(t, asleep=rise < 0.5)}</g>')
            s.append(sparkles(t, seed=44, n=12, area=(400, 1000, 1100, 1500)))
    elif t < tsu - 0.2:
        s = [hermitage(t, 'g_wk2', NIGHT, '#3E4A2A'), stars(t, 51, 60, 700), moon(880, 380, 54)]
        k = popscale(t, tdy)
        s.append(f'<circle cx="250" cy="1450" r="{200*k+10*math.sin(t*4):.0f}" fill="url(#halo)" opacity=".6"/>')
        s.append(put(250, 1800, 0.52, asura(t, '#E0B088', BARK, 'raise' if t > tdy else 'stand', beard=True, headwear='crown', seed=4)
                                        if t > tdy else dyumatsena(t)))
        s.append(put(430, 1800, 0.44, shaibya(t, pose='namaste', look=6)))
        w = ease(clamp((t - tr) / 1.6))
        s.append(put(1100 - 300 * w, 1800, 0.46, satyavan(t, walk=1.0 if w < 1 else 0, look=-6)))
        s.append(put(1260 - 300 * w, 1790, 0.44, savitri(t, hermit=True, walk=1.0 if w < 1 else 0, look=-6)))
        if t > tdy: s.append(eye_icon(540, 820, ease(clamp((t - tdy) / 1.0)), 0.9))
    else:
        s = [hermitage(t, 'g_wk3', DAWN, GROUND)]
        w = ease(clamp((t - tsu) / 2.0))
        for i in range(3):
            s.append(put(1250 - 420 * w + i * 110, 1800, 0.4, prince(t, ['#C9976A', '#E6B88E', '#B07A50'][i], pose='namaste' if w >= 1 else 'stand', bow=False, seed=i + 2, walk=1.0 if w < 1 else 0, look=-6)))
        s.append(put(250, 1800, 0.52, asura(t, '#E0B088', BARK, 'raise' if t > trj else 'stand', beard=True, headwear='crown', seed=4)))
        s.append(put(420, 1800, 0.46, satyavan(t, look=6)))
        s.append(put(560, 1790, 0.44, savitri(t, hermit=True, look=6)))
        if t > trj:
            s.append(crown_icon(540, 820, popscale(t, trj)))
            s.append(sparkles(t, seed=47, n=16, area=(100, 1000, 700, 1500)))
    over = tag('सत्यवान जागे', 540, 380, popscale(t, tj) * (1 - clamp((t - tr + 0.3) / 0.3)), 64)
    over += tag('ससुर की आँखें लौटीं', 540, 380, popscale(t, tdy) * (1 - clamp((t - tsu + 0.3) / 0.3)), 58)
    over += tag('शाल्व देश से संदेश', 540, 380, popscale(t, tsu) * (1 - clamp((t - trj + 0.3) / 0.3)), 58)
    over += tag('राज्य वापस', 540, 380, popscale(t, trj), 66)
    return S.frame('wake', t, ''.join(s), over)


def banyan(x, y, s, t):
    sw = 2 * math.sin(t * 1.2)
    g = f'<g transform="translate({x},{y}) scale({s}) rotate({sw:.1f})">'
    g += f'<path d="M-70 0 Q-50 -300 -40 -520 L40 -520 Q50 -300 70 0Z" fill="#6A4A2E" stroke="{O}" stroke-width="6"/>'
    for cx, cy, r in ((-260, -620, 190), (260, -620, 190), (0, -760, 230), (-140, -500, 160), (150, -500, 160)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#3E7A4A" stroke="{O}" stroke-width="6"/>'
    for i, rx in enumerate((-300, -200, 220, 320)):
        g += f'<path d="M{rx} -480 L{rx+5*math.sin(t+i):.0f} -60" stroke="#8A6A4A" stroke-width="7"/>'
    return g + '</g>'


def scene_end(t):
    a = SC['end']['start']
    tp, tm, tv = when('पतिव्रता माहात्म्य'), when('मान्यता'), when('वट सावित्री व्रत')
    s = [sky(*DAWN, 'g_en')]
    rise = ease(clamp((t - a) / 6))
    s.append(f'<circle cx="840" cy="{1100-200*rise:.0f}" r="120" fill="url(#aglow)"/><circle cx="840" cy="{1100-200*rise:.0f}" r="56" fill="#FFE38A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>')
    s.append(banyan(540, 1300, 1.0, t))
    if t > tv:
        k = ease(clamp((t - tv) / 1.5))
        s.append(f'<ellipse cx="540" cy="1080" rx="{90*k:.0f}" ry="26" fill="none" stroke="#F2F2E6" stroke-width="8" stroke-dasharray="20 8"/>')
    s.append(put(380, 1800, 0.48, satyavan(t, pose='namaste', look=6)))
    s.append(put(700, 1790, 0.46, savitri(t, hermit=True, pose='namaste', glow=0.4, look=-6)))
    over = source_card('महाभारत, वन पर्व 3.277 से 3.283', popscale(t, tp) * (1 - clamp((t - tm + 0.3) / 0.3)), 420)
    over += tag('वट सावित्री व्रत', 540, 420, popscale(t, tv), 66)
    over += source_card('मान्यता', popscale(t, tm), 620) if t > tm else ''
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'recap': scene_recap, 'words': scene_words, 'boon1': scene_boon1, 'boon2': scene_boon2,
          'boon3': scene_boon3, 'boon4': scene_boon4, 'boon5': scene_boon5, 'release': scene_release,
          'wake': scene_wake, 'end': scene_end}
