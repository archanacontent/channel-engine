import json, math, random
from chars import *
from draw import _f

TM = json.load(open('/home/claude/hanuman/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
XDEFS = ('<defs><filter id="sil"><feColorMatrix type="matrix" values="0 0 0 0 0.08  0 0 0 0 0.05  0 0 0 0 0.16  0 0 0 1 0"/></filter>'
         '<linearGradient id="lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FA8C8"/><stop offset="1" stop-color="#2F7598"/></linearGradient></defs>')


def when(scene, word, end=False):
    for c in SC[scene]['caps']:
        if word in c['text'].replace('*', ''):
            return c['end'] if end else c['start']
    raise KeyError(word)


def captions(scene, t):
    cur = None
    for c in SC[scene]['caps']:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start']) if cur else ''


def cam(scene, t, z0=1.0, z1=1.06, cx=540, cy=900):
    a, b = SC[scene]['start'], SC[scene]['end']
    z = z0 + (z1 - z0) * ease((t - a) / (b - a))
    return f'translate({cx} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


def frame(scene, t, world, over=''):
    return svg(XDEFS + f'<g transform="{cam(scene, t)}">{world}</g>{over}{captions(scene, t)}')


def tree(x, y, s, c='#4E8F4A'):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-12" y="-120" width="24" height="130" fill="#7A5232" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="0" cy="-170" r="80" fill="{c}" stroke="{O}" stroke-width="5"/><circle cx="-60" cy="-130" r="50" fill="{c}" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="60" cy="-130" r="50" fill="{c}" stroke="{O}" stroke-width="5"/><circle cx="-20" cy="-190" r="30" fill="#6BAA5E"/></g>')


def lotus(x, y, s):
    p = ''.join(f'<g transform="rotate({a})"><path d="M0 0 Q-14 -24 0 -50 Q14 -24 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/></g>' for a in (-50, -25, 0, 25, 50))
    return f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="4" rx="46" ry="12" fill="#5E9A52" stroke="{O}" stroke-width="3"/>{p}</g>'


def forest_lake(t, warm=0.0):
    s = [sky('#F2B66B' if warm else '#78B4E0', '#F7D9A8' if warm else '#BFE0F0', '#EFF3DC', 'g_fl')]
    s.append(f'<circle cx="820" cy="360" r="{70}" fill="#FFF3C4"/><circle cx="820" cy="360" r="170" fill="url(#halo)"/>')
    for x, y, sc in [(200, 300, 1.0), (640, 240, 0.8)]:
        s.append(cloud(x + 12 * t, y, sc, '#FFFFFF', 0.85))
    s.append('<path d="M0 900 L140 700 L260 820 L420 600 L560 800 L700 680 L860 820 L1080 640 V1000 H0Z" fill="#8FAF8A"/>')
    s.append('<path d="M0 980 Q300 900 540 960 T1080 930 V1100 H0Z" fill="#6E9F5E"/>')
    for x in (60, 180, 900, 1020): s.append(tree(x, 1000, 0.8, '#4E8F4A'))
    s.append('<rect x="0" y="1000" width="1080" height="920" fill="#86B868"/>')
    s.append('<ellipse cx="540" cy="1160" rx="620" ry="150" fill="url(#lake)" stroke="#2B1B3A" stroke-width="5"/>')
    for k in range(6):
        y = 1110 + k * 20
        s.append(f'<path d="M{(k*170+t*20)%800+60:.0f} {y} q25 -5 50 0" fill="none" stroke="#CDEBF5" stroke-width="3" opacity=".7"/>')
    for x, y, sc in [(180, 1170, 0.9), (330, 1215, 0.7), (720, 1190, 0.8), (880, 1130, 0.6), (560, 1240, 0.7)]:
        s.append(lotus(x, y + 3 * math.sin(t * 1.5 + x), sc))
    s.append('<path d="M0 1320 Q300 1290 540 1330 T1080 1310 V1920 H0Z" fill="#7DB06A"/>')
    for x in (40, 1040): s.append(tree(x, 1700, 1.3, '#3F7F45'))
    return ''.join(s)


def mountain_top(t, dusk=False):
    s = [sky('#E58A5A' if dusk else '#78B4E0', '#F2C08A' if dusk else '#BFE0F0', '#F8E7C8' if dusk else '#E8F2E4', 'g_mt')]
    for x, y, sc in [(260, 260, 1.0), (800, 380, 0.8)]: s.append(cloud(x + 10 * t, y, sc, '#FFFFFF', 0.8))
    s.append('<path d="M0 1180 L200 1000 L380 1120 L620 900 L840 1080 L1080 960 V1400 H0Z" fill="#9FB89A"/>')
    s.append('<ellipse cx="760" cy="1300" rx="300" ry="50" fill="url(#lake)" stroke="#2B1B3A" stroke-width="4"/>')
    s.append('<rect x="0" y="1290" width="1080" height="630" fill="#8DB878" opacity="0"/>')
    s.append('<path d="M-60 1920 L-60 1260 Q120 1180 300 1240 Q470 1300 600 1420 Q700 1520 760 1920Z" fill="#8C7A6A" stroke="#2B1B3A" stroke-width="6"/>')
    s.append('<path d="M-60 1300 Q120 1220 300 1280 Q420 1320 520 1400" fill="none" stroke="#A8968A" stroke-width="14"/>')
    s.append('<path d="M760 1920 Q840 1600 1080 1560 V1920Z" fill="#6E5E52" stroke="#2B1B3A" stroke-width="6"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a = SC['hook']['start']
    s = [sky('#1C1438', '#3C2668', '#7A4A6E', 'g_hk'), stars(t, 8, 90, 1100)]
    s.append(f'<circle cx="540" cy="1150" r="420" fill="url(#halo)" opacity=".8"/>')
    s.append('<path d="M0 1700 Q540 1640 1080 1700 V1920 H0Z" fill="#2A1A4F"/>')
    td = when('hook', 'in disguise')
    k = clamp((t - td + 0.4) / 0.6)
    if k < 1:
        s.append(f'<g opacity="{1-k:.2f}">{put(540, 1720, 0.95, hanuman(t, look=0))}</g>')
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">{put(540, 1720, 0.95, ascetic(t, silhouette=True))}</g>')
        s.append(f'<text x="540" y="780" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="150" fill="#FFE7B0" opacity="{0.9*k:.2f}">?</text>')
    s.append(sparkles(t, 4, 18, (40, 1040, 120, 1500), avoid=(300, 780, 800, 1750)))
    lab = label('The first meeting', 230, clamp((t - a - 0.2) / 0.5), 74) + label('A lesser-known chapter of the Ramayana', 310, clamp((t - a - 0.6) / 0.5), 38, '#FFFFFF')
    fi = clamp(t / 0.6)
    return frame('hook', t, ''.join(s), lab + (f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''))


def scene_lake(t):
    a, b = SC['lake']['start'], SC['lake']['end']
    p = (t - a) / (b - a)
    s = [forest_lake(t)]
    x0 = 180 + 300 * p
    s.append(put(x0, 1740, 0.72, prince(t, LAKSH, walk=1, look=4, seed=2)))
    s.append(put(x0 + 230, 1730, 0.74, prince(t + 0.4, RAMA, walk=1, look=4)))
    lab = label('Lake Pampa', 200, clamp((t - when('lake', 'Lake Pampa')) / 0.4), 66)
    return frame('lake', t, ''.join(s), lab)


def scene_sugriva(t):
    s = [mountain_top(t)]
    # tiny brothers by the lake
    s.append(put(700, 1300, 0.16, prince(t, LAKSH, walk=1, seed=2)) + put(760, 1300, 0.16, prince(t, RAMA, walk=1)))
    tf = when('sugriva', 'to kill him')
    scared = t > when('sugriva', 'in fear') - 0.2
    s.append(put(300, 1640, 0.9, sugriva(t, pose='scared' if scared else 'stand', look=6, shake=1.0 if t > tf else 0.3 if scared else 0)))
    ta = when('sugriva', 'armed strangers')
    if t > ta:
        k = clamp((t - ta) / 0.4)
        s.append(f'<circle cx="730" cy="1240" r="{90*k:.0f}" fill="none" stroke="#FFE38A" stroke-width="8" stroke-dasharray="14 10" opacity="{k:.2f}"/>')
    lab = label('Mount Rishyamuka', 200, clamp((t - SC['sugriva']['start'] - 0.2) / 0.4) * (1 - clamp((t - ta) / 0.4)), 60)
    lab += label('Vali?', 200, clamp((t - when('sugriva', 'Vali')) / 0.4), 80, '#FFB0A0')
    return frame('sugriva', t, ''.join(s), lab)


def scene_send(t):
    s = [mountain_top(t)]
    s.append(put(250, 1660, 0.82, sugriva(t, pose='point', look=6)))
    s.append(put(700, 1700, 0.9, hanuman(t, pose='namaste', look=-5, seed=3)))
    tm = when('send', 'wisest minister')
    lab = label('Hanuman', 200, clamp((t - tm) / 0.4), 80)
    return frame('send', t, ''.join(s), lab)


def scene_disguise(t):
    a, b = SC['disguise']['start'], SC['disguise']['end']
    s = [mountain_top(t)]
    tm = when('disguise', 'monkey form'); ts = when('disguise', 'came down')
    g = clamp((t - tm) / max(0.1, ts - tm))
    sw = clamp((t - ts) / 0.35)
    s.append(f'<circle cx="540" cy="1250" r="{200+250*g*(1-sw)+120*sw:.0f}" fill="url(#halo)" opacity="{0.3+0.7*g:.2f}"/>')
    r = random.Random(2)
    for i in range(30):
        ang = r.uniform(0, 6.28) + t * 2; rad = r.uniform(80, 360) * (0.4 + g)
        if g > 0.05: s.append(spark(540 + math.cos(ang) * rad, 1300 + math.sin(ang) * rad * 1.3, r.choice([10, 14, 18]), 0.9 * g * (1 - sw * 0.7)))
    if sw < 1:
        s.append(f'<g opacity="{1-sw:.2f}">{put(540, 1700, 0.9, hanuman(t, look=0))}</g>')
    if sw > 0:
        down = 60 * ease((t - ts - 0.4) / 2.0)
        s.append(f'<g opacity="{sw:.2f}">{put(540, 1700 + down, 0.9, ascetic(t, pose="staff", glow=0.4*(1-ease((t-ts)/2))))}</g>')
    flash = 0.6 * clamp(1 - abs(t - ts) / 0.2)
    return frame('disguise', t, ''.join(s), f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{flash:.2f}"/>' if flash > 0 else '')


def wind(t, cx, cy, k):
    out = ''
    for i in range(5):
        y = cy + i * 70 - 140; ph = (t * 300 + i * 160) % 1400 - 300
        out += f'<path d="M{ph:.0f} {y} q60 -30 120 0 t120 0 q40 -40 0 -60" fill="none" stroke="#E6F6FF" stroke-width="7" stroke-linecap="round" opacity="{0.8*k:.2f}"/>'
    return out


def scene_meet(t):
    s = [forest_lake(t)]
    tb = when('meet', 'bowed'); tt = when('meet', 'the truth'); tw = when('meet', 'wind god')
    bow = clamp(1 - abs(t - tb - 0.6) / 0.6)
    glow = 0.5 * clamp((t - tt) / 0.5)
    s.append(put(230, 1740, 0.8, ascetic(t, pose='namaste', bowing=bow, glow=glow, look=4)))
    talking = t > tt
    s.append(put(610, 1730, 0.74, prince(t, LAKSH, look=-4, seed=2)))
    s.append(put(860, 1720, 0.76, prince(t, RAMA, look=-4)))
    wk = clamp((t - tw) / 0.4)
    over = wind(t, 540, 900, wk) if wk > 0 else ''
    lab = label("Sugriva's minister", 220, clamp((t - when('meet', "minister")) / 0.4), 62) + label('Son of Vayu, the wind god', 300, wk, 44, '#FFFFFF')
    return frame('meet', t, ''.join(s) + over, lab)


def tag(text, x, y, k, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(40).getlength(text) + 60
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="-40" width="{w:.0f}" height="78" rx="20" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="14" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="40" fill="{col}">{text}</text></g>')


def scene_praise(t):
    s = [forest_lake(t, warm=1)]
    tr = when('praise', 'Rig'); ty = when('praise', 'Yajur'); tsv = when('praise', 'Sama Vedas')
    te = when('praise', 'single error'); tc = when('praise', 'clear and pleasing'); tsw = when('praise', 'raised sword'); two = when('praise', 'won over')
    amazed = t < when('praise', 'No one could')
    s.append(put(190, 1740, 0.72, ascetic(t, pose='namaste', look=4, glow=0.2)))
    s.append(put(560, 1730, 0.72, prince(t, LAKSH, look=4, seed=2, mouth='smile')))
    s.append(put(860, 1720, 0.76, prince(t, RAMA, pose='talk' if not amazed else 'stand', look=-4, mouth='wow' if amazed else 'open')))
    over = ''
    over += tag('Rig Veda', 540, 330, popscale(t, tr))
    over += tag('Yajur Veda', 540, 450, popscale(t, ty))
    over += tag('Sama Veda', 540, 570, popscale(t, tsv))
    fade = 1 - clamp((t - te + 0.3) / 0.3)
    if fade < 1:
        over = f'<g opacity="{fade:.2f}">{over}</g>'
        over += tag('No errors', 540, 330, popscale(t, te))
        over += tag('Clear, pleasing voice', 540, 450, popscale(t, tc))
        over += tag('Even an enemy disarmed', 540, 570, popscale(t, tsw))
    return frame('praise', t, ''.join(s), over)


def hills_scroll(t):
    s = [sky('#F2B66B', '#F7D9A8', '#FBEFD8', 'g_hs')]
    s.append(f'<circle cx="820" cy="380" r="80" fill="#FFF3C4"/><circle cx="820" cy="380" r="200" fill="url(#halo)"/>')
    for layer, (col, sp, base, amp) in enumerate([('#C7B89A', 60, 1100, 140), ('#9FB89A', 160, 1350, 120), ('#7DA56E', 420, 1600, 90)]):
        off = -(t * sp) % 600
        d = f'M{off-600:.0f} {base} '
        for i in range(6):
            x = off - 600 + i * 300
            d += f'Q{x+150:.0f} {base-amp if i%2==0 else base-amp*0.4:.0f} {x+300:.0f} {base} '
        d += f'V1920 H{off-600:.0f}Z'
        s.append(f'<path d="{d}" fill="{col}"/>')
        if layer == 2:
            for i in range(4):
                x = (off + i * 330) % 1500 - 200
                s.append(tree(x, base + 60, 0.7, '#3F7F45'))
    for i in range(8):
        y = 500 + i * 110; x = (1200 - (t * 1400 + i * 260) % 1500)
        s.append(f'<line x1="{x:.0f}" y1="{y}" x2="{x+160:.0f}" y2="{y}" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity=".6"/>')
    return ''.join(s)


def scene_carry(t):
    a = SC['carry']['start']
    tr = when('carry', 'true form')
    if t < tr + 0.5:
        s = [forest_lake(t, warm=1)]
        sw = clamp((t - tr) / 0.35)
        s.append(f'<circle cx="300" cy="1300" r="{250+200*sw:.0f}" fill="url(#halo)" opacity="{0.4+0.6*sw:.2f}"/>')
        if sw < 1: s.append(f'<g opacity="{1-sw:.2f}">{put(260, 1740, 0.8, ascetic(t, pose="namaste", glow=0.3))}</g>')
        if sw > 0: s.append(f'<g opacity="{sw:.2f}">{put(260, 1740, 0.8 + 0.3 * sw, hanuman(t, look=4))}</g>')
        s.append(put(610, 1730, 0.74, prince(t, LAKSH, look=-4, seed=2, mouth='wow')))
        s.append(put(860, 1720, 0.76, prince(t, RAMA, look=-4)))
        return frame('carry', t, ''.join(s))
    s = [hills_scroll(t)]
    bob = 30 * math.sin(t * 5)
    han = hanuman(t, pose='carry', look=6, tailsway=2)
    riders = put(-165, -600, 0.4, prince(t, LAKSH, look=5, seed=2, bow=False)) + put(165, -600, 0.4, prince(t, RAMA, look=5, bow=False))
    s.append(f'<g transform="translate(520 {1640+bob:.0f}) rotate(6) scale(1.1)">{riders}{han}</g>')
    lab = label('To Sugriva', 220, clamp((t - when('carry', 'to Sugriva')) / 0.4), 70)
    return frame('carry', t, ''.join(s), lab)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [mountain_top(t, dusk=True)]
    s.append(put(150, 1640, 0.62, sugriva(t, pose='namaste', look=5)))
    s.append(put(360, 1680, 0.66, hanuman(t, pose='namaste', look=5, seed=3)))
    s.append(put(640, 1740, 0.62, prince(t, LAKSH, look=-4, seed=2)))
    s.append(put(860, 1760, 0.64, prince(t, RAMA, look=-4)))
    s.append(sparkles(t, 9, 14, (40, 1040, 120, 900)))
    tv = when('end', 'Valmiki')
    k = clamp((t - tv) / 0.5)
    over = ''
    if k > 0:
        over += f'<rect x="140" y="160" width="800" height="230" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6" opacity="{k:.2f}"/>'
        over += f'<g opacity="{k:.2f}"><text x="540" y="250" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="54" fill="#5A2A10">Valmiki Ramayana</text>'
        over += '<text x="540" y="330" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="40" fill="#7A4A26">Kishkindha Kanda · Chapters 3 and 4</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'lake': scene_lake, 'sugriva': scene_sugriva, 'send': scene_send, 'disguise': scene_disguise,
          'meet': scene_meet, 'praise': scene_praise, 'carry': scene_carry, 'end': scene_end}
