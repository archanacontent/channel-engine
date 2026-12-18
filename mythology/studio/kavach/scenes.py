import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
_ab = _load('abscenes', '/home/claude/abhimanyu/scenes.py')
_kh = _load('khscenes', '/home/claude/kharmas/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_dg = _load('dgscenes', '/home/claude/durga/scenes.py')
_nk = _load('nkscenes', '/home/claude/nachiketa/scenes.py')
_lk = _load('lkscenes', '/home/claude/lakshmi/scenes.py')
_mn = _load('mnscenes', '/home/claude/meenakshi/scenes.py')
arjuna, army, soldier = _vs.arjuna, _vs.army, _vs.soldier
surya, indra, vajra, spear = _kh.surya, _pr.indra, _dg.vajra, _dg.spear
gold_heap, cow, house, petals = _nk.gold_heap, _lk.cow, _lk.house, _mn.petals
big_x, tick, shards = _ab.big_x, _ab.tick, _ab.shards

S = Story('/home/claude/kavach/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# surya palette (brand.yaml): Karna is Surya's son; the previous video used vishnu
SKY = ('#7A2A0A', '#E8702A', '#FFD27A')
GROUND, ACCENT = '#B8602A', '#FFF2C0'
NIGHT = ('#0E0820', '#2A1A48', '#4A2E6A')
DUSK = ('#3A1410', '#9A3A1E', '#E8902A')
HEAVEN = ('#2A3A7A', '#5A7AC8', '#BFD8F0')


# ---------------- characters and props (reusable) ----------------
def kavach(k=1.0, glow=0.0, t=0.0):
    """Karna's natural golden armour over an asura-style torso (feet at 0,0). k fades it."""
    if k <= 0: return ''
    g = f'<g opacity="{k:.2f}">'
    if glow > 0: g += f'<ellipse cx="0" cy="-500" rx="{170+10*math.sin(t*4):.0f}" ry="190" fill="url(#sunglow)" opacity="{glow:.2f}"/>'
    g += (f'<path d="M-88 -592 Q0 -615 88 -592 L80 -404 Q0 -380 -80 -404Z" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
          f'<path d="M-60 -560 Q0 -575 60 -560 M-66 -500 Q0 -515 66 -500 M-66 -445 Q0 -460 66 -445" fill="none" stroke="#B8862B" stroke-width="6"/>'
          f'<circle cx="0" cy="-520" r="30" fill="#FFE8A0" stroke="{O}" stroke-width="5"/>'
          + ''.join(f'<path d="M0 -520 L{46*math.cos(a):.0f} {-520+46*math.sin(a):.0f}" stroke="#E8702A" stroke-width="5"/>' for a in [i * math.pi / 4 for i in range(8)])
          + '<circle cx="0" cy="-520" r="14" fill="#E8702A"/>')
    return g + '</g>'


def kundal(k=1.0, t=0.0):
    """Karna's two golden ear-rings, at the asura head's ear positions."""
    if k <= 0: return ''
    sw = 4 * math.sin(t * 3)
    return ''.join(f'<g opacity="{k:.2f}" transform="rotate({sw:.1f} {x} -688)"><circle cx="{x}" cy="-650" r="34" fill="url(#sunglow)"/>'
                   f'<circle cx="{x}" cy="-650" r="22" fill="#F2C230" stroke="{O}" stroke-width="5"/><circle cx="{x}" cy="-650" r="9" fill="#E8302E"/></g>' for x in (-66, 66))


def karna(t, pose='stand', armour=1.0, earrings=1.0, glow=0.6, look=0, expr='calm', bow_k=0.0):
    """Karna, Surya's son: red cloth, crown, golden kavach and kundal (fade with armour / earrings). Feet at 0,0."""
    g = asura(t, '#C98F62', '#C8362E', pose, headwear='crown', expr=expr, seed=15, look=look)
    g += kavach(armour, glow * armour, t) + kundal(earrings, t)
    if bow_k > 0 and pose == 'stand': g += f'<g opacity="{bow_k:.2f}">{_vs.bow(-100, -398, 0.9)}</g>'
    return g


def kunti(t, pose='stand', glow=0.0): return woman(t, '#E6B88E', '#E8913A', '#E2A93B', pose=pose, crown=True, glow=glow)


def old_brahmin(t, pose='stand', look=0):
    """An old Brahmin: white dhoti, white beard, saffron head wrap, sacred thread. Feet at 0,0."""
    g = asura(t, '#E0B088', '#F4F1EA', pose, beard=True, headwear='turban', seed=23, look=look)
    return g + f'<path d="M-70 -590 L60 -410" stroke="#F4F1EA" stroke-width="7"/><path d="M-70 -590 L60 -410" stroke="{O}" stroke-width="2" opacity=".5"/>'


def ghatotkacha(t, pose='raise', look=0):
    """Ghatotkacha, Bhima's rakshasa son: dark skin, black cloth, crown, fierce face. Draw big."""
    return asura(t, '#6A4A5A', '#2A1A2A', pose, headwear='crown', expr='evil', seed=24, look=look)


def baby_kavach(x, y, s, t, glow=1.0):
    """Newborn Karna in a cloth, already wearing a tiny golden armour and ear-rings."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle r="{220*glow:.0f}" fill="url(#sunglow)"/>'
            f'<ellipse cx="0" cy="40" rx="120" ry="60" fill="#F4F1EA" stroke="{O}" stroke-width="5"/>'
            f'<ellipse cx="10" cy="8" rx="70" ry="44" fill="#F2C230" stroke="{O}" stroke-width="5"/><circle cx="10" cy="8" r="16" fill="#E8702A"/>'
            f'<circle cx="-78" cy="-14" r="46" fill="#D9A877" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-96 -20 q8 6 16 0 M-70 -20 q8 6 16 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-86 4 q8 6 16 0" fill="none" stroke="{O}" stroke-width="3"/>'
            f'<circle cx="-120" cy="0" r="12" fill="#F2C230" stroke="{O}" stroke-width="3"/><circle cx="-36" cy="0" r="12" fill="#F2C230" stroke="{O}" stroke-width="3"/></g>')


def deflect_arrows(t, x, y, t0, n=5, seed=3):
    """Arrows flying in at x,y from the right and bouncing off."""
    if t < t0: return ''
    r = random.Random(seed); g = ''
    for i in range(n):
        st = t0 + i * 0.5; u = t - st
        if u < 0 or u > 1.4: continue
        yy = y + r.uniform(-90, 90)
        if u < 0.5:
            px, py, ang = x + 600 * (1 - u / 0.5) + 60, yy, 180
        else:
            v = u - 0.5; px, py, ang = x + 60 + 300 * v, yy - 400 * v + 500 * v * v, 180 + 400 * v
        g += (f'<g transform="translate({px:.0f},{py:.0f}) rotate({ang:.0f})" opacity="{1 - max(0, u-1.0)/0.4:.2f}"><line x1="0" y1="0" x2="120" y2="0" stroke="{O}" stroke-width="9"/>'
              f'<line x1="0" y1="0" x2="120" y2="0" stroke="#C98A3A" stroke-width="5"/><path d="M0 0 L22 -11 L22 11Z" fill="#9AA4B8" stroke="{O}" stroke-width="3"/></g>')
        if 0.45 < u < 0.75: g += f'<circle cx="{x+60}" cy="{yy:.0f}" r="{60*(u-0.45)/0.3+10:.0f}" fill="none" stroke="#FFF2C0" stroke-width="6" opacity="{1-(u-0.45)/0.3:.2f}"/>'
    return g


def flying_spear(x0, y0, x1, y1, u, glow=1.0):
    """Indra's shakti in flight from x0,y0 to x1,y1 (u 0..1), glowing."""
    if u <= 0: return ''
    u = min(u, 1.0); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="110" fill="url(#sunglow)" opacity="{glow:.2f}"/>'
            f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f})">{spear(0, 60, 0.9)}</g>')


