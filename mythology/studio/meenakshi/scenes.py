import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dh = _load('dhscenes', '/home/claude/dhruva/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_mk = _load('mkscenes', '/home/claude/markandeya/scenes.py')
_sr = _load('srscenes', '/home/claude/shivaratri/scenes.py')
_nc = _load('ncscenes', '/home/claude/nachiketa/scenes.py')
vis, throne, palace_bg_dh = _dh.vis, _pr.throne, _dh.palace_bg
king, queen, indra, tree = _pr.king, _pr.queen, _pr.indra, _pr.tree
brahma, yajna, lotus = _br.brahma, _br.yajna, _br.lotus
kailash_bg, fire_pit = _hh.kailash_bg, _hh.fire_pit
gopuram, deva = _mk.gopuram, _mk.deva
bow_arrow, horse = _sr.bow_arrow, _nc.horse

S = Story('/home/claude/meenakshi/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# devi palette (brand.yaml); vishnu was used for the previous video
SKY = ('#3A0A14', '#8E1B2A', '#D9363E')
GROUND, ACCENT = '#5A1A2A', '#F2C230'
NIGHT = ('#1A0610', '#3A0A14', '#8E1B2A')
WARM = ('#8E1B2A', '#D9363E', '#F2B07A')
MK_SKIN = '#6FAE7E'   # Meenakshi's emerald complexion in Madurai iconography


# ---------------- characters (reusable) ----------------
def meenakshi(t, pose='stand', crown=True, bow=False, glow=0.0, **kw):
    """Meenakshi (Tadatakai): green skin, red silk, gold border. Feet at 0,0. bow=True puts a bow in her right hand."""
    g = woman(t, MK_SKIN, '#C8202E', '#E2A93B', pose=pose, crown=crown, glow=glow, **kw)
    if bow: g += bow_arrow(110, -470, 1.3, -90, draw=0.0, arrow=False)
    return g


def parrot(x, y, s, t):
    b = 4 * math.sin(t * 5)
    return (f'<g transform="translate({x:.0f},{y+b:.0f}) scale({s})"><ellipse cx="0" cy="0" rx="34" ry="48" fill="#3EAE4A" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="8" cy="-50" r="26" fill="#3EAE4A" stroke="{O}" stroke-width="5"/><path d="M28 -52 Q48 -46 34 -30Z" fill="#E8402A" stroke="{O}" stroke-width="4"/>'
            f'<circle cx="14" cy="-56" r="5" fill="{O}"/><path d="M-20 40 L-40 110 L-4 50Z" fill="#2E8E3A" stroke="{O}" stroke-width="4"/></g>')


def malayadhwaja(t, pose='stand', **kw): return king(t, pose, **kw)
def kanchanamala(t, **kw): return queen(t, **kw)
def sumati(t, pose='stand', **kw): return asura(t, '#C98F62', '#2E6B4A', pose, beard=True, headwear='turban', seed=4, **kw)
def soldier(t, i, pose='stand'): return asura(t, ['#B07A50', '#C98F62', '#A06A48'][i % 3], ['#8E1B2A', '#3A2A4A', '#5A3A1A'][i % 3], pose, headwear='turban', seed=i + 7)
def shiva(t, **kw): return shiva_stand(t, **kw)


def madurai_bg(t, gid, cols=WARM):
    s = [sky(*cols, gid), f'<path d="M0 1180 Q540 1140 1080 1180 V1920 H0Z" fill="#B88A5A"/>']
    s.append(gopuram(200, 1190, 0.7) + gopuram(880, 1190, 0.7))
    s.append(gopuram(540, 1210, 1.0))
    s.append(f'<rect x="0" y="1480" width="1080" height="440" fill="#9A6A40" opacity=".45"/>')
    return ''.join(s)


def palace(t, gid, cols=WARM):
    return palace_bg_dh(t, gid).replace(f'id="{gid}"', f'id="{gid}"')


def garland(x0, x1, y, t, n=9):
    g = f'<path d="M{x0} {y} Q{(x0+x1)/2} {y+90+6*math.sin(t*2):.0f} {x1} {y}" fill="none" stroke="#F7A01E" stroke-width="16" stroke-dasharray="2 20" stroke-linecap="round"/>'
    return g


def petals(t, seed=1, n=20):
    r = random.Random(seed); g = ''
    for i in range(n):
        x0 = r.uniform(0, 1080); sp = r.uniform(80, 160); ph = r.uniform(0, 1)
        y = ((t * sp + ph * 1900) % 1900) - 60
        x = x0 + 30 * math.sin(t * 2 + i)
        g += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="12" ry="7" fill="{["#F7A8C8", "#F7C21E", "#E8402A"][i % 3]}" transform="rotate({(t*90+i*40)%360:.0f} {x:.0f} {y:.0f})"/>'
    return g


def army(t, x0, y, s, n, gap, walk=0.0):
    g = ''
    for i in range(n):
        g += put(x0 + i * gap, y + 6 * abs(math.sin(t * 6 + i)) * walk, s, soldier(t, i))
    return g


# ---------------- scenes ----------------
def scene_hook(t):
    s = [madurai_bg(t, 'g_hk', NIGHT), stars(t, 4, 50, 700)]
    s.append(f'<circle cx="540" cy="1280" r="{360+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".6"/>')
    s.append(put(380, 1600, 0.5, meenakshi(t, 'namaste')))
    s.append(place(700, 1640, 0.6, shiva(t, look=-4)))
    s.append(petals(t, 2, 16))
    over = tag('मीनाक्षी कल्याणम', 540, 520, popscale(t, when('मीनाक्षी')), 64, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_yajna(t):
    a = SC['yajna']['start']
    tp, tno, ty = when('पांड्य'), when('कोई संतान'), when('यज्ञ', 'yajna')
    s = [palace(t, 'g_yj')]
    s.append(put(300, 1620, 0.46, malayadhwaja(t, 'pray' if t > ty else 'stand', look=4)))
    s.append(put(780, 1620, 0.46, kanchanamala(t, pose='namaste' if t > ty else 'stand', look=-4, mouth='sad' if tno < t < ty else 'smile')))
    if t > ty:
        k = ease(clamp((t - ty) / 0.8))
        s.append(f'<g opacity="{k:.2f}">' + yajna(540, 1540, t, 1.0) + '</g>')
        s.append(f'<circle cx="540" cy="1400" r="{160+20*math.sin(t*6):.0f}" fill="url(#fireglow)" opacity="{k:.2f}"/>')
    over = source_card('तिरुविलैयाडल पुराणम', popscale(t, a + 0.2) * (1 - clamp((t - tp + 0.3) / 0.3)), 420)
    over += tag('राजा मलयध्वज, रानी कांचनमाला', 540, 420, popscale(t, tp) * (1 - clamp((t - tno + 0.3) / 0.3)), 50)
    over += tag('कोई संतान नहीं', 540, 420, popscale(t, tno) * (1 - clamp((t - ty + 0.3) / 0.3)), 60, '#FFB0A0')
    over += tag('पुत्र के लिए यज्ञ', 540, 420, popscale(t, ty), 60)
    return S.frame('yajna', t, ''.join(s), over)


def scene_birth(t):
    a = SC['birth']['start']
    tag_, tg, t3, tak, tpa = when('अग्नि'), when('गोद'), when('तीन स्तन'), when('आकाशवाणी'), when('पति')
    s = [palace(t, 'g_bh')]
    s.append(put(250, 1620, 0.46, malayadhwaja(t, 'pray', look=4)))
    s.append(put(820, 1620, 0.46, kanchanamala(t, pose='hold' if t > tg else 'namaste', look=-4)))
    s.append(yajna(540, 1540, t, 1.0))
    s.append(f'<circle cx="540" cy="1400" r="{200+30*math.sin(t*6):.0f}" fill="url(#fireglow)"/>')
    up = ease(clamp((t - tag_) / 1.5))
    mv = ease(clamp((t - tg + 0.8) / 1.0))
    cx, cy = 540 + 230 * mv, 1500 - 220 * up + 190 * mv
    if t > tag_:
        s.append(f'<circle cx="{cx:.0f}" cy="{cy-150:.0f}" r="{120*up:.0f}" fill="url(#halo)"/>')
        s.append(put(cx, cy, (0.22 - 0.04 * mv) * up, meenakshi(t, crown=False)))
    if t > tak:
        u = ease(clamp((t - tak) / 1.0))
        s.append(f'<path d="M540 200 L540 {200+600*u:.0f}" stroke="url(#beam)" stroke-width="160" opacity=".8"/>')
        s.append(sparkles(t, seed=8, n=12, area=(300, 780, 200, 900)))
    over = tag('यज्ञ की अग्नि से बालिका', 540, 420, popscale(t, tag_) * (1 - clamp((t - t3 + 0.3) / 0.3)), 56, '#FFD54A')
    over += tag('तीन स्तन', 540, 420, popscale(t, t3) * (1 - clamp((t - tak + 0.3) / 0.3)), 62)
    over += tag('आकाशवाणी: पुत्र की तरह पालो', 540, 420, popscale(t, tak) * (1 - clamp((t - tpa + 0.3) / 0.3)), 50)
    over += tag('पति से मिलते ही तीसरा गायब', 540, 420, popscale(t, tpa), 50, '#FFD54A')
    return S.frame('birth', t, ''.join(s), over)


def target(x, y, s, hit=0.0):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-8" y="0" width="16" height="260" fill="#6A4A2E" stroke="{O}" stroke-width="4"/>'
    for r, c in ((90, '#F4F1EA'), (64, '#D9363E'), (38, '#F4F1EA'), (16, '#D9363E')):
        g += f'<circle cx="0" cy="0" r="{r}" fill="{c}" stroke="{O}" stroke-width="4"/>'
    if hit > 0: g += f'<line x1="0" y1="0" x2="{150*hit:.0f}" y2="-20" stroke="{O}" stroke-width="10"/><line x1="0" y1="0" x2="{150*hit:.0f}" y2="-20" stroke="#E9E2D0" stroke-width="5"/>'
    return g + '</g>'


def scene_queen(t):
    a = SC['queen']['start']
    tn, tbow, tr, tm, tf = when('तडातकै'), when('धनुष'), when('रानी', 'queen'), when('मीनाक्षी', 'queen'), when('मछली')
    s = []
    if t < tr - 0.2:
        s.append(sky(*WARM, 'g_qn') + f'<path d="M0 1200 Q540 1160 1080 1200 V1920 H0Z" fill="#6B8F3A"/>')
        s.append(tree(120, 1210, 0.9, t, '#3E7A4A') + tree(980, 1210, 0.8, t, '#3E7A4A'))
        if t < tbow:
            s.append(put(540, 1620, 0.3, meenakshi(t, crown=False)))
        else:
            k = clamp((t - tbow) / 2.4)
            s.append(target(880, 1260, 0.8, hit=1.0 if k > 0.45 else 0))
            if k < 0.5:
                s.append(put(380, 1620, 0.44, meenakshi(t, crown=False, look=6, bow=True)))
                if k > 0.3:
                    ax = 470 + 1200 * (k - 0.3)
                    s.append(f'<line x1="{ax:.0f}" y1="1405" x2="{ax+120:.0f}" y2="1400" stroke="{O}" stroke-width="10"/>')
            else:
                rx = 1100 - 900 * ease(clamp((k - 0.5) / 0.5))
                s.append(horse(rx, 1500, 1.3, t))
                s.append(put(rx + 10, 1470, 0.3, meenakshi(t, crown=False, look=6)))
    else:
        s.append(palace(t, 'g_qn2'))
        s.append(throne(540, 1640, 0.9))
        s.append(put(540, 1600, 0.46, meenakshi(t, 'bless', bow=False)))
        s.append(f'<circle cx="540" cy="1260" r="{220+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".5"/>')
        if t > tm:
            k = popscale(t, tf)
            s.append(f'<g transform="translate(540 820) scale({k:.2f})"><path d="M-160 0 Q0 -120 160 0 Q0 120 -160 0Z" fill="#F4F1EA" stroke="{O}" stroke-width="7"/>'
                     f'<circle r="54" fill="#2E211B"/><circle cx="-14" cy="-16" r="14" fill="#FFF"/>'
                     f'<path d="M160 0 L230 -50 L230 50Z" fill="#F4F1EA" stroke="{O}" stroke-width="6" opacity=".9"/></g>')
    over = tag('तडातकै', 540, 420, popscale(t, tn) * (1 - clamp((t - tbow + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('धनुष और घुड़सवारी', 540, 420, popscale(t, tbow) * (1 - clamp((t - tr + 0.3) / 0.3)), 60)
    over += tag('मदुरै की रानी', 540, 420, popscale(t, tr) * (1 - clamp((t - tm + 0.3) / 0.3)), 64)
    over += tag('मीनाक्षी: मछली जैसी आँखें', 540, 420, popscale(t, tm), 54, '#FFD54A')
    return S.frame('queen', t, ''.join(s), over)


def scene_conquest(t):
    a = SC['conquest']['start']
    ts, td, ti = when('सुमति'), when('दिग्विजय'), when('इंद्र', 'conquest')
    s = [sky(*SKY, 'g_cq'), f'<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="{GROUND}"/>']
    w = (t - a) * 60
    for i in range(4):
        fx = (i * 320 - w) % 1400 - 160
        s.append(f'<path d="M{fx:.0f} 1200 L{fx+80:.0f} 1060 L{fx+160:.0f} 1200Z" fill="#7A2A3A" stroke="{O}" stroke-width="4" opacity=".7"/>')
    s.append(army(t, 40, 1640, 0.3, 4, 120, walk=1.0))
    s.append(horse(700, 1480, 1.5, t))
    s.append(put(710, 1440, 0.34, meenakshi(t, look=6, bow=True)))
    if t > ts - 0.2 and t < ti:
        s.append(put(520, 1640, 0.38, sumati(t, look=6)))
    if t > ti:
        k = ease(clamp((t - ti) / 1.0))
        s.append(f'<g opacity="{k:.2f}">' + put(1000 - 80 * k, 1640, 0.38, indra(t, 'pray', look=-6)) + '</g>')
    over = tag('मंत्री सुमति', 540, 420, popscale(t, ts) * (1 - clamp((t - td + 0.3) / 0.3)), 60)
    over += tag('दिग्विजय', 540, 420, popscale(t, td) * (1 - clamp((t - ti + 0.3) / 0.3)), 70, '#FFD54A')
    over += tag('इंद्र भी हारे', 540, 420, popscale(t, ti), 64)
    return S.frame('conquest', t, ''.join(s), over)


def scene_kailash(t):
    a = SC['kailash']['start']
    tk, tsa, tg, tl, tv, tpv = when('कैलाश', 'kailash'), when('सामने'), when('गायब', 'kailash'), when('लजा'), when('वर'), when('पार्वती')
    s = [kailash_bg(t, 'g_kl', 'dusk')]
    w = ease(clamp((t - a) / 2.5))
    shy = t > tl
    s.append(army(t, -200 + 200 * w, 1700, 0.26, 3, 110, walk=1.0 - w))
    s.append(put(220 + 120 * w, 1640, 0.46, meenakshi(t, 'namaste' if shy else 'stand', bow=not shy, look=6, glow=0.6 * ease(clamp((t - tpv) / 1.0)))))
    if t > tsa - 0.4:
        k = ease(clamp((t - tsa + 0.4) / 1.0))
        s.append(f'<circle cx="760" cy="1280" r="{320*k:.0f}" fill="url(#halo)" opacity=".7"/>')
        s.append(f'<g opacity="{k:.2f}">' + place(760, 1660, 0.6, shiva(t, look=-4)) + '</g>')
    if t > tg:
        u = clamp((t - tg) / 1.0)
        if u < 1: s.append(f'<circle cx="{340}" cy="1400" r="{80*(1-u)+10:.0f}" fill="url(#aglow)" opacity="{1-u:.2f}"/>')
    if shy:
        for i in range(2):
            s.append(f'<circle cx="{320+i*44}" cy="1300" r="12" fill="#F27A9A" opacity=".6"/>')
        s.append(petals(t, 5, 10))
    over = tag('कैलाश', 540, 420, popscale(t, tk) * (1 - clamp((t - tg + 0.3) / 0.3)), 70)
    over += tag('पहली भेंट', 540, 420, popscale(t, tg) * (1 - clamp((t - tv + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('यही मेरे वर हैं', 540, 420, popscale(t, tv) * (1 - clamp((t - tpv + 0.3) / 0.3)), 62)
    over += tag('देवी पार्वती का रूप', 540, 420, popscale(t, tpv), 60, '#FFD54A')
    return S.frame('kailash', t, ''.join(s), over)


def scene_promise(t):
    a, b = SC['promise']['start'], SC['promise']['end']
    tm = when('मदुरै', 'promise')
    s = [kailash_bg(t, 'g_pm', 'gold')]
    s.append(place(760, 1660, 0.6, shiva(t, look=-4)))
    w = ease(clamp((t - tm) / 2.0))
    s.append(put(330 - 500 * w, 1640, 0.46, meenakshi(t, 'namaste' if w == 0 else 'stand', walk=1.0 if w > 0 else 0.0, look=-6)))
    s.append(f'<g transform="translate(560 900) scale({popscale(t, a + 0.3):.2f})"><circle r="70" fill="#F7C21E" stroke="{O}" stroke-width="6"/><circle r="40" fill="none" stroke="{O}" stroke-width="6"/></g>')
    over = tag('विवाह का वचन', 540, 420, popscale(t, a + 0.2), 64, '#FFD54A')
    return S.frame('promise', t, ''.join(s), over)


def scene_wedding(t):
    a = SC['wedding']['start']
    ts, tb, tv, th = when('सुंदरेश्वर'), when('ब्रह्मा', 'wedding'), when('विष्णु', 'wedding'), when('हाथ', 'wedding')
    s = [madurai_bg(t, 'g_wd')]
    s.append(garland(0, 1080, 300, t) + garland(0, 1080, 420, t + 1))
    if t < tb - 0.2:
        w = ease(clamp((t - a) / 3.0))
        s.append(place(1180 - 440 * w, 1660, 0.6, shiva(t, look=-4)))
        for i in range(3):
            s.append(put(1280 - 440 * w + i * 140, 1660, 0.34, deva(t, i, 'pray')))
        s.append(put(300, 1640, 0.46, meenakshi(t, 'namaste', look=6)))
        s.append(put(110, 1640, 0.4, kanchanamala(t, look=6)))
    else:
        s.append(fire_pit(540, 1560, t))
        s.append(put(330, 1640, 0.46, meenakshi(t, 'give' if t > th else 'namaste', look=6)))
        s.append(place(760, 1660, 0.6, shiva(t, look=-4)))
        s.append(put(150, 1500, 0.34, brahma(t, 'stand', look=4)))
        if t > tv - 0.2:
            k = ease(clamp((t - tv + 0.2) / 0.8))
            s.append(f'<g opacity="{k:.2f}">' + put(910, 1500, 0.36, vis(t, pose='reach')) + '</g>')
        if t > th:
            s.append(f'<circle cx="540" cy="1380" r="{90+10*math.sin(t*4):.0f}" fill="url(#halo)"/>')
            s.append(petals(t, 9, 24))
    over = tag('सुंदरेश्वर', 540, 560, popscale(t, ts) * (1 - clamp((t - tb + 0.3) / 0.3)), 70, '#FFD54A')
    over += tag('ब्रह्मा के मंत्र', 540, 560, popscale(t, tb) * (1 - clamp((t - tv + 0.3) / 0.3)), 60)
    over += tag('विष्णु ने बहन का हाथ दिया', 540, 560, popscale(t, tv), 56)
    return S.frame('wedding', t, ''.join(s), over)


def scene_rule(t):
    a = SC['rule']['start']
    tsp, tr = when('सुंदर पांड्य'), when('राज', 'rule')
    s = [palace(t, 'g_rl')]
    s.append(throne(380, 1650, 0.8) + throne(720, 1650, 0.8))
    s.append(put(380, 1600, 0.44, meenakshi(t, 'bless')))
    s.append(place(720, 1640, 0.56, shiva(t, look=-2)))
    s.append(parrot(250, 1220, 0.9, t))
    s.append(sparkles(t, seed=14, n=12, area=(200, 880, 600, 1200)))
    over = tag('सुंदर पांड्य', 540, 420, popscale(t, tsp) * (1 - clamp((t - tr + 0.3) / 0.3)), 70, '#FFD54A')
    over += tag('मदुरै पर राज', 540, 420, popscale(t, tr), 66)
    return S.frame('rule', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    tc = when('चित्तिरई')
    s = [madurai_bg(t, 'g_en', NIGHT), stars(t, 7, 40, 700)]
    for i in range(7):
        x = 90 + i * 150
        s.append(f'<circle cx="{x}" cy="{1250+10*math.sin(t*3+i):.0f}" r="18" fill="#FFE38A" opacity="{0.6+0.4*math.sin(t*4+i):.2f}"/>')
    s.append(put(380, 1620, 0.46, meenakshi(t, 'namaste')))
    s.append(place(700, 1660, 0.6, shiva(t, look=-4)))
    s.append(petals(t, 11, 18))
    over = source_card('तिरुविलैयाडल पुराणम, मदुरै परंपरा', popscale(t, a + 0.2) * (1 - clamp((t - tc + 0.3) / 0.3)), 420)
    over += tag('चित्तिरई: मीनाक्षी तिरुकल्याणम', 540, 420, popscale(t, tc), 52, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'yajna': scene_yajna, 'birth': scene_birth, 'queen': scene_queen, 'conquest': scene_conquest,
          'kailash': scene_kailash, 'promise': scene_promise, 'wedding': scene_wedding, 'rule': scene_rule, 'end': scene_end}
