import sys, math, random
sys.path.insert(0, '/home/claude')
from common_v import *

S = Story('/home/claude/manabasa/timing.json')
SC, when, TM = S.SC, S.when, S.TM
WHITE = '#FFF6E6'


def room(t, gid='g_rm'):
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', gid)]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    for x in (90, 990):
        s.append(f'<rect x="{x-40}" y="200" width="80" height="950" fill="#8A3E2A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M380 1150 L380 640 Q540 520 700 640 L700 1150Z" fill="#5A3A2A" stroke="{O}" stroke-width="6"/>')
    s.append(f'<path d="M400 1150 L400 660 Q540 560 680 660 L680 1150Z" fill="#E8B060" opacity=".35"/>')
    for i in range(11):
        s.append(f'<path d="M{60+i*96} 120 q48 50 96 0" fill="none" stroke="#2E8B57" stroke-width="10"/><circle cx="{108+i*96}" cy="150" r="14" fill="#F2A33A" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)


def foot(x, y, s, o=1.0, flip=1):
    return (f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s*flip:.2f} {s:.2f})">'
            f'<ellipse cx="0" cy="0" rx="20" ry="34" fill="{WHITE}"/>' + ''.join(f'<circle cx="{-14+j*7}" cy="-44" r="5" fill="{WHITE}"/>' for j in range(5)) + '</g>')


FEET = [(540 + 60 * ((-1) ** i), 1880 - i * 70, 1.25 - i * 0.07) for i in range(9)]


def footprints(t, t0, dt=0.35):
    out = ''
    for i, (x, y, s) in enumerate(FEET):
        k = clamp((t - t0 - i * dt) / 0.3)
        if k > 0: out += foot(x, y, s, k, 1 if i % 2 else -1)
    return out


def lotus_jhoti(cx, cy, r, k):
    """rice-paste lotus drawn progressively"""
    if k <= 0: return ''
    out = ''
    n = 8
    for i in range(n):
        u = clamp(k * n - i)
        if u <= 0: break
        a = i / n * 360
        L = 1500
        out += (f'<g transform="translate({cx},{cy}) rotate({a}) scale(1 0.6)"><path d="M0 0 Q-{r*0.35:.0f} -{r*0.6:.0f} 0 -{r:.0f} Q{r*0.35:.0f} -{r*0.6:.0f} 0 0" fill="none" stroke="{WHITE}" stroke-width="10" '
                f'stroke-dasharray="{L}" stroke-dashoffset="{L*(1-u):.0f}" stroke-linecap="round"/></g>')
    out += f'<ellipse cx="{cx}" cy="{cy}" rx="{r*0.18*k:.0f}" ry="{r*0.08*k:.0f}" fill="{WHITE}"/>'
    return out


def khatuli(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-40" width="400" height="40" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
            f'<rect x="-180" y="0" width="30" height="60" fill="#6E4625"/><rect x="150" y="0" width="30" height="60" fill="#6E4625"/></g>')


def mana(x, y, s, fill, t, decorated=True):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-120 0 L120 0 L100 -200 L-100 -200Z" fill="#C98A3A" stroke="{O}" stroke-width="6"/>'
    for k in range(5): g += f'<line x1="{-108+k*2}" y1="{-30-k*36}" x2="{108-k*2}" y2="{-30-k*36}" stroke="#A86E2A" stroke-width="4"/>'
    for k in range(8): g += f'<line x1="{-100+k*28}" y1="0" x2="{-90+k*26}" y2="-200" stroke="#A86E2A" stroke-width="3"/>'
    if fill > 0:
        h = 90 * fill
        g += f'<path d="M-104 -196 Q0 {-196-h:.0f} 104 -196Z" fill="#E6BE5A" stroke="{O}" stroke-width="4"/>'
        r = random.Random(1)
        for i in range(int(30 * fill)):
            g += f'<ellipse cx="{r.uniform(-80,80):.0f}" cy="{-200-r.uniform(0,h*0.8):.0f}" rx="6" ry="3" fill="#B8862B" transform="rotate({r.uniform(0,180):.0f})"/>'
    if decorated:
        g += f'<path d="M-110 -150 Q0 -110 110 -150 L106 -110 Q0 -70 -106 -110Z" fill="#C8202E" stroke="{O}" stroke-width="4"/>'
        g += f'<circle cx="0" cy="-60" r="16" fill="#F2A33A" stroke="{O}" stroke-width="3"/>'
    return g + '</g>'


