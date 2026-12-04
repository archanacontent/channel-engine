import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_tr = _load('trscenes', '/home/claude/tripura/scenes.py')
krishna, man, ghats_world = _dr.krishna, _dr.man, _tr.ghats_world

S = Story('/home/claude/kedar/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# temple palette (brand.yaml)
SKY = ('#3A2E2A', '#7A6250', '#D9B07A')
GROUND, ACCENT = '#8A6A4A', '#E8C060'
SNOWSKY = ('#2A3A5A', '#6A7A9A', '#D9C8A8')
PAN_SKIN = ['#E6B88E', '#D9A877', '#C9A27A', '#E6B88E', '#D9A877']
PAN_DHOTI = ['#F2EEE6', '#C8362E', '#3E6FB5', '#2E8B57', '#8E4AA6']


def pandava(t, i, pose='stand', **kw): return man(t, PAN_SKIN[i], PAN_DHOTI[i], pose, seed=i, **kw)
def bhima(t, pose='stand', **kw): return man(t, '#D9A877', '#C8362E', pose, beard=False, seed=1, **kw)


def pandava_row(t, x0, y, s, gap, walk=0.0, pose='stand', o=1.0):
    out = ''
    for i in range(5):
        bob = -abs(math.sin(t * 6 + i)) * 10 * walk
        out += f'<g opacity="{o:.2f}">{put(x0 + i * gap, y + bob, s, pandava(t, i, pose))}</g>'
    return out


def bull(t, x, y, s, graze=0.0, col='#ECE6DA', shade='#C8BEB0', glow=0.0, flip=1, buffalo=False):
    """Side-view bull facing left (flip=-1 faces right). Feet at y=0. ~560 wide, ~380 tall.
    buffalo=True draws a dark buffalo with swept-back horns and no hump."""
    if buffalo: col, shade = '#3A3434', '#242020'
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*flip:.3f} {s:.3f})">'
    if glow > 0: g += f'<ellipse cx="0" cy="-200" rx="420" ry="300" fill="url(#halo)" opacity="{glow:.2f}"/>'
    sw = 8 * math.sin(t * 3)
    # legs
    for lx, ph in ((-170, 0), (-120, 1.5), (140, 0.7), (190, 2.2)):
        g += f'<rect x="{lx-18}" y="-170" width="36" height="170" rx="14" fill="{shade if lx in (-120, 190) else col}" stroke="{O}" stroke-width="5"/>'
        g += f'<rect x="{lx-20}" y="-22" width="40" height="22" rx="6" fill="#4A3A2A" stroke="{O}" stroke-width="4"/>'
    # tail
    g += f'<path d="M240 -280 Q300 {-200+sw:.0f} 290 -90" fill="none" stroke="{O}" stroke-width="16" stroke-linecap="round"/><path d="M240 -280 Q300 {-200+sw:.0f} 290 -90" fill="none" stroke="{col}" stroke-width="9" stroke-linecap="round"/>'
    g += f'<ellipse cx="290" cy="-80" rx="16" ry="28" fill="#4A3A2A" stroke="{O}" stroke-width="4"/>'
    # body
    g += f'<path d="M-220 -330 Q-240 -160 -180 -150 L230 -150 Q270 -200 250 -300 Q220 -350 -140 -350Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    if not buffalo:
        g += f'<path d="M-200 -330 Q-180 -440 -90 -420 Q-60 -380 -80 -340Z" fill="{col}" stroke="{O}" stroke-width="6"/>'  # hump
        g += f'<path d="M-230 -260 Q-250 -170 -200 -130 Q-180 -200 -190 -260Z" fill="{shade}" stroke="{O}" stroke-width="5"/>'  # dewlap
    # head (lowers when grazing)
    hd = 90 * graze * (0.6 + 0.4 * abs(math.sin(t * 1.5)))
    g += f'<g transform="translate(-240 {-300+hd:.0f}) rotate({-25*graze:.1f})">'
    g += f'<path d="M0 0 Q-40 -30 -110 -10 Q-150 20 -140 70 Q-100 100 -40 80 Q10 60 0 0Z" fill="{col}" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="-130" cy="60" rx="24" ry="20" fill="#D9A0A0" stroke="{O}" stroke-width="4"/><circle cx="-70" cy="10" r="8" fill="{O}"/>'
    if buffalo:
        g += f'<path d="M-40 -20 Q20 -60 60 -10 Q30 -40 -20 -6Z" fill="#D8D0C0" stroke="{O}" stroke-width="4"/>'
    else:
        g += f'<path d="M-50 -20 Q-60 -80 -30 -100" fill="none" stroke="{O}" stroke-width="16" stroke-linecap="round"/><path d="M-50 -20 Q-60 -80 -30 -100" fill="none" stroke="#E8D8B0" stroke-width="9" stroke-linecap="round"/>'
    g += f'<ellipse cx="-20" cy="-4" rx="26" ry="12" fill="{shade}" stroke="{O}" stroke-width="4"/></g>'
    return g + '</g>'


