import json, math, random
from chars2 import *
from draw import _f

TM = json.load(open('/home/claude/lakshmi/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
XDEFS = ('<defs><filter id="sil"><feColorMatrix type="matrix" values="0 0 0 0 0.08  0 0 0 0 0.05  0 0 0 0 0.16  0 0 0 1 0"/></filter>'
         '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FA3C7"/><stop offset="1" stroke-color="#1F5F86" stop-color="#1F5F86"/></linearGradient>'
         '<radialGradient id="cursglow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".7"/><stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient></defs>')


def when(scene, word, end=False):
    for c in SC[scene]['caps']:
        if word in c['text'].replace('*', ''):
            return c['end'] if end else c['start']
    print('MISSING',scene,word); return 1e9


def captions(scene, t):
    cur = None
    for c in SC[scene]['caps']:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start']) if cur else ''


def prog(scene, t):
    a, b = SC[scene]['start'], SC[scene]['end']
    return clamp((t - a) / (b - a))


def frame(scene, t, world, over='', z=(1.0, 1.05), c=(540, 1000)):
    zz = z[0] + (z[1] - z[0]) * ease(prog(scene, t))
    return svg(XDEFS + f'<g transform="translate({c[0]} {c[1]}) scale({zz:.4f}) translate({-c[0]} {-c[1]})">{world}</g>{over}{captions(scene, t)}')


def fade_swap(t, t0, a, b, d=0.4):
    k = clamp((t - t0) / d)
    out = ''
    if k < 1: out += f'<g opacity="{1-k:.2f}">{a}</g>'
    if k > 0: out += f'<g opacity="{k:.2f}">{b}</g>'
    return out


def tree(x, y, s, c='#4E8F4A'):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-12" y="-120" width="24" height="130" fill="#7A5232" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="0" cy="-170" r="80" fill="{c}" stroke="{O}" stroke-width="5"/><circle cx="-60" cy="-130" r="50" fill="{c}" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="60" cy="-130" r="50" fill="{c}" stroke="{O}" stroke-width="5"/><circle cx="-20" cy="-190" r="30" fill="#6BAA5E"/></g>')


def lotus(x, y, s):
    p = ''.join(f'<g transform="rotate({a})"><path d="M0 0 Q-14 -24 0 -50 Q14 -24 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/></g>' for a in (-50, -25, 0, 25, 50))
    return f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="46" ry="12" fill="#5E9A52" stroke="{O}" stroke-width="3"/>{p}</g>'



# ---------------- backgrounds ----------------
def day_sky(gid='g_day', warm=False):
    return sky('#F2B66B' if warm else '#78B4E0', '#F7D9A8' if warm else '#BFE0F0', '#F4EAD2', gid)


def puri_temple(x, y, s, flag_t=0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-420" y="-120" width="840" height="140" fill="#C9A27A" stroke="{O}" stroke-width="6"/>'
    for i in range(-400, 420, 60): g += f'<rect x="{i}" y="-150" width="40" height="34" fill="#C9A27A" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-260 -120 Q-260 -360 -170 -420 L170 -420 Q260 -360 260 -120Z" fill="#E8D6B8" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-170 -420 Q-190 -760 0 -980 Q190 -760 170 -420Z" fill="#F1E4CC" stroke="{O}" stroke-width="6"/>'
    for k in range(9):
        yy = -440 - k * 58; w = 168 - k * 15
        g += f'<path d="M{-w} {yy} Q0 {yy-14} {w} {yy}" fill="none" stroke="#B89A72" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="-990" rx="56" ry="20" fill="#E2C49A" stroke="{O}" stroke-width="5"/>'
    g += f'<line x1="0" y1="-1010" x2="0" y2="-1150" stroke="{O}" stroke-width="7"/>'
    g += f'<circle cx="0" cy="-1060" r="34" fill="none" stroke="#3E6E9E" stroke-width="10"/>'
    for a in range(0, 180, 45): g += f'<line x1="{-34*math.cos(math.radians(a)):.0f}" y1="{-1060-34*math.sin(math.radians(a)):.0f}" x2="{34*math.cos(math.radians(a)):.0f}" y2="{-1060+34*math.sin(math.radians(a)):.0f}" stroke="#3E6E9E" stroke-width="6"/>'
    w = 12 * math.sin(flag_t * 3)
    g += f'<path d="M0 -1150 Q60 {-1140+w:.0f} 130 {-1130:.0f} Q70 {-1110-w:.0f} 0 -1100Z" fill="#E8602A" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M-80 20 L-80 -70 Q0 -130 80 -70 L80 20Z" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>'
    for lx in (-150, 150):
        g += f'<path d="M{lx-30} 20 L{lx-30} -40 Q{lx} -110 {lx+30} -40 L{lx+30} 20Z" fill="#D9C2A0" stroke="{O}" stroke-width="5"/><circle cx="{lx}" cy="-70" r="18" fill="#D9C2A0" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def hut(x, y, s, col='#C99A6A'):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-120" y="-150" width="240" height="150" fill="{col}" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-160 -140 L0 -280 L160 -140Z" fill="#B88A3E" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<line x1="{-150+i*30}" y1="-145" x2="{-10+i*4}" y2="-260" stroke="#8E6A2E" stroke-width="3"/>' for i in range(10)) +
            f'<rect x="-34" y="-100" width="68" height="100" fill="#5A3A2A" stroke="{O}" stroke-width="4"/></g>')


def house(x, y, s, col='#E8D2B0'):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-140" y="-220" width="280" height="220" fill="{col}" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-150" y="-240" width="300" height="26" fill="#B8865A" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-36" y="-130" width="72" height="130" fill="#7A4A26" stroke="{O}" stroke-width="4"/><rect x="-110" y="-180" width="44" height="50" fill="#5A3A2A"/><rect x="66" y="-180" width="44" height="50" fill="#5A3A2A"/></g>')


def street(t, warm=False, gid='g_st'):
    s = [day_sky(gid, warm)]
    s.append(puri_temple(540, 1000, 0.45, t))
    for i, x in enumerate((-40, 260, 820, 1120)):
        s.append(house(x, 1180, 1.0, ['#E8D2B0', '#E6C9A8', '#EAD8BC', '#E3CBA6'][i]))
    s.append('<rect x="0" y="1180" width="1080" height="740" fill="#D8BE94"/>')
    s.append('<path d="M300 1920 L480 1180 L600 1180 L780 1920Z" fill="#CBAE82"/>')
    return ''.join(s)


def odia_home(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_oh')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    for x in (100, 980):
        s.append(f'<rect x="{x-40}" y="200" width="80" height="950" fill="#8A3E2A" stroke="{O}" stroke-width="5"/>')
    # jhoti rangoli
    for cx, cy, r in [(540, 1560, 230), (220, 1720, 90), (860, 1720, 90)]:
        for k in range(12):
            a = k * math.pi / 6
            s.append(f'<ellipse cx="{cx+math.cos(a)*r*0.55:.0f}" cy="{cy+math.sin(a)*r*0.3:.0f}" rx="{r*0.22:.0f}" ry="{r*0.1:.0f}" fill="none" stroke="#FFF6E6" stroke-width="6" transform="rotate({math.degrees(a):.0f} {cx+math.cos(a)*r*0.55:.0f} {cy+math.sin(a)*r*0.3:.0f})"/>')
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r*0.2:.0f}" ry="{r*0.1:.0f}" fill="#FFF6E6"/>')
    for i in range(5):
        x = 320 + i * 110; y = 1840 - i * 40
        s.append(f'<g transform="translate({x},{y}) rotate(-20)"><ellipse rx="22" ry="34" fill="none" stroke="#FFF6E6" stroke-width="5"/>' + ''.join(f'<circle cx="{-14+j*7}" cy="-42" r="5" fill="#FFF6E6"/>' for j in range(5)) + '</g>')
    # mana: grain measure with paddy and red cloth
    s.append(f'<ellipse cx="540" cy="1330" rx="170" ry="40" fill="#8A5A2E"/>')
    s.append(f'<path d="M420 1150 L660 1150 L630 1320 L450 1320Z" fill="#C98A3A" stroke="{O}" stroke-width="6"/>')
    s.append(f'<path d="M410 1150 Q540 1020 670 1150Z" fill="#E6BE5A" stroke="{O}" stroke-width="5"/>')
    for i in range(40):
        r = random.Random(i); s.append(f'<ellipse cx="{r.uniform(440,640):.0f}" cy="{r.uniform(1080,1145):.0f}" rx="6" ry="3" fill="#B8862B" transform="rotate({r.uniform(0,180):.0f} 0 0)"/>')
    s.append(f'<path d="M430 1160 Q540 1200 650 1160 L640 1210 Q540 1240 440 1210Z" fill="#C8202E" stroke="{O}" stroke-width="4"/>')
    s.append(diya(330, 1330, 1.0, t, 1) + diya(750, 1330, 1.0, t, 2))
    return ''.join(s)


def chandala_quarter(t):
    s = [day_sky('g_cq', True)]
    s.append('<path d="M0 1050 Q300 980 600 1030 T1080 1000 V1300 H0Z" fill="#9FB89A"/>')
    for x, sc in [(120, 0.9), (420, 0.8), (980, 0.95)]:
        s.append(hut(x, 1220, sc))
    s.append('<rect x="0" y="1220" width="1080" height="700" fill="#C9A878"/>')
    s.append(tree(720, 1230, 0.9))
    return ''.join(s)


def gold_palace(x, y, s, t):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-360" y="-300" width="720" height="300" fill="#F2C14E" stroke="{O}" stroke-width="6"/>'
    for cx in (-300, -180, -60, 60, 180, 300):
        g += f'<rect x="{cx-18}" y="-290" width="36" height="290" fill="#E8735A" stroke="{O}" stroke-width="4"/>'
    g += f'<rect x="-380" y="-330" width="760" height="40" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
    for cx, w, h in [(-240, 120, 160), (0, 200, 280), (240, 120, 160)]:
        g += f'<path d="M{cx-w/2} -330 Q{cx} {-330-h} {cx+w/2} -330Z" fill="#FFE08A" stroke="{O}" stroke-width="5"/>'
        g += f'<line x1="{cx}" y1="{-330-h*0.5}" x2="{cx}" y2="{-330-h*0.5-50}" stroke="{O}" stroke-width="5"/><circle cx="{cx}" cy="{-330-h*0.5-54}" r="9" fill="#C8202E"/>'
    g += f'<path d="M-80 0 L-80 -170 Q0 -240 80 -170 L80 0Z" fill="#8A3E2A" stroke="{O}" stroke-width="5"/>'
    g += f'<circle cx="0" cy="-260" r="{40+6*math.sin(t*2):.0f}" fill="url(#halo)"/>'
    return g + '</g>'


def seashore(t, gid='g_ss', warm=True):
    s = [sky('#F0A060' if warm else '#78B4E0', '#F7D0A0' if warm else '#BFE0F0', '#FBEBD0', gid)]
    s.append('<rect x="0" y="1000" width="1080" height="260" fill="url(#sea)"/>')
    for k in range(5):
        y = 1030 + k * 45; off = (t * 40 + k * 90) % 200
        s.append(f'<path d="M{-200+off:.0f} {y} ' + ' '.join(f'q50 -14 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".7"/>')
    s.append('<path d="M0 1230 Q300 1200 540 1240 T1080 1220 V1920 H0Z" fill="#F1D9A8"/>')
    return ''.join(s)


def kitchen(t):
    s = [sky('#5A4A3A', '#7A6450', '#9A8068', 'g_kt')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#8A6E52"/>')
    s.append('<rect x="0" y="1140" width="1080" height="20" fill="#5A4636"/>')
    for x in (150, 300, 830, 960):
        s.append(f'<path d="M{x-60} 1150 Q{x-70} 1060 {x} 1050 Q{x+70} 1060 {x+60} 1150Z" fill="#B8603A" stroke="{O}" stroke-width="5"/><ellipse cx="{x}" cy="1050" rx="38" ry="10" fill="#3A2A20"/>')
    return ''.join(s)


def cot(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-90" width="400" height="30" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<line x1="{-190+i*25}" y1="-90" x2="{-190+i*25}" y2="-60" stroke="#D9C2A0" stroke-width="3"/>' for i in range(16)) +
            f'<rect x="-196" y="-60" width="16" height="60" fill="#6E4625"/><rect x="180" y="-60" width="16" height="60" fill="#6E4625"/></g>')


def tag(text, x, y, k, size=44, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 64
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    t2 = when('hook', 'Jagannath of Puri')
    s = [sky('#1C1438', '#3C2668', '#7A4A6E', 'g_hk'), stars(t, 8, 100, 1100)]
    s.append('<path d="M0 1700 Q540 1640 1080 1700 V1920 H0Z" fill="#2A1A4F"/>')
    s.append(f'<circle cx="540" cy="1250" r="420" fill="url(#halo)" opacity=".7"/>')
    a = put(540, 1720, 0.95, prince(t, RAMA, look=0))
    b = put(400, 1720, 0.88, deity(t, 'jag', mood='sad', brows='sad')) + put(800, 1720, 0.8, deity(t, 'bal', mood='sad', brows='sad'))
    s.append(fade_swap(t, t2 - 0.2, a, b))
    over = ''
    k1 = popscale(t, when('hook', 'fourteen years')) * (1 - clamp((t - t2 + 0.2) / 0.3))
    if k1 > 0: over += f'<g opacity="{min(1,k1):.2f}">{label("14 years", 330, 1, 120)}{label("as Rama", 430, 1, 52, "#FFFFFF")}</g>'
    k2 = popscale(t, when('hook', 'twelve years'))
    if k2 > 0: over += f'<g opacity="{min(1,k2):.2f}">{label("12 years", 330, 1, 120, "#FFB0A0")}{label("as Jagannath", 430, 1, 52, "#FFFFFF")}</g>'
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return frame('hook', t, ''.join(s), over)


def scene_intro(t):
    s = [odia_home(t)]
    k = clamp((t - SC['intro']['start'] - 0.2) / 0.5)
    over = label('The Lakshmi Purana', 300, k, 92)
    over += label('by Balaram Das, in Odia', 400, clamp((t - when('intro', 'Balaram Das')) / 0.4), 48, '#FFFFFF')
    over += label('Every Thursday of Margashira', 480, clamp((t - when('intro', 'Thursday')) / 0.4), 44, '#FFE7B0')
    return frame('intro', t, ''.join(s), over)


def scene_outing(t):
    td = when('outing', 'old woman')
    if t < td - 0.2:
        s = [day_sky('g_out')]
        s.append(puri_temple(540, 1250, 0.8, t))
        s.append('<rect x="0" y="1250" width="1080" height="670" fill="#D8BE94"/>')
        s.append(put(330, 1760, 0.78, lakshmi(t, pose='namaste', look=4)))
        s.append(put(750, 1770, 0.8, deity(t, 'jag')))
        return frame('outing', t, ''.join(s))
    s = [street(t)]
    p = clamp((t - td) / 4)
    s.append(f'<circle cx="540" cy="1350" r="{300*(1-clamp((t-td)/0.8)):.0f}" fill="url(#halo)"/>')
    s.append(put(260 + 420 * p, 1760, 0.8, lakshmi_old(t, pose='stick', walk=1, look=4)))
    return frame('outing', t, ''.join(s))


def scene_shriya(t):
    s = [chandala_quarter(t)]
    ta = when('shriya', 'appeared'); tl = when('shriya', 'lotus flowers'); ti = when('shriya', 'Immortality')
    for i, x in enumerate((420, 520, 620, 720)):
        k = popscale(t, tl + i * 0.15)
        if k > 0: s.append(f'<g transform="translate({x},{1800+ (i%2)*30}) scale({k:.2f})">' + lotus(0, 0, 1.3) + '</g>')
    s.append(put(250, 1760, 0.82, shriya(t, pose='namaste', look=5, seed=2)))
    if t > ta - 0.3:
        k = clamp((t - ta + 0.3) / 0.6)
        s.append(f'<g opacity="{k:.2f}">{put(820, 1760, 0.85, lakshmi(t, pose="bless", look=-5, glow=0.6))}</g>')
        s.append(sparkles(t, 6, 16, (560, 1060, 700, 1700)))
    over = tag('Except immortality', 540, 330, popscale(t, ti), 52)
    if t > ta + 0.5:
        r = random.Random(4)
        for i in range(10):
            ph = (t * 0.5 + i / 10) % 1
            x = 300 + r.uniform(-120, 120); y = 1100 - 400 * ph
            over += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="#FFD54A" stroke="{O}" stroke-width="3" opacity="{(1-ph)*0.9:.2f}"/>'
    return frame('shriya', t, ''.join(s), over)


def forest(t, gid='g_fr'):
    s = [day_sky(gid)]
    s.append('<path d="M0 1000 L160 820 L320 960 L520 760 L720 940 L900 800 L1080 920 V1250 H0Z" fill="#8FAF8A"/>')
    for x in (80, 260, 860, 1010): s.append(tree(x, 1250, 1.1, '#4E8F4A'))
    s.append('<rect x="0" y="1250" width="1080" height="670" fill="#86B868"/>')
    return ''.join(s)


def scene_balabhadra(t):
    s = [forest(t)]
    ta = when('balabhadra', 'untouchable'); ti = when('balabhadra', 'impure'); tl = when('balabhadra', 'I leave')
    angry = t > ta
    s.append(put(300, 1760, 0.85, deity(t, 'bal', pose='point' if t > ti else 'stand', mood='open' if t > ti else ('angry' if angry else 'smile'), brows='angry' if angry else None)))
    s.append(put(780, 1760, 0.85, deity(t, 'jag', mood='sad' if t > ti else 'smile', brows='sad' if t > ti else None)))
    over = tag('Elder brother', 300, 420, popscale(t, when('balabhadra', 'elder brother')) * (1 - clamp((t - ta) / 0.3)), 44)
    if t > ta:
        # thought bubble: hut
        k = popscale(t, ta)
        over += f'<g transform="translate(560 560) scale({k:.2f})"><ellipse rx="230" ry="170" fill="#FFFFFF" stroke="{O}" stroke-width="5"/>{hut(0, 100, 0.7)}</g>'
        over += f'<circle cx="390" cy="760" r="{22*k:.0f}" fill="#FFF" stroke="{O}" stroke-width="4"/><circle cx="350" cy="820" r="{14*k:.0f}" fill="#FFF" stroke="{O}" stroke-width="4"/>'
        if t > ti: over = f'<g opacity="{1-clamp((t-ti)/0.3):.2f}">{over}</g>'
    if t > tl: over += label('If she stays, I leave.', 360, clamp((t - tl) / 0.3), 66, '#FFB0A0')
    return frame('balabhadra', t, ''.join(s), over)


def temple_gate(t, gid='g_tg'):
    s = [day_sky(gid, True)]
    s.append(puri_temple(540, 1300, 1.25, t))
    s.append('<rect x="0" y="1300" width="1080" height="620" fill="#D8BE94"/>')
    return ''.join(s)


def scene_door(t):
    s = [temple_gate(t)]
    tb = when('door', 'barred')
    tf = when('door', 'fine')
    s.append(put(420, 1780, 0.7, deity(t, 'jag', pose='reach' if tf - 0.2 < t < tb else 'stand', mood='open' if tf - 0.3 < t < tb else ('sad' if t > tb else 'smile'), brows='sad' if t > tb else None)))
    s.append(put(700, 1780, 0.72, deity(t, 'bal', pose='point' if t > tb else 'stand', mood='angry', brows='angry')))
    if t > tb - 0.3:
        k = clamp((t - tb + 0.3) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(150, 1820, 0.62, lakshmi(t, look=5, mouth="sad"))}</g>')
        s.append(f'<line x1="300" y1="1300" x2="300" y2="1840" stroke="#5A3A2A" stroke-width="{14*k:.0f}" stroke-linecap="round"/>')
    over = tag('A fine instead?', 420, 420, popscale(t, tf) * (1 - clamp((t - when('door', 'would not move')) / 0.3)), 48)
    return frame('door', t, ''.join(s), over)


def cow(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="120" ry="65" fill="#FFFFFF" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="-30" cy="-10" r="22" fill="#5A3A2A"/><circle cx="40" cy="20" r="16" fill="#5A3A2A"/>'
            + ''.join(f'<rect x="{lx}" y="40" width="22" height="70" fill="#FFF" stroke="{O}" stroke-width="4"/>' for lx in (-90, -50, 40, 80)) +
            f'<ellipse cx="140" cy="-40" rx="50" ry="40" fill="#FFFFFF" stroke="{O}" stroke-width="5"/><path d="M120 -76 l-14 -30 M160 -76 l14 -30" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="150" cy="-46" r="6" fill="{O}"/><ellipse cx="172" cy="-24" rx="16" ry="12" fill="#F2B8B0"/></g>')


def scene_argue(t):
    s = [temple_gate(t, 'g_ag')]
    tn = when('argue', 'No one listened')
    s.append(put(300, 1780, 0.82, lakshmi(t, pose='curse' if t < tn else 'stand', mouth='open' if t < tn - 0.3 else 'sad', look=5, brows='angry')))
    s.append(put(720, 1780, 0.7, deity(t, 'jag', mood='sad', brows='sad')))
    s.append(put(920, 1790, 0.72, deity(t, 'bal', mood='angry', brows='angry')))
    tc = when('argue', "cowherd")
    k = popscale(t, tc) * (1 - clamp((t - tn) / 0.3))
    over = ''
    if k > 0:
        over += f'<g transform="translate(560 520) scale({k:.2f})"><ellipse rx="250" ry="180" fill="#FFF" stroke="{O}" stroke-width="5"/>{cow(-40, 30, 0.9)}</g>'
    return frame('argue', t, ''.join(s), over)


def scene_curse(t):
    s = [sky('#1A0A22', '#5A1A3A', '#A8402E', 'g_cu'), stars(t, 4, 60, 900)]
    s.append(f'<circle cx="430" cy="1250" r="{460+30*math.sin(t*3):.0f}" fill="url(#cursglow)"/>')
    s.append(puri_temple(820, 1500, 0.55, t))
    s.append('<rect x="0" y="1500" width="1080" height="420" fill="#3A1A2A"/>')
    to = when('curse', 'ornaments'); tc = when('curse', 'curse'); t12 = when('curse', 'twelve years')
    if t > to:
        for i in range(8):
            k = clamp((t - to - i * 0.12) / 0.7)
            x = 340 + (i - 4) * 36; y = 1100 + 640 * (k ** 2)
            s.append(f'<circle cx="{x:.0f}" cy="{min(y,1745):.0f}" r="14" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    s.append(put(400, 1760, 0.9, lakshmi(t, pose='curse' if t > tc else 'stand', mouth='open' if t > tc else 'sad', brows='angry' if t > tc else None, look=4, glow=0.4 if t > tc else 0)))
    s.append(put(820, 1760, 0.55, deity(t, 'jag', mood='sad', brows='sad')) + put(960, 1765, 0.55, deity(t, 'bal', mood='sad', brows='sad')))
    over = label('12 years', 330, clamp((t - t12) / 0.3), 120, '#FFB0A0')
    tn = when('curse', 'no food')
    for i, (txt, w) in enumerate([('No food', 'no food'), ('No water', 'no water'), ('No clothes', 'no clothes')]):
        over += tag(txt, 540, 470 + i * 110, popscale(t, when('curse', w) if w != 'no water' else when('curse', 'no water')), 44)
    tw = when('curse', 'chandala woman')
    if t > tw - 0.3:
        over = f'<g opacity="{1-clamp((t-tw+0.3)/0.3):.2f}">{over}</g>' + tag('Until a chandala woman serves you', 540, 400, popscale(t, tw), 40)
    return frame('curse', t, ''.join(s), over)


def scene_palace(t):
    tv = when('palace', 'eight Vetalas'); tsa = when('palace', 'Saraswati')
    if t < tv - 0.2:
        s = [seashore(t, 'g_pl')]
        k = ease((t - when('palace', 'palace of gold')) / 1.5)
        s.append(f'<g opacity="{k:.2f}">{gold_palace(540, 1290 + 200 * (1 - k), 1.0, t)}</g>')
        s.append(sparkles(t, 7, 24, (100, 1000, 500, 1300)))
        s.append(put(840, 1800, 0.62, lakshmi(t, pose='bless', look=-5)))
        over = label('Vishwakarma', 300, clamp((t - when('palace', 'Vishwakarma')) / 0.4), 76)
        return frame('palace', t, ''.join(s), over)
    if t < tsa - 0.2:
        s = [sky('#0E0B26', '#1E1A4A', '#3A2A6A', 'g_nt'), stars(t, 14, 120, 1100)]
        s.append(puri_temple(540, 1400, 0.85, t))
        s.append('<rect x="0" y="1400" width="1080" height="520" fill="#2A2040"/>')
        s.append(cot(380, 1700, 0.8) + cot(760, 1720, 0.8))
        s.append(f'<g transform="translate(470 1630) rotate(-90) scale(0.3)">{deity(t, "jag")}</g>')
        s.append(f'<g transform="translate(850 1650) rotate(-90) scale(0.3)">{deity(t, "bal")}</g>')
        for i in range(8):
            ph = ((t - tv) * 0.35 + i / 8) % 1
            x = 1180 - ph * 1400; y = 700 + 90 * math.sin(i * 1.7) + 40 * math.sin(t * 3 + i)
            s.append(vetala(t, x, y, 0.75, i))
        s.append(f'<text x="520" y="1470" font-family="Poppins" font-weight="700" font-size="60" fill="#DDE6FF" opacity="{0.5+0.5*math.sin(t*3):.2f}">z z z</text>')
        over = label('8 Vetalas', 300, clamp((t - tv) / 0.4), 80, '#BFF5E2')
        return frame('palace', t, ''.join(s), over)
    s = [street(t, gid='g_ps')]
    s.append(f'<circle cx="540" cy="1250" r="380" fill="url(#halo)"/>')
    s.append(put(540, 1780, 0.9, saraswati(t, prop='veena', look=0, glow=0.5)))
    over = tag('Give them nothing', 540, 360, popscale(t, when('palace', 'Give them nothing')), 56)
    return frame('palace', t, ''.join(s), over)


def scene_wake(t):
    td = when('wake', 'Indradyumna')
    if t < td - 0.2:
        s = [kitchen(t)]
        s.append(cot(300, 1820, 0.9) + cot(780, 1820, 0.9))
        s.append(put(300, 1760, 0.66, deity(t, 'jag', torn=True, mood='sad', brows='sad', pose='belly')))
        s.append(put(780, 1760, 0.66, deity(t, 'bal', torn=True, mood='sad', brows='sad', pose='belly')))
        over = tag('Empty', 540, 420, popscale(t, when('wake', 'empty')), 60)
        return frame('wake', t, ''.join(s), over)
    s = [day_sky('g_dry', True)]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#C9A878"/>')
    s.append('<ellipse cx="540" cy="1450" rx="460" ry="160" fill="#B08A5A" stroke="#7A5A3A" stroke-width="6"/>')
    r = random.Random(3)
    for i in range(22):
        x = r.uniform(140, 940); y = r.uniform(1340, 1560)
        s.append(f'<path d="M{x:.0f} {y:.0f} l{r.uniform(-40,40):.0f} {r.uniform(-20,20):.0f} l{r.uniform(-40,40):.0f} {r.uniform(-20,20):.0f}" stroke="#6E4E30" stroke-width="5" fill="none"/>')
    s.append(put(540, 1830, 0.55, deity(t, 'jag', torn=True, mood='sad', brows='sad')))
    over = label('Indradyumna tank', 330, clamp((t - td) / 0.4), 70)
    return frame('wake', t, ''.join(s), over)


def scene_beg(t):
    tt = when('beg', 'thieves'); tr = when('beg', 'vanished'); tw = when('beg', 'wind'); tm = when('beg', 'mud')
    p = prog('beg', t)
    if t < tr - 0.2:
        s = [street(t, gid='g_bg')]
        x = 200 + 200 * clamp((t - SC['beg']['start']) / (tt - SC['beg']['start']))
        s.append(put(x, 1760, 0.72, deity(t, 'bal', torn=True, mood='sad', brows='sad', walk=1 if t < tt else 0)))
        s.append(put(x + 260, 1770, 0.72, deity(t, 'jag', torn=True, mood='sad', brows='sad', pose='beg' if t > tt - 1.5 else 'stand', walk=1 if t < tt - 1.5 else 0, umbrella=t < tt - 1.5)))
        over = ''
        if t > tt - 0.2:
            k = clamp((t - tt + 0.2) / 0.4)
            s.append(f'<g opacity="{k:.2f}">{put(900, 1700, 0.6, maid(t, 1, pose="curse", brows="angry", mouth="open"))}</g>')
            over += tag('Thieves!', 760, 520, popscale(t, tt), 64, '#FFB0A0')
        return frame('beg', t, ''.join(s), over)
    if t < tm - 0.2:
        s = [street(t, gid='g_bg2')]
        s.append(put(300, 1770, 0.72, deity(t, 'jag', torn=True, mood='sad', brows='sad', pose='beg')))
        s.append(put(760, 1760, 0.7, woman(t, '#E6B88E', '#E8913A', '#C8202E', pose='serve', prop='plate' if t < tr + 0.6 else None, look=-5)))
        over = ''
        if tr < t < tr + 0.9:
            k = clamp((t - tr) / 0.6)
            over += ''.join(spark(640 + 60 * math.cos(i) * k * 2, 1440 + 60 * math.sin(i) * k * 2, 16, 1 - k) for i in range(8))
        if t > tw:
            k = clamp((t - tw) / 2.0)
            over += ''.join(f'<path d="M{-200+1400*((t-tw)*0.5+i*0.13)%1400:.0f} {700+i*70} q60 -30 120 0 t120 0" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity=".8"/>' for i in range(6))
            r = random.Random(1)
            for i in range(30):
                x = 380 + r.uniform(-40, 40) + 900 * k * r.uniform(0.6, 1.2); y = 1420 - 300 * k * r.uniform(0, 1) + r.uniform(-20, 20)
                over += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="8" ry="5" fill="#FFF8E6" stroke="{O}" stroke-width="2" opacity="{1-k*0.6:.2f}"/>'
        return frame('beg', t, ''.join(s), over)
    s = [day_sky('g_mud', True)]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#86B868"/>')
    s.append('<ellipse cx="540" cy="1500" rx="480" ry="170" fill="#6E5236" stroke="#4A3626" stroke-width="6"/>')
    for i in range(10):
        x = 160 + i * 80; s.append(f'<circle cx="{x}" cy="{1480+20*math.sin(i):.0f}" r="{10+8*abs(math.sin(t*2+i)):.0f}" fill="#5A4028"/>')
    s.append(put(380, 1600, 0.6, deity(t, 'jag', torn=True, mood='sad', brows='sad', pose='reach')))
    s.append(put(720, 1610, 0.6, deity(t, 'bal', torn=True, mood='sad', brows='sad')))
    over = tag('Mud', 540, 420, popscale(t, tm), 64)
    return frame('beg', t, ''.join(s), over)


def scene_gate(t):
    s = [seashore(t, 'g_gt')]
    s.append(gold_palace(540, 1300, 1.0, t))
    tm = when('gate', 'maids')
    s.append(put(280, 1800, 0.66, deity(t, 'bal', torn=True, pose='namaste', mood='open' if t < tm else 'sad', brows='sad')))
    s.append(put(520, 1810, 0.66, deity(t, 'jag', torn=True, pose='namaste', mood='open' if t < tm else 'sad', brows='sad')))
    if t > tm - 0.3:
        k = clamp((t - tm + 0.3) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(820, 1790, 0.62, maid(t, 0, pose="give", look=-5, mouth="open"))}</g>')
    over = tag('Vedic chant', 400, 420, popscale(t, when('gate', 'Vedas')) * (1 - clamp((t - tm) / 0.3)), 48)
    return frame('gate', t, ''.join(s), over)


def hearth(x, y, t, lit=False, broken=False, smoke=0.0):
    g = f'<g transform="translate({x},{y})">'
    g += f'<path d="M-130 0 L-110 -70 L110 -70 L130 0Z" fill="#8A5A3A" stroke="{O}" stroke-width="5"/>'
    for i in range(5): g += f'<rect x="{-80+i*34}" y="-20" width="70" height="14" rx="6" fill="#7A4A26" stroke="{O}" stroke-width="3" transform="rotate({-10+i*5} {-45+i*34} -13)"/>'
    if not broken:
        g += f'<path d="M-90 -70 Q-110 -200 0 -210 Q110 -200 90 -70Z" fill="#C8643A" stroke="{O}" stroke-width="5"/><ellipse cx="0" cy="-206" rx="54" ry="12" fill="#5A2A1A"/>'
    else:
        for i in range(7):
            r = random.Random(i)
            g += f'<polygon points="{r.uniform(-160,160):.0f},{-20+r.uniform(-30,10):.0f} {r.uniform(-160,160):.0f},{-60+r.uniform(-30,10):.0f} {r.uniform(-160,160):.0f},{-10:.0f}" fill="#C8643A" stroke="{O}" stroke-width="3"/>'
    if smoke > 0:
        for i in range(4):
            ph = (t * 0.6 + i / 4) % 1
            g += f'<circle cx="{-20+30*math.sin(ph*6+i):.0f}" cy="{-90-ph*300:.0f}" r="{20+30*ph:.0f}" fill="#BBB" opacity="{(1-ph)*0.5*smoke:.2f}"/>'
    return g + '</g>'


def scene_pots(t):
    s = [seashore(t, 'g_pt')]
    s.append(gold_palace(540, 1260, 0.7, t))
    ta = when('pots', 'not to light'); tsm = when('pots', 'smashed the pots')
    s.append(hearth(540, 1800, t, broken=t > tsm + 0.2, smoke=1.0 if when('pots', 'never caught') - 0.5 < t < tsm else 0.0))
    s.append(put(260, 1770, 0.68, deity(t, 'bal', torn=True, pose='smash' if t > tsm - 0.3 else 'stand', mood='open' if t > tsm - 0.3 else 'sad', brows='angry' if t > when('pots', 'never caught') else 'sad')))
    s.append(put(840, 1770, 0.68, deity(t, 'jag', torn=True, mood='sad', brows='sad', pose='belly')))
    over = label('Agni', 300, clamp((t - ta + 0.8) / 0.4) * (1 - clamp((t - tsm + 1) / 0.3)), 90, '#FFB07A')
    return frame('pots', t, ''.join(s), over)


def scene_feast(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_fs')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    for x in (100, 980): s.append(f'<rect x="{x-40}" y="200" width="80" height="950" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    tk = when('feast', 'knew that taste')
    eat = t > when('feast', 'same feast') + 0.5
    s.append(f'<rect x="200" y="1560" width="680" height="40" rx="10" fill="#7A4A26" stroke="{O}" stroke-width="5"/>')
    for x in (330, 600): s.append(f'<ellipse cx="{x}" cy="1550" rx="110" ry="24" fill="#3E8E5A" stroke="{O}" stroke-width="4"/><ellipse cx="{x}" cy="1536" rx="50" ry="22" fill="#FFF8E6"/><circle cx="{x+50}" cy="1534" r="16" fill="#E8913A"/>')
    s.append(put(330, 1780, 0.66, deity(t, 'bal', torn=True, pose='eat' if eat else 'namaste', mood='open' if eat else 'smile', seed=1)))
    s.append(put(600, 1780, 0.66, deity(t, 'jag', torn=True, pose='eat' if eat else 'namaste', mood='open' if eat else 'smile', seed=2)))
    s.append(put(900, 1780, 0.7, lakshmi(t, pose='serve', prop='plate', look=-5)))
    over = tag('That taste!', 460, 420, popscale(t, tk), 60)
    return frame('feast', t, ''.join(s), over)


def scene_reunion(t):
    ti = when('reunion', 'Inside')
    if t < ti - 0.2:
        s = [seashore(t, 'g_ru')]
        s.append(gold_palace(540, 1300, 1.0, t))
        s.append(put(300, 1790, 0.7, deity(t, 'bal', torn=True, pose='point', mood='open', seed=2)))
        s.append(put(640, 1800, 0.7, deity(t, 'jag', torn=True, mood='smile')))
        over = tag('The fault was mine', 540, 420, popscale(t, when('reunion', 'the fault')), 50)
        return frame('reunion', t, ''.join(s), over)
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_ru2')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    s.append(f'<circle cx="540" cy="1250" r="420" fill="url(#halo)"/>')
    s.append(put(360, 1780, 0.82, deity(t, 'jag', torn=True, pose='reach', mood='smile')))
    s.append(put(740, 1780, 0.84, lakshmi(t, pose='stand', look=-5)))
    s.append(sparkles(t, 2, 16, (60, 1020, 300, 1100)))
    return frame('reunion', t, ''.join(s))


def brahmin(t, **kw):
    return woman(t, '#E6B88E', '#F4F1EA', '#C8A060', **kw)


def scene_condition(t):
    tb = when('condition', 'Brahmins'); ta = when('condition', 'Jagannath agreed')
    if t < tb - 0.2:
        s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_cd')]
        s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
        s.append(put(360, 1780, 0.82, deity(t, 'jag', torn=True, mood='smile')))
        s.append(put(740, 1780, 0.84, lakshmi(t, pose='bless', look=-5, mouth='open')))
        over = tag('One condition', 540, 400, popscale(t, when('condition', 'one condition')), 60)
        return frame('condition', t, ''.join(s), over)
    if t < ta - 0.2:
        s = [street(t, True, 'g_cd2')]
        s.append(f'<rect x="300" y="1620" width="480" height="30" rx="10" fill="#7A4A26" stroke="{O}" stroke-width="4"/>')
        s.append(f'<ellipse cx="540" cy="1610" rx="120" ry="26" fill="#3E8E5A" stroke="{O}" stroke-width="4"/><ellipse cx="540" cy="1596" rx="56" ry="22" fill="#FFF8E6"/>')
        s.append(put(300, 1780, 0.72, prince(t, '#E6B88E', pose='talk', bow=False, look=4)))
        s.append(put(780, 1780, 0.72, shriya(t, pose='give', look=-5)))
        over = tag("From each other's hands", 540, 400, popscale(t, when('condition', "each other's hands")), 48)
        return frame('condition', t, ''.join(s), over)
    s = [temple_gate(t, 'g_cd3')]
    p = clamp((t - ta) / 4)
    s.append(put(260 + 250 * p, 1790, 0.66, deity(t, 'jag', walk=1)))
    s.append(put(470 + 250 * p, 1790, 0.66, lakshmi(t, walk=1, look=-4)))
    s.append(put(120 + 250 * p, 1800, 0.62, deity(t, 'bal', walk=1)))
    s.append(sparkles(t, 9, 16, (60, 1020, 200, 1100)))
    return frame('condition', t, ''.join(s))


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [odia_home(t + 5)]
    s.append(put(860, 1780, 0.6, lakshmi(t, pose='bless', look=-5, glow=0.4)))
    over = label('Manabasa Gurubar', 300, clamp((t - when('end', 'Manabasa')) / 0.4), 90)
    over += label('Begins 26 November 2026', 400, clamp((t - when('end', '26 November')) / 0.4), 50, '#FFFFFF')
    tk = when('end', 'Lakshmi Purana')
    k = clamp((t - tk) / 0.5)
    if k > 0:
        over = f'<g opacity="{1-k:.2f}">{over}</g>'
        over += f'<rect x="140" y="180" width="800" height="230" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6" opacity="{k:.2f}"/>'
        over += f'<g opacity="{k:.2f}"><text x="540" y="275" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="58" fill="#5A2A10">The Lakshmi Purana</text>'
        over += '<text x="540" y="350" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="34" fill="#7A4A26">Balaram Das · Odia, 15th to 16th century</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'outing': scene_outing, 'shriya': scene_shriya, 'balabhadra': scene_balabhadra,
          'door': scene_door, 'argue': scene_argue, 'curse': scene_curse, 'palace': scene_palace, 'wake': scene_wake, 'beg': scene_beg,
          'gate': scene_gate, 'pots': scene_pots, 'feast': scene_feast, 'reunion': scene_reunion, 'condition': scene_condition, 'end': scene_end}