def falling_grain(x, y, t, t0, dur=2.0):
    if not (t0 < t < t0 + dur): return ''
    r = random.Random(4); out = ''
    for i in range(24):
        ph = ((t - t0) * 1.3 + i / 24) % 1
        out += f'<ellipse cx="{x+r.uniform(-30,30):.0f}" cy="{y-300+300*ph:.0f}" rx="6" ry="3" fill="#E6BE5A"/>'
    return out


def broom(x, y, ang):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f})"><line x1="0" y1="-160" x2="0" y2="0" stroke="#8A5A2E" stroke-width="10"/>'
            f'<path d="M-40 0 L40 0 L30 90 L-30 90Z" fill="#D9B66A" stroke="{O}" stroke-width="4"/></g>')


def pitha(x, y, kind, k):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><ellipse rx="110" ry="30" fill="#D9DEE6" stroke="{O}" stroke-width="5"/>'
    if kind == 0:
        g += ''.join(f'<path d="M{-60+i*40} -10 q20 -50 40 0z" fill="#FFF8E6" stroke="{O}" stroke-width="3"/>' for i in range(3))
    elif kind == 1:
        g += f'<ellipse cx="0" cy="-10" rx="80" ry="20" fill="#F4E2B0" stroke="{O}" stroke-width="3"/>' + ''.join(f'<circle cx="{-50+i*25}" cy="{-10+(i%2)*6}" r="3" fill="#C8A060"/>' for i in range(5))
    elif kind == 2:
        g += ''.join(f'<circle cx="{-50+i*50}" cy="-18" r="22" fill="#C8743A" stroke="{O}" stroke-width="3"/>' for i in range(3))
    else:
        g += f'<path d="M-70 -10 Q0 -60 70 -10Z" fill="#FFF8E6" stroke="{O}" stroke-width="3"/>' + ''.join(f'<circle cx="{-30+i*20}" cy="-24" r="4" fill="#8E4AA6"/>' for i in range(4))
    return g + '</g>'


def palm_book(x, y, s, t):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for i in range(5):
        off = 6 * i + (8 * math.sin(t * 3) if i == 4 else 0)
        g += f'<rect x="-200" y="{-20-off:.0f}" width="400" height="34" rx="14" fill="#E8D2A0" stroke="{O}" stroke-width="3"/>'
    g += ''.join(f'<line x1="-170" y1="{-36-24+j*8}" x2="170" y2="{-36-24+j*8}" stroke="#8A5A2E" stroke-width="2"/>' for j in range(2))
    g += f'<line x1="-150" y1="-70" x2="-150" y2="30" stroke="#C8202E" stroke-width="5"/>'
    return g + '</g>'


def lakshmi_walk(t, x, y, s, o):
    return f'<g opacity="{o:.2f}">' + f'<circle cx="{x}" cy="{y-430*s:.0f}" r="{420*s:.0f}" fill="url(#halo)"/>' + put(x, y, s, lakshmi(t, walk=1, pose='bless', look=0)) + '</g>'


def scene_hook(t):
    s = [room(t)]
    s.append(footprints(t, 0.6, 0.45))
    k = clamp((t - when('माँ लक्ष्मी', 'hook')) / 0.8)
    if k > 0: s.append(lakshmi_walk(t, 540, 1120, 0.5, k * 0.9))
    over = tag('लक्ष्मी पाद', 540, 320, popscale(t, when('पैरों के निशान')), 60)
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    s = [room(t, 'g_in'), footprints(t, -10)]
    s.append(mana(540, 1450, 1.2, 1.0, t))
    for i, x in enumerate((300, 780)): s.append(diya(x, 1460, 1.2, t, i))
    over = label('माणबसा गुरुवार', 300, clamp((t - when('माणबसा गुरुवार', 'intro')) / 0.4), 106)
    tp = when('पहला गुरुवार')
    if t > tp:
        over += f'<g transform="translate(540 470) scale({popscale(t,tp):.2f})"><rect x="-250" y="-70" width="500" height="130" rx="30" fill="#FFD54A" stroke="{O}" stroke-width="5"/><text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="60" fill="#2B1055">पहला गुरुवार</text></g>'
    return S.frame('intro', t, ''.join(s), over)


