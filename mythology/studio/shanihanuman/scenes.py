import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, diya, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hn = _load('hnchars', '/home/claude/hanuman/chars.py')
_pc = _load('pcscenes', '/home/claude/panchami/scenes.py')
_sv = _load('svscenes', '/home/claude/savitri/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_mh = _load('mhscenes', '/home/claude/mahisha/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_bh = _load('bhscenes', '/home/claude/balhanuman/scenes.py')
hanuman, ravana, narada, palace_bg, rocks, tree = _hn.hanuman, _pc.ravana, _sv.narada, _vr.palace_bg, _mh.rocks, _pr.tree
tick = _bh.tick

S = Story('/home/claude/shanihanuman/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# surya palette (brand.yaml): Shani is Surya's son; the previous video used hanuman
SKY = ('#7A2A0A', '#E8702A', '#FFD27A')
GROUND, ACCENT = '#B8602A', '#FFF2C0'
NIGHT = ('#0E0820', '#2A1A48', '#4A2E6A')

GRAHA = [('सूर्य', '#F2A030'), ('चंद्र', '#E8EEF8'), ('मंगल', '#D0402E'), ('बुध', '#5AAA5A'), ('गुरु', '#F2D040'),
         ('शुक्र', '#F4F1EA'), ('शनि', '#2E3A6A'), ('राहु', '#4A4A6A'), ('केतु', '#8A6A5A')]


# ---------------- characters and props (reusable) ----------------
def shani(t, pose='stand', look=0, glow=0.0, expr='calm'):
    """Shani Dev: deep blue-black skin, black cloth, gold crown, a dark blue aura. Feet at 0,0."""
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#blueaura)" opacity="{glow:.2f}"/>'
    return g + asura(t, '#3E4A7A', '#1A1A2A', pose, headwear='crown', expr=expr, seed=33, look=look)


def graha_disc(x, y, s, col, face_up=1.0, t=0.0, eyes_glow=0.0):
    """One planet as a round face. face_up 1 shows the face, 0 shows the plain back (lying face down)."""
    sx = abs(math.cos((1 - face_up) * math.pi / 2)) if face_up < 1 else 1
    sx = max(0.08, 2 * abs(face_up - 0.5))
    show_face = face_up >= 0.5
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s*sx:.3f} {s:.3f})"><circle r="70" fill="{col}" stroke="{O}" stroke-width="6"/>'
    if show_face:
        g += (f'<circle cx="-22" cy="-10" r="9" fill="{O}"/><circle cx="22" cy="-10" r="9" fill="{O}"/>'
              f'<path d="M-20 24 q20 12 40 0" fill="none" stroke="{O}" stroke-width="5" stroke-linecap="round"/>')
        if eyes_glow > 0:
            g += f'<circle cx="0" cy="-10" r="{60+6*math.sin(t*8):.0f}" fill="url(#blueaura)" opacity="{eyes_glow:.2f}"/>'
    else:
        g += f'<path d="M-46 -20 Q0 -40 46 -20 M-50 16 Q0 -4 50 16" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="6"/>'
    return g + '</g>'


