import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f, stars


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vd = _load('vdscenes', '/home/claude/vidura/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_bb = _load('bbscenes', '/home/claude/barbarik/scenes.py')
word_list, palace = _vd.word_list, _vd.palace
rishi, throne, water, tree = _pr.rishi, _pr.throne, _pr.water, _pr.tree
brahma, elephant, snake, hill = _br.brahma, _mh.elephant, _sk.snake, _bb.hill
vishnu = lambda t, **kw: deity(t, 'vis', **kw)
lakshmi_ = lambda t, **kw: woman(t, '#F2C79A', '#C8202E', '#E2A93B', crown=True, **kw)

S = Story('/home/claude/prahlad/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): Narasimha is Vishnu's avatar; the morning video (Ayyappa, Part 1) used ekadashi
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
DUSK = ('#2A1A3A', '#8A3A4A', '#F28A4A')
RED = ('#2A0A14', '#6A1A2A', '#B8362E')


# ---------------- characters and props (reusable) ----------------
def lion_head(t, roar=0.0, mood='fierce', crown=True):
    """Front-facing lion face for Narasimha, centred on 0,0, about 330 wide with the mane."""
    s=[]
    n=22
    pts=[]
    for i in range(n*2):
        a=i*math.pi/n; r=(175 if i%2==0 else 135)+6*math.sin(t*4+i)
        pts.append(f'{r*math.cos(a):.0f},{r*math.sin(a)*1.08+10:.0f}')
    s.append(f'<polygon points="{" ".join(pts)}" fill="#C8621E" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>')
    s.append(f'<circle r="118" cy="8" fill="#E8902E" stroke="{O}" stroke-width="5"/>')
    s.append(f'<ellipse rx="96" ry="104" cy="14" fill="#F2B24A" stroke="{O}" stroke-width="5"/>')
    # ears
    for sx in (-1,1):
        s.append(f'<ellipse cx="{sx*78}" cy="-82" rx="26" ry="30" fill="#F2B24A" stroke="{O}" stroke-width="5"/><ellipse cx="{sx*78}" cy="-80" rx="12" ry="15" fill="#B8502A"/>')
    # brows and eyes (molten gold)
    br = 14 if mood=='fierce' else 0
    for sx in (-1,1):
        s.append(f'<ellipse cx="{sx*38}" cy="-14" rx="22" ry="17" fill="#FFD54A" stroke="{O}" stroke-width="4"/><circle cx="{sx*38}" cy="-13" r="8" fill="#7A2A0A"/>')
        s.append(f'<path d="M{sx*14} {-34-br*0.2:.0f} L{sx*66} {-44+br*0.5-6:.0f}" stroke="{O}" stroke-width="9" stroke-linecap="round"/>')
    # muzzle
    s.append(f'<path d="M-46 40 Q0 18 46 40 Q52 88 0 98 Q-52 88 -46 40Z" fill="#FBE0B0" stroke="{O}" stroke-width="4"/>')
    s.append(f'<path d="M-20 22 L20 22 L0 46Z" fill="#5A2A1A" stroke="{O}" stroke-width="3"/>')
    m = 10 + 36*roar
    s.append(f'<path d="M-34 66 Q0 {66+m:.0f} 34 66 Q0 {72+m*1.6:.0f} -34 66Z" fill="#7A1A1A" stroke="{O}" stroke-width="4"/>')
    if roar>0.1:
        for sx in (-1,1): s.append(f'<path d="M{sx*24} 66 l{sx*-6} {14*roar+6:.0f} l{sx*-6} {-14*roar-6:.0f}Z" fill="#FFF" stroke="{O}" stroke-width="2"/>')
    if crown:
        s.append(f'<path d="M-80 -110 L-90 -200 L-45 -160 L0 -230 L45 -160 L90 -200 L80 -110Z" fill="#E2A93B" stroke="{O}" stroke-width="5" stroke-linejoin="round"/><circle cy="-150" r="15" fill="#C8202E" stroke="{O}" stroke-width="3"/>')
    return ''.join(s)

def claws(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})">'+''.join(f'<path d="M{-24+i*16} 8 q-3 26 6 34 q-1 -18 6 -32Z" fill="#FFF6E0" stroke="{O}" stroke-width="3"/>' for i in range(4))+'</g>'

def narasimha(t, pose='raise', roar=0.0, glow=0.0, mood='fierce'):
    """Lord Narasimha: golden body, yellow dhoti, lion head with crown, claws on the hands. Feet at 0,0, about 1000 tall."""
    g = f'<ellipse cx="0" cy="-480" rx="{300+200*glow:.0f}" ry="{560+200*glow:.0f}" fill="url(#halo)" opacity="{min(1,glow):.2f}"/>' if glow else ''
    body = asura(t, '#E8A23A', '#F2C230', pose, headwear='none', seed=21)
    hand = {'raise': [(-100,-400),(210,-770)], 'stand':[(-100,-400),(100,-400)], 'evil':[(-200,-770),(210,-770)], 'pray':[(0,-520)]}.get(pose, [])
    cl = ''.join(claws(x, y, 1.0) for x, y in hand)
    return g + body + cl + f'<g transform="translate(0 -690)">{lion_head(t, roar, mood)}</g>'

def prahlad(t, pose='namaste', glow=0.0, look=0, mouth='smile'):
    """Prahlad as a boy: yellow dhoti, Vaishnava tilak. Feet at 0,0; draw at about 0.6 of an adult."""
    g = f'<ellipse cx="0" cy="-480" rx="{200+200*glow:.0f}" ry="{480+160*glow:.0f}" fill="url(#halo)" opacity="{min(1,glow):.2f}"/>' if glow else ''
    return g + prince(t, '#F0C49A', pose=pose, bow=False, seed=5, look=look, mouth=mouth)

def hiranyakashipu(t, pose='evil', expr='evil', look=0):
    """Hiranyakashipu: purple-skinned daitya king, red dhoti, gold crown. Feet at 0,0."""
    return asura(t, '#7A4A8A', '#C8362E', pose, headwear='crown', expr=expr, seed=5, look=look)



def hall(t, gid, cols=SKY, pillar_k=1.0, crack=0.0, burst=0.0):
    """Hiranyakashipu's assembly hall with one great pillar in the middle."""
    s = [sky(*cols, gid)]
    s.append(f'<rect x="0" y="1260" width="1080" height="660" fill="{GROUND}"/>')
    for i in range(6): s.append(f'<rect x="0" y="{1260+i*60}" width="1080" height="4" fill="#000" opacity=".15"/>')
    for x in (70, 1010):
        s.append(f'<rect x="{x-40}" y="200" width="80" height="1060" fill="#5A4A8A" stroke="{O}" stroke-width="5"/>')
    s.append('<path d="M30 200 Q540 40 1050 200" fill="none" stroke="#E2A93B" stroke-width="18"/>')
    if pillar_k > 0 and burst < 1:
        g = f'<g opacity="{(1-burst)*pillar_k:.2f}">'
        g += f'<rect x="440" y="300" width="200" height="960" fill="#8A7AB8" stroke="{O}" stroke-width="6"/>'
        g += f'<rect x="410" y="260" width="260" height="60" rx="10" fill="#E2A93B" stroke="{O}" stroke-width="5"/><rect x="410" y="1230" width="260" height="50" rx="10" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
        for yy in range(380, 1220, 140): g += f'<rect x="440" y="{yy}" width="200" height="10" fill="#000" opacity=".15"/>'
        if crack > 0:
            c = ease(crack)
            g += (f'<path d="M540 760 L{540-60*c:.0f} {760-180*c:.0f} M540 760 L{540+70*c:.0f} {760-140*c:.0f} M540 760 L{540-50*c:.0f} {760+200*c:.0f} M540 760 L{540+60*c:.0f} {760+170*c:.0f}" stroke="#FFE7A0" stroke-width="{8+6*c:.0f}" stroke-linecap="round"/>'
                  f'<circle cx="540" cy="760" r="{60*c:.0f}" fill="url(#halo)"/>')
        s.append(g + '</g>')
    if burst > 0:
        for i in range(14):
            ang = i * 2 * math.pi / 14 + 0.3
            d = 120 + 700 * ease(burst)
            x, y = 540 + d * math.cos(ang), 760 + d * math.sin(ang) * 0.9
            s.append(f'<rect x="{x-30:.0f}" y="{y-24:.0f}" width="60" height="48" fill="#8A7AB8" stroke="{O}" stroke-width="4" opacity="{1-burst:.2f}" transform="rotate({ang*90:.0f} {x:.0f} {y:.0f})"/>')
    return ''.join(s)


def rays(cx, cy, t, n=16, r0=120, r1=900, o=0.35, col='#FFE7A0'):
    g = ''
    for i in range(n):
        a = i * 2 * math.pi / n + t * 0.3
        a2 = a + math.pi / n * 0.6
        g += f'<path d="M{cx+r0*math.cos(a):.0f} {cy+r0*math.sin(a):.0f} L{cx+r1*math.cos(a):.0f} {cy+r1*math.sin(a):.0f} L{cx+r1*math.cos(a2):.0f} {cy+r1*math.sin(a2):.0f}Z" fill="{col}" opacity="{o:.2f}"/>'
    return g


def flames(t, x0, x1, y, h=260, k=1.0, seed=0):
    if k <= 0: return ''
    g = ''
    n = int((x1 - x0) / 60)
    for i in range(n + 1):
        x = x0 + i * 60
        hh = h * k * (0.7 + 0.3 * math.sin(t * 7 + i * 1.7 + seed))
        g += f'<path d="M{x-44} {y} Q{x-50} {y-hh*0.5:.0f} {x} {y-hh:.0f} Q{x+50} {y-hh*0.5:.0f} {x+44} {y}Z" fill="url(#flame)" stroke="#C8501E" stroke-width="3" opacity=".92"/>'
    return g


def doorway(t, gid, cols):
    """The doorway of the assembly hall: an arch with the threshold step."""
    s = [sky(*cols, gid)]
    s.append(f'<rect x="0" y="1260" width="1080" height="660" fill="#3A2A4A"/>')
    s.append(f'<path d="M150 1300 L150 520 Q540 220 930 520 L930 1300 L840 1300 L840 560 Q540 330 240 560 L240 1300Z" fill="#6A5A9A" stroke="{O}" stroke-width="6"/>')
    s.append(f'<rect x="120" y="1290" width="840" height="60" rx="10" fill="#E2A93B" stroke="{O}" stroke-width="6"/>')
    return ''.join(s)


def qmark(t, t0, y=820):
    if t < t0: return ''
    k = popscale(t, t0)
    return f'<text x="540" y="{y-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>'


def shake(t, k):
    return f'translate({8*k*math.sin(t*53):.1f} {6*k*math.cos(t*41):.1f})'


def no_list(x, y, pairs, ks, size=50):
    """Rows of crossed-out words: the conditions of the boon."""
    g = ''
    for i, (txt, k) in enumerate(zip(pairs, ks)):
        if k <= 0: continue
        cx = x + (i % 2 - 0.5) * 420; cy = y + (i // 2) * 120
        w = _f(size).getlength(txt) + 70
        g += (f'<g transform="translate({cx:.0f} {cy:.0f}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="{-size:.0f}" width="{w:.0f}" height="{size*1.8:.0f}" rx="24" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
              f'<text y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#FFE7B0">न {txt}</text></g>')
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tb = when('बालक', 'hook')
    s = [sky(*RED, 'g_hk'), f'<rect x="0" y="1300" width="1080" height="620" fill="#3A1A1A"/>']
    s.append(put(540, 1800, 0.62, prahlad(t, glow=0.6 + 0.15 * math.sin(t * 4))))
    s.append(flames(t, 120, 960, 1840, 320, clamp((t - a) / 0.8)))
    s.append(qmark(t, tb + 0.6, 760))
    over = tag('आग भी न जला सकी', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_brother(t):
    a, b = SC['brother']['start'], SC['brother']['end']
    tv, ts = when('विष्णु', 'brother'), when('शत्रु', 'brother')
    s = [palace(t, 'g_bh')]
    s.append(throne(540, 1560, 0.9))
    s.append(put(540, 1860, 0.9, hiranyakashipu(t, 'evil' if t > ts - 1 else 'stand', 'evil')))
    if t > tv:
        k = popscale(t, tv)
        s.append(f'<g opacity="{0.85*k:.2f}"><circle cx="880" cy="640" r="{150*k:.0f}" fill="url(#halo)"/>' + put(880, 820, 0.32 * k, vishnu(t)) + '</g>')
    if t > ts:
        s.append(f'<rect width="1080" height="1920" fill="#C8202E" opacity="{0.18*clamp((t-ts)/0.4)*(0.7+0.3*math.sin(t*6)):.2f}"/>')
    over = tag('हिरण्यकशिपु', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ts) / 0.3)), 80, '#FFD54A')
    over += tag('विष्णु से बैर', 540, 330, popscale(t, ts), 80, '#FFD54A')
    over += source_card('भागवत पुराण 7.2', clamp((t - a - 1.0) / 0.4) * (1 - clamp((t - tv) / 0.3)), 520)
    return S.frame('brother', t, ''.join(s), over)


