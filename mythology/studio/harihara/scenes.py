import json, math, random, sys, os, importlib.util
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT, asura, shiva_stand, place


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


ts = _load('tscenes', '/home/claude/tulsi/scenes.py')
tr = _load('trscenes', '/home/claude/tripura/scenes.py')
palki, ghats_world = ts.palki, tr.ghats_world

TM = json.load(open('/home/claude/harihara/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
ALL = [(s['scene'], c) for s in TM for c in s['caps']]
XDEFS = ('<defs><radialGradient id="sunglow"><stop offset="0" stop-color="#FFE8A0" stop-opacity=".9"/><stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="blueaura"><stop offset="0" stop-color="#7FB8FF" stop-opacity=".6"/><stop offset="1" stop-color="#7FB8FF" stop-opacity="0"/></radialGradient></defs>')


def when(word, scene=None):
    for sc, c in ALL:
        if (scene is None or sc == scene) and word in c['text'].replace('*', ''):
            return c['start']
    print('MISSING', word); return 1e9


def captions(t):
    cur = None
    for _, c in ALL:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start'], y=1640) if cur else ''


def tag(text, x, y, k, size=48, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 56
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def cam(name, t, cx=540, cy=1000, pan=40):
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    punch = 0.10 * (1 - ease((t - a) / 0.6))
    z = 1.0 + punch + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


def frame(name, t, world, over=''):
    a = SC[name]['start']
    fl = 0.5 * (1 - clamp((t - a) / 0.25)) if a > 0.1 else 0
    flash = f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{fl:.2f}"/>' if fl > 0 else ''
    return svg(XDEFS + f'<g transform="{cam(name, t)}">{world}</g>{over}{flash}{captions(t)}')


def lotus(x, y, s, o=1.0):
    p = ''.join(f'<g transform="rotate({a})"><path d="M0 0 Q-16 -28 0 -58 Q16 -28 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/></g>' for a in (-56, -28, 0, 28, 56))
    return f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="4" rx="40" ry="10" fill="#5E9A52"/>{p}</g>'


def linga(x, y, s, t, glow=0.0, tulsi=0.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<circle cy="-160" r="{240+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<path d="M-180 0 L180 0 L150 -60 L-150 -60Z" fill="#6E6A78" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-150 -60 Q-160 -110 0 -110 Q160 -110 150 -60Z M150 -80 L250 -75 L250 -55 L150 -60Z" fill="#8A8696" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-70 -100 L-70 -240 Q-70 -320 0 -320 Q70 -320 70 -240 L70 -100Z" fill="#4A4656" stroke="{O}" stroke-width="5"/>'
    for k in (-14, 0, 14): g += f'<line x1="-50" y1="{-230+k}" x2="50" y2="{-230+k}" stroke="#F4F1EA" stroke-width="5" stroke-linecap="round"/>'
    g += f'<circle cx="0" cy="-260" r="7" fill="#D0353A"/>'
    if tulsi:
        g += ''.join(f'<ellipse cx="{-30+i*20}" cy="{-150}" rx="10" ry="18" fill="#4FA14A" stroke="{O}" stroke-width="2" opacity="{tulsi:.2f}" transform="rotate({-30+i*20} {-30+i*20} -150)"/>' for i in range(4))
    return g + '</g>'


def bilva(x, y, s=1.0, o=1.0):
    return (f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
            + ''.join(f'<ellipse cx="{dx}" cy="{dy}" rx="14" ry="26" fill="#4E8F3A" stroke="{O}" stroke-width="3" transform="rotate({r} {dx} {dy})"/>' for dx, dy, r in [(-16, 0, -35), (16, 0, 35), (0, -18, 0)]) + '</g>')


def tulsi_sprig(x, y, s=1.0, o=1.0):
    return (f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><line x1="0" y1="20" x2="0" y2="-40" stroke="#4E7A3A" stroke-width="5"/>'
            + ''.join(f'<ellipse cx="{(i%2*2-1)*12}" cy="{10-i*12}" rx="8" ry="14" fill="#4FA14A" stroke="{O}" stroke-width="2" transform="rotate({(i%2*2-1)*40} {(i%2*2-1)*12} {10-i*12})"/>' for i in range(5)) + '</g>')


def kailash_bg(t, gid, mood='dusk'):
    cols = {'dusk': ('#1A1440', '#4A3A8A', '#E0907A'), 'night': ('#0E0B26', '#1E1A4A', '#3A2A6A'), 'gold': ('#3A1A10', '#8A4A1E', '#E0A050')}[mood]
    s = [sky(*cols, gid), stars(t, 6, 70, 800)]
    s.append('<path d="M-60 1250 L300 700 L460 860 L620 600 L860 900 L1140 1250Z" fill="#C9D6EE" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<path d="M620 600 L560 720 L610 700 L650 760 L690 690Z M300 700 L250 800 L300 780 L340 820Z" fill="#FFFFFF"/>')
    s.append('<rect x="0" y="1250" width="1080" height="670" fill="#6A5A7A"/>')
    s.append('<ellipse cx="880" cy="1330" rx="190" ry="40" fill="#5FA8C8" stroke="#2B1B3A" stroke-width="4"/>')
    return ''.join(s)


def fire_pit(x, y, t):
    g = f'<g transform="translate({x},{y})"><path d="M-90 0 L90 0 L70 -40 L-70 -40Z" fill="#8A5A3A" stroke="{O}" stroke-width="4"/>'
    for i in range(5):
        xx = -48 + i * 24; h = 60 + 30 * abs(math.sin(t * 7 + i))
        g += f'<path d="M{xx-14} -40 Q{xx-10} {-40-h*0.6:.0f} {xx} {-40-h:.0f} Q{xx+10} {-40-h*0.6:.0f} {xx+14} -40Z" fill="#FFB040"/>'
    return g + '</g>'


def counter(n, k=1.0, col='#FFD54A'):
    return (f'<g transform="translate(540 330) scale({k:.2f})"><rect x="-200" y="-90" width="400" height="170" rx="40" fill="{col}" stroke="{O}" stroke-width="6"/>'
            f'<text y="40" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="120" fill="#2B1055">{n}</text></g>')


def worship_set(t, lotus_count=0, basket=True):
    s = []
    s.append(linga(700, 1540, 1.0, t, glow=0.5))
    s.append(fire_pit(330, 1600, t))
    s.append(put(280, 1820, 0.72, deity(t, 'vis', pose='namaste', eyes='closed' if lotus_count == 0 else 'open')))
    if basket:
        s.append(f'<path d="M420 1800 L560 1800 L540 1870 L440 1870Z" fill="#B88A3E" stroke="{O}" stroke-width="5"/>')
        for i in range(5): s.append(lotus(445 + i * 22, 1795, 0.45))
    for i in range(min(lotus_count, 14)):
        ang = -math.pi + i / 13 * math.pi
        s.append(lotus(700 + 220 * math.cos(ang), 1500 + 70 * math.sin(ang) + 30, 0.6))
    return ''.join(s)


def scene_hook(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_hk')]
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)"/>')
    s.append('<path d="M0 1720 Q540 1660 1080 1720 V1920 H0Z" fill="#3A2A5A"/>')
    s.append(put(540, 1760, 0.95, deity(t, 'vis')))
    k = popscale(t, when('कमल में'))
    over = label('कमलनयन', 300, clamp((t - when('कमलनयन')) / 0.4), 110)
    if k > 0:
        over += lotus(540, 620, 2.4 * k, 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * 4)))
        over += label('?', 560, k, 140, '#FFB0A0')
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return frame('hook', t, ''.join(s), over)


def scene_setup(t):
    td = when('शिव की आराधना')
    s = [sky('#2A0A1C', '#6E1A2A', '#A8402E', 'g_su') if t < td - 0.3 else '']
    if t < td - 0.3:
        s.append('<rect x="0" y="1400" width="1080" height="520" fill="#3A1418"/>')
        for i, x in enumerate((200, 540, 880)):
            s.append(put(x + 6 * math.sin(t * 9 + i), 1780, 0.7, asura(t, ['#7A4E8E', '#4F7F8C', '#A65A55'][i], '#2B1B3A', 'evil', expr='evil', seed=i)))
        over = tag('शिव पुराण', 540, 300, popscale(t, SC['setup']['start'] + 0.1), 56)
        return frame('setup', t, ''.join(s), over)
    s = [kailash_bg(t, 'g_su2')]
    s.append(worship_set(t, 0))
    return frame('setup', t, ''.join(s), label('शिव आराधना', 300, clamp((t - td) / 0.4), 90))


def scene_lotus(t):
    a, b = SC['lotus']['start'], SC['lotus']['end']
    s = [kailash_bg(t, 'g_lt')]
    tl = when('हर नाम पर')
    n_flying = 0
    count = 0
    if t > tl:
        count = int(1 + 400 * ((t - tl) / (b - tl)) ** 1.5)
        rate = 3.0
        for i in range(6):
            ph = ((t - tl) * rate / 6 * 3 + i / 6) % 1
            x = 490 + (700 - 490) * ph; y = 1790 - 380 * math.sin(math.pi * ph) - 200 * ph
            s.append(lotus(x, y, 0.55, 1.0))
    s.append(worship_set(t, min(14, int(count / 25)) if t > tl else 0))
    over = tag('मानसरोवर', 540, 300, popscale(t, when('मानसरोवर')) * (1 - clamp((t - when('एक हज़ार कमल')) / 0.3)), 52)
    if t > when('एक हज़ार कमल'):
        over = counter(count if t > tl else 1000, popscale(t, when('एक हज़ार कमल')))
    return frame('lotus', t, ''.join(s), over)


def scene_hide(t):
    s = [kailash_bg(t, 'g_hd', 'night')]
    s.append(worship_set(t, 14))
    th = when('एक कमल छिपा')
    k = clamp((t - th) / 1.2)
    if k < 1:
        x = 560 + 300 * ease(k); y = 1800 - 900 * ease(k)
        s.append(lotus(x, y, 0.6))
    if k > 0:
        s.append(f'<circle cx="860" cy="900" r="{140*min(1,k*2):.0f}" fill="url(#blueaura)" opacity="{1-k*0.5:.2f}"/>')
    over = counter(int(400 + 500 * clamp((t - SC['hide']['start']) / 4)))
    over += tag('परीक्षा', 540, 480, popscale(t, when('परीक्षा')), 52)
    return frame('hide', t, ''.join(s), over)


def scene_missing(t):
    s = [kailash_bg(t, 'g_ms', 'night')]
    s.append(worship_set(t, 14, basket=True))
    s.append(f'<path d="M420 1800 L560 1800 L540 1870 L440 1870Z" fill="#B88A3E" stroke="{O}" stroke-width="5"/>')
    tn = when('हज़ारवाँ कमल')
    over = counter(999)
    if t > tn:
        over = counter(999, 1.0 + 0.05 * math.sin(t * 12), '#FF8A8A') + label('1000?', 560, clamp((t - tn) / 0.3), 110, '#FFB0A0')
    return frame('missing', t, ''.join(s), over)


def scene_eye(t):
    tp = when('प्रकट')
    s = [kailash_bg(t, 'g_ey', 'night')]
    s.append(linga(700, 1540, 1.0, t, glow=0.5 + 0.5 * clamp((t - tp) / 0.5)))
    s.append(fire_pit(330, 1600, t))
    reach = t > when('एक नेत्र') and t < tp + 0.3
    s.append(put(280, 1820, 0.72, deity(t, 'vis', pose='reach' if reach else 'namaste')))
    if when('आँखों को कमल') < t < tp:
        s.append(lotus(280, 1820 - 700 * 0.72, 1.0 + 0.2 * math.sin(t * 5), 0.7))
    if t > tp - 0.2:
        k = clamp((t - tp + 0.2) / 0.6)
        s.append(f'<circle cx="760" cy="1200" r="{500*k:.0f}" fill="url(#halo)"/>')
        s.append(f'<g opacity="{k:.2f}">{place(760, 1480, 0.62, shiva_stand(t))}</g>')
    fl = 0.7 * clamp(1 - abs(t - tp) / 0.3)
    over = f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{fl:.2f}"/>' if fl > 0 else ''
    over += tag('आँखें = कमल', 540, 320, popscale(t, when('आँखों को कमल')) * (1 - clamp((t - tp) / 0.3)), 56)
    over += label('रुको!', 320, clamp((t - when('रोक')) / 0.3), 110, '#FFFFFF')
    return frame('eye', t, ''.join(s), over)


def chakra(x, y, r, t):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({t*500%360:.0f})"><circle r="{r*1.8:.0f}" fill="url(#halo)"/><circle r="{r}" fill="#FFE08A" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<path d="M0 {-r} L{r*0.2:.0f} {-r*1.38:.0f} L{-r*0.2:.0f} {-r*1.38:.0f}Z" fill="#FFE08A" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in range(0, 360, 30))
            + f'<circle r="{r*0.35:.0f}" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>')


def scene_chakra(t):
    s = [kailash_bg(t, 'g_ch', 'gold')]
    s.append(f'<circle cx="540" cy="1200" r="500" fill="url(#halo)"/>')
    tc = when('सुदर्शन चक्र')
    got = t > tc + 1.2
    s.append(put(300, 1820, 0.78, deity(t, 'vis', pose='point' if got else 'namaste', prop='chakra' if got else None)))
    s.append(place(780, 1500, 0.66, shiva_stand(t)))
    if tc < t <= tc + 1.2:
        k = ease((t - tc) / 1.2)
        s.append(chakra(800 - 360 * k, 900 + 100 * math.sin(math.pi * k), 70 - 25 * k, t))
    over = label('सुदर्शन चक्र', 300, clamp((t - tc) / 0.4) * (1 - clamp((t - when('लिंग पुराण')) / 0.3)), 92)
    tp = when('पद्माक्ष')
    if t > when('लिंग पुराण'):
        over += tag('लिंग पुराण', 540, 280, popscale(t, when('लिंग पुराण')), 50)
        k = popscale(t, tp)
        if k > 0:
            over += f'<g transform="translate(540 520) scale({k:.2f})"><ellipse rx="160" ry="80" fill="#FFF" stroke="{O}" stroke-width="6"/>{lotus(0, 40, 1.6)}</g>'
            over += label('पद्माक्ष · कमलनयन', 700, k, 64)
    return frame('chakra', t, ''.join(s), over)


def scene_kashi(t):
    s = [ghats_world(t)]
    tv = when('वैकुंठ चतुर्दशी', 'kashi')
    over = tag('परंपरा', 540, 260, popscale(t, SC['kashi']['start'] + 0.1), 44) + label('काशी', 380, clamp((t - when('काशी')) / 0.4), 110)
    if t > tv:
        over = label('वैकुंठ चतुर्दशी', 320, clamp((t - tv) / 0.4), 100) + label('23 नवंबर 2026', 430, clamp((t - tv - 0.3) / 0.4), 56, '#FFFFFF')
    return frame('kashi', t, ''.join(s), over)


def scene_swap(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_sw'), '<rect x="0" y="1300" width="1080" height="620" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    s.append(linga(280, 1700, 0.85, t, glow=0.4, tulsi=clamp((t - when('शिव को तुलसी') - 0.9) / 0.3)))
    s.append(put(800, 1720, 0.62, deity(t, 'vis')))
    t1 = when('शिव को तुलसी'); t2 = when('विष्णु को बेलपत्र')
    if t > t1:
        k = ease((t - t1) / 0.9)
        if k < 1: s.append(tulsi_sprig(800 - 520 * k, 1000 + 400 * k - 300 * math.sin(math.pi * k), 2.2))
    if t > t2:
        k = ease((t - t2) / 0.9)
        x = 280 + 520 * k; y = 1300 - 300 * math.sin(math.pi * k)
        s.append(bilva(x, y if k < 1 else 1430, 2.0))
    over = tag('अनोखी परंपरा', 540, 300, popscale(t, when('अनोखी')), 54)
    over += tag('शिव → तुलसी', 300, 440, popscale(t, t1), 46) + tag('विष्णु → बेलपत्र', 780, 440, popscale(t, t2), 46)
    return frame('swap', t, ''.join(s), over)


def mahakal_palki(x, y, t):
    g = f'<g transform="translate({x:.0f},{y:.0f})"><rect x="-330" y="-20" width="660" height="22" rx="10" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<rect x="-130" y="-230" width="260" height="210" rx="16" fill="#F2C230" stroke="{O}" stroke-width="5"/><path d="M-150 -230 Q0 -340 150 -230Z" fill="#E8302E" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-90" y="-200" width="180" height="160" rx="12" fill="#FFF3C4"/>' + linga(0, -40, 0.42, t)
    return g + '</g>'


def temple(x, y, s):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-260" width="400" height="260" fill="#E8D6B8" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-160 -260 Q-160 -520 0 -640 Q160 -520 160 -260Z" fill="#F1E4CC" stroke="{O}" stroke-width="5"/><path d="M0 -640 L0 -720" stroke="{O}" stroke-width="5"/><path d="M0 -720 l60 14 l-60 14z" fill="#E8602A"/>'
    g += f'<path d="M-60 0 L-60 -140 Q0 -200 60 -140 L60 0Z" fill="#5A3A2A" stroke="{O}" stroke-width="5"/></g>'
    return g


def scene_ujjain(t):
    a, b = SC['ujjain']['start'], SC['ujjain']['end']
    tm = when('चातुर्मास')
    s = [sky('#0E0B26', '#1E1A4A', '#3A2A6A', 'g_uj'), stars(t, 12, 100, 1000)]
    s.append('<rect x="0" y="1350" width="1080" height="570" fill="#3A2A40"/>')
    s.append(temple(860, 1360, 0.9))
    if t < tm - 0.2:
        p = clamp((t - a) / (tm - a))
        x = -200 + 760 * ease(p)
        s.append(mahakal_palki(x, 1500 + 8 * math.sin(t * 6), t))
        for dx in (-270, 270):
            s.append(put(x + dx, 1830, 0.5, asura(t, '#D9A877', '#F2EEE6', 'raise', headwear='turban', seed=int(dx))))
        r = random.Random(1)
        for i in range(14):
            ph = ((t - a) * 0.5 + i / 14) % 1
            s.append(f'<circle cx="{r.uniform(60,1020):.0f}" cy="{200+1100*ph:.0f}" r="9" fill="{["#F2A33A","#E8302E","#FFD54A"][i%3]}"/>')
        over = label('उज्जैन', 300, clamp((t - a - 0.1) / 0.4), 100) + tag('महाकाल की सवारी', 540, 420, popscale(t, when('महाकाल')), 54) + tag('गोपाल मंदिर', 860, 820, popscale(t, when('गोपाल मंदिर')), 44)
        return frame('ujjain', t, ''.join(s), over)
    s.append(f'<circle cx="540" cy="1150" r="440" fill="url(#halo)"/>')
    s.append(place(320, 1560, 0.6, shiva_stand(t)))
    s.append(put(800, 1800, 0.68, deity(t, 'vis', pose='reach')))
    k = ease((t - when('विष्णु को सौंपते')) / 1.2)
    gx = 380 + 300 * k
    s.append(f'<g transform="translate({gx:.0f},{1050-80*math.sin(math.pi*k):.0f})"><circle r="90" fill="#3E7FC8" stroke="{O}" stroke-width="5"/><path d="M-60 -30 Q0 -10 60 -40 M-80 20 Q-10 40 70 10" fill="none" stroke="#6EBE6A" stroke-width="18" stroke-linecap="round"/><circle r="130" fill="url(#halo)"/></g>')
    over = tag('सृष्टि का भार', 540, 300, popscale(t, when('सृष्टि का भार')), 56)
    return frame('ujjain', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_en')]
    s.append('<rect x="0" y="1650" width="1080" height="270" fill="#3A2A5A"/>')
    s.append(f'<circle cx="540" cy="1250" r="500" fill="url(#halo)"/>')
    s.append(place(330, 1560, 0.66, shiva_stand(t)))
    s.append(put(760, 1780, 0.74, deity(t, 'vis', pose='namaste')))
    s.append(sparkles(t, 5, 18, (60, 1020, 200, 1100)))
    over = label('हरि हर मिलन', 300, clamp((t - a - 0.1) / 0.4), 110) + label('वैकुंठ चतुर्दशी की शुभकामनाएँ', 420, clamp((t - when('शुभकामनाएँ')) / 0.4), 58, '#FFFFFF')
    k = clamp((t - (b - 2.6)) / 0.5)
    if k > 0:
        over += f'<g opacity="{k:.2f}"><rect x="140" y="540" width="800" height="140" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/><text x="540" y="628" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="44" fill="#5A2A10">स्रोत: शिव पुराण, लिंग पुराण, परंपरा</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'setup': scene_setup, 'lotus': scene_lotus, 'hide': scene_hide, 'missing': scene_missing, 'eye': scene_eye,
          'chakra': scene_chakra, 'kashi': scene_kashi, 'swap': scene_swap, 'ujjain': scene_ujjain, 'end': scene_end}
