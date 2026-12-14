import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, shiva_meditate, place, diya, cloud, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_vn = _load('vnscenes', '/home/claude/vinayaka/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_vr = _load('vrscenes', '/home/claude/vrinda/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
kartikeya, vel, peacock, parvati, garland = _vn.kartikeya, _vn.vel, _vn.peacock, _vn.parvati, _vn.garland
brahma, kailash_bg, flames, deva = _br.brahma, _hh.kailash_bg, _vr.flames, _nk.deva

S = Story('/home/claude/skanda/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# shiva palette (brand.yaml); devi was used for the previous video
SKY = ('#141238', '#2E2260', '#5A3A7A')
GROUND, ACCENT = '#3E3A6A', '#9AD8F0'
WAR = ('#2A0E1E', '#5A1A3A', '#A23A4A')


# ---------------- characters (reusable) ----------------
def taraka(t, pose='evil', look=0):
    """Tarakasura: dark violet skin, maroon dhoti, tall crown, evil brows. Feet at 0,0."""
    return asura(t, '#4A3A7A', '#7A1A2A', pose, headwear='crown', expr='evil', seed=7, look=look)


def _face(dx, dy, s, t, look=0, seed=0):
    sk = '#F2C79A'
    blink = ((t + seed) % 3.7) < 0.12
    eyes = ''.join((f'<path d="M{ex-11} 0 q11 7 22 0" fill="none" stroke="{O}" stroke-width="4"/>' if blink else
                    f'<ellipse cx="{ex}" cy="0" rx="10" ry="9" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="0" r="5" fill="{O}"/>')
                   for ex in (-22, 22))
    return (f'<g transform="translate({dx},{dy}) scale({s})"><ellipse cx="0" cy="0" rx="60" ry="68" fill="{sk}" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-54 -38 L-58 -100 L-28 -74 L0 -118 L28 -74 L58 -100 L54 -38Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-60 -28 Q0 -52 60 -28" fill="none" stroke="#3B2A22" stroke-width="14" stroke-linecap="round"/>{eyes}'
            f'<path d="M-12 40 q12 5 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/></g>')


def shanmukha(t, pose='stand', look=0, spear=True):
    """Kartikeya with six faces: five behind the main one, the main face from kartikeya(). Feet at 0,0."""
    extra = (_face(0, -850, 0.72, t, look, 1) + _face(-100, -690, 0.8, t, look, 2) + _face(100, -690, 0.8, t, look, 3)
             + _face(-180, -680, 0.66, t, look, 4) + _face(180, -680, 0.66, t, look, 5))
    return extra + kartikeya(t, pose=pose, look=look, spear=spear)


def kamadeva(t, look=0):
    """Kamadeva: green dhoti, crown, a sugarcane bow with a flower arrow. Feet at 0,0."""
    g = asura(t, '#E8B88A', '#2E8B57', 'raise', headwear='crown', seed=3, look=look)
    g += (f'<path d="M210 -900 Q300 -770 210 -640" fill="none" stroke="#6A9A3A" stroke-width="14"/>'
          f'<line x1="210" y1="-900" x2="210" y2="-640" stroke="#FFF" stroke-width="3"/>'
          f'<circle cx="150" cy="-770" r="18" fill="#F06A9A" stroke="{O}" stroke-width="4"/>')
    return g


def reeds(t, y=1300, n=22, gold=0.0, seed=4):
    r = random.Random(seed); out = []
    col = '#6A9A3A' if gold < 0.5 else '#E2B84A'
    for i in range(n):
        x = i * 1080 / (n - 1) + r.uniform(-20, 20); h = r.uniform(260, 420); sw = 10 * math.sin(t * 1.6 + i)
        out.append(f'<path d="M{x:.0f} {y} Q{x+sw:.0f} {y-h*0.6:.0f} {x+sw*2:.0f} {y-h:.0f}" fill="none" stroke="{O}" stroke-width="12"/>'
                   f'<path d="M{x:.0f} {y} Q{x+sw:.0f} {y-h*0.6:.0f} {x+sw*2:.0f} {y-h:.0f}" fill="none" stroke="{col}" stroke-width="7"/>'
                   f'<ellipse cx="{x+sw*2:.0f}" cy="{y-h-20:.0f}" rx="10" ry="34" fill="#B88A4A" stroke="{O}" stroke-width="3"/>')
    return ''.join(out)


def krittika(t, i, **kw):
    return woman(t, ['#F2D3B0', '#E6B88E', '#D9A877'][i % 3], ['#E8913A', '#8E4AA6', '#2E7DBA', '#C8202E', '#2E8B57', '#F2C230'][i % 6], '#E2A93B', seed=i, **kw)


def baby(x, y, s, t, glow=1.0):
    b = 4 * math.sin(t * 3)
    return (f'<g transform="translate({x},{y+b:.0f}) scale({s})"><circle r="{160*glow:.0f}" fill="url(#halo)"/>'
            f'<ellipse cx="0" cy="40" rx="70" ry="50" fill="#F2E6C8" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="0" cy="-30" r="46" fill="#F2C79A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M-16 -30 q6 5 12 0 M4 -30 q6 5 12 0" fill="none" stroke="{O}" stroke-width="4"/><path d="M-8 -6 q8 5 16 0" fill="none" stroke="{O}" stroke-width="3"/></g>')


def svarga(t, gid, cols=SKY):
    s = [sky(*cols, gid), stars(t, 9, 60, 800)]
    for x, y, sc in ((180, 1120, 1.2), (900, 1100, 1.0), (540, 1180, 1.6)):
        s.append(cloud(x, y, sc, '#E8E4F8'))
    s.append('<g transform="translate(540 1150)"><rect x="-260" y="-420" width="520" height="420" fill="#E8D8A8" stroke="#2B1B3A" stroke-width="6"/>'
             '<path d="M-300 -420 L0 -600 L300 -420Z" fill="#E2A93B" stroke="#2B1B3A" stroke-width="6"/>'
             '<rect x="-80" y="-220" width="160" height="220" fill="#7A5A3A" stroke="#2B1B3A" stroke-width="5"/></g>')
    s.append(f'<rect x="0" y="1180" width="1080" height="740" fill="{GROUND}"/>')
    return ''.join(s)


def battle_bg(t, gid):
    s = [sky(*WAR, gid)]
    for i in range(8):
        x = (i * 160 + t * 40) % 1240 - 80
        s.append(f'<circle cx="{x:.0f}" cy="{1050-60*math.sin(i):.0f}" r="{90+20*math.sin(t+i):.0f}" fill="#3A1A2A" opacity=".55"/>')
    s.append('<path d="M0 1180 Q540 1120 1080 1180 V1920 H0Z" fill="#4A2A2A"/>')
    return ''.join(s)


def boon_card(n, text, x, y, k, col='#FFD54A'):
    if k <= 0: return ''
    w = _f(46).getlength(text) + 170
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="140" rx="30" fill="#2A1A4A" stroke="{col}" stroke-width="6"/>'
            f'<circle cx="{-w/2+70:.0f}" cy="0" r="46" fill="{col}" stroke="{O}" stroke-width="4"/><text x="{-w/2+70:.0f}" y="20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#2B1055">{n}</text>'
            f'<text x="{-w/2+125:.0f}" y="16" font-family="{FONT}" font-weight="700" font-size="46" fill="#FFF4D2">{text}</text></g>')


def shiva_at(x, y, s, t, kind='stand', eyes='open'):
    return place(x, y, s, shiva_stand(t, eyes=eyes) if kind == 'stand' else shiva_meditate(t, eyes=eyes))


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    tp = when('शिव का पुत्र')
    s = [battle_bg(t, 'g_hk')]
    s.append(put(330, 1800, 0.95, taraka(t, 'evil', look=6)))
    k = clamp((t - tp) / 0.6)
    s.append(f'<g opacity="{k:.2f}"><circle cx="820" cy="1300" r="{300*k:.0f}" fill="url(#halo)"/>' + put(820, 1800, 0.62, kartikeya(t, look=-6)) + '</g>')
    over = tag('तारकासुर', 330, 330, popscale(t, a + 0.4), 60, '#FF8A6A')
    over += tag('शिव का पुत्र?', 760, 470, popscale(t, tp), 58, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_today(t):
    a, b = SC['today']['start'], SC['today']['end']
    ts, tk, tm = when('स्कंद षष्ठी', 'today'), when('भगवान कार्तिकेय'), when('मुरुगन')
    s = [kailash_bg(t, 'g_td', 'dusk')]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".8"/>')
    s.append(put(560, 1820, 1.0, peacock(t, flap=0.6, rider=kartikeya(t, look=4))))
    for i, x in enumerate((110, 970)):
        s.append(diya(x, 1800, 1.2, t, seed=i))
    over = tag('स्कंद षष्ठी', 540, 300, popscale(t, ts), 72, '#FFD54A')
    over += tag('स्कंद, मुरुगन, सुब्रह्मण्य', 540, 450, popscale(t, tm), 50)
    over += tag('भगवान कार्तिकेय', 540, 450, popscale(t, tk) * (1 - clamp((t - tm + 0.3) / 0.3)), 54)
    return S.frame('today', t, ''.join(s), over)


def scene_tapas(t):
    a, b = SC['tapas']['start'], SC['tapas']['end']
    tt, tk = when('तारकासुर', 'tapas'), when('कठोर तपस्या')
    s = [sky('#1A0E2A', '#3A2A5A', '#7A4A6A', 'g_tp'), stars(t, 3, 70, 900)]
    s.append('<path d="M0 1200 Q540 1140 1080 1200 V1920 H0Z" fill="#3A2E3A"/>')
    s.append(_hh.fire_pit(540, 1560, t))
    s.append(put(540, 1500, 0.78, asura(t, '#4A3A7A', '#7A1A2A', 'pray', headwear='crown', seed=7)))
    k = clamp((t - tk - 1.0) / 1.2)
    if k > 0:
        s.append(f'<g opacity="{k:.2f}">' + put(860, 1260, 0.5, brahma(t, 'raise', look=-6, glow=0.8)) + '</g>')
    over = source_card('शिव पुराण, रुद्र संहिता', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - tt + 0.2) / 0.3)), 330)
    over += tag('तारकासुर', 540, 330, popscale(t, tt), 62, '#FF8A6A')
    over += tag('कठोर तपस्या', 540, 470, popscale(t, tk), 52)
    return S.frame('tapas', t, ''.join(s), over)