def cell(x, y, s, t, door=1.0, dark=1.0, inner=''):
    """A sealed stone cell. door 1 is shut, 0 is broken open. inner is drawn inside (cut-away)."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">'
    g += f'<rect x="-260" y="-640" width="520" height="640" fill="#4A4250" stroke="{O}" stroke-width="8"/>'
    r = random.Random(2)
    for row in range(8):
        for col in range(4):
            off = 65 if row % 2 else 0
            g += f'<rect x="{-260+col*130+off-65:.0f}" y="{-640+row*80}" width="130" height="80" fill="none" stroke="#2A2430" stroke-width="4"/>'
    g += f'<rect x="-180" y="-520" width="360" height="520" fill="#120E18"/>'
    g += inner
    if dark > 0: g += f'<rect x="-180" y="-520" width="360" height="520" fill="#120E18" opacity="{0.75*dark:.2f}"/>'
    if door > 0:
        g += f'<g opacity="{door:.2f}"><rect x="-180" y="-520" width="360" height="520" fill="#5A4A3A" stroke="{O}" stroke-width="6"/>'
        g += ''.join(f'<rect x="{-150+i*75}" y="-500" width="18" height="480" fill="#2A2430"/>' for i in range(5))
        g += f'<rect x="-40" y="-300" width="80" height="80" rx="10" fill="#9A8A5A" stroke="{O}" stroke-width="5"/></g>'
    elif door == 0:
        pass
    return g + '</g>'


def door_bits(x, y, u):
    """Pieces of a broken door flying apart (u 0..1)."""
    if u <= 0 or u >= 1: return ''
    g = ''
    for i, (dx, dy, rot) in enumerate(((-1, -0.6, -200), (1, -0.8, 240), (-0.6, 0.2, 140), (0.8, 0.1, -160))):
        g += (f'<g transform="translate({x+dx*420*u:.0f},{y+dy*300*u+500*u*u:.0f}) rotate({rot*u:.0f})" opacity="{1-u:.2f}">'
              f'<rect x="-70" y="-110" width="140" height="220" fill="#5A4A3A" stroke="{O}" stroke-width="6"/></g>')
    return g


def gaze_beam(x0, y0, x1, y1, k, t):
    if k <= 0: return ''
    xm, ym = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    return (f'<path d="M{x0} {y0} L{xm:.0f} {ym:.0f}" stroke="#7FB8FF" stroke-width="{26+6*math.sin(t*10):.0f}" stroke-linecap="round" opacity=".55"/>'
            f'<path d="M{x0} {y0} L{xm:.0f} {ym:.0f}" stroke="#E6F2FF" stroke-width="8" stroke-linecap="round"/>')


def lanka_bg(t, gid):
    s = [sky(*NIGHT, gid), stars(t, 9, 80, 900)]
    for i, (x, h) in enumerate(((140, 620), (320, 820), (540, 980), (760, 820), (940, 620))):
        s.append(f'<rect x="{x-70}" y="{1250-h}" width="140" height="{h}" fill="#C8902E" stroke="{O}" stroke-width="6"/>'
                 f'<path d="M{x-90} {1250-h} L{x} {1250-h-120} L{x+90} {1250-h}Z" fill="#E8B040" stroke="{O}" stroke-width="6"/>')
        for j in range(3): s.append(f'<rect x="{x-24}" y="{1250-h+60+j*140}" width="48" height="70" rx="20" fill="#FFE08A" opacity="{0.6+0.3*math.sin(t*2+i+j):.2f}"/>')
    s.append('<rect x="0" y="1240" width="1080" height="680" fill="#3A2A2A"/>')
    return ''.join(s)


def temple_bg(t, gid):
    s = [sky(*SKY, gid), '<rect x="0" y="1250" width="1080" height="670" fill="#8A4A2A"/>']
    s.append(f'<path d="M240 1250 L240 760 L540 520 L840 760 L840 1250Z" fill="#E8C080" stroke="{O}" stroke-width="7"/>'
             f'<path d="M540 300 L620 520 L460 520Z" fill="#C8362E" stroke="{O}" stroke-width="6"/><rect x="380" y="860" width="320" height="390" fill="#5A2A14"/>')
    return ''.join(s)


def day_card(x, y, k, text='शनिवार'):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><rect x="-180" y="-150" width="360" height="300" rx="28" fill="#FFF6E6" stroke="{O}" stroke-width="7"/>'
            f'<rect x="-180" y="-150" width="360" height="90" rx="28" fill="#2E3A6A" stroke="{O}" stroke-width="7"/>'
            f'<circle cx="-100" cy="-160" r="14" fill="#E2A93B" stroke="{O}" stroke-width="4"/><circle cx="100" cy="-160" r="14" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
            f'<text x="0" y="60" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="84" fill="#2E3A6A">{text}</text></g>')


def shani_on_head(t, x, y, s, wobble=0.0, k=1.0):
    """Small Shani sitting on top of a figure's head at x,y (scale s)."""
    if k <= 0: return ''
    w = wobble * 12 * math.sin(t * 22)
    return f'<g opacity="{min(1,k):.2f}" transform="translate({x:.0f},{y:.0f}) rotate({w:.1f})">{put(0, 0, s, shani(t, "stand"))}</g>'


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    ts = when('शनि देव', 'hook')
    s = [temple_bg(t, 'g_hk')]
    s.append(f'<circle cx="540" cy="1250" r="{320+14*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1840, 0.95, hanuman(t, pose='stand', look=0)))
    over = day_card(540, 380, popscale(t, a + 0.5))
    if t > ts:
        u = ease((t - ts) / 0.8)
        over += f'<g opacity="{u:.2f}">{put(1100 - 220*u, 1840, 0.72, shani(t, "pray", look=-4, glow=0.6))}</g>' + tag('शनि देव', 880, 1160, popscale(t, ts), 48)
    return S.frame('hook', t, ''.join(s), over)


def scene_folk(t):
    a, b = SC['folk']['start'], SC['folk']['end']
    s = [sky(*SKY, 'g_fk'), '<rect x="0" y="1300" width="1080" height="620" fill="#8A4A2A"/>']
    s.append(tree(200, 1320, 1.1, t, '#5A7A2A') + tree(900, 1320, 1.0, t, '#5A7A2A'))
    s.append(put(330, 1840, 0.85, woman(t, '#D9A877', '#E8913A', '#C8362E', pose='stand', old=True, look=4)))
    for i, x in enumerate((640, 800)):
        s.append(put(x, 1840, 0.6, woman(t, ['#E6B88E', '#C98F62'][i], ['#3E8E5A', '#8E4AA6'][i], '#E2A93B', look=-4, seed=i + 3)))
    over = source_card('लोक परंपरा', popscale(t, a + 0.3), y=320) + tag('कई रूप', 540, 520, popscale(t, when('कई रूप')), 52)
    return S.frame('folk', t, ''.join(s), over)


def _grahas(t, face_up=0.0, glow_shani=0.0, y=1380, xs=None):
    xs = xs or [120 + i * 105 for i in range(9)]
    return ''.join(graha_disc(x, y + (i % 2) * 40, 0.72, c, face_up, t, glow_shani if n == 'शनि' else 0) for i, ((n, c), x) in enumerate(zip(GRAHA, xs)))


def scene_ravana(t):
    a, b = SC['ravana']['start'], SC['ravana']['end']
    tr, tn, tb, tp = when('रावण', 'ravana'), when('नवग्रहों'), when('बंदी'), when('पीठ')
    s = [palace_bg(t, 'g_rv')]
    s.append(put(540, 1420, 0.95, ravana(t, 'evil' if t > tb else 'stand', look=0)))
    s.append(_grahas(t, 0.0 if t > tp - 0.5 else 1.0))
    step = clamp((t - tp) / 0.4)
    over = tag('रावण', 540, 250, popscale(t, tr), 54)
    if t > tn - 0.1: over += tag('नवग्रह बंदी', 540, 380, popscale(t, tn), 50)
    if t > tp: over += tag('औंधे मुँह', 540, 510, popscale(t, tp - 0.4), 48)
    if step > 0: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.25*(1-step):.2f}"/>'
    return S.frame('ravana', t, ''.join(s), over)


