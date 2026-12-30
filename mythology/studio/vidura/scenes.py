import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f, stars, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_ab = _load('abscenes', '/home/claude/abhimanyu/scenes.py')
_kh = _load('khscenes', '/home/claude/kharmas/scenes.py')
_sk = _load('skscenes', '/home/claude/shakuntala/scenes.py')
dhritarashtra, sanjaya, army = _vs.dhritarashtra, _vs.sanjaya, _vs.army
court_bg, dice_board, pandavas = _dr.court_bg, _dr.dice_board, _dr.pandavas
rishi, baby, throne = _pr.rishi, _pr.baby, _pr.throne
yudhishthira, donkey, bird = _ab.yudhishthira, _kh.donkey, _sk.bird

S = Story('/home/claude/vidura/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# temple palette (brand.yaml): Hastinapura palace; the morning video (the four yugas) used vishnu
SKY = ('#3A2E2A', '#7A6250', '#D9B07A')
GROUND, ACCENT = '#8A6A4A', '#E8C060'
NIGHT = ('#140E10', '#2E2420', '#5A4634')


# ---------------- characters and props (reusable) ----------------
def vidura(t, pose='stand', look=0, glow=0.0):
    """Vidura: elder counsellor in pale grey-blue, white beard, simple turban, no crown. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>' if glow else ''
    return g + asura(t, '#D9A877', '#9AB0C8', pose, beard=True, headwear='turban', seed=12, look=look)


def duryodhana(t, pose='stand', look=0, expr='calm'):
    """Duryodhana as a grown prince: dark red cloth, gold crown. Feet at 0,0."""
    return asura(t, '#D9A877', '#8E1B2A', pose, headwear='crown', expr=expr, seed=13, look=look)


def palace(t, gid, night=False):
    s = [sky(*(NIGHT if night else SKY), gid)]
    s.append(f'<rect x="0" y="1200" width="1080" height="720" fill="{"#3A2A22" if night else GROUND}"/>')
    for i in range(6): s.append(f'<rect x="0" y="{1200+i*60}" width="1080" height="4" fill="#000" opacity=".15"/>')
    for x in (90, 990):
        s.append(f'<rect x="{x-45}" y="240" width="90" height="960" fill="#C9A27A" stroke="{O}" stroke-width="5"/><rect x="{x-65}" y="220" width="130" height="40" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    s.append('<path d="M45 240 Q540 60 1035 240" fill="none" stroke="#E2A93B" stroke-width="18"/>')
    if night:
        s.append(f'<g><circle cx="540" cy="520" r="110" fill="#2A2030" stroke="{O}" stroke-width="6"/>'
                 f'<circle cx="560" cy="500" r="40" fill="#FFF6D8"/><circle cx="575" cy="490" r="36" fill="#2A2030"/></g>')
    return ''.join(s)


def lamp_row(t, y=1220):
    return ''.join(diya(180 + i * 240, y, 1.4, t, seed=i) for i in range(4))


def word_list(x, y, items, k_list, size=50, col='#FFE7B0', fill='#3C2668', cols=2, dx=460, dy=130):
    g = ''
    for i, (txt, k) in enumerate(zip(items, k_list)):
        if k <= 0: continue
        cx = x + (i % cols - (cols - 1) / 2) * dx
        cy = y + (i // cols) * dy
        w = _f(size).getlength(txt) + 60
        g += (f'<g transform="translate({cx:.0f} {cy:.0f}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="{-size*1.0:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="26" fill="{fill}" stroke="#FFD54A" stroke-width="5"/>'
              f'<text y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{txt}</text></g>')
    return g


def gate(x, y, s, t, label, k=1.0):
    """A dark doorway with flames inside: a 'gate of hell'."""
    if k <= 0: return ''
    fl = ''.join(f'<path d="M{-50+i*50} 0 Q{-70+i*50} {-90-20*math.sin(t*8+i):.0f} {-50+i*50} {-160-30*math.sin(t*6+i):.0f} Q{-30+i*50} {-90:.0f} {-50+i*50} 0Z" fill="url(#flame)" opacity=".9"/>' for i in range(3))
    return (f'<g transform="translate({x},{y}) scale({s*k:.2f})"><path d="M-120 0 L-120 -260 Q0 -360 120 -260 L120 0Z" fill="#1A0E10" stroke="#C9A27A" stroke-width="16"/>'
            f'{fl}<text y="90" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="70" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">{label}</text></g>')


def village(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s:.2f})"><rect x="-70" y="-90" width="140" height="90" fill="#C99A6A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-95 -85 L0 -170 L95 -85Z" fill="#B8863A" stroke="{O}" stroke-width="5"/><rect x="-18" y="-55" width="36" height="55" fill="#5A3A2A"/></g>')


def number_badge(x, y, k, n):
    if k <= 0: return ''
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><circle r="80" fill="#FFD54A" stroke="#1A1030" stroke-width="8"/>'
            f'<text y="34" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="100" fill="#2B1055">{n}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tq = when('कीमत', 'hook')
    s = [palace(t, 'g_hk')]
    s.append(throne(320, 1500, 0.8))
    s.append(put(320, 1800, 0.8, dhritarashtra(t, look=4)))
    s.append(put(780, 1800, 0.8, vidura(t, 'raise', look=-5, glow=0.3)))
    if t > tq:
        k = popscale(t, tq)
        s.append(f'<text x="540" y="{900-20*math.sin(t*3):.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{200*k:.0f}" fill="#FFD54A" stroke="#1A1030" stroke-width="10" paint-order="stroke">?</text>')
    over = tag('विदुर की सलाह', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tq) / 0.3)), 76, '#FFD54A')
    over += tag('कीमत पूरे कुल ने चुकाई', 540, 330, popscale(t, tq), 58)
    return S.frame('hook', t, ''.join(s), over)


def scene_who(t):
    a, b = SC['who']['start'], SC['who']['end']
    tb, t3 = when('भाई', 'who'), when('तीन बार')
    s = [palace(t, 'g_wh')]
    if t < tb:
        s.append(put(260, 1800, 0.74, rishi(t, 'stand', look=5, glow=0.3)))
        s.append(put(820, 1800, 0.7, maid(t, 0, pose='namaste', look=-5)))
        k = clamp((t - a - 1.5) / 0.8)
        s.append(f'<g opacity="{k:.2f}">' + put(540, 1800, 0.62, vidura(t, 'pray', glow=0.4)) + '</g>')
    else:
        s.append(put(240, 1800, 0.74, dhritarashtra(t, look=4)))
        s.append(put(540, 1800, 0.74, vidura(t, 'stand', look=0)))
        s.append(put(840, 1800, 0.74, asura(t, '#F2D3B0', '#F4F1EA', 'stand', headwear='crown', seed=14, look=-4)))  # Pandu, pale
        for i in range(3):
            s.append(number_badge(300 + i * 240, 1000, popscale(t, t3 + i * 0.35), i + 1))
    over = tag('व्यास और दासी के पुत्र', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tb) / 0.3)), 58)
    over += tag('धृतराष्ट्र, विदुर, पांडु', 540, 330, popscale(t, tb) * (1 - clamp((t - t3) / 0.3)), 58)
    over += tag('तीन सलाह', 540, 330, popscale(t, t3), 80, '#FFD54A')
    return S.frame('who', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    tc, tv, tm = when('गधे', 'birth'), when('त्याग'), when('मोह')
    s = [palace(t, 'g_bt', night=t > tc)]
    s.append(number_badge(130, 780, popscale(t, a + 0.2), 1))
    cry = 1.0 if tc < t < tv else 0.2
    s.append(f'<circle cx="540" cy="1360" r="{160+20*math.sin(t*6):.0f}" fill="url(#halo)" opacity=".5"/>')
    s.append(baby(540, 1380, 1.4, cry=cry, t=t))
    if tc < t < tv:
        s.append(put(170, 1780, 0.7, donkey(t, run=0.0, flip=1)))
        for i in range(4):
            col = ['#B8B0C0', '#C8B8A0', '#B8B0C0', '#D0C0A8'][i]
            s.append(bird(260 + i * 180, 760 + 40 * math.sin(t * 2 + i), 1.3, t, i, col))
    if t > tv:
        s.append(put(240, 1800, 0.78, dhritarashtra(t, look=4)))
        s.append(put(840, 1800, 0.78, vidura(t, 'raise', look=-5)))
    over = tag('दुर्योधन का जन्म', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tc) / 0.3)), 66)
    over += tag('अपशकुन', 540, 330, popscale(t, tc) * (1 - clamp((t - tv) / 0.3)), 80, '#FFD54A')
    over += tag('कुल के लिए एक का त्याग', 540, 330, popscale(t, tv) * (1 - clamp((t - tm) / 0.3)), 56)
    over += tag('मोह जीता', 540, 330, popscale(t, tm), 80, '#FFD54A')
    over += source_card('आदि पर्व, खंड 115', clamp((t - tv) / 0.4) * (1 - clamp((t - tm) / 0.3)), 560)
    return S.frame('birth', t, ''.join(s), over)


def scene_dice(t):
    a, b = SC['dice']['start'], SC['dice']['end']
    tf, tr, ty = when('फूट'), when('भाग्य'), when('युधिष्ठिर', 'dice')
    s = [court_bg(t, 'g_dc', 'gold')]
    s.append(number_badge(130, 780, popscale(t, a + 0.2), 2))
    s.append(dice_board(540, 1520, t, 1.0 if t < ty else 0.3))
    s.append(put(250, 1800, 0.76, dhritarashtra(t, look=4)))
    if t < ty:
        s.append(put(790, 1800, 0.76, vidura(t, 'raise' if t < tr else 'stand', look=-5)))
        if t > tf:
            k = clamp((t - tf) / 0.5)
            s.append(f'<path d="M540 1100 l-30 60 l40 20 l-30 70" fill="none" stroke="#FF6A3D" stroke-width="14" stroke-linecap="round" opacity="{k:.2f}"/>')
    else:
        u = ease(clamp((t - ty) / 2.0))
        s.append(put(790 + 340 * u, 1800 - 12 * abs(math.sin(t * 6)), 0.76, vidura(t, 'stand', look=5)))
        s.append(f'<g opacity="{u:.2f}">' + put(1300 - 450 * u, 1800, 0.7, yudhishthira(t, 'stand', look=-5)) + '</g>')
    over = tag('द्यूत से पहले', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tf) / 0.3)), 70)
    over += tag('भाइयों में फूट, कुल का नाश', 540, 330, popscale(t, tf) * (1 - clamp((t - tr) / 0.3)), 54, '#FFD54A')
    over += tag('भाग्य के भरोसे', 540, 330, popscale(t, tr), 66)
    over += source_card('सभा पर्व, खंड 56', clamp((t - tr) / 0.4) * (1 - clamp((t - ty) / 0.3)), 560)
    return S.frame('dice', t, ''.join(s), over)


def scene_night(t):
    a, b = SC['night']['start'], SC['night']['end']
    ts, tn = when('संजय', 'night'), when('नींद', 'night')
    s = [palace(t, 'g_nt', night=True), lamp_row(t, 1230)]
    s.append(number_badge(130, 780, popscale(t, a + 0.2), 3))
    if t < tn:
        u = ease(clamp((t - ts) / 1.5))
        s.append(put(300, 1800, 0.8, dhritarashtra(t, look=4)))
        s.append(put(1150 - 380 * u, 1800 - 12 * abs(math.sin(t * 6)) * (1 - u), 0.76, sanjaya(t, 'namaste' if u >= 1 else 'stand', look=-5)))
        if t > ts + 2:
            s.append(f'<g transform="translate(770 1080) scale({popscale(t, ts+2):.2f})"><rect x="-90" y="-60" width="180" height="120" rx="10" fill="#F4E4C1" stroke="{O}" stroke-width="5"/><path d="M-90 -60 L0 10 L90 -60" fill="none" stroke="{O}" stroke-width="5"/></g>')
    else:
        sway = 6 * math.sin(t * 2.2)
        s.append(f'<g transform="rotate({sway:.1f} 400 1800)">' + put(400, 1800, 0.8, dhritarashtra(t, look=4)) + '</g>')
        u = ease(clamp((t - when('बुलवाया')) / 1.6))
        s.append(f'<g opacity="{u:.2f}">' + put(1100 - 300 * u, 1800, 0.78, vidura(t, 'pray', look=-5)) + '</g>')
        for i in range(3):
            uu = ((t - tn) * 0.5 + i / 3) % 1
            s.append(f'<text x="{560+60*uu:.0f}" y="{1000-200*uu:.0f}" font-family="{FONT}" font-weight="700" font-size="70" fill="#FFD54A" opacity="{1-uu:.2f}" stroke="#1A1030" stroke-width="6" paint-order="stroke">?</text>')
    over = tag('युद्ध से पहले की रात', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - ts) / 0.3)), 62)
    over += tag('संजय का संदेश, कल सभा में', 540, 330, popscale(t, ts) * (1 - clamp((t - tn) / 0.3)), 52)
    over += tag('नींद नहीं आई', 540, 330, popscale(t, tn), 74, '#FFD54A')
    over += source_card('उद्योग पर्व, प्रजागर पर्व', clamp((t - tn) / 0.4) * (1 - clamp((t - tn - 3) / 0.4)), 560)
    return S.frame('night', t, ''.join(s), over)


def scene_sleep(t):
    a, b = SC['sleep']['start'], SC['sleep']['end']
    words = ['चोर', 'कामी', 'धन', 'असफल', 'बलवान']
    labels = ['चोर', 'कामी', 'धन खो चुका', 'असफल', 'बलवान से पीड़ित']
    tl = when('दूसरों के धन')
    s = [palace(t, 'g_sl', night=True), lamp_row(t, 1230)]
    s.append(put(250, 1800, 0.76, dhritarashtra(t, look=4)))
    s.append(put(830, 1800, 0.76, vidura(t, 'raise', look=-5)))
    ks = [popscale(t, when(w, 'sleep')) * (1 - clamp((t - tl) / 0.3)) for w in words]
    s.append(word_list(540, 640, labels, ks, size=50, cols=2, dx=440, dy=140))
    if t > tl:
        k = popscale(t, tl)
        s.append(f'<g transform="translate(540 820) scale({k:.2f})"><circle r="150" fill="#3A2A22" stroke="#FFD54A" stroke-width="8"/>'
                 f'<circle cx="-30" cy="10" r="60" fill="#F2C230" stroke="{O}" stroke-width="6"/><circle cx="30" cy="-20" r="60" fill="#F2C230" stroke="{O}" stroke-width="6"/>'
                 f'<text x="120" y="-90" font-family="{FONT}" font-weight="700" font-size="120" fill="#FFD54A" stroke="#1A1030" stroke-width="8" paint-order="stroke">?</text></g>')
    over = tag('किसे नींद नहीं आती', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tl) / 0.3)), 62, '#FFD54A')
    over += tag('दूसरों के धन का लोभ?', 540, 330, popscale(t, tl), 60)
    return S.frame('sleep', t, ''.join(s), over)


def scene_niti(t):
    a, b = SC['niti']['start'], SC['niti']['end']
    t6, tg = when('छह दोष'), when('नरक के द्वार')
    words = ['नींद', 'तंद्रा', 'भय', 'क्रोध', 'आलस्य', 'टालने']
    labels = ['नींद', 'तंद्रा', 'भय', 'क्रोध', 'आलस्य', 'टालना']
    tk = when('लोभ', 'niti') - 1.6
    s = [palace(t, 'g_nt2', night=True), lamp_row(t, 1230)]
    if t < t6:
        s.append(f'<circle cx="540" cy="1300" r="{360+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".6"/>')
        s.append(put(540, 1800, 0.82, vidura(t, 'raise', glow=0.4)))
    elif t < tk:
        s.append(put(830, 1800, 0.7, vidura(t, 'raise', look=-5)))
        ks = [popscale(t, when(w, 'niti')) for w in words]
        s.append(word_list(400, 640, labels, ks, size=56, cols=2, dx=340, dy=150))
        for i, k in enumerate(ks):
            if t > when(words[i], 'niti') + 0.6:
                cx = 400 + (i % 2 - 0.5) * 340; cy = 640 + (i // 2) * 150
                s.append(f'<path d="M{cx-110:.0f} {cy-10:.0f} L{cx+110:.0f} {cy-10:.0f}" stroke="#FF6A3D" stroke-width="10" stroke-linecap="round"/>')
    else:
        s.append(gate(240, 1300, 1.0, t, 'काम', popscale(t, tk)))
        s.append(gate(540, 1300, 1.0, t, 'क्रोध', popscale(t, tk + 0.6)))
        s.append(gate(840, 1300, 1.0, t, 'लोभ', popscale(t, when('लोभ', 'niti'))))
    over = tag('विदुर नीति', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - t6) / 0.3)), 84, '#FFD54A')
    over += tag('छह दोष छोड़ो', 540, 330, popscale(t, t6) * (1 - clamp((t - tk) / 0.3)), 70)
    over += tag('नरक के तीन द्वार', 540, 330, popscale(t, tg), 66, '#FFD54A')
    return S.frame('niti', t, ''.join(s), over)


def scene_share(t):
    a, b = SC['share']['start'], SC['share']['end']
    th, tv = when('न्यायपूर्ण'), when('कुछ गाँव')
    s = [palace(t, 'g_sh')]
    s.append(put(250, 1800, 0.76, dhritarashtra(t, look=4)))
    s.append(put(830, 1800, 0.76, vidura(t, 'raise' if t > th else 'stand', look=-5, glow=0.3)))
    if t > th and t < tv:
        k = popscale(t, th)
        s.append(f'<g transform="translate(540 1000) scale({k:.2f})"><circle r="170" fill="#F2C230" stroke="{O}" stroke-width="8"/>'
                 f'<path d="M0 0 L0 -170 A170 170 0 0 1 147 85Z" fill="#E8913A" stroke="{O}" stroke-width="6" transform="rotate({8*math.sin(t*2):.1f})"/></g>')
    if t > tv:
        for i in range(5):
            k = popscale(t, tv + i * 0.25)
            s.append(f'<g opacity="{k:.2f}">' + village(200 + i * 170, 1180 + 30 * (i % 2), 0.9 * k) + '</g>')
    over = tag('सबसे बड़ी सलाह', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - th) / 0.3)), 72, '#FFD54A')
    over += tag('पांडवों का हिस्सा लौटाओ', 540, 330, popscale(t, th) * (1 - clamp((t - tv) / 0.3)), 58, '#FFD54A')
    over += tag('कुछ गाँव ही दे दो', 540, 330, popscale(t, tv), 64)
    return S.frame('share', t, ''.join(s), over)


def scene_refuse(t):
    a, b = SC['refuse']['start'], SC['refuse']['end']
    td = when('धर्म', 'refuse')
    s = [palace(t, 'g_rf')]
    s.append(throne(330, 1500, 0.8))
    s.append(put(330, 1800, 0.8, dhritarashtra(t, look=4)))
    s.append(put(640, 1800, 0.66, duryodhana(t, 'stand', look=-4)))
    s.append(f'<g opacity=".8">' + put(900, 1800, 0.6, vidura(t, 'stand', look=-5)) + '</g>')
    if t > td:
        k = popscale(t, td)
        s.append(f'<g transform="translate(540 900) scale({k:.2f})"><rect x="-260" y="-80" width="520" height="150" rx="30" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
                 f'<text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#5A2A10">धर्म = विजय</text></g>')
    over = tag('पुत्र को नहीं छोड़ सकता', 540, 330, popscale(t, a + 0.3), 58, '#FFD54A')
    over += source_card('उद्योग पर्व, खंड 39', clamp((t - a - 0.6) / 0.4) * (1 - clamp((t - td) / 0.3)), 560)
    return S.frame('refuse', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tw = when('कुरुक्षेत्र', 'end')
    if t < tw - 1.2:
        s = [palace(t, 'g_en')]
        s.append(put(330, 1800, 0.8, dhritarashtra(t, look=4)))
        s.append(put(760, 1800, 0.8, vidura(t, 'pray', look=-5)))
        for i in range(3):
            s.append(number_badge(300 + i * 240, 980, popscale(t, a + 0.4 + i * 0.3), i + 1))
            if t > a + 1.6 + i * 0.3:
                x = 300 + i * 240
                s.append(f'<path d="M{x-60} 920 L{x+60} 1040 M{x+60} 920 L{x-60} 1040" stroke="#C8202E" stroke-width="16" stroke-linecap="round"/>')
    else:
        s = [sky('#2A1A14', '#7A3A1E', '#D9803A', 'g_en2'), '<path d="M0 1250 L260 1170 L560 1240 L820 1160 L1080 1230 V1400 H0Z" fill="#3A2A22" opacity=".7"/>', f'<rect x="0" y="1380" width="1080" height="540" fill="{GROUND}"/>']
        s.append(army(t, -40, 330, 1450, 2, '#C8362E', 3, 1, 0.8))
        s.append(army(t, 750, 1120, 1450, 2, '#2F6FB5', 4, -1, 0.8))
    over = tag('सुनी, पर मानी नहीं', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - tw + 1.2) / 0.3)), 66, '#FFD54A')
    over += tag('कुरुक्षेत्र', 540, 330, popscale(t, tw - 1.2), 84, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'who': scene_who, 'birth': scene_birth, 'dice': scene_dice, 'night': scene_night, 'sleep': scene_sleep,
          'niti': scene_niti, 'share': scene_share, 'refuse': scene_refuse, 'end': scene_end}
