import json, math, random, sys, os
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT, asura

TM = json.load(open('/home/claude/bhishma/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
ALL = [(s['scene'], c) for s in TM for c in s['caps']]
XDEFS = ('<defs><linearGradient id="river" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6FB8D8"/><stop offset="1" stop-color="#2F7598"/></linearGradient>'
         '<radialGradient id="sunglow"><stop offset="0" stop-color="#FFE8A0" stop-opacity=".9"/><stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient></defs>')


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


def bhishma_stand(t, **kw): return asura(t, '#E6B88E', '#F4F1EA', beard=True, headwear='crown', seed=5, **kw)
def yudhi(t, **kw): return asura(t, '#E6B88E', '#F2C230', headwear='crown', seed=2, **kw)
def krishna(t, **kw):
    g = deity(t, 'vis', **kw)
    return g + (f'<g transform="translate(26 -880) rotate(14)"><path d="M0 0 Q-26 -70 0 -150 Q26 -70 0 0Z" fill="#2E8B57" stroke="{O}" stroke-width="4"/>'
                f'<ellipse cx="0" cy="-104" rx="14" ry="20" fill="#1F5FA8" stroke="{O}" stroke-width="3"/><circle cx="0" cy="-104" r="7" fill="#FFD54A"/></g>')


def arrow(x, y, ang, L=120, col='#C98A3A'):
    dx, dy = math.cos(math.radians(ang)) * L, math.sin(math.radians(ang)) * L
    return (f'<line x1="{x-dx:.0f}" y1="{y-dy:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{O}" stroke-width="8" stroke-linecap="round"/>'
            f'<line x1="{x-dx:.0f}" y1="{y-dy:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
            f'<circle cx="{x-dx:.0f}" cy="{y-dy:.0f}" r="7" fill="#E9E2D0" stroke="{O}" stroke-width="2"/>')


def arrow_bed(cx, cy, t, breath=True):
    """Bhishma lying on bed of arrows; head to the left"""
    out = ''
    r = random.Random(3)
    for i in range(34):
        x = cx - 330 + i * 20
        ang = -90 + r.uniform(-14, 14)
        out += arrow(x + r.uniform(-6, 6), cy - 60 + r.uniform(-15, 15), ang, 200 + r.uniform(-20, 20))
    b = 4 * math.sin(t * 1.5) if breath else 0
    out += f'<g transform="translate({cx+280},{cy+20+b:.1f}) rotate(-90) scale(0.62)">{bhishma_stand(t, pose="stand", look=0)}</g>'
    for i in range(9):
        x = cx - 260 + i * 60
        out += arrow(x + r.uniform(-10, 10), cy - 10 + r.uniform(-20, 20), -70 + r.uniform(-15, 15), 110)
    return out


def battlefield(t, gid):
    s = [sky('#2A0A1C', '#7A2A2A', '#E08A4A', gid)]
    s.append('<circle cx="820" cy="760" r="120" fill="#FFD08A" opacity=".9"/><circle cx="820" cy="760" r="300" fill="url(#sunglow)"/>')
    s.append('<path d="M0 1200 L200 1080 L420 1180 L640 1060 L860 1170 L1080 1090 V1400 H0Z" fill="#5A2A2A"/>')
    s.append('<rect x="0" y="1360" width="1080" height="560" fill="#7A4A2E"/>')
    for i in range(7):
        x = 80 + i * 160; s.append(f'<line x1="{x}" y1="1360" x2="{x}" y2="1180" stroke="#3A1A12" stroke-width="6"/><path d="M{x} 1180 l50 14 l-50 14z" fill="#C8362E"/>')
    return ''.join(s)


def scene_hook(t):
    s = [sky('#1A1440', '#3C2668', '#8A4A6E', 'g_hk'), stars(t, 9, 100, 1100)]
    s.append('<rect x="0" y="1450" width="1080" height="470" fill="#3A2240"/>')
    s.append(f'<circle cx="540" cy="1250" r="420" fill="url(#halo)" opacity=".6"/>')
    s.append(arrow_bed(560, 1360, t))
    tq = when('आख़िरी पाँच दिन', 'hook')
    over = label('माघ', 300, clamp((t - when('माघ महीने')) / 0.4) * (1 - clamp((t - tq) / 0.3)), 120)
    if t > tq:
        for i in range(5):
            k = popscale(t, tq + i * 0.18)
            if k > 0:
                over += f'<g transform="translate({300+i*120},420) scale({k:.2f})"><circle r="46" fill="#FFD54A" stroke="{O}" stroke-width="5"/><text y="18" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="50" fill="#2B1055">{i+1}</text></g>'
        over += label('कार्तिक?', 300, clamp((t - tq) / 0.4), 96)
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return frame('hook', t, ''.join(s), over)


def scene_war(t):
    a, b = SC['war']['start'], SC['war']['end']
    s = [battlefield(t, 'g_wr')]
    tf = when('बाणों की शय्या')
    fall = ease((t - tf + 0.4) / 1.0)
    if fall < 1:
        s.append(f'<g transform="rotate({-80*fall:.1f} 640 1720)">{put(640, 1720, 0.85, bhishma_stand(t, pose="raise", look=-4))}</g>')
    else:
        s.append(arrow_bed(600, 1500, t))
    # volleys of arrows from the left
    if t > when('अर्जुन') - 0.3:
        r = random.Random(8)
        for i in range(16):
            ph = ((t - a) * 0.9 + i / 16) % 1
            x = -100 + 820 * ph; y = 900 + r.uniform(-120, 180) + 200 * ph
            s.append(arrow(x, y, 15 + 10 * ph, 130, '#E0B060'))
    s.append(put(120, 1760, 0.7, asura(t, '#E6B88E', '#F2EEE6', 'raise', headwear='crown', look=4, seed=7)))
    over = tag('दसवाँ दिन', 540, 320, popscale(t, when('दसवें दिन')), 56)
    return frame('war', t, ''.join(s), over)


def scene_wait(t):
    a, b = SC['wait']['start'], SC['wait']['end']
    u = clamp((t - when('उत्तरायण') + 0.5) / 3.0)
    s = [sky('#3A2A6A', '#C9765A', '#F2C08A', 'g_wt')]
    ang = math.pi * (0.95 - 0.55 * u)
    sx, sy = 540 + 440 * math.cos(ang), 900 - 520 * math.sin(ang)
    s.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="320" fill="url(#sunglow)"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="90" fill="#FFE08A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M100 900 A440 520 0 0 1 980 900" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="14 14" opacity=".5"/>')
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#6A4A3A"/>')
    s.append(arrow_bed(560, 1420, t))
    over = tag('इच्छा मृत्यु', 540, 300, popscale(t, when('इच्छा मृत्यु')), 56) + tag('उत्तरायण की प्रतीक्षा', 540, 300, popscale(t, when('उत्तरायण')) * 0, 50)
    if t > when('उत्तरायण'):
        over = label('उत्तरायण', 300, clamp((t - when('उत्तरायण')) / 0.4), 100)
    return frame('wait', t, ''.join(s), over)


def scene_teach(t):
    s = [sky('#3A2A6A', '#C9765A', '#F2C08A', 'g_tc')]
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#6A4A3A"/>')
    s.append(arrow_bed(380, 1440, t))
    a = SC['teach']['start']
    p = ease((t - a) / 2.5)
    s.append(put(1180 - 440 * p, 1800, 0.62, krishna(t, walk=1 if p < 1 else 0, pose='namaste' if p >= 1 else 'stand')))
    s.append(put(1320 - 400 * p, 1810, 0.6, yudhi(t, pose='pray' if p >= 1 else 'stand', look=-4)))
    tv = when('विष्णु सहस्रनाम')
    k = popscale(t, tv)
    over = tag('राजधर्म', 540, 320, popscale(t, when('राजधर्म')) * (1 - clamp((t - tv) / 0.3)), 60)
    if k > 0:
        over += (f'<g transform="translate(540 520) scale({k:.2f}) rotate({3*math.sin(t*2):.1f})"><rect x="-260" y="-150" width="520" height="300" rx="18" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
                 f'<text x="0" y="-60" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#5A2A10">विष्णु सहस्रनाम</text>'
                 + ''.join(f'<line x1="-200" y1="{-10+i*40}" x2="{200-(i%2)*80}" y2="{-10+i*40}" stroke="#B89A72" stroke-width="8" stroke-linecap="round"/>' for i in range(4)) + '</g>')
        for i in range(8):
            ph = ((t - tv) * 0.5 + i / 8) % 1
            over += spark(300 + i * 60, 760 - 300 * ph, 12, 1 - ph)
    return frame('teach', t, ''.join(s), over)


def scene_gift(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_gf'), stars(t, 4, 60, 900)]
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#3A2A5A"/>')
    s.append(f'<circle cx="760" cy="1250" r="{420+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(arrow_bed(330, 1440, t))
    s.append(put(780, 1790, 0.75, krishna(t, pose='reach' if t > when('पाँच दिन', 'gift') else 'namaste')))
    tf = when('आख़िरी पाँच दिन', 'gift')
    over = tag('परंपरा', 540, 260, popscale(t, SC['gift']['start'] + 0.1) * (1 - clamp((t - tf) / 0.3)), 44)
    if t > tf:
        for i in range(5):
            k = popscale(t, tf + i * 0.2)
            if k > 0:
                ang = -math.pi / 2 + (i - 2) * 0.45
                x = 540 + 330 * math.cos(ang) * 1.6; y = 760 + 330 * math.sin(ang) * 0.9
                over += f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="50" fill="#FFD54A" stroke="{O}" stroke-width="5"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="54" fill="#2B1055">{i+1}</text></g>'
        over += label('भीष्म पंचक', 330, clamp((t - when('भीष्म के नाम')) / 0.4), 110)
    tp = when('पद्म पुराण')
    if t > tp:
        over += (f'<g opacity="{clamp((t-tp)/0.4):.2f}"><rect x="220" y="1040" width="640" height="120" rx="24" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
                 f'<text x="540" y="1120" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#5A2A10">पद्म पुराण</text></g>')
    return frame('gift', t, ''.join(s), over)


def food_plate(x, y, k, t):
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><ellipse rx="230" ry="60" fill="#D9DEE6" stroke="{O}" stroke-width="6"/>'
    g += f'<ellipse cx="-80" cy="-20" rx="80" ry="34" fill="#FFF8E6" stroke="{O}" stroke-width="4"/><ellipse cx="60" cy="-16" rx="50" ry="24" fill="#E8C060" stroke="{O}" stroke-width="4"/>'
    g += f'<ellipse cx="150" cy="-10" rx="40" ry="20" fill="#7FB86A" stroke="{O}" stroke-width="4"/>'
    for i in range(3):
        ph = ((t * 0.6) + i / 3) % 1
        g += f'<path d="M{-60+i*50} {-60-120*ph:.0f} q-14 -20 0 -40" fill="none" stroke="#FFFFFF" stroke-width="6" opacity="{(1-ph)*0.6:.2f}"/>'
    return g + '</g>'


def no_icon(x, y, k, kind):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="78" fill="#FFF6E6" stroke="{O}" stroke-width="5"/>'
    if kind == 'fish':
        g += f'<path d="M-50 0 Q0 -40 40 0 Q0 40 -50 0Z" fill="#6FA8D8" stroke="{O}" stroke-width="4"/><path d="M40 0 l24 -22 l0 44z" fill="#6FA8D8" stroke="{O}" stroke-width="4"/>'
    elif kind == 'egg':
        g += f'<ellipse rx="34" ry="46" fill="#FFFFFF" stroke="{O}" stroke-width="4"/>'
    elif kind == 'meat':
        g += f'<path d="M-40 10 Q-50 -40 0 -40 Q50 -30 30 20 Q0 40 -40 10Z" fill="#C8643A" stroke="{O}" stroke-width="4"/><rect x="24" y="12" width="40" height="12" rx="6" fill="#F4F1EA" stroke="{O}" stroke-width="3" transform="rotate(30 24 12)"/>'
    else:
        g += f'<path d="M0 -44 Q40 0 0 44 Q-40 0 0 -44Z" fill="#C88AB8" stroke="{O}" stroke-width="4"/><path d="M0 -44 l0 -20" stroke="#5E9A52" stroke-width="6"/>'
    g += '<line x1="-56" y1="-56" x2="56" y2="56" stroke="#E8302E" stroke-width="14" stroke-linecap="round"/>'
    return g + '</g>'


def scene_vrat(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_vr'), '<rect x="0" y="1180" width="1080" height="740" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    for i, x in enumerate((140, 940)): s.append(diya(x, 1520, 1.1, t, i))
    s.append(food_plate(540, 1420, popscale(t, when('सात्विक')), t))
    over = tag('एकादशी से पूर्णिमा', 540, 300, popscale(t, when('एकादशी', 'vrat')), 54)
    if t > when('सात्विक'):
        over = tag('सात्विक भोजन', 540, 300, popscale(t, when('सात्विक')), 58)
    for i, (w, kind) in enumerate([('मांस', 'meat'), ('मछली', 'fish'), ('अंडा', 'egg'), ('प्याज़ लहसुन', 'onion')]):
        over += no_icon(210 + i * 220, 560, popscale(t, when(w, 'vrat')), kind)
    return frame('vrat', t, ''.join(s), over)


FLOW = [('कमल', '#F7A8C8', -10), ('बेलपत्र', '#4FA14A', -300), ('चंदन', '#F4E2B0', -470), ('जवा फूल', '#E8302E', -600), ('मालती', '#FFFFFF', -800)]


def flower(kind, col, k=1.0):
    if kind == 'बेलपत्र':
        return ''.join(f'<ellipse cx="{dx}" cy="{dy}" rx="14" ry="26" fill="{col}" stroke="{O}" stroke-width="3" transform="rotate({r} {dx} {dy})"/>' for dx, dy, r in [(-14, 0, -30), (14, 0, 30), (0, -16, 0)])
    if kind == 'चंदन':
        return f'<ellipse rx="30" ry="18" fill="{col}" stroke="{O}" stroke-width="3"/>'
    return ''.join(f'<g transform="rotate({a})"><ellipse cy="-18" rx="11" ry="20" fill="{col}" stroke="{O}" stroke-width="2.5"/></g>' for a in range(0, 360, 60)) + '<circle r="9" fill="#FFD54A"/>'


def scene_flowers(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_fw')]
    s.append('<rect x="0" y="1700" width="1080" height="220" fill="#3A2A5A"/>')
    s.append(f'<circle cx="540" cy="1250" r="480" fill="url(#halo)"/>')
    s.append(put(540, 1720, 0.95, deity(t, 'vis', pose='namaste')))
    over = ''
    for i, (name, col, yoff) in enumerate(FLOW):
        t0 = when(name, 'flowers')
        if t < t0: continue
        u = ease((t - t0) / 0.9)
        tx, ty = 540 + (i % 2 * 2 - 1) * 60 * (1 if i in (1, 3) else 0), 1720 + yoff * 0.95
        if i == 3: tx = 540 + 110
        x0, y0 = 120 if i % 2 else 960, 300
        x = x0 + (tx - x0) * u; y = y0 + (ty - y0) * u - 160 * math.sin(math.pi * u)
        s.append(f'<g transform="translate({x:.0f},{y:.0f}) scale({1.3 if u < 1 else 1.1})">{flower(name, col)}</g>')
        if i == 3: s.append(f'<g transform="translate({540-110},{ty:.0f}) scale({1.1*u:.2f})">{flower(name, col)}</g>')
    cur = None
    for i, (name, col, yoff) in enumerate(FLOW):
        if t >= when(name, 'flowers') - 0.1: cur = i
    if cur is not None:
        over += f'<g transform="translate(540 330)"><rect x="-170" y="-70" width="340" height="130" rx="30" fill="#FFD54A" stroke="{O}" stroke-width="5"/><text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#2B1055">दिन {cur+1}</text></g>'
    return frame('flowers', t, ''.join(s), over)


def scene_tarpan(t):
    s = [sky('#F2B66B', '#F7D9A8', '#FBEFD8', 'g_tp')]
    s.append('<rect x="0" y="1200" width="1080" height="400" fill="url(#river)"/>')
    for k in range(5):
        off = (t * 40 + k * 90) % 200
        s.append(f'<path d="M{-200+off:.0f} {1230+k*60} ' + ' '.join('q50 -12 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".6"/>')
    s.append('<path d="M0 1560 Q540 1520 1080 1560 V1920 H0Z" fill="#C9A878"/>')
    s.append(put(380, 1860, 0.75, asura(t, '#D9A877', '#F4F1EA', 'pray', headwear='turban', look=4, seed=3)))
    tt = when('तर्पण')
    if t > tt - 0.4:
        k = clamp((t - tt + 0.4) / 0.4)
        s.append(f'<g transform="translate(560 1300) rotate({-30*k:.0f})"><path d="M-50 -60 L50 -60 L40 40 Q0 60 -40 40Z" fill="#C8743A" stroke="{O}" stroke-width="5"/></g>')
        r = random.Random(3)
        for i in range(24):
            ph = ((t - tt) * 1.4 + i / 24) % 1
            x = 600 + 10 * math.sin(i) + 20 * ph; y = 1290 + 300 * ph
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{6 if i%3 else 4}" fill="{"#BFE8FF" if i%3 else "#2B1B3A"}" opacity="{1-ph*0.5:.2f}"/>')
    over = tag('कोई संतान नहीं', 540, 320, popscale(t, when('कोई संतान')) * (1 - clamp((t - when('तिल')) / 0.3)), 56)
    over += tag('तिल + जल = तर्पण', 540, 320, popscale(t, when('तिल')), 58)
    return frame('tarpan', t, ''.join(s), over)


def boat(x, y, s, t, i):
    g = f'<g transform="translate({x:.0f},{y+6*math.sin(t*2+i):.0f}) scale({s}) rotate({4*math.sin(t*1.5+i):.1f})">'
    g += f'<path d="M-90 0 L90 0 L60 40 L-60 40Z" fill="{["#FFFFFF","#F2C230","#E8302E","#3EC1D3"][i%4]}" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M0 0 L0 -80 L60 -10Z" fill="#FFF6E6" stroke="{O}" stroke-width="4"/>'
    g += diya(-40, 0, 0.6, t, i, glow=True)
    return g + '</g>'


def scene_odisha(t):
    tb = when('बोइत बंदाण')
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_od') if t > tb - 0.3 else sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_od2')]
    if t < tb - 0.3:
        s.append('<rect x="0" y="1180" width="1080" height="740" fill="#B8603A"/>')
        s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
        s.append(food_plate(540, 1420, popscale(t, when('हबिसा')), t))
        k = popscale(t, when('मछली खाने'))
        over = label('ओडिशा: पंचुका', 300, clamp((t - SC['odisha']['start'] - 0.1) / 0.4), 90) + no_icon(540, 600, k, 'fish')
        over += tag('हबिसा', 540, 780, popscale(t, when('हबिसा')), 60)
        return frame('odisha', t, ''.join(s), over)
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="url(#river)"/>')
    s.append(f'<circle cx="540" cy="700" r="110" fill="#FFF4D2"/><circle cx="540" cy="700" r="300" fill="url(#halo)"/>')
    for i in range(7):
        x = (120 + i * 160 + (t - tb) * 30 * (1 + i % 3)) % 1250 - 80
        s.append(boat(x, 1350 + (i % 3) * 140, 0.9, t, i))
    over = label('बोइत बंदाण', 300, clamp((t - tb) / 0.4), 100)
    return frame('odisha', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_en'), '<rect x="0" y="1450" width="1080" height="470" fill="#3A2A5A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)"/>')
    s.append(arrow_bed(560, 1450, t))
    over = label('भीष्म पंचक', 280, clamp((t - a - 0.1) / 0.4), 110) + label('20 से 24 नवंबर', 400, clamp((t - when('20 से 24')) / 0.4), 70, '#FFFFFF')
    td = when('तीसरा दिन')
    for i in range(5):
        k = popscale(t, a + 0.3 + i * 0.15)
        if k > 0:
            on = t > td and i == 2
            over += f'<g transform="translate({300+i*120},560) scale({k*(1.25 if on else 1):.2f})"><circle r="46" fill="{"#FF5DA2" if on else "#FFD54A"}" stroke="{O}" stroke-width="5"/><text y="18" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="50" fill="#2B1055">{20+i}</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'war': scene_war, 'wait': scene_wait, 'teach': scene_teach, 'gift': scene_gift, 'vrat': scene_vrat,
          'flowers': scene_flowers, 'tarpan': scene_tarpan, 'odisha': scene_odisha, 'end': scene_end}