def scene_narada(t):
    a, b = SC['narada']['start'], SC['narada']['end']
    tc, tpl, tg, tf = when('छाती'), when('पलटा'), when('शनि की दृष्टि'), when('चेहरे')
    s = [palace_bg(t, 'g_nd')]
    s.append(put(300, 1420, 0.9, ravana(t, 'stand', look=4)))
    s.append(put(790, 1420, 0.85, narada(t, 'raise', look=-4, glow=0.4)))
    flip = clamp((t - tpl) / 0.8)
    s.append(_grahas(t, flip, clamp((t - tg) / 0.5)))
    over = tag('नारद मुनि', 790, 520, popscale(t, a + 0.3) * (1 - clamp((t - tg + 0.3) / 0.3)), 48)
    if t > tc: over += tag('छाती पर पैर', 540, 330, popscale(t, tc) * (1 - clamp((t - tg + 0.3) / 0.3)), 50)
    if t > tg:
        over += gaze_beam(750, 1370, 300 + 0.9 * 24, 1420 - 0.9 * 700, clamp((t - tg) / 0.5), t)
        over += tag('शनि की दृष्टि', 540, 330, popscale(t, tg), 54)
    if t > tf: over += tag('रावण पर', 300, 500, popscale(t, tf), 48)
    return S.frame('narada', t, ''.join(s), over)