def scene_clean(t):
    s = [sky('#140D33', '#3D2370', '#6B3A8C', 'g_cl'), stars(t, 3, 70, 700), '<circle cx="860" cy="300" r="60" fill="#FFF4D2"/>']
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    a = SC['clean']['start']
    sweep = math.sin((t - a) * 4)
    x = 300 + 300 * ((t - a) / 6 % 1)
    s.append(put(x, 1820, 0.7, woman(t, '#C98F62', '#2E8B57', '#E2A93B', pose='give', look=5)))
    s.append(broom(x + 150, 1600, 25 * sweep))
    r = random.Random(2)
    for i in range(10):
        ph = ((t - a) * 1.5 + i / 10) % 1
        s.append(f'<circle cx="{x+200+80*ph+r.uniform(-20,20):.0f}" cy="{1700-60*ph:.0f}" r="{8*(1-ph)+2:.0f}" fill="#E8C68A" opacity="{1-ph:.2f}"/>')
    tk = when('साफ़ घर')
    if t > tk:
        s.append(sparkles(t, 9, 20, (60, 1020, 900, 1800)))
    over = tag('बुधवार की रात', 540, 320, popscale(t, a + 0.1), 58) + tag('साफ़ घर = लक्ष्मी', 540, 450, popscale(t, tk), 54)
    return S.frame('clean', t, ''.join(s), over)