def scene_boon(t):
    a, b = SC['boon']['start'], SC['boon']['end']
    t1, t2 = when('पहला'), when('दूसरा')
    s = [sky('#1A0E2A', '#3A2A5A', '#7A4A6A', 'g_bn'), stars(t, 3, 70, 900)]
    s.append('<path d="M0 1200 Q540 1140 1080 1200 V1920 H0Z" fill="#3A2E3A"/>')
    s.append(put(260, 1300, 0.55, brahma(t, 'raise', look=6, glow=0.6)))
    s.append(put(760, 1800, 0.8, taraka(t, 'raise' if t < t2 else 'evil', look=-6)))
    over = source_card('शिव पुराण, पार्वती खंड 15', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - t1 + 0.2) / 0.3)), 330)
    over += boon_card('1', 'बल में कोई बराबर नहीं', 540, 330, popscale(t, t1))
    over += boon_card('2', 'मृत्यु: केवल शिव पुत्र से', 540, 500, popscale(t, t2))
    return S.frame('boon', t, ''.join(s), over)


def scene_why(t):
    a, b = SC['why']['start'], SC['why']['end']
    tt, tp = when('तपस्या', 'why'), when('पुत्र', 'why')
    s = [kailash_bg(t, 'g_wy', 'night')]
    s.append('<circle cx="540" cy="1250" r="420" fill="url(#blueaura)" opacity=".8"/>')
    s.append(shiva_at(540, 1720, 0.95, t, 'meditate', 'closed'))
    for i in range(10):
        u = ((t * 0.12 + i / 10) % 1)
        s.append(f'<circle cx="{100+i*95}" cy="{1500-900*u:.0f}" r="6" fill="#FFF" opacity="{0.6*math.sin(u*math.pi):.2f}"/>')
    over = tag('गहरी तपस्या', 540, 330, popscale(t, tt), 60)
    over += tag('कोई पुत्र नहीं', 540, 470, popscale(t, tp), 58, '#FFD54A')
    return S.frame('why', t, ''.join(s), over)