def scene_boon(t):
    a, b = SC['boon']['start'], SC['boon']['end']
    tbr, tin = when('ब्रह्मा', 'boon'), when('भीतर', 'boon')
    words = ['भीतर', 'बाहर', 'दिन', 'रात', 'धरती', 'आकाश', 'शस्त्र', 'मनुष्य', 'पशु']
    s = [sky('#1E1A3A', '#3A2E6A', '#8A6AB8', 'g_bo'), f'<rect x="0" y="1300" width="1080" height="620" fill="#2E2A4A"/>']
    s.append(put(330, 1860, 0.8, hiranyakashipu(t, 'pray', 'calm')))
    if t > tbr:
        k = popscale(t, tbr)
        s.append(f'<circle cx="780" cy="1300" r="{260*k:.0f}" fill="url(#halo)" opacity=".8"/>' + put(780, 1860, 0.78 * k, brahma(t, 'bless' if False else 'stand', glow=0.3)))
    if t > tin - 0.2:
        s.append(f'<rect x="0" y="0" width="1080" height="1280" fill="#0E0820" opacity="{0.45*clamp((t-tin+0.2)/0.4):.2f}"/>')
        ks = [popscale(t, when(w, 'boon')) for w in words]
        s.append(no_list(540, 520, words, ks, 52))
    over = tag('ब्रह्मा जी का वर', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
    over += source_card('भागवत पुराण 7.3.36', clamp((t - tbr - 0.6) / 0.4) * (1 - clamp((t - tin + 0.4) / 0.3)), 560)
    return S.frame('boon', t, ''.join(s), over)


def scene_son(t):
    a, b = SC['son']['start'], SC['son']['end']
    tg, tp = when('गुरुकुल', 'son'), when('प्रह्लाद बोले', 'son')
    if t < tg:
        s = [palace(t, 'g_sn')]
        s.append(put(330, 1860, 0.85, hiranyakashipu(t, 'stand', 'calm', look=4)))
        s.append(put(720, 1860, 0.6, prahlad(t, glow=0.4)))
        over = tag('प्रह्लाद', 540, 330, popscale(t, a + 0.3), 84, '#FFD54A')
    else:
        s = [sky('#2A4A6A', '#5A8AAA', '#B8D8E8', 'g_sg'), f'<rect x="0" y="1280" width="1080" height="640" fill="#4A7A4A"/>']
        s.append(tree(100, 1300, 1.0, t)); s.append(tree(990, 1300, 1.1, t))
        s.append(put(250, 1860, 0.82, rishi(t, 'raise' if t < tp else 'stand', look=4)))
        s.append(put(560, 1860, 0.56, prince(t, '#E6B88E', pose='stand', bow=False, seed=2, look=4)))
        s.append(put(820, 1860, 0.56, prahlad(t, glow=0.3 + 0.3 * clamp((t - tp) / 0.5), look=-4)))
        ks = [popscale(t, when(w, 'son')) for w in ['सुनना', 'कीर्तन', 'स्मरण']]
        s.append(word_list(540, 700, ['श्रवण', 'कीर्तन', 'स्मरण'], ks, size=60, cols=3, dx=300))
        s.append(qmark(t, tg + 0.6, 760) if t < tp else '')
        over = tag('सबसे अच्छी विद्या', 540, 330, popscale(t, tg), 72, '#FFD54A')
        over += source_card('भागवत पुराण 7.5.23', clamp((t - tp - 1.5) / 0.4), 520)
    return S.frame('son', t, ''.join(s), over)


def scene_attempts(t):
    a, b = SC['attempts']['start'], SC['attempts']['end']
    te, tsn, tz, tm, tf, tw, tn = (when(w, 'attempts') for w in ('हाथियों', 'साँपों', 'ज़हर', 'पहाड़', 'आग', 'पानी', 'कुछ भी नहीं'))
    if t < te:
        s = [palace(t, 'g_at')]
        s.append(put(330, 1860, 0.85, hiranyakashipu(t, 'evil', 'evil', look=4)))
        s.append(put(760, 1860, 0.6, prahlad(t, glow=0.3, look=-4)))
        over = tag('मारने का आदेश', 540, 330, popscale(t, a + 0.3), 76, '#FFD54A')
        return S.frame('attempts', t, ''.join(s), over)
    s = [sky(*RED, 'g_at2'), f'<rect x="0" y="1300" width="1080" height="620" fill="#3A1A2A"/>']
    px, py = 540, 1820
    if tm <= t < tf:
        u = ease(clamp((t - tm) / 1.6))
        s.append(hill(200, 1320, 1.4, '#3A2A3A'))
        py = 900 + u * 920
        px = 300 + u * 240
    if tw <= t < tn:
        s.append(water(t, 1300, ('#2E4A7A', '#7FB8E8')))
    s.append(put(px, py, 0.6, prahlad(t, glow=0.7 + 0.1 * math.sin(t * 5))))
    if te <= t < tsn:
        u = ease(clamp((t - te) / 1.2))
        s.append(elephant(t, -80 + 300 * u, 1880, 0.55, 1, 'up'))
    if tsn <= t < tz:
        s.append(snake(240, 1820, 0.9, t, 1, 0.6)); s.append(f'<g transform="translate(1080 0) scale(-1 1)">' + snake(240, 1820, 0.9, t + 1, 1, 0.6) + '</g>')
    if tz <= t < tm:
        k = popscale(t, tz)
        s.append(f'<g transform="translate(760 1300) scale({k:.2f})"><path d="M-50 -100 L50 -100 L60 60 Q0 90 -60 60Z" fill="#5A8A3A" stroke="{O}" stroke-width="5"/><rect x="-30" y="-140" width="60" height="44" fill="#8A6A4A" stroke="{O}" stroke-width="4"/>'
                 f'<text y="20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="60" fill="#FFF">☠</text></g>')
    if tf <= t < tw:
        s.append(flames(t, 140, 940, 1860, 300, clamp((t - tf) / 0.5)))
    if t >= tn:
        s.append(rays(px, py - 300, t, o=0.25))
    labels = [(te, tsn, 'हाथी'), (tsn, tz, 'विषैले साँप'), (tz, tm, 'ज़हर'), (tm, tf, 'पहाड़ से गिराया'), (tf, tw, 'आग'), (tw, tn, 'पानी'), (tn, 1e9, 'कुछ भी नहीं हुआ')]
    over = ''.join(tag(lb, 540, 330, popscale(t, t0) * (1 - clamp((t - t1) / 0.25)), 80, '#FFD54A') for t0, t1, lb in labels)
    over += source_card('भागवत पुराण 7.5.43-44', clamp((t - tn - 0.4) / 0.4), 520)
    return S.frame('attempts', t, ''.join(s), over)


def scene_pillar(t):
    a, b = SC['pillar']['start'], SC['pillar']['end']
    tk, tmk = when('खंभे', 'pillar'), when('मुक्का', 'pillar')
    hit = tmk + 0.4
    crack = clamp((t - hit) / 0.6)
    s = [hall(t, 'g_pi', crack=crack)]
    s.append(put(780, 1860, 0.6, prahlad(t, glow=0.4, look=-4)))
    reach = 'raise' if t > tmk - 0.4 else 'evil'
    hx = 300 + 60 * ease(clamp((t - tmk + 0.4) / 0.8))
    s.append(f'<g transform="{shake(t, crack*(1-clamp((t-hit-1)/0.6)))}">' + put(hx, 1860, 0.85, hiranyakashipu(t, reach, 'evil', look=4)) + '</g>')
    over = tag('कहाँ है तेरा भगवान?', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tk) / 0.3)), 66, '#FFD54A')
    over += tag('क्या इस खंभे में?', 540, 330, popscale(t, tk), 72, '#FFD54A')
    over += source_card('भागवत पुराण 7.8.12-14', clamp((t - hit - 0.8) / 0.4), 520)
    return S.frame('pillar', t, ''.join(s), over)