def scene_jhoti(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_jh'), '<rect x="0" y="1050" width="1080" height="870" fill="#B8603A"/>']
    tj = when('झोटी चिता')
    s.append(lotus_jhoti(540, 1450, 520, clamp((t - when('कच्चे चावल')) / 3.5)))
    tp = when('लक्ष्मी पाद')
    for i in range(4):
        k = clamp((t - tp - i * 0.3) / 0.3)
        if k > 0: s.append(foot(380 + i * 110, 1860 - (i % 2) * 30, 1.3, k, 1 if i % 2 else -1))
    k = clamp((t - SC['jhoti']['start']) / 3.5)
    hx = 540 + 400 * math.cos(k * 6.283 + math.pi); hy = 1450 + 240 * math.sin(k * 6.283 + math.pi)
    s.append(f'<g transform="translate({hx:.0f},{hy-40:.0f}) rotate(-20)"><circle r="26" fill="#C98F62" stroke="{O}" stroke-width="4"/><line x1="0" y1="10" x2="0" y2="60" stroke="#8A5A2E" stroke-width="6"/><circle cx="0" cy="66" r="9" fill="{WHITE}"/></g>')
    over = label('झोटी चिता', 300, clamp((t - tj) / 0.4), 106) + tag('कमल', 360, 460, popscale(t, when('कमल', 'jhoti')), 52) + tag('लक्ष्मी पाद', 720, 460, popscale(t, tp), 52)
    return S.frame('jhoti', t, ''.join(s), over)


def scene_mana(t):
    s = [room(t, 'g_mn'), footprints(t, -10)]
    tm = when('माण', 'mana'); tk = when('खटुली'); tf = when('नए धान'); tr = when('माँ लक्ष्मी का रूप')
    s.append(khatuli(540, 1600, 1.4))
    if t > tk:
        k = clamp((t - tk) / 0.8)
        s.append(f'<ellipse cx="540" cy="1544" rx="{260*k:.0f}" ry="16" fill="#E6BE5A"/>')
    fill = clamp((t - tf) / 2.0)
    s.append(mana(540, 1540, 1.3, fill, t, decorated=t > tr - 0.3))
    s.append(falling_grain(540, 1270, t, tf, 2.0))
    if t > tr:
        k = clamp((t - tr) / 0.6)
        s.append(f'<circle cx="540" cy="1300" r="{360*k:.0f}" fill="url(#halo)"/>')
        s.append(f'<g opacity="{0.55*k:.2f}">{put(540, 1150, 0.42, lakshmi(t, pose="bless"))}</g>')
    th = when('नई फ़सल')
    over = label('माण', 300, clamp((t - tm) / 0.4) * (1 - clamp((t - tk) / 0.3)), 120) + tag('बाँस का पात्र', 540, 440, popscale(t, when('बाँस')) * (1 - clamp((t - tk) / 0.3)), 54)
    over += tag('खटुली', 540, 320, popscale(t, tk) * (1 - clamp((t - tr) / 0.3)), 56) + label('माँ लक्ष्मी का रूप', 320, clamp((t - tr) / 0.4) * (1 - clamp((t - th) / 0.3)), 82)
    over += label('नई फ़सल का धन्यवाद', 320, clamp((t - th) / 0.4), 76)
    return S.frame('mana', t, ''.join(s), over)


ITEMS = [('मंडा पीठा', 0), ('चकुली', 1), ('काकरा पीठा', 2), ('चावल की खीर', 3)]


def scene_bhog(t):
    s = [room(t, 'g_bh'), footprints(t, -10)]
    s.append(mana(540, 1400, 0.9, 1.0, t))
    for i, (name, kind) in enumerate(ITEMS):
        x = 210 + (i % 2) * 660; y = 1560 + (i // 2) * 220
        s.append(pitha(x, y, kind, popscale(t, when(name, 'bhog'))))
    over = label('भोग', 300, clamp((t - SC['bhog']['start']) / 0.4), 110)
    for i, (name, kind) in enumerate(ITEMS):
        x = 210 + (i % 2) * 660; y = 1440 + (i // 2) * 220
        over += tag(name, x, y, popscale(t, when(name, 'bhog')), 38)
    return S.frame('bhog', t, ''.join(s), over)


def scene_purana(t):
    s = [room(t, 'g_pu'), footprints(t, -10)]
    s.append(mana(820, 1520, 0.8, 1.0, t))
    s.append(put(330, 1850, 0.78, woman(t, '#C98F62', '#E8302E', '#E2A93B', pose='give', mouth='open', look=4)))
    s.append(palm_book(460, 1450, 0.9, t))
    tb = when('ऊँच नीच')
    over = label('लक्ष्मी पुराण', 300, clamp((t - SC['purana']['start'] - 0.1) / 0.4), 100)
    if t > tb - 0.2:
        k = clamp((t - tb + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(780, 1180, 0.4, lakshmi(t, pose="bless", glow=0.5))}</g>')
        over += tag('ऊँच नीच का भेद टूटा', 540, 440, popscale(t, tb), 54)
    return S.frame('purana', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    s = [room(t, 'g_en'), footprints(t, a - 0.5, 0.25)]
    s.append(lakshmi_walk(t, 540, 1180, 0.5, clamp((t - a - 1.5) / 0.8)))
    for i, x in enumerate((180, 900)): s.append(diya(x, 1700, 1.3, t, i))
    over = ''
    for i, (d, m) in enumerate((('26', 'नवं'), ('3', 'दिसं'), ('10', 'दिसं'), ('17', 'दिसं'))):
        k = popscale(t, when('26 नवंबर') + i * 0.25)
        if k > 0:
            hl = i == 0
            over += (f'<g transform="translate({210+i*220},460) scale({k*(1.15 if hl else 1):.2f})"><rect x="-90" y="-90" width="180" height="180" rx="30" fill="{"#FF5DA2" if hl else "#FFD54A"}" stroke="{O}" stroke-width="5"/>'
                     f'<text y="10" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="80" fill="#2B1055">{d}</text><text y="64" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="34" fill="#2B1055">{m}</text></g>')
    over += label('माणबसा गुरुवार', 280, 1, 100)
    if t > when('हार्दिक', 'end'):
        over += label('की हार्दिक शुभकामनाएँ', 680, clamp((t - when('हार्दिक', 'end')) / 0.4), 66, '#FFFFFF')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'clean': scene_clean, 'jhoti': scene_jhoti, 'mana': scene_mana, 'bhog': scene_bhog, 'purana': scene_purana, 'end': scene_end}