def himalaya(t, gid, cols=SNOWSKY, ground=GROUND):
    s = [sky(*cols, gid)]
    s.append('<path d="M-40 1150 L170 720 L300 860 L480 560 L640 820 L800 650 L1120 1100 V1300 H-40Z" fill="#7A86A8" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<path d="M480 560 L430 660 L470 645 L510 690 L540 640Z M800 650 L760 730 L800 715 L835 750 L850 720Z M170 720 L140 790 L175 775 L205 800Z" fill="#FFFFFF"/>')
    for i, (x, y, sc) in enumerate([(220, 520, 1.0), (840, 440, 0.8)]):
        s.append(cloud(x + 30 * math.sin(t * 0.4 + i), y, sc, '#F4EEFF', 0.6))
    s.append(f'<path d="M0 1240 Q540 1160 1080 1240 V1920 H0Z" fill="{ground}"/>')
    s.append('<path d="M0 1420 Q540 1360 1080 1420 V1920 H0Z" fill="#6A7A3A" opacity=".6"/>')
    return ''.join(s)


def kedar_temple(x, y, s, glow=0.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow > 0: g += f'<ellipse cx="0" cy="-260" rx="420" ry="360" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<rect x="-230" y="-90" width="460" height="90" fill="#8A8070" stroke="{O}" stroke-width="5"/>'  # plinth
    g += f'<rect x="-200" y="-330" width="400" height="240" fill="#A89C88" stroke="{O}" stroke-width="5"/>'  # mandapa
    for k in range(5): g += f'<line x1="-200" y1="{-300+k*45}" x2="200" y2="{-300+k*45}" stroke="#7A705E" stroke-width="3"/>'
    g += f'<path d="M-230 -330 L230 -330 L180 -380 L-180 -380Z" fill="#7A705E" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-130 -380 L-110 -620 Q0 -700 110 -620 L130 -380Z" fill="#B8AC96" stroke="{O}" stroke-width="5"/>'  # shikhara
    for k in range(6): g += f'<path d="M{-125+k*4} {-410-k*40} Q0 {-425-k*42} {125-k*4} {-410-k*40}" fill="none" stroke="#7A705E" stroke-width="4"/>'
    g += f'<path d="M-50 -640 Q0 -700 50 -640Z" fill="#E2A93B" stroke="{O}" stroke-width="4"/><path d="M0 -690 L0 -760" stroke="{O}" stroke-width="5"/><path d="M0 -760 l60 14 l-60 14z" fill="#E8602A"/>'
    g += f'<path d="M-60 -90 L-60 -210 Q0 -260 60 -210 L60 -90Z" fill="#3A2A1E" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def shila(x, y, s, t, glow=0.6):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<ellipse cx="0" cy="-90" rx="{260+20*math.sin(t*2):.0f}" ry="200" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-200 0 Q-210 -90 -120 -150 Q-40 -230 60 -180 Q170 -130 200 0Z" fill="#5A5450" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-120 -150 Q-40 -230 60 -180" fill="none" stroke="#8A847E" stroke-width="10" stroke-linecap="round"/>'
    g += f'<path d="M-90 -110 Q0 -140 80 -100" fill="none" stroke="#F4F1EA" stroke-width="7"/><path d="M-90 -90 Q0 -120 80 -80" fill="none" stroke="#F4F1EA" stroke-width="7"/>'
    g += f'<ellipse cx="0" cy="-104" rx="9" ry="14" fill="#D0353A"/>'
    for i, a in enumerate(range(-160, 200, 60)):
        g += f'<circle cx="{a}" cy="-6" r="16" fill="{["#F2A12E", "#E8302E", "#FFD54A"][i % 3]}" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def arrows_down(t, seed=2):
    r = random.Random(seed); s = []
    for i in range(12):
        x, y = r.randint(40, 1040), r.randint(1300, 1520); a = r.randint(-40, 40)
        s.append(f'<g transform="translate({x},{y}) rotate({a})"><line x1="0" y1="0" x2="0" y2="-110" stroke="{O}" stroke-width="9"/><line x1="0" y1="0" x2="0" y2="-110" stroke="#C98A3A" stroke-width="5"/><path d="M-12 -110 l12 -26 l12 26z" fill="#9AA4AE" stroke="{O}" stroke-width="3"/></g>')
    return ''.join(s)


def scene_hook(t):
    tk = when('केदारनाथ')
    s = [himalaya(t, 'g_hk')]
    s.append(bull(t, 600, 1560, 0.95, graze=0.6, glow=0.5 + 0.2 * math.sin(t * 2)))
    s.append(pandava_row(t, -40, 1790, 0.34, 70, o=0.9))
    k = popscale(t, tk)
    if k > 0: s.append(f'<g opacity="{k:.2f}">{kedar_temple(860, 1240, 0.45, glow=0.5)}</g>')
    over = tag('केदारनाथ', 540, 330, k, 70)
    return S.frame('hook', t, ''.join(s), over)


def scene_war(t):
    tk = when('श्रीकृष्ण')
    s = [sky('#2A1A1A', '#7A3A2A', '#D9804A', 'g_wr'), '<circle cx="820" cy="760" r="90" fill="#FFB060" opacity=".8"/>']
    s.append(f'<path d="M0 1260 Q540 1200 1080 1260 V1920 H0Z" fill="#6A4A3A"/>')
    s.append(arrows_down(t))
    for i, x in enumerate((140, 270, 400, 530, 660)):
        bow = 10 + 6 * math.sin(t * 1.2 + i)
        s.append(f'<g transform="rotate({bow:.1f} {x} 1780)">{put(x, 1800, 0.46, pandava(t, i, "pray"))}</g>')
    k = ease(clamp((t - tk + 0.4) / 0.9))
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{put(1180 - 260 * k, 1800, 0.56, krishna(t, pose="point", mood="smile"))}</g>')
    over = tag('महाभारत युद्ध के बाद', 540, 330, popscale(t, SC['war']['start'] + 0.3), 56)
    return S.frame('war', t, ''.join(s), over)


def scene_kashi(t):
    tno, thim = when('मिलना नहीं'), when('हिमालय')
    s = [ghats_world(t)]
    s.append(pandava_row(t, 90, 1780, 0.38, 95, walk=0.0))
    leave = ease(clamp((t - thim + 0.3) / 1.6))
    turn = 1 if t < tno else -1
    o = 1 - 0.9 * leave
    sg = f'<g transform="translate({760 + 400*leave:.0f},{1800 - 300*leave:.0f}) scale({0.62*turn:.2f} 0.62) translate(-270,-1662)">{shiva_stand(t, look=4)}</g>'
    s.append(f'<g opacity="{o:.2f}">{sg}</g>')
    over = tag('काशी', 540, 330, popscale(t, when('काशी', 'kashi')), 70)
    return S.frame('kashi', t, ''.join(s), over)


def scene_bull(t):
    a = SC['bull']['start']
    tb = when('बैल', 'bull')
    s = [himalaya(t, 'g_bl')]
    walk = ease(clamp((t - a) / 3.5))
    s.append(pandava_row(t, -500 + 520 * walk, 1790, 0.36, 80, walk=1.0 if walk < 1 else 0.0))
    # Shiva turns into the bull
    k = ease(clamp((t - tb + 0.2) / 0.8))
    if k < 1:
        s.append(f'<g opacity="{1-k:.2f}">{place(790, 1700, 0.5, shiva_stand(t))}</g>')
    if k > 0:
        s.append(f'<circle cx="790" cy="1450" r="{120+200*k:.0f}" fill="url(#halo)" opacity="{0.9*(1-k)+0.2:.2f}"/>')
        s.append(f'<g opacity="{k:.2f}">{bull(t, 800, 1640, 0.7, graze=1.0)}</g>')
        for i in range(5):
            s.append(f'<path d="M{600+i*70} 1650 l10 -40 l8 40 l10 -30 l6 30" fill="#4E8A3A" stroke="{O}" stroke-width="3"/>')
    over = tag('गढ़वाल', 540, 330, popscale(t, when('गढ़वाल')), 64)
    return S.frame('bull', t, ''.join(s), over)


def scene_bhima(t):
    tp, tgrab, tsink = when('पहचान'), when('पूँछ'), when('धरती में समाने')
    s = [himalaya(t, 'g_bh')]
    sink = ease(clamp((t - tsink) / 2.0))
    grab = ease(clamp((t - tgrab + 0.2) / 0.6))
    # bull, clipped by the ground as it sinks
    s.append('<clipPath id="ground_clip"><rect x="0" y="0" width="1080" height="1662"/></clipPath>')
    shake = 6 * math.sin(t * 30) * (1 if grab > 0 and sink < 1 else 0)
    s.append(f'<g clip-path="url(#ground_clip)">{bull(t, 480 + shake, 1660 + 400 * sink, 0.85, graze=0.2)}</g>')
    s.append(f'<path d="M0 1662 Q540 1640 1080 1662 V1920 H0Z" fill="{GROUND}"/>')
    if sink > 0:
        for i in range(8):
            u = ((t - tsink) * 1.2 + i / 8) % 1
            s.append(f'<circle cx="{380 + i * 30 + 60 * u:.0f}" cy="{1650 - 120 * u:.0f}" r="{14 + 10 * u:.0f}" fill="#8A6A4A" opacity="{0.8*(1-u):.2f}"/>')
    bx = 1060 - 200 * ease(clamp((t - tp) / 0.8))
    s.append(put(bx, 1880, 0.62, bhima(t, 'raise' if grab > 0 else 'stand', look=-6)))
    over = tag('भीम', 540, 330, popscale(t, when('भीम', 'bhima')), 70)
    return S.frame('bhima', t, ''.join(s), over)


PLACES = [('केदारनाथ', 'कूबड़', 540, 980), ('तुंगनाथ', 'भुजाएँ', 230, 1060), ('रुद्रनाथ', 'मुख', 850, 1060),
          ('मध्यमहेश्वर', 'नाभि', 330, 1290), ('कल्पेश्वर', 'जटाएँ', 760, 1290)]


def scene_parts(t):
    times = [when(p[0], 'parts') for p in PLACES]
    tpk = when('पंच केदार')
    s = [himalaya(t, 'g_pt', ground='#6A5A4A')]
    for i, (name, part, x, y) in enumerate(PLACES):
        k = popscale(t, times[i])
        if k <= 0: continue
        on = 1.0 if (i == len(PLACES) - 1 or t < times[i + 1] + 0.2) and t < tpk else 0.0
        s.append(f'<circle cx="{x}" cy="{y}" r="{90 + 50*on:.0f}" fill="url(#halo)" opacity="{0.4 + 0.5*on:.2f}"/>')
        s.append(f'<g transform="translate({x},{y}) scale({k:.2f})"><path d="M-40 0 L0 -70 L40 0Z" fill="#E8C060" stroke="{O}" stroke-width="5"/><rect x="-44" y="0" width="88" height="40" fill="#A89C88" stroke="{O}" stroke-width="5"/></g>')
    if t > tpk:
        pts = ' '.join(f'{x},{y}' for _, _, x, y in [PLACES[1], PLACES[0], PLACES[2], PLACES[4], PLACES[3], PLACES[1]])
        s.append(f'<polyline points="{pts}" fill="none" stroke="#FFE7B0" stroke-width="6" stroke-dasharray="18 14" stroke-dashoffset="{-t*60:.0f}"/>')
    # the single tag shows the current place
    cur = None
    for i, tt in enumerate(times):
        if t >= tt: cur = i
    if t >= tpk:
        over = tag('पंच केदार', 540, 330, popscale(t, tpk), 70)
    elif cur is not None:
        name, part, _, _ = PLACES[cur]
        over = tag(f'{part}: {name}', 540, 330, popscale(t, times[cur]), 60)
    else:
        over = ''
        s.append(bull(t, 540, 1560, 0.8, glow=0.4))
    if cur == 0 and t < times[1]:
        s.append(f'<g opacity="{1-clamp((t-times[0])/0.8):.2f}">{bull(t, 540, 1560, 0.8, glow=0.4)}</g>')
    return S.frame('parts', t, ''.join(s), over)


def scene_purana(t):
    a = SC['purana']['start']
    tbuf, ttail, tnep = when('भैंसे'), when('पूँछ', 'purana'), when('नेपाल')
    s = [sky(*SKY, 'g_pu'), f'<path d="M0 1300 Q540 1240 1080 1300 V1920 H0Z" fill="{GROUND}"/>']
    k = ease(clamp((t - tbuf + 0.3) / 0.8))
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{bull(t, 560, 1640, 0.8, buffalo=True)}</g>')
    g = ease(clamp((t - ttail + 0.2) / 0.6))
    if g > 0:
        s.append(f'<g opacity="{g:.2f}">{put(870, 1800, 0.5, pandava(t, 1, "raise"))}{put(980, 1820, 0.44, pandava(t, 2, "raise"))}</g>')
    n = ease(clamp((t - tnep + 0.2) / 1.2))
    if n > 0:
        hx, hy = 560 - 240 * 0.8, 1640 - 300 * 0.8
        x, y = hx + (180 - hx) * n, hy + (760 - hy) * n
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{70 + 20*math.sin(t*5):.0f}" fill="url(#sunglow)"/>')
    over = source_card('शिव पुराण, कोटिरुद्र संहिता, अध्याय 19', popscale(t, a + 0.3), 420)
    over += tag('नेपाल', 540, 640, popscale(t, tnep), 60)
    return S.frame('purana', t, ''.join(s), over)


def scene_nara(t):
    ttap, tjy = when('तपस्या'), when('ज्योतिर्लिंग')
    s = [himalaya(t, 'g_nr', cols=('#141238', '#2E2260', '#7A6A9A'), ground='#C8D0E0')]
    s.append(stars(t, 8, 60, 700))
    j = ease(clamp((t - tjy + 0.2) / 1.0))
    s.append(f'<circle cx="540" cy="1420" r="{120 + 320*j:.0f}" fill="url(#sunglow)" opacity="{0.3 + 0.6*j:.2f}"/>')
    s.append(f'<g transform="translate(540 1560)"><ellipse cx="0" cy="0" rx="90" ry="24" fill="#9AA4AE" stroke="{O}" stroke-width="5"/>'
             f'<path d="M-50 0 L-50 -110 Q0 -170 50 -110 L50 0Z" fill="#5A5450" stroke="{O}" stroke-width="5"/></g>')
    for x, flip in ((250, 1), (830, -1)):
        glow = 0.3 + 0.3 * ease(clamp((t - ttap) / 1.0))
        s.append(f'<g transform="translate({x},1800) scale({0.55*flip:.2f} 0.55)">{ascetic(t, "namaste", glow=glow)}</g>')
    over = tag('नर और नारायण', 540, 330, popscale(t, when('नर और नारायण')), 60)
    return S.frame('nara', t, ''.join(s), over)


def scene_end(t):
    tsh, thh = when('कूबड़ जैसी शिला'), when('हर हर महादेव')
    s = [himalaya(t, 'g_en', cols=SKY)]
    z = ease(clamp((t - tsh + 0.5) / 1.0))
    if z < 1:
        s.append(f'<g opacity="{1-z:.2f}">{kedar_temple(540, 1520, 1.15, glow=0.5)}</g>')
    if z > 0:
        s.append(f'<g opacity="{z:.2f}"><rect width="1080" height="1920" fill="#2A1E16"/>'
                 f'<circle cx="540" cy="1200" r="520" fill="url(#sunglow)" opacity=".5"/>{shila(540, 1440, 1.6, t)}'
                 f'{diya(250, 1540, 1.2, t, seed=1)}{diya(830, 1540, 1.2, t, seed=2)}</g>')
    if t > thh: s.append(sparkles(t, seed=12, n=18, area=(100, 980, 500, 1400)))
    over = tag('हर हर महादेव', 540, 330, popscale(t, thh), 64)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'war': scene_war, 'kashi': scene_kashi, 'bull': scene_bull, 'bhima': scene_bhima,
          'parts': scene_parts, 'purana': scene_purana, 'nara': scene_nara, 'end': scene_end}