def scene_prison(t):
    a, b = SC['prison']['start'], SC['prison']['end']
    shut = clamp((t - a - 1.0) / 0.6)
    s = [sky(*NIGHT, 'g_pr'), '<rect x="0" y="1250" width="1080" height="670" fill="#2A2030"/>']
    s.append(cell(560, 1500, 1.25, t, door=shut, dark=0.4, inner=put(0, 0, 0.55, shani(t, 'pray', glow=0.3))))
    s.append(put(220, 1840, 0.8, ravana(t, 'evil', look=4)))
    over = tag('बंद अँधेरी कोठरी', 540, 300, popscale(t, a + 0.5), 54)
    if 0 < t - a - 1.6 < 0.3: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.4*(1-(t-a-1.6)/0.3):.2f}"/>'
    return S.frame('prison', t, ''.join(s), over)


def scene_lanka(t):
    a, b = SC['lanka']['start'], SC['lanka']['end']
    tl, tm = when('लंका', 'lanka'), when('मुक्त')
    tbreak = when('कोठरी तोड़ी')
    if t < tbreak - 0.2:
        s = [lanka_bg(t, 'g_lk')]
        u = ease((t - a) / 2.2)
        s.append(put(-200 + 600 * u, 1300 - 600 * math.sin(u * math.pi) * 0.6, 0.7, f'<g transform="rotate({-40*(1-u):.0f} 0 -400)">{hanuman(t, pose="carry", look=4)}</g>'))
        over = tag('लंका', 540, 300, popscale(t, tl), 56) + tag('सीता माता की खोज', 540, 440, popscale(t, a + 0.8), 46)
        return S.frame('lanka', t, ''.join(s), over)
    s = [sky(*NIGHT, 'g_lk2'), '<rect x="0" y="1250" width="1080" height="670" fill="#2A2030"/>']
    open_u = clamp((t - tbreak) / 0.6)
    s.append(cell(700, 1500, 1.15, t, door=1 - open_u, dark=0.4 * (1 - open_u), inner=put(0, 0, 0.55, shani(t, 'pray' if t < tm else 'stand', glow=0.3 + 0.5 * open_u))))
    s.append(door_bits(700, 1200, clamp((t - tbreak) / 1.0)))
    s.append(put(260, 1840, 0.9, hanuman(t, pose='point' if t < tbreak + 0.4 else 'namaste', look=4)))
    over = ''
    if t > tm: over += tag('शनि देव मुक्त', 540, 300, popscale(t, tm), 56) + tick(540, 470, popscale(t, tm + 0.3), 0.7)
    return S.frame('lanka', t, ''.join(s), over)


def scene_head(t):
    a, b = SC['head']['start'], SC['head']['end']
    tk, ts, tok = when('कष्ट', 'head'), when('सिर'), when('ठीक है')
    s = [lanka_bg(t, 'g_hd')]
    hx, hy, hs = 330, 1840, 0.95
    s.append(put(hx, hy, hs, hanuman(t, pose='namaste' if t > tok else 'stand', look=4)))
    jump = ease((t - ts - 0.4) / 1.0)
    if jump <= 0:
        s.append(put(780, 1840, 0.8, shani(t, 'raise' if t > tk else 'stand', look=-4, glow=0.5)))
    else:
        sx = 780 + (hx - 780) * jump; sy = 1840 + (hy - hs * 790 - 1840) * jump - 300 * math.sin(jump * math.pi)
        sc = 0.8 + (0.3 - 0.8) * jump
        s.append(put(sx, sy, sc, shani(t, 'stand', glow=0.5)))
    over = tag('कष्ट', 780, 560, popscale(t, tk) * (1 - clamp((t - ts + 0.2) / 0.3)), 52)
    if t > ts: over += tag('सिर पर', 540, 300, popscale(t, ts), 56)
    if t > tok: over += tag('ठीक है', 540, 440, popscale(t, tok), 52)
    return S.frame('head', t, ''.join(s), over)