def scene_terror(t):
    a, b = SC['terror']['start'], SC['terror']['end']
    tl, ts = when('तीनों लोक'), when('स्वर्ग', 'terror')
    s = [svarga(t, 'g_tr', WAR)]
    u = clamp((t - ts) / 2.5)
    for i in range(3):
        s.append(put(420 + i * 150 - 700 * ease(u), 1820, 0.5, deva(t, i, 'pray')))
    s.append(put(860 - 200 * ease(clamp((t - tl) / 2)), 1820, 0.82, taraka(t, 'evil', look=-6)))
    over = tag('तीनों लोक जीते', 540, 300, popscale(t, tl), 58, '#FF8A6A')
    over += tag('स्वर्ग से निकाले देवता', 540, 440, popscale(t, ts), 50)
    return S.frame('terror', t, ''.join(s), over)


def scene_kama(t):
    a, b = SC['kama']['start'], SC['kama']['end']
    tk, te, tb = when('कामदेव'), when('तीसरे नेत्र'), when('भस्म')
    s = [kailash_bg(t, 'g_km', 'dusk')]
    s.append(shiva_at(330, 1720, 0.9, t, 'meditate', 'closed' if t < te - 0.4 else 'open'))
    burn = clamp((t - te) / 1.2)
    if burn > 0:
        fx, fy = 330, 1720 - 0.9 * 724
        L = ease(clamp((t - te) / 0.4))
        s.append(f'<line x1="{fx}" y1="{fy:.0f}" x2="{fx+(760-fx)*L:.0f}" y2="{fy+(1300-fy)*L:.0f}" stroke="#FFB040" stroke-width="{22*(1-0.5*burn):.0f}" stroke-linecap="round" opacity="{1-clamp((t-te-1.5)/0.5):.2f}"/>'
                 f'<circle cx="{fx}" cy="{fy:.0f}" r="30" fill="url(#fireglow)"/>')
    gone = clamp((t - te - 0.6) / 1.2)
    xk = 1300 - 540 * ease(clamp((t - tk + 0.4) / 1.4))
    if gone < 1:
        s.append(f'<g opacity="{1-gone:.2f}">' + put(xk, 1800, 0.62, kamadeva(t, look=-6)) + '</g>')
    if burn > 0:
        s.append(f'<g opacity="{1-clamp((t-te-2.6)/0.8):.2f}">' + flames(760, 1800, 260, t, 7, 380 * burn) + '</g>')
    if gone > 0.6:
        s.append(f'<ellipse cx="760" cy="1800" rx="140" ry="26" fill="#8A8A8A" opacity="{gone:.2f}"/>')
    over = tag('कामदेव', 760, 330, popscale(t, tk) * (1 - clamp((t - te + 0.3) / 0.3)), 60)
    over += tag('तीसरा नेत्र', 540, 330, popscale(t, te), 62, '#FFD54A')
    return S.frame('kama', t, ''.join(s), over)