def scene_narasimha(t):
    a, b = SC['narasimha']['start'], SC['narasimha']['end']
    tg, tn, tnail = when('गर्जना', 'narasimha'), when('नरसिंह', 'narasimha'), when('नाखून', 'narasimha')
    burst = clamp((t - tg - 0.4) / 1.0)
    s = [hall(t, 'g_na', crack=1.0, burst=burst)]
    if burst > 0:
        s.append(rays(540, 900, t, o=0.3 * burst))
        k = ease(clamp((t - tg - 0.6) / 0.9))
        s.append(f'<g transform="{shake(t, 1-clamp((t-tg-2)/1))}">' + put(540, 1880, 0.95 * (0.6 + 0.4 * k), narasimha(t, 'evil', roar=0.9 if t < tn + 1.5 else 0.4, glow=0.6 * k)) + '</g>')
    s.append(put(200, 1880, 0.7, hiranyakashipu(t, 'stand', 'evil', look=6)))
    if t > tnail:
        s.append(f'<circle cx="360" cy="{1880-0.95*400:.0f}" r="{50+10*math.sin(t*8):.0f}" fill="url(#halo)"/><circle cx="740" cy="{1880-0.95*770:.0f}" r="{50+10*math.sin(t*8):.0f}" fill="url(#halo)"/>')
    over = tag('गर्जना!', 540, 330, popscale(t, tg) * (1 - clamp((t - tn) / 0.3)), 84, '#FFD54A')
    over += tag('भगवान नरसिंह', 540, 330, popscale(t, tn) * (1 - clamp((t - when('मनुष्य', 'narasimha')) / 0.3)), 84, '#FFD54A')
    over += tag('न पूरे मनुष्य, न पूरे सिंह', 540, 330, popscale(t, when('मनुष्य', 'narasimha')), 58, '#FFD54A')
    return S.frame('narasimha', t, ''.join(s), over)