def scene_rocks(t):
    a, b = SC['rocks']['start'], SC['rocks']['end']
    tc, tch, tu = when('चट्टानें'), when('चोट'), when('उतर गए')
    s = [sky('#2A0A1C', '#6E1A2A', '#C2452E', 'g_rk'), '<path d="M0 1450 L200 1200 L380 1380 L600 1150 L820 1400 L1080 1250 V1600 H0Z" fill="#4A1A24"/>',
         '<rect x="0" y="1550" width="1080" height="370" fill="#3A1418"/>']
    hit = abs(math.sin((t - a) * 3.2)) if t > tc - 0.3 else 0
    hx, hy, hs = 470, 1860, 1.0
    s.append(put(hx, hy - 30 * hit, hs, hanuman(t, pose='carry', look=0, mouth='open', shake=0.3 if t > tc else 0)))
    if t > tc - 0.3: s.append(rocks(t, hx, hy - 820, 7, 6))
    s.append(tree(880, 1600, 0.8, t, '#4A6A2A'))
    off = ease((t - tu) / 1.0)
    if off < 1:
        s.append(shani_on_head(t, hx + 500 * off, hy - hs * 790 - 30 * hit + 1000 * off * off - 200 * math.sin(off * math.pi), 0.3, wobble=1.0 if t > tch else 0.2))
    else:
        s.append(put(880, 1860, 0.7, shani(t, 'stand', look=-4)))
    over = tag('चट्टानें और पेड़', 540, 300, popscale(t, tc), 52)
    if t > tch: over += tag('शनि को चोट', 540, 440, popscale(t, tch), 52)
    return S.frame('rocks', t, ''.join(s), over)


def scene_vow(t):
    a, b = SC['vow']['start'], SC['vow']['end']
    tn, tv, tbh, tvc = when('कष्ट नहीं दे सकता'), when('वर'), when('भक्तों'), when('वचन', 'vow')
    s = [sky(*SKY, 'g_vw'), f'<circle cx="540" cy="900" r="{300+20*math.sin(t*2):.0f}" fill="url(#sunglow)"/>', '<rect x="0" y="1300" width="1080" height="620" fill="#8A4A2A"/>']
    s.append(put(300, 1840, 0.95, hanuman(t, pose='namaste' if t > tbh else 'stand', look=4)))
    s.append(put(780, 1840, 0.88, shani(t, 'pray' if t < tvc else 'raise', look=-4, glow=0.5)))
    over = tag('कष्ट नहीं दे सकता', 540, 300, popscale(t, tn) * (1 - clamp((t - tbh + 0.3) / 0.3)), 50)
    if t > tv and t < tbh - 0.3: over += tag('वर माँगिए', 540, 440, popscale(t, tv), 52)
    if t > tbh - 0.3:
        over += tag('मेरे भक्तों को कष्ट नहीं', 540, 300, popscale(t, tbh - 0.3), 50)
        for i, x in enumerate((160, 920)):
            over += put(x, 1000, 0.35, woman(t, ['#E6B88E', '#C98F62'][i], ['#3E8E5A', '#8E4AA6'][i], '#E2A93B', pose='namaste', seed=i)) if popscale(t, tbh + 0.2 * i) > 0.5 else ''
    if t > tvc: over += tag('वचन', 540, 460, popscale(t, tvc), 60) + tick(540, 640, popscale(t, tvc + 0.3), 0.7)
    return S.frame('vow', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    th = when('हनुमान जी', 'answer')
    s = [temple_bg(t, 'g_an')]
    s.append(f'<circle cx="540" cy="1250" r="{320+14*math.sin(t*3):.0f}" fill="url(#halo)"/>')
    s.append(put(540, 1760, 0.85, hanuman(t, pose='stand', look=0)))
    for i, x in enumerate((140, 940)):
        s.append(diya(x, 1700, 1.6, t, seed=i))
    if t > th:
        for i, x in enumerate((230, 850)):
            s.append(put(x, 1860, 0.6, woman(t, ['#E6B88E', '#C98F62'][i], ['#3E8E5A', '#8E4AA6'][i], '#E2A93B', pose='namaste', look=(4 if i == 0 else -4), seed=i)))
    over = day_card(540, 340, popscale(t, a + 0.3))
    if t > th: over += tag('हनुमान पूजा', 540, 580, popscale(t, th), 54)
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'folk': scene_folk, 'ravana': scene_ravana, 'narada': scene_narada, 'prison': scene_prison,
          'lanka': scene_lanka, 'head': scene_head, 'rocks': scene_rocks, 'vow': scene_vow, 'answer': scene_answer}