def scene_parvati(t):
    a, b = SC['parvati']['start'], SC['parvati']['end']
    tv = when('विवाह', 'parvati')
    s = [kailash_bg(t, 'g_pv', 'gold')]
    if t < tv - 0.3:
        s.append(_hh.fire_pit(540, 1640, t))
        s.append(put(540, 1560, 0.78, parvati(t, pose='namaste')))
    else:
        s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".9"/>')
        s.append(shiva_at(380, 1800, 0.78, t, 'stand', 'open'))
        s.append(put(700, 1800, 0.72, parvati(t, pose='namaste', look=-4)))
        s.append(garland(540, 900, 520, clamp((t - tv) / 0.5)))
        s.append(_vn.petals(t, tv, seed=4, n=22))
    over = tag('पार्वती जी की तपस्या', 540, 300, popscale(t, a + 0.3) * (1 - clamp((t - tv + 0.3) / 0.3)), 56)
    over += tag('शिव पार्वती विवाह', 540, 300, popscale(t, tv), 62, '#FFD54A')
    return S.frame('parvati', t, ''.join(s), over)


def scene_birth(t):
    a, b = SC['birth']['start'], SC['birth']['end']
    ta, tg, tr, tk, tm, tn = when('अग्नि', 'birth'), when('गंगा', 'birth'), when('सरकंडों'), when('कृत्तिकाओं'), when('छह मुख'), when('कार्तिकेय', 'birth')
    s = [sky('#1A1440', '#3A4A8A', '#9AB8D8', 'g_bi')]
    s.append('<path d="M0 1180 Q540 1120 1080 1180 V1920 H0Z" fill="#3E5A3A"/>')
    s.append('<path d="M-40 1250 Q300 1200 540 1300 T1120 1280 V1400 Q760 1360 540 1420 T-40 1380Z" fill="url(#river)" stroke="#2B1B3A" stroke-width="4"/>')
    gold = clamp((t - tr) / 1.5)
    s.append(reeds(t, 1460, gold=gold))
    # the glow travels: fire, then river, then the reeds
    if t < tg:
        u = clamp((t - ta + 0.5) / 1.0)
        s.append(f'<circle cx="540" cy="600" r="{120*u:.0f}" fill="url(#fireglow)"/>' + flames(540, 700, 160, t, 5, 200 * u))
    elif t < tr:
        u = clamp((t - tg) / (tr - tg))
        s.append(f'<circle cx="{200+600*u:.0f}" cy="{1320+20*math.sin(t*3):.0f}" r="90" fill="url(#halo)"/>')
    if t >= tr and t < tm - 0.2:
        s.append(baby(540, 1400, 1.0 + 0.2 * clamp((t - tr) / 1), t))
    if t >= tk:
        for i in range(6):
            ang = math.pi * (0.15 + 0.7 * i / 5)
            k = clamp((t - tk - 0.15 * i) / 0.5)
            x, y = 540 - 420 * math.cos(ang), 1720 - 160 * math.sin(ang)
            s.append(f'<g opacity="{k:.2f}">' + put(x, y, 0.38, krittika(t, i, pose='namaste', look=4 if x < 540 else -4)) + '</g>')
    if t >= tm - 0.2:
        k = popscale(t, tm - 0.2)
        s.append('<circle cx="540" cy="1300" r="420" fill="url(#halo)"/>' + put(540, 1640, 0.55 * k, shanmukha(t, spear=False)))
    over = source_card('वाल्मीकि रामायण, बालकांड 37', clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - ta + 0.1) / 0.3)), 330)
    over += tag('अग्नि', 540, 330, popscale(t, ta) * (1 - clamp((t - tg + 0.2) / 0.3)), 60)
    over += tag('गंगा', 540, 330, popscale(t, tg) * (1 - clamp((t - tr + 0.2) / 0.3)), 60)
    over += tag('सरकंडों का वन', 540, 330, popscale(t, tr) * (1 - clamp((t - tk + 0.2) / 0.3)), 58)
    over += tag('छह कृत्तिकाएँ', 540, 330, popscale(t, tk) * (1 - clamp((t - tm + 0.2) / 0.3)), 58)
    over += tag('षण्मुख', 540, 330, popscale(t, tm) * (1 - clamp((t - tn + 0.2) / 0.3)), 62, '#FFD54A')
    over += tag('कार्तिकेय', 540, 330, popscale(t, tn), 70, '#FFD54A')
    return S.frame('birth', t, ''.join(s), over)