def scene_kill(t):
    a, b = SC['kill']['start'], SC['kill']['end']
    tna, tlist, tsa = when('नाखूनों', 'kill'), when('न भीतर', 'kill'), when('संध्या', 'kill')
    dusk = clamp((t - tsa) / 1.2)
    cols = DUSK if dusk > 0.5 else SKY
    s = [doorway(t, 'g_ki', cols)]
    if dusk > 0:
        s.append(f'<circle cx="540" cy="{560+120*dusk:.0f}" r="90" fill="#FFB060" opacity="{dusk:.2f}"/><circle cx="540" cy="{560+120*dusk:.0f}" r="240" fill="url(#sunglow)" opacity="{0.7*dusk:.2f}"/>')
    flash = 0.6 * (1 - clamp((t - tna) / 0.35)) if t > tna else 0
    s.append(put(540, 1300, 0.78, narasimha(t, 'evil' if t < tna + 1 else 'stand', roar=0.6, glow=0.4)))
    if t < tna + 0.6:
        s.append(f'<g transform="translate(540 1050) rotate(-80)">' + put(0, 330, 0.55, hiranyakashipu(t, 'evil', 'evil')) + '</g>')
    if flash > 0:
        s.append(f'<path d="M380 900 L700 1150 M420 860 L740 1110 M460 820 L780 1070" stroke="#FFF6E0" stroke-width="14" stroke-linecap="round" opacity="{flash*1.6:.2f}"/>')
    if t > tlist - 0.2:
        s.append(f'<rect width="1080" height="1920" fill="#0E0820" opacity="{0.4*clamp((t-tlist+0.2)/0.4)*(1-dusk):.2f}"/>')
        ws = ['भीतर, न बाहर', 'धरती, न आकाश', 'शस्त्र', 'मनुष्य, न पशु']
        ks = [popscale(t, when(w, 'kill')) * (1 - dusk) for w in ['न भीतर', 'न धरती', 'न शस्त्र', 'न मनुष्य']] if dusk <= 0 else [0, 0, 0, 0]
        s.append(no_list(540, 600, ws, ks, 48))
    over = tag('सभा का द्वार', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tlist) / 0.3)), 76, '#FFD54A')
    over += tag('वर की हर शर्त पूरी', 540, 330, popscale(t, tlist) * (1 - clamp((t - tsa) / 0.3)), 66, '#FFD54A')
    over += tag('संध्या: न दिन, न रात', 540, 330, popscale(t, tsa), 64, '#FFD54A')
    over += source_card('भागवत पुराण 7.8.29', clamp((t - tna - 0.8) / 0.4) * (1 - clamp((t - tlist + 0.4) / 0.3)), 520)
    over += source_card('संध्या का समय: मान्यता', clamp((t - tsa - 1.0) / 0.4), 520)
    return S.frame('kill', t, ''.join(s), over)