def shakti_icon(x, y, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="110" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
            f'<circle r="90" fill="url(#sunglow)"/><g transform="rotate(35)">{spear(0, 70, 0.5)}</g></g>')


def bubble(x, y, rx, ry, k, inner='', col='#2A1A48'):
    """Dream bubble with three small circles trailing down-left."""
    if k <= 0: return ''
    g = f'<g opacity="{min(1,k):.2f}">'
    for i, (dx, dy, r) in enumerate(((-rx*0.55, ry*1.05, 26), (-rx*0.7, ry*1.3, 18), (-rx*0.8, ry*1.5, 12))):
        g += f'<circle cx="{x+dx:.0f}" cy="{y+dy:.0f}" r="{r}" fill="{col}" stroke="#FFD54A" stroke-width="4"/>'
    g += f'<ellipse cx="{x}" cy="{y}" rx="{rx*k:.0f}" ry="{ry*k:.0f}" fill="{col}" opacity=".9" stroke="#FFD54A" stroke-width="6"/>'
    return g + inner + '</g>'


def sun_bg(t, gid, cols=SKY, sun=True, ground=True):
    s = [sky(*cols, gid)]
    if sun: s.append(f'<circle cx="780" cy="460" r="{260+10*math.sin(t*2):.0f}" fill="url(#sunglow)"/><circle cx="780" cy="460" r="90" fill="#FFE8A0" opacity=".95"/>')
    if ground:
        s.append(f'<path d="M0 1100 L260 1030 L540 1090 L820 1010 L1080 1080 V1300 H0Z" fill="{GROUND}" opacity=".75"/>')
        s.append('<rect x="0" y="1200" width="1080" height="720" fill="#6A3A1E"/>')
    return ''.join(s)