def scene_general(t):
    a, b = SC['general']['start'], SC['general']['end']
    tg = when('सेनापति')
    s = [svarga(t, 'g_ge')]
    s.append('<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1800, 0.72, shanmukha(t, 'raise' if t > tg else 'stand')))
    for i, x in enumerate((140, 300, 780, 940)):
        s.append(put(x, 1860, 0.42, deva(t, i, 'pray', look=6 if x < 540 else -6)))
    over = tag('देव सेनापति', 540, 300, popscale(t, tg), 66, '#FFD54A')
    return S.frame('general', t, ''.join(s), over)


def scene_fight(t):
    a, b = SC['fight']['start'], SC['fight']['end']
    tk, ts, tv = when('कुमार खंड'), when('शक्ति'), when('वध')
    s = [battle_bg(t, 'g_fi')]
    clash = math.sin(t * 6) * 20 * (1 - clamp((t - tv) / 0.3))
    fall = clamp((t - tv) / 0.8)
    s.append(f'<g transform="rotate({75*ease(fall):.1f} 800 1820)" opacity="{1-0.4*fall:.2f}">' + put(780 + clash, 1820, 0.8, taraka(t, 'evil', look=-6)) + '</g>')
    s.append(put(300 - clash, 1820, 0.74, shanmukha(t, 'stand', look=6, spear=False)))
    # the spear (shakti) flies at the asura
    if t >= ts:
        u = ease(clamp((t - ts) / max(0.3, tv - ts)))
        x, y = 400 + 360 * u, 1180 + 40 * u
        s.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate(90)">' + vel(0, 300, -300) + '</g>')
        if u >= 1:
            s.append(f'<circle cx="780" cy="1220" r="{160*clamp((t-tv)/0.4):.0f}" fill="url(#fireglow)" opacity="{1-clamp((t-tv-0.5)/0.6):.2f}"/>')
    else:
        s.append(vel(300 + 0.74 * 112, 1820 - 0.74 * 20, 1820 - 0.74 * 900))
    over = source_card('शिव पुराण, कुमार खंड', clamp((t - tk) / 0.4) * (1 - clamp((t - ts + 0.2) / 0.3)), 330)
    over += tag('शक्ति (भाला)', 540, 330, popscale(t, ts) * (1 - clamp((t - tv + 0.2) / 0.3)), 58, '#FFD54A')
    over += tag('तारकासुर वध', 540, 330, popscale(t, tv), 64, '#FFD54A')
    return S.frame('fight', t, ''.join(s), over)


def scene_meaning(t):
    a, b = SC['meaning']['start'], SC['meaning']['end']
    tw = when('वर', 'meaning')
    s = [svarga(t, 'g_mn')]
    s.append('<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".9"/>')
    s.append(put(540, 1800, 0.7, shanmukha(t, 'raise')))
    s.append(_vn.petals(t, a + 0.3, seed=6, n=20))
    over = boon_card('2', 'मृत्यु: केवल शिव पुत्र से', 540, 330, popscale(t, a + 0.3))
    if t > tw + 0.6:
        k = popscale(t, tw + 0.6)
        cx_ = 540 + (_f(46).getlength('मृत्यु: केवल शिव पुत्र से') + 170) / 2 + 60
        over += (f'<g transform="translate({cx_:.0f} 330) scale({k:.2f})"><circle r="48" fill="#3E8E4A" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-22 0 l14 16 l28 -32" stroke="#FFF" stroke-width="10" fill="none" stroke-linecap="round"/></g>')
    return S.frame('meaning', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [kailash_bg(t, 'g_en', 'gold')]
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".9"/>')
    s.append(put(560, 1840, 1.0, peacock(t, flap=0.8, rider=kartikeya(t, look=4))))
    s.append(diya(120, 1820, 1.1, t, seed=1) + diya(960, 1820, 1.1, t, seed=2))
    s.append(_vn.petals(t, a, seed=8, n=24))
    over = tag('स्कंद षष्ठी', 540, 320, popscale(t, a + 0.2), 72, '#FFD54A')
    over += source_card('शिव पुराण, वाल्मीकि रामायण', clamp((t - a - 0.8) / 0.5), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'today': scene_today, 'tapas': scene_tapas, 'boon': scene_boon, 'why': scene_why,
          'terror': scene_terror, 'kama': scene_kama, 'parvati': scene_parvati, 'birth': scene_birth,
          'general': scene_general, 'fight': scene_fight, 'meaning': scene_meaning, 'end': scene_end}
