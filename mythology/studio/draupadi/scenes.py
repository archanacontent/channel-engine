import json, math, random, sys, os
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT, asura

TM = json.load(open('/home/claude/draupadi/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
XDEFS = ('<defs><radialGradient id="blueaura"><stop offset="0" stop-color="#7FB8FF" stop-opacity=".6"/><stop offset="1" stop-color="#7FB8FF" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="cursglow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".6"/><stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient></defs>')
DR = dict(skin='#C98F62', saree='#B0174A', border='#E2A93B')
SAREE_COLS = ['#B0174A', '#E8913A', '#2E8B57', '#3E6FB5', '#8E4AA6', '#E2A93B', '#D9363E', '#1F9E9A']


def when(scene, word, end=False):
    for c in SC[scene]['caps']:
        if word in c['text'].replace('*', ''):
            return c['end'] if end else c['start']
    print('MISSING', scene, word); return 1e9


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


def tag(text, x, y, k, size=48, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 64
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def draupadi(t, **kw): return woman(t, DR['skin'], DR['saree'], DR['border'], crown=True, **kw)


def krishna(t, **kw):
    g = deity(t, 'vis', **kw)
    g += (f'<g transform="translate(26 -880) rotate(14)"><path d="M0 0 Q-26 -70 0 -150 Q26 -70 0 0Z" fill="#2E8B57" stroke="{O}" stroke-width="4"/>'
          f'<ellipse cx="0" cy="-104" rx="14" ry="20" fill="#1F5FA8" stroke="{O}" stroke-width="3"/><circle cx="0" cy="-104" r="7" fill="#FFD54A"/></g>')
    return g


def man(t, skin='#D9A877', dhoti='#E2A93B', pose='stand', beard=False, headwear='crown', expr='calm', seed=0, look=0):
    return asura(t, skin, dhoti, pose, beard=beard, headwear=headwear, expr=expr, seed=seed, look=look)


def court_bg(t, gid, mood='night'):
    cols = {'night': ('#140D33', '#3D2370', '#6B3A8C'), 'red': ('#2A0A1C', '#6E1A2A', '#A8402E'), 'gold': ('#3A1A10', '#8A4A1E', '#E0A050')}[mood]
    s = [sky(*cols, gid)]
    s.append('<rect x="0" y="1180" width="1080" height="740" fill="#4A2E3A"/>')
    for i in range(6): s.append(f'<rect x="0" y="{1180+i*60}" width="1080" height="4" fill="#000" opacity=".15"/>')
    for x in (90, 990):
        s.append(f'<rect x="{x-45}" y="240" width="90" height="940" fill="#C9A27A" stroke="{O}" stroke-width="5"/><rect x="{x-65}" y="220" width="130" height="40" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    s.append('<path d="M45 240 Q540 60 1035 240" fill="none" stroke="#E2A93B" stroke-width="18"/>')
    for i in range(7):
        x = 160 + i * 127
        s.append(f'<path d="M{x-40} 300 Q{x} 360 {x+40} 300" fill="none" stroke="#E2A93B" stroke-width="5" opacity=".7"/>')
    return ''.join(s)


def chakra(x, y, r, t):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({t*500%360:.0f})"><circle r="{r*1.8:.0f}" fill="url(#halo)"/><circle r="{r}" fill="#FFE08A" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<path d="M0 {-r} L{r*0.2:.0f} {-r*1.38:.0f} L{-r*0.2:.0f} {-r*1.38:.0f}Z" fill="#FFE08A" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in range(0, 360, 30))
            + f'<circle r="{r*0.35:.0f}" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>')


def ribbon(x0, y0, x1, y1, t, n=8, w=26, amp=40, cols=SAREE_COLS, o=1.0):
    out = ''
    for i in range(n):
        c = cols[i % len(cols)]
        ph = t * 6 + i * 0.7
        pts = []
        for k in range(21):
            u = k / 20
            x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + amp * math.sin(u * 9 + ph) * math.sin(math.pi * u) + (i - n / 2) * 6
            pts.append(f'{x:.0f},{y:.0f}')
        out += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o:.2f}"/>'
    return out


def heap(x, y, k, t):
    if k <= 0: return ''
    out = ''
    r = random.Random(9)
    n = int(4 + 22 * k)
    for i in range(n):
        layer = i // 6; px = x + r.uniform(-170, 170) * (1 - layer * 0.15); py = y - layer * 46 * (0.6 + k * 0.4)
        out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{r.uniform(70,120):.0f}" ry="{r.uniform(20,32):.0f}" fill="{SAREE_COLS[i%8]}" stroke="{O}" stroke-width="3"/>'
    return out


# ---------------- scenes ----------------
def scene_hook(t):
    s = [court_bg(t, 'g_hk')]
    s.append(f'<circle cx="540" cy="1250" r="440" fill="url(#halo)" opacity=".6"/>')
    s.append(put(330, 1780, 0.85, draupadi(t, pose='surrender', look=0, mouth='sad', glow=0.3)))
    s.append(f'<g opacity=".9">{put(780, 1780, 0.82, krishna(t, eyes="open"))}</g>')
    tq = when('hook', 'छोटे से टुकड़े')
    k = popscale(t, tq)
    if k > 0:
        s.append(f'<g transform="translate(540 760) scale({k:.2f}) rotate({8*math.sin(t*2):.1f})"><path d="M-110 -30 L110 -40 L120 30 L-100 40Z" fill="{DR["saree"]}" stroke="{O}" stroke-width="5"/><path d="M-110 20 L120 18 L120 30 L-100 40Z" fill="{DR["border"]}"/></g>')
    over = label('इतनी देर क्यों?', 300, clamp((t - when('hook', 'इतनी देर')) / 0.4), 96)
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return frame('hook', t, ''.join(s), over)


def scene_rajasuya(t):
    s = [court_bg(t, 'g_rj', 'gold')]
    tc = when('rajasuya', 'सुदर्शन चक्र')
    s.append(f'<path d="M440 1700 L640 1700 L600 1600 L480 1600Z" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>')
    s.append(flames_small(540, 1600, t))
    s.append(put(260, 1780, 0.8, krishna(t, pose='point' if t > tc - 0.3 else 'stand', prop='chakra' if t < tc + 0.2 else None)))
    alive = t < tc + 0.8
    if alive:
        expr = 'evil'
        s.append(f'<g opacity="{1-clamp((t-tc-0.4)/0.4):.2f}">{put(820, 1780, 0.8, man(t, "#D9A877", "#7A2A2A", "evil", expr=expr, look=-4))}</g>')
    if t > tc:
        k = clamp((t - tc) / 0.5)
        x = 380 + (820 - 380) * k
        s.append(chakra(x, 1200, 50, t))
    over = label('शिशुपाल', 300, clamp((t - when('rajasuya', 'शिशुपाल')) / 0.4) * (1 - clamp((t - tc) / 0.3)), 92, '#FFB0A0')
    tn = when('rajasuya', 'सौ बार')
    cnt = int(1 + 99 * ease((t - tn) / max(0.5, tc - tn - 0.4))) if t > tn else 0
    if 0 < cnt and t < tc:
        over += f'<text x="820" y="760" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="120" fill="#FFB0A0" stroke="#2B1055" stroke-width="10" paint-order="stroke">{cnt}</text>'
    return frame('rajasuya', t, ''.join(s), over)


def flames_small(cx, cy, t):
    out = ''
    for i in range(5):
        x = cx - 60 + i * 30; h = 60 + 30 * abs(math.sin(t * 7 + i))
        out += f'<path d="M{x-16} {cy} Q{x-12} {cy-h*0.6:.0f} {x} {cy-h:.0f} Q{x+12} {cy-h*0.6:.0f} {x+16} {cy}Z" fill="#FFB040"/>'
    return out


def scene_cloth(t):
    s = [court_bg(t, 'g_cl', 'gold')]
    tcut = when('cloth', 'उँगली कट गई'); ttear = when('cloth', 'साड़ी का टुकड़ा'); ttie = when('cloth', 'बाँध दिया'); tv = when('cloth', 'वचन')
    s.append(put(330, 1780, 0.85, draupadi(t, pose='give' if t > ttear else 'stand', look=5, mouth='sad' if t < ttie else 'smile')))
    s.append(put(760, 1780, 0.85, krishna(t, pose='reach' if t > tcut else 'stand', mood='smile')))
    over = ''
    # close-up inset of finger
    if t > tcut:
        k = popscale(t, tcut)
        inset = (f'<circle r="230" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M-180 60 Q-60 40 40 30 L150 20 Q180 20 180 50 Q180 80 150 80 L40 90 Q-60 100 -180 120Z" fill="#5F8FD6" stroke="{O}" stroke-width="5"/>')
        if t < ttie:
            inset += f'<line x1="100" y1="25" x2="110" y2="85" stroke="#D0353A" stroke-width="8"/>' + ''.join(f'<circle cx="{110+i*6}" cy="{95+i*22+(t*40)%20:.0f}" r="7" fill="#D0353A"/>' for i in range(2))
        if t > ttie:
            kk = clamp((t - ttie) / 0.5)
            inset += f'<rect x="80" y="{15}" width="{60*kk:.0f}" height="80" rx="10" fill="{DR["saree"]}" stroke="{O}" stroke-width="4"/><rect x="80" y="70" width="{60*kk:.0f}" height="12" fill="{DR["border"]}"/>'
        over += f'<g transform="translate(540 700) scale({k:.2f})">{inset}</g>'
    if t > tv:
        over = f'<g opacity="{1-clamp((t-tv)/0.4):.2f}">{over}</g>' + label('इस ऋण को मैं चुकाऊँगा', 330, clamp((t - when('cloth', 'ऋण')) / 0.4), 66)
        s.append(f'<circle cx="760" cy="1300" r="{300+20*math.sin(t*3):.0f}" fill="url(#blueaura)"/>')
    return frame('cloth', t, ''.join(s), over)


def dice_board(x, y, t, k=1.0):
    g = f'<g transform="translate({x},{y})">'
    g += f'<path d="M-260 0 L260 0 L200 -110 L-200 -110Z" fill="#6E4625" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-120 -100 L120 -100 L150 -10 L-150 -10Z" fill="#C8362E" opacity=".7"/>'
    for i, (dx, rot) in enumerate([(-50, 20), (40, -15), (0, 45)]):
        jump = 30 * abs(math.sin(t * 6 + i)) * k
        g += f'<g transform="translate({dx} {-60-jump:.0f}) rotate({rot+t*90*k:.0f})"><rect x="-20" y="-20" width="40" height="40" rx="6" fill="#F4F1EA" stroke="{O}" stroke-width="4"/><circle r="5" fill="{O}"/></g>'
    return g + '</g>'


def scene_dice(t):
    tdr = when('dice', 'दुःशासन')
    if t < tdr - 0.2:
        s = [court_bg(t, 'g_dc')]
        s.append(dice_board(540, 1640, t))
        s.append(put(240, 1790, 0.75, man(t, '#E6B88E', '#F2EEE6', 'stand', look=4)))
        s.append(put(840, 1790, 0.75, man(t, '#C9A27A', '#3E6E3E', 'raise', beard=True, headwear='turban', expr='evil', look=-4)))
        tl = when('dice', 'सब कुछ हार'); td = when('dice', 'दाँव पर')
        over = tag('राज्य', 540, 420, popscale(t, tl), 52) + tag('भाई', 540, 540, popscale(t, tl + 0.5), 52) + tag('स्वयं', 540, 660, popscale(t, tl + 1.0), 52)
        if t > td - 0.3:
            over = f'<g opacity="{1-clamp((t-td+0.3)/0.3):.2f}">{over}</g>' + tag('द्रौपदी', 540, 540, popscale(t, td), 72, '#FFB0A0')
        return frame('dice', t, ''.join(s), over)
    s = [court_bg(t, 'g_dc2')]
    p = clamp((t - tdr) / 4)
    s.append(put(200 + 300 * p, 1790, 0.78, man(t, '#D9A877', '#7A2A2A', 'stand', expr='evil', look=5)))
    s.append(put(60 + 300 * p, 1800, 0.78, draupadi(t, walk=1, mouth='sad', look=5)))
    s.append(put(900, 1760, 0.6, man(t, '#E6B88E', '#F2EEE6', 'stand', beard=True, headwear='crown', look=-4)))
    return frame('dice', t, ''.join(s), label('दुःशासन', 300, clamp((t - tdr) / 0.4), 90, '#FFB0A0'))


def elders(t, y=1700):
    return (put(560, y, 0.6, man(t, '#E6B88E', '#F2EEE6', 'stand', beard=True, headwear='crown', look=-4, seed=1))
            + put(760, y + 10, 0.6, man(t, '#D9A877', '#E8913A', 'stand', beard=True, headwear='turban', look=-4, seed=2))
            + put(950, y - 10, 0.62, man(t, '#E6B88E', '#7A4A26', 'stand', beard=True, headwear='crown', look=0, seed=3)))


def scene_question(t):
    s = [court_bg(t, 'g_qs')]
    s.append(f'<rect x="860" y="1300" width="180" height="420" rx="20" fill="#E2A93B" stroke="{O}" stroke-width="5" opacity=".9"/>')
    s.append(elders(t))
    tb = when('question', 'धर्म की गति')
    s.append(put(230, 1790, 0.82, draupadi(t, pose='ask' if t < tb else 'stand', mouth='open' if t < tb - 0.4 else 'sad', look=5, brows='angry')))
    over = ''
    for i, (w, n) in enumerate([('भीष्म', 'भीष्म'), ('द्रोण', 'द्रोण'), ('धृतराष्ट्र', 'धृतराष्ट्र')]):
        over += tag(n, [560, 760, 950][i], 1000, popscale(t, when('question', 'भीष्म') + i * 0.45) * (1 - clamp((t - when('question', 'खुद को हार')) / 0.3)), 40)
    tq = when('question', 'खुद को हार')
    over += tag('पहले खुद को हारा?', 540, 380, popscale(t, tq) * (1 - clamp((t - tb) / 0.3)), 58)
    over += tag('क्या यही धर्म है?', 540, 500, popscale(t, when('question', 'क्या यही')) * (1 - clamp((t - tb) / 0.3)), 58, '#FFB0A0')
    over += label('धर्म की गति सूक्ष्म है', 380, clamp((t - tb) / 0.4), 70)
    if t > when('question', 'सभा चुप'):
        over += label('...', 520, 1, 120, '#FFFFFF')
    return frame('question', t, ''.join(s), over)


def scene_pull(t):
    s = [court_bg(t, 'g_pl', 'red')]
    s.append(put(330, 1790, 0.84, draupadi(t, pose='hold', mouth='sad', look=5, brows='angry')))
    tug = 10 * math.sin(t * 8)
    s.append(ribbon(380, 1450, 700 + tug, 1420, t, n=1, w=34, amp=12, cols=[DR['saree']]))
    s.append(put(800 + tug, 1790, 0.84, man(t, '#D9A877', '#7A2A2A', 'evil', expr='evil', look=-5)))
    return frame('pull', t, ''.join(s))


def pandavas(t, y=1760, bow=True):
    out = ''
    for i, x in enumerate((160, 340, 540, 740, 920)):
        inner = man(t, ['#E6B88E', '#D9A877', '#C9A27A', '#E6B88E', '#D9A877'][i], ['#F2EEE6', '#C8362E', '#3E6FB5', '#2E8B57', '#8E4AA6'][i], 'stand', look=0, seed=i)
        out += f'<g transform="translate({x},{y}) scale(0.5)"><g transform="translate(0 {14 if bow else 0})">{inner}</g></g>'
    return out


def scene_condemn(t):
    s = [court_bg(t, 'g_cn', 'red')]
    tp = when('condemn', 'धिक्कार')
    if t < tp - 0.2:
        s.append(put(540, 1790, 0.85, draupadi(t, pose='stand', mouth='sad', look=0)))
        return frame('condemn', t, ''.join(s))
    s.append(f'<circle cx="540" cy="900" r="360" fill="url(#cursglow)"/>')
    s.append(put(540, 1300, 0.72, draupadi(t, pose='curse', mouth='open', brows='angry', look=0)))
    s.append(pandavas(t, 1820, bow=t > when('condemn', 'सिर झुकाए') - 1.0))
    over = label('धिक्कार है!', 300, clamp((t - tp) / 0.3), 110, '#FFB0A0')
    over += tag('पाँच वीर पति', 540, 440, popscale(t, when('condemn', 'पाँच वीर पति')) * (1 - clamp((t - when('condemn', 'सिर झुकाए')) / 0.3)), 56)
    return frame('condemn', t, ''.join(s), over)


def scene_surrender(t):
    s = [court_bg(t, 'g_sr', 'night')]
    tl = when('surrender', 'साड़ी छोड़'); th = when('surrender', 'दोनों हाथ'); tg = when('surrender', 'हे गोविंद')
    pose = 'hold' if t < tl else ('stand' if t < th else 'surrender')
    k = clamp((t - th) / 0.8)
    s.append(f'<circle cx="540" cy="1150" r="{200+300*k:.0f}" fill="url(#halo)" opacity="{0.3+0.7*k:.2f}"/>')
    s.append(put(540, 1790, 0.9, draupadi(t, pose=pose, mouth='open' if t > tg else 'sad', look=0, glow=0.5 * k)))
    if t > tg:
        kk = clamp((t - tg) / 0.6)
        s.append(f'<g opacity="{0.5*kk:.2f}">{put(540, 1000, 0.5, krishna(t))}</g>')
    over = label('हे गोविंद!', 300, clamp((t - tg) / 0.3), 110) + label('हे द्वारकावासी!', 430, clamp((t - when('surrender', 'द्वारकावासी')) / 0.3), 80)
    return frame('surrender', t, ''.join(s), over)


def scene_miracle(t):
    s = [court_bg(t, 'g_mr', 'night')]
    tf = when('miracle', 'थककर गिर')
    s.append(f'<circle cx="300" cy="1150" r="420" fill="url(#halo)"/>')
    s.append(f'<g opacity=".35">{put(300, 960, 0.45, krishna(t))}</g>')
    k = clamp((t - SC['miracle']['start']) / (SC['miracle']['end'] - SC['miracle']['start']))
    fall = clamp((t - tf) / 0.8)
    s.append(heap(840, 1820, k, t))
    if fall < 1:
        s.append(ribbon(400, 1420, 790, 1470, t, n=8, w=22, amp=50))
    s.append(put(300, 1790, 0.84, draupadi(t, pose='surrender', look=0, glow=0.5)))
    s.append(f'<g transform="rotate({70*ease(fall):.0f} 820 1800)">{put(820, 1790, 0.8, man(t, "#D9A877", "#7A2A2A", "evil" if fall == 0 else "stand", expr="evil", look=-5))}</g>')
    s.append(sparkles(t, 6, 18, (60, 1020, 300, 1300)))
    over = tag('अनंत साड़ी', 540, 380, popscale(t, when('miracle', 'बढ़ने')), 60)
    return frame('miracle', t, ''.join(s), over)


def scene_message(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_ms')]
    s.append(f'<circle cx="540" cy="1150" r="480" fill="url(#halo)"/>')
    s.append('<path d="M0 1720 Q540 1660 1080 1720 V1920 H0Z" fill="#3A2A5A"/>')
    s.append(put(330, 1760, 0.82, draupadi(t, pose='namaste', look=5)))
    s.append(put(760, 1760, 0.84, krishna(t, pose='namaste' if t < when('message', 'छोटा सा टुकड़ा') else 'reach')))
    tp = when('message', 'छोटा सा टुकड़ा')
    over = tag('भक्ति कथा', 540, 260, popscale(t, SC['message']['start'] + 0.1) * (1 - clamp((t - tp) / 0.3)), 44)
    over += label('पुकारना भक्त का कर्तव्य है', 380, clamp((t - when('message', 'भक्त का कर्तव्य')) / 0.4) * (1 - clamp((t - tp) / 0.3)), 64)
    if t > tp:
        k = popscale(t, tp)
        over += f'<g transform="translate(540 700) scale({k:.2f}) rotate({6*math.sin(t*2):.1f})"><path d="M-110 -30 L110 -40 L120 30 L-100 40Z" fill="{DR["saree"]}" stroke="{O}" stroke-width="5"/><path d="M-110 20 L120 18 L120 30 L-100 40Z" fill="{DR["border"]}"/></g>'
        over += label('अनंत', 380, clamp((t - when('message', 'अनंत')) / 0.4), 110)
    return frame('message', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [court_bg(t, 'g_en', 'night')]
    s.append(f'<circle cx="540" cy="1250" r="440" fill="url(#halo)" opacity=".6"/>')
    s.append(put(540, 1780, 0.8, draupadi(t, pose='namaste', look=0)))
    k = clamp((t - a - 0.2) / 0.5)
    over = f'<rect x="120" y="170" width="840" height="300" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6" opacity="{k:.2f}"/>'
    over += f'<g opacity="{k:.2f}"><text x="540" y="260" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="58" fill="#5A2A10">महाभारत, सभा पर्व</text>'
    over += f'<text x="540" y="330" text-anchor="middle" font-family="{FONT}" font-weight="600" font-size="34" fill="#7A4A26">राजसूय, शिशुपाल, द्यूत, द्रौपदी का प्रश्न</text>'
    over += f'<text x="540" y="400" text-anchor="middle" font-family="{FONT}" font-weight="600" font-size="34" fill="#7A4A26">साड़ी का टुकड़ा, अंतिम पुकार: भक्ति परंपरा</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'rajasuya': scene_rajasuya, 'cloth': scene_cloth, 'dice': scene_dice, 'question': scene_question, 'pull': scene_pull,
          'condemn': scene_condemn, 'surrender': scene_surrender, 'miracle': scene_miracle, 'message': scene_message, 'end': scene_end}