def heaven_bg(t, gid):
    s = [sky(*HEAVEN, gid)]
    for i, (x, y, sc) in enumerate(((180, 520, 1.3), (860, 380, 1.0), (600, 760, 0.9))):
        s.append(cloud(x + 30 * math.sin(t * 0.4 + i), y, sc))
    s.append(cloud(540, 1500, 4.2, '#F4EEFF'))
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    ti = when('इंद्र', 'hook')
    s = [sun_bg(t, 'g_hk')]
    s.append(put(540, 1820, 1.05, karna(t, 'stand', glow=1.0, look=0)))
    over = tag('कवच', 300, 1180, popscale(t, a + 0.6), 50) + tag('कुंडल', 800, 980, popscale(t, a + 1.0), 50)
    if t > ti:
        u = ease((t - ti) / 0.8)
        over += f'<g opacity="{u:.2f}">{put(980 - 120*u, 900, 0.42, indra(t, "raise"))}</g>' + tag('इंद्र', 860, 380, popscale(t, ti), 52)
    return S.frame('hook', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    tk, ta = when('कुंती', 'birth'), when('अजेय')
    if t < when('यह कवच') - 0.2:
        s = [sun_bg(t, 'g_bt', ground=False), '<rect x="0" y="1300" width="1080" height="620" fill="#7A4A2A"/>']
        beam = clamp((t - when('सूर्य देव', 'birth')) / 0.8)
        if beam > 0: s.append(f'<path d="M700 460 L860 460 L700 1500 L360 1500Z" fill="url(#ray)" opacity="{beam:.2f}"/>')
        s.append(put(330, 1820, 0.9, kunti(t)))
        bk = popscale(t, when('कवच', 'birth'))
        if bk > 0: s.append(baby_kavach(700, 1500, 1.1 * bk, t))
        over = source_card('महाभारत, आदि पर्व', popscale(t, a + 0.3), y=300)
        over += tag('कुंती', 330, 840, popscale(t, tk), 48) + tag('सूर्य देव', 780, 680, popscale(t, when('सूर्य देव', 'birth')), 48)
        over += tag('कवच और कुंडल', 700, 1260, popscale(t, when('कुंडल', 'birth')), 46)
        return S.frame('birth', t, ''.join(s), over)
    s = [sun_bg(t, 'g_bt2')]
    s.append(army(t, 700, 1080, 1220, 2, '#5A3A8A', 4, -1, 0.55))
    s.append(put(400, 1840, 1.0, karna(t, 'raise', glow=1.0, look=3)))
    s.append(deflect_arrows(t, 400, 1340, when('यह कवच') + 0.2, 6))
    over = tag('शरीर का हिस्सा', 540, 320, popscale(t, when('हिस्सा')), 52) + tag('अजेय', 540, 460, popscale(t, ta), 64)
    return S.frame('birth', t, ''.join(s), over)


def scene_indra(t):
    a, b = SC['indra']['start'], SC['indra']['end']
    ti, tar = when('इंद्र', 'indra'), when('अर्जुन', 'indra')
    s = [heaven_bg(t, 'g_in')]
    bob = 14 * math.sin(t * 1.6)
    s.append(put(540 if t < tar - 0.2 else 360, 1520 + bob, 0.95, indra(t, 'raise' if t > ti else 'stand')))
    s.append(put(540 if t < tar - 0.2 else 360, 1520 + bob, 0.95, vajra(210, -800, 1.1, 20)))
    over = source_card('महाभारत, वन पर्व', popscale(t, a + 0.3), y=300)
    over += tag('वनवास का 13वाँ साल', 540, 470, popscale(t, when('तेरहवें')) * (1 - clamp((t - tar + 0.4) / 0.3)), 50)
    if t > tar - 0.2:
        u = ease((t - tar + 0.2) / 0.8)
        s.append(f'<g opacity="{u:.2f}">{put(780, 1560 + bob, 0.85, arjuna(t, "stand", look=-3))}</g>')
        over += tag('अर्जुन के पिता', 540, 470, popscale(t, tar + 0.3), 50)
        kk = popscale(t, when('हरा सके'))
        if kk > 0: over += put(920, 880, 0.34 * kk, karna(t, 'stand', look=-2)) + tag('कर्ण', 920, 560, kk, 40)
    return S.frame('indra', t, ''.join(s), over)


def scene_dream(t):
    a, b = SC['dream']['start'], SC['dream']['end']
    ts, tb = when('सपने'), when('ब्राह्मण', 'dream')
    s = [sky(*NIGHT, 'g_dr'), stars(t, 6, 80, 1000), '<rect x="0" y="1380" width="1080" height="540" fill="#2A1A2A"/>']
    s.append('<rect x="120" y="1370" width="840" height="90" rx="20" fill="#6A3A2A" stroke="#1A1030" stroke-width="5"/>')
    breath = 4 * math.sin(t * 2)
    s.append(f'<g transform="translate(660 1390) rotate(-90) translate(0 {breath:.1f})">{put(0, 0, 0.62, karna(t, "stand", glow=0.3))}</g>')
    k = clamp((t - ts + 0.4) / 0.6)
    inner = put(560, 1000, 0.62, surya(t, 'raise')) if t < tb - 0.2 else ''
    if t > tb - 0.2:
        inner = put(440, 960, 0.55, old_brahmin(t, 'raise')) + put(680, 860, 0.55, kavach(1.0, 0.6, t)) + big_x(680, 560, popscale(t, when('मत देना')), 0.9)
    s.append(bubble(560, 680, 400, 380, k, inner))
    over = tag('सपना', 220, 250, popscale(t, ts), 52)
    over += tag('ब्राह्मण = इंद्र', 540, 250, popscale(t, tb), 52) if t > tb else ''
    return S.frame('dream', t, ''.join(s), over)


def scene_vow(t):
    a, b = SC['vow']['start'], SC['vow']['end']
    td, ta, tsh = when('दान', 'vow'), when('असत्य'), when('अचूक शक्ति', 'vow')
    s = [sun_bg(t, 'g_vw', cols=DUSK)]
    s.append(put(330, 1820, 0.95, karna(t, 'raise' if t < ta else 'stand', look=4)))
    s.append(put(790, 1820, 0.85, surya(t, 'stand' if t < tsh else 'raise', look=-4)))
    over = tag('दान में मना नहीं', 540, 300, popscale(t, td), 54)
    if t > ta - 0.1:
        over += tag('मृत्यु', 280, 470, popscale(t, ta - 0.6), 44) + f'<text x="540" y="486" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#FFF2C0" stroke="#1A1030" stroke-width="8" paint-order="stroke" opacity="{clamp((t-ta+0.4)/0.3):.2f}">&lt;</text>' + tag('असत्य', 800, 470, popscale(t, ta), 52)
    if t > tsh - 0.2:
        over = tag('बदले में', 540, 300, popscale(t, tsh - 0.2), 50) + shakti_icon(540, 560, popscale(t, tsh)) + tag('अचूक शक्ति', 540, 740, popscale(t, tsh + 0.3), 52)
    return S.frame('vow', t, ''.join(s), over)


def scene_brahmin(t):
    a, b = SC['brahmin']['start'], SC['brahmin']['end']
    tg, tv, tc, tr, tk = when('सोना'), when('गाँव'), when('गायें'), when('राज्य'), when('कवच', 'brahmin')
    s = [sun_bg(t, 'g_br')]
    u = ease((t - a) / 2.0)
    s.append(put(1180 - 360 * u, 1840, 0.9, old_brahmin(t, 'raise' if t > tk else 'stand', look=-4)))
    s.append(put(290, 1840, 0.9, karna(t, 'raise' if tg < t < tk else 'stand', look=4)))
    over = tag('ब्राह्मण वेश', 540, 280, popscale(t, a + 0.3) * (1 - clamp((t - tg + 0.3) / 0.3)), 52)
    items = [(gold_heap(0, 30, 1.0, t), 'सोना', tg), (house(0, 60, 0.45) if True else '', 'गाँव', tv), (cow(0, 0, 0.6), 'गायें', tc), (crown_card(), 'राज्य', tr)]
    for i, (inner, w, t0) in enumerate(items):
        k = popscale(t, t0)
        if k <= 0: continue
        x, y = 180 + i * 240, 520
        crossed = clamp((t - tk) / 0.4)
        over += f'<g transform="translate({x},{y}) scale({k*0.9:.2f})"><circle r="105" fill="#FFF6E6" stroke="{O}" stroke-width="6"/><g transform="scale(.75)">{inner}</g></g>'
        over += tag(w, x, y + 150, k, 40)
        if crossed > 0: over += f'<path d="M{x-70} {y-70} L{x-70+140*crossed:.0f} {y-70+140*crossed:.0f}" stroke="#E8302E" stroke-width="16" stroke-linecap="round"/>'
    if t > tk:
        over += tag('सिर्फ कवच और कुंडल', 540, 300, popscale(t, tk), 52)
    return S.frame('brahmin', t, ''.join(s), over)


def crown_card():
    return (f'<path d="M-60 30 L-66 -60 L-30 -30 L0 -90 L30 -30 L66 -60 L60 30Z" fill="#E2A93B" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="0" cy="-30" r="12" fill="#D0353A" stroke="{O}" stroke-width="3"/>')


def scene_deal(t):
    a, b = SC['deal']['start'], SC['deal']['end']
    tsh, tgive, tone, tret = when('अचूक शक्ति', 'deal'), when('इंद्र ने शक्ति'), when('एक', 'deal'), when('लौट आएगी')
    s = [sun_bg(t, 'g_dl', sun=False), f'<circle cx="760" cy="900" r="{340+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{clamp((t-tgive+0.6)/0.6):.2f}"/>']
    s.append(put(290, 1840, 0.9, karna(t, 'raise' if t < tgive else 'stand', look=4)))
    reveal = clamp((t - tgive + 0.6) / 0.6)
    if reveal < 1: s.append(f'<g opacity="{1-reveal:.2f}">{put(780, 1840, 0.9, old_brahmin(t, "stand", look=-4))}</g>')
    if reveal > 0: s.append(f'<g opacity="{reveal:.2f}">{put(780, 1840, 0.9, indra(t, "raise"))}{put(780, 1840, 0.9, spear(210, -770, 1.2))}</g>')
    over = shakti_icon(540, 520, popscale(t, tsh)) * 1 if t < tgive else ''
    over += tag('अचूक शक्ति', 540, 300, popscale(t, tsh), 52) if t < tgive else tag('इंद्र', 780, 760, popscale(t, tgive), 52)
    if t > tone - 0.1:
        k = popscale(t, tone - 0.1)
        over += (f'<g transform="translate(540 470) scale({k:.2f})"><circle r="110" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
                 f'<text x="0" y="48" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="140" fill="#C8362E">1</text></g>')
        over += tag('सिर्फ एक शत्रु', 540, 650, k, 50)
    if t > tret:
        u = clamp((t - tret) / 1.0)
        over += f'<path d="M300 900 Q540 {700-200*u:.0f} 780 900" fill="none" stroke="#FFD54A" stroke-width="10" stroke-dasharray="20 14" opacity="{u:.2f}"/>' + tag('फिर लौट आएगी', 540, 820, popscale(t, tret), 44)
    return S.frame('deal', t, ''.join(s), over)


def scene_cut(t):
    a, b = SC['cut']['start'], SC['cut']['end']
    tu, tkd, tn, tf = when('उतारा'), when('कुंडल', 'cut'), when('कोई निशान'), when('फूल')
    s = [sun_bg(t, 'g_ct')]
    arm_u = ease((t - tu) / 1.4)
    ear_u = ease((t - tkd) / 1.0)
    s.append(put(330, 1840, 0.95, karna(t, 'stand', armour=1.0 if arm_u <= 0 else 0.0, earrings=1.0 if ear_u <= 0 else 0.0, look=4)))
    s.append(put(820, 1840, 0.9, indra(t, 'stand', look=-4)))
    if arm_u > 0:
        # armour travels from Karna's torso to Indra's hands
        x = 330 + (700 - 330) * arm_u; y = 1840 - 0.95 * 0 - 120 * math.sin(arm_u * math.pi)
        s.append(put(x, y, 0.95, kavach(1.0, 1.0, t)))
    if ear_u > 0:
        for i, ex in enumerate((-66, 66)):
            sx, sy = 330 + 0.95 * ex, 1840 - 0.95 * 650
            x = sx + (800 + ex * 0.6 - sx) * ear_u; y = sy - 160 * math.sin(ear_u * math.pi) + (1840 - 0.95 * 430 - sy) * ear_u
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="22" fill="#F2C230" stroke="{O}" stroke-width="5"/><circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#E8302E"/>')
    over = tag('बिना दर्द दिखाए', 540, 300, popscale(t, a + 0.4) * (1 - clamp((t - tn + 0.3) / 0.3)), 54)
    if t > tn - 0.2: over += tag('कोई निशान नहीं', 540, 300, popscale(t, tn), 56) + tick(540, 500, popscale(t, tn + 0.4), 0.9)
    if t > tf - 0.3: s.append(petals(t - tf, 5, 26))
    return S.frame('cut', t, ''.join(s), over)


def scene_later(t):
    a, b = SC['later']['start'], SC['later']['end']
    tg, tn = when('घटोत्कच'), when('नहीं बचा')
    s = [sky(*NIGHT, 'g_lt'), stars(t, 8, 60, 900), '<rect x="0" y="1240" width="1080" height="680" fill="#2A1A2A"/>']
    s.append(army(t, 0, 420, 1250, 2, '#C8362E', 5, 1, 0.5))
    throw = when('चलाई')
    fall = ease((t - throw - 1.0) / 0.9)
    s.append(f'<g transform="rotate({75*fall:.0f} 820 1860) translate({-200*fall:.0f} {-60*fall:.0f})">{put(820, 1860, 1.25, ghatotkacha(t, "evil" if fall < 0.05 else "stand", look=-4))}</g>')
    s.append(put(260, 1860, 0.85, karna(t, 'raise' if t < throw else 'stand', armour=0, earrings=0, look=4)))
    if t < throw: s.append(put(260, 1860, 0.85, spear(210, -770, 1.2)))
    if t < throw + 1.05: s.append(flying_spear(260 + 180, 1860 - 700, 800, 1860 - 1000, clamp((t - throw) / 1.0)))
    over = source_card('महाभारत, द्रोण पर्व', popscale(t, a + 0.3), y=300) + tag('घटोत्कच', 820, 470, popscale(t, tg), 50)
    if t > throw + 1.0 and t < throw + 1.3: over += f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{0.6*(1-(t-throw-1.0)/0.3):.2f}"/>'
    if t > tn - 0.6:
        over = shakti_icon(540, 520, popscale(t, tn - 0.6)) + big_x(660, 420, popscale(t, tn), 0.7) + tag('अर्जुन के लिए अस्त्र नहीं', 540, 300, popscale(t, tn - 0.6), 48)
    return S.frame('later', t, ''.join(s), over)


def scene_answer(t):
    a, b = SC['answer']['start'], SC['answer']['end']
    td, tc, tv = when('दान', 'answer'), when('चेतावनी'), when('वचन', 'answer')
    s = [sun_bg(t, 'g_an', cols=DUSK)]
    s.append(f'<g opacity="{0.25+0.15*math.sin(t):.2f}">{put(540, 1380, 1.4, surya(t, "stand", glow=0.7))}</g>')
    s.append(put(540, 1860, 1.0, karna(t, 'stand', armour=0, earrings=0, look=0)))
    over = tag('दान', 540, 300, popscale(t, td), 64)
    if t > tc: over += tag('चेतावनी के बाद भी', 540, 440, popscale(t, tc), 50)
    if t > tv: over += tag('वचन नहीं तोड़ा', 540, 580, popscale(t, tv), 58)
    return S.frame('answer', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'birth': scene_birth, 'indra': scene_indra, 'dream': scene_dream, 'vow': scene_vow,
          'brahmin': scene_brahmin, 'deal': scene_deal, 'cut': scene_cut, 'later': scene_later, 'answer': scene_answer}