def scene_calm(t):
    a, b = SC['calm']['start'], SC['calm']['end']
    tl, tbr, tst, tsh = when('लक्ष्मी', 'calm'), when('ब्रह्मा', 'calm'), when('स्तुति', 'calm'), when('शांत', 'calm')
    calm = clamp((t - tsh) / 1.0)
    s = [sky(*(SKY if calm > 0.5 else RED), 'g_ca'), f'<rect x="0" y="1320" width="1080" height="600" fill="{GROUND}"/>']
    if calm < 1: s.append(rays(540, 900, t, o=0.3 * (1 - calm), col='#FF8A4A'))
    s.append(put(540, 1500, 0.8, narasimha(t, 'stand' if calm > 0.3 else 'evil', roar=0.8 * (1 - calm), glow=0.5, mood='calm' if calm > 0.3 else 'fierce')))
    if t < tbr:
        s.append(f'<g transform="{shake(t, 0.5)}">' + put(200, 1880, 0.55, brahma(t)) + '</g>')
        if t > tl: s.append(put(930, 1880, 0.58, lakshmi_(t, pose='namaste')))
        over = tag('देवता भी डर गए', 540, 330, popscale(t, a + 0.3), 72, '#FFD54A')
    else:
        u = ease(clamp((t - tbr - 0.5) / 2.0))
        s.append(put(900 - 160 * u, 1880, 0.55, prahlad(t, glow=0.5, look=-4)))
        over = tag('प्रह्लाद की स्तुति', 540, 330, popscale(t, tbr) * (1 - clamp((t - tsh) / 0.3)), 72, '#FFD54A')
        over += tag('भगवान शांत हुए', 540, 330, popscale(t, tsh), 76, '#FFD54A')
    over += source_card('भागवत पुराण 7.9', clamp((t - tst) / 0.4) * (1 - clamp((t - tsh) / 0.3)), 520)
    return S.frame('calm', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tk, tp, t21 = when('कामना', 'end'), when('पिता', 'end'), when('इक्कीस', 'end')
    s = [sky(*SKY, 'g_en'), f'<rect x="0" y="1320" width="1080" height="600" fill="{GROUND}"/>', stars(t, 4, 60, 900)]
    s.append(put(420, 1820, 0.78, narasimha(t, 'stand', roar=0, glow=0.4 + 0.1 * math.sin(t * 2), mood='calm')))
    s.append(put(800, 1820, 0.56, prahlad(t, glow=0.5, look=-4)))
    if t > t21:
        k = popscale(t, t21)
        s.append(f'<g transform="translate(540 760) scale({k:.2f})"><circle r="150" fill="#FFD54A" stroke="#1A1030" stroke-width="10"/>'
                 f'<text y="58" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="170" fill="#2B1055">21</text></g>')
    over = tag('कोई कामना न रहे', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tp) / 0.3)), 70, '#FFD54A')
    over += tag('पिता के लिए क्षमा', 540, 330, popscale(t, tp) * (1 - clamp((t - t21) / 0.3)), 70, '#FFD54A')
    over += tag('इक्कीस पीढ़ियाँ पवित्र', 540, 330, popscale(t, t21), 66, '#FFD54A')
    over += source_card('भागवत पुराण 7.10.7-18', clamp((t - t21 - 1.2) / 0.4), 520)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'brother': scene_brother, 'boon': scene_boon, 'son': scene_son, 'attempts': scene_attempts,
          'pillar': scene_pillar, 'narasimha': scene_narasimha, 'kill': scene_kill, 'calm': scene_calm, 'end': scene_end}
