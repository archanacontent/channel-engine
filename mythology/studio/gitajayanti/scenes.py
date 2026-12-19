import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, _f


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


# Arjuna, the chariot, Gandiva, armies and Krishna come from the 18 Dec Gita chapter 1 video.
_vs = _load('vsscenes', '/home/claude/vishada/scenes.py')
krishna, arjuna, bow, chariot, in_chariot, army, ring_waves = _vs.krishna, _vs.arjuna, _vs.bow, _vs.chariot, _vs.in_chariot, _vs.army, _vs.ring_waves
rays, shake, conch = _vs.rays, _vs.shake, _vs.conch

S = Story('/home/claude/gitajayanti/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# vishnu palette (brand.yaml): Gita Jayanti; the previous video used krishna
SKY = ('#0B2447', '#19376D', '#576CBC')
GROUND, ACCENT = '#24508A', '#F7D060'
FIELD = '#2E5A44'
NIGHT = ('#060E22', '#0B2447', '#19376D')


def field_bg(t, gid, cols=SKY, armies=True, sun=True):
    s = [sky(*cols, gid)]
    if sun: s.append('<circle cx="820" cy="520" r="260" fill="url(#sunglow)"/><circle cx="820" cy="520" r="80" fill="#FFE8A0" opacity=".9"/>')
    s.append('<path d="M0 1120 L240 1040 L520 1110 L780 1030 L1080 1100 V1300 H0Z" fill="#1E3A5A" opacity=".7"/>')
    s.append(f'<rect x="0" y="1240" width="1080" height="680" fill="{FIELD}"/>')
    if armies:
        s.append(army(t, -40, 330, 1250, 2, '#C8362E', 3, 1, 0.75))
        s.append(army(t, 750, 1120, 1250, 2, '#2F6FB5', 4, -1, 0.75))
    return ''.join(s)


def gita_book(x, y, s, t, open_k=0.0, glow=0.0):
    """The Gita as a bound book that opens (open_k 0..1) with glowing pages. Centre at x,y."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    if glow > 0: g += f'<circle r="{360+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    if open_k < 0.05:
        g += (f'<rect x="-200" y="-260" width="400" height="520" rx="18" fill="#C8202E" stroke="{O}" stroke-width="7"/>'
              f'<rect x="-170" y="-230" width="340" height="460" rx="10" fill="none" stroke="#FFD54A" stroke-width="6"/>'
              f'<text x="0" y="-40" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="92" fill="#FFE7B0">गीता</text>'
              f'<circle cx="0" cy="90" r="46" fill="none" stroke="#FFD54A" stroke-width="6"/>')
    else:
        w = 380 * open_k
        for sx in (-1, 1):
            g += f'<path d="M0 -240 Q{sx*w*0.5:.0f} -280 {sx*w:.0f} -250 L{sx*w:.0f} 250 Q{sx*w*0.5:.0f} 220 0 260Z" fill="#FFF6E0" stroke="{O}" stroke-width="6"/>'
            for j in range(7):
                yy = -170 + j * 56
                g += f'<line x1="{sx*40}" y1="{yy}" x2="{sx*(w-40):.0f}" y2="{yy}" stroke="#B89A72" stroke-width="8" stroke-linecap="round" opacity="{open_k:.2f}"/>'
        g += f'<line x1="0" y1="-250" x2="0" y2="260" stroke="{O}" stroke-width="6"/>'
    return g + '</g>'


def qmark(x, y, k, size=110):
    if k <= 0: return ''
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.2f})"><circle r="{size*0.6:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="6"/>'
            f'<text y="{size*0.33:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#2B1055">?</text></g>')


def soul_flame(x, y, s, t, k=1.0):
    """The atma as a steady flame of light."""
    if k <= 0: return ''
    f = 1 + 0.08 * math.sin(t * 7)
    return (f'<g opacity="{k:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle r="{150*f:.0f}" fill="url(#halo)"/>'
            f'<g transform="scale(1 {f:.3f})"><path d="M0 -110 Q46 -40 34 10 Q0 50 -34 10 Q-46 -40 0 -110Z" fill="url(#flame)" stroke="#FFF3C4" stroke-width="4"/></g></g>')


def garment(x, y, s, col, worn=0.0, o=1.0):
    """A kurta shape; worn 0..1 greys it and adds patches."""
    if o <= 0: return ''
    c = col if worn < 0.5 else '#9C8A78'
    g = (f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><path d="M-60 -120 L-120 -80 L-96 -30 L-70 -50 L-70 120 L70 120 L70 -50 L96 -30 L120 -80 L60 -120 Q0 -90 -60 -120Z" fill="{c}" stroke="{O}" stroke-width="6"/>')
    if worn > 0.5:
        g += f'<rect x="-40" y="0" width="30" height="26" fill="#7A6A5A" stroke="{O}" stroke-width="3" transform="rotate(12)"/><path d="M20 60 l14 -16 l10 14 l12 -18" fill="none" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'


def fruit_icon(x, y, k, crossed=0.0):
    if k <= 0: return ''
    g = (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="96" fill="#1E2A5A" stroke="#FFD54A" stroke-width="7"/>'
         f'<circle cx="0" cy="12" r="46" fill="#E8913A" stroke="{O}" stroke-width="5"/><path d="M0 -30 Q20 -60 44 -52 Q30 -30 0 -30Z" fill="#5FA84A" stroke="{O}" stroke-width="4"/>')
    if crossed > 0:
        L = 70 * crossed
        g += f'<line x1="-70" y1="-70" x2="{-70+2*L:.0f}" y2="{-70+2*L:.0f}" stroke="#E8302E" stroke-width="16" stroke-linecap="round"/>'
    return g + '</g>'


def action_icon(x, y, k, t):
    """A hand-and-bow icon for 'karma'."""
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="96" fill="#1E2A5A" stroke="#7FD36A" stroke-width="7"/>'
            f'<g transform="rotate({-20+8*math.sin(t*4):.0f})">{bow(0, 0, 0.75, -90)}</g></g>')


def moon_phase(x, y, r, lit=0.8):
    """Waxing gibbous moon (shukla ekadashi)."""
    return (f'<g transform="translate({x},{y})"><circle r="{r*1.8:.0f}" fill="url(#moonglow)"/><circle r="{r}" fill="#2A3460"/>'
            f'<path d="M0 {-r} A{r} {r} 0 0 1 0 {r} A{r*(2*lit-1):.0f} {r} 0 0 1 0 {-r}Z" fill="#FFF6D8"/></g>')


def bubble(x, y, text, k, size=56, w=None):
    if k <= 0: return ''
    w = w or _f(size).getlength(text) + 80
    return (f'<g transform="translate({x} {y}) scale({k:.2f})"><rect x="{-w/2:.0f}" y="-80" width="{w:.0f}" height="130" rx="40" fill="#FFFFFF" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-30 48 L0 100 L24 48Z" fill="#FFFFFF" stroke="{O}" stroke-width="6"/><path d="M-26 44 L22 44" stroke="#FFFFFF" stroke-width="10"/>'
            f'<text y="6" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="#2B1055">{text}</text></g>')


# ---------------- scenes ----------------
def scene_hook(t):
    a, b = SC['hook']['start'], SC['hook']['end']
    s = [field_bg(t, 'g_hk')]
    u = ease((t - a) / 2.0)
    s.append(put(-300 + 760 * u, 1760, 0.85, in_chariot(t, arjuna(t, 'stand', look=4), krishna(t, pose='point' if u >= 1 else 'stand'), 1.0 if u < 1 else 0.0)))
    tq = when('आज भी')
    rise = ease((t - tq + 0.3) / 1.2)
    over = gita_book(540, 780 - 120 * rise, 0.7 * rise, t, open_k=0, glow=rise) if rise > 0 else ''
    over += tag('कुरुक्षेत्र', 540, 300, popscale(t, a + 0.3), 60)
    over += qmark(870, 560, popscale(t, tq + 0.8))
    return S.frame('hook', t, ''.join(s), over)


def scene_day(t):
    a, b = SC['day']['start'], SC['day']['end']
    tj = when('गीता जयंती')
    s = [sky(*NIGHT, 'g_dy'), stars(t, 3, 110, 900)]
    s.append(moon_phase(880, 640 + 20 * math.sin(t * 0.6), 80, 0.86))
    s.append(f'<rect x="0" y="1380" width="1080" height="540" fill="{FIELD}"/>')
    glow = clamp((t - when('उपदेश', 'day')) / 0.6)
    s.append(f'<circle cx="540" cy="1250" r="{460+30*math.sin(t*2):.0f}" fill="url(#halo)" opacity="{0.4+0.5*glow:.2f}"/>')
    s.append(rays(600, 1150, t, o=0.25 * glow))
    s.append(put(560, 1900, 1.0, in_chariot(t, arjuna(t, 'pray', look=4), krishna(t, pose='point' if glow > 0 else 'stand'), 0.0, banner=False, horses=1)))
    over = ''
    if t < tj:
        over += tag('मार्गशीर्ष शुक्ल एकादशी', 540, 300, popscale(t, when('मार्गशीर्ष')), 52)
        over += tag('मान्यता', 240, 520, popscale(t, a + 0.3), 44)
    else:
        over += label('गीता जयंती', 360, clamp((t - tj) / 0.4), 120)
        over += tag('20 दिसंबर', 540, 520, popscale(t, tj + 0.5), 52)
    return S.frame('day', t, ''.join(s), over)


def scene_book(t):
    a, b = SC['book']['start'], SC['book']['end']
    t18 = when('अठारह'); t700 = when('सात सौ')
    s = [sky(*SKY, 'g_bk'), stars(t, 5, 60, 800), f'<rect x="0" y="1500" width="1080" height="420" fill="{GROUND}"/>']
    # the big Mahabharata volume, the Gita glows out of it
    s.append(f'<g transform="translate(540 1440) rotate({3*math.sin(t*1.5):.1f})"><rect x="-300" y="-180" width="600" height="180" rx="16" fill="#7A3A1A" stroke="{O}" stroke-width="7"/>'
             f'<text x="0" y="-70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#FFE7B0">महाभारत</text></g>')
    lift = ease((t - when('भीष्म पर्व') + 0.2) / 1.2)
    open_k = ease((t - t18 + 0.2) / 0.8)
    s.append(gita_book(540, 1250 - 420 * lift, 0.5 + 0.45 * lift, t, open_k=open_k, glow=lift))
    over = tag('भीष्म पर्व', 540, 300, popscale(t, when('भीष्म पर्व')), 58)
    if t > t18:
        n = int(18 * clamp((t - t18) / 0.8))
        over += tag(f'{n} अध्याय', 300, 470, popscale(t, t18), 56)
    if t > t700:
        n = int(700 * clamp((t - t700) / 0.9))
        over += tag(f'{n} श्लोक', 780, 470, popscale(t, t700), 56)
    return S.frame('book', t, ''.join(s), over)


def scene_doubt(t):
    a, b = SC['doubt']['start'], SC['doubt']['end']
    tb = when('धनुष', 'doubt'); td = when('धर्म')
    s = [field_bg(t, 'g_db', cols=('#1E2A5A', '#4A5A98', '#C8A07A'))]
    drop = ease((t - tb) / 1.0)
    s.append(f'<g transform="{shake(t, 0.3 * clamp((t - tb) / 0.5))}">{put(540, 1880, 1.1, arjuna(t, "sad", bow_k=0, look=0))}</g>')
    bx, by = 540 - 110 + 30 * drop, 1880 - 1.1 * 380 + 380 * drop
    s.append(f'<g transform="translate({bx:.0f},{by:.0f}) rotate({-60+60*drop:.0f})">{bow(0, 0, 1.0, 0)}</g>')
    over = tag('अपने ही सामने', 540, 300, popscale(t, when('अपनों')), 52)
    if t > td:
        over = tag('धर्म क्या है?', 540, 300, popscale(t, td), 58)
        for i, (x, y) in enumerate(((300, 640), (780, 600), (540, 500))):
            over += qmark(x, y + 20 * math.sin(t * 3 + i), popscale(t, td + 0.2 * i), 90)
    return S.frame('doubt', t, ''.join(s), over)


def scene_disciple(t):
    a, b = SC['disciple']['start'], SC['disciple']['end']
    ts = when('शिष्य'); tc = when('साफ़')
    s = [sky(*SKY, 'g_dc'), f'<rect x="0" y="1480" width="1080" height="440" fill="{FIELD}"/>']
    s.append(f'<circle cx="760" cy="1200" r="{380+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity="{0.5+0.4*clamp((t-ts)/0.6):.2f}"/>')
    bow_down = ease((t - ts) / 0.8)
    s.append(put(300, 1860 + 60 * bow_down, 0.9, arjuna(t, 'pray', look=6)))
    s.append(put(760, 1860, 0.9, krishna(t, pose='stand')))
    over = source_card('गीता 2.7', popscale(t, a + 0.3), y=330)
    over += bubble(330, 620, 'मैं आपका शिष्य हूँ', popscale(t, ts), 52)
    if t > tc: over = source_card('गीता 2.7', 1, y=330) + bubble(330, 620, 'मेरे लिए क्या सही है?', popscale(t, tc), 52)
    return S.frame('disciple', t, ''.join(s), over)


def scene_soul(t):
    a, b = SC['soul']['start'], SC['soul']['end']
    tk = when('पुराने कपड़े')
    s = [sky(*NIGHT, 'g_sl'), stars(t, 7, 90, 1100), f'<rect x="0" y="1520" width="1080" height="400" fill="{GROUND}"/>']
    s.append(put(780, 1880, 0.85, krishna(t, pose='point')))
    over = ''
    if t < tk:
        s.append(soul_flame(360, 1000, 1.6, t, clamp((t - a) / 0.6)))
        over += source_card('गीता 2.20', popscale(t, a + 0.4), y=330)
        over += tag('न जन्म', 260, 560, popscale(t, when('जन्म', 'soul')), 50) + tag('न मृत्यु', 480, 560, popscale(t, when('मरती')), 50)
    else:
        sw = ease((t - when('नए', 'soul')) / 1.0)
        s.append(garment(300 - 140 * sw, 1050 + 300 * sw, 1.2, '#7A8AB8', worn=1.0, o=1 - sw))
        s.append(garment(300, 1050, 1.2 * sw, '#F7D060', o=sw) if sw > 0 else '')
        tb = when('शरीर', 'soul')
        if t > tb:
            s.append(soul_flame(300, 1050 + 60 * math.sin(t * 2), 1.2, t, clamp((t - tb) / 0.5)))
        over += source_card('गीता 2.22', popscale(t, tk), y=330)
    return S.frame('soul', t, ''.join(s), over)


def scene_karma(t):
    a, b = SC['karma']['start'], SC['karma']['end']
    tm = when('यानी'); tn = when('न करने')
    s = [field_bg(t, 'g_km', armies=False), army(t, -40, 1120, 1250, 2, '#C8362E', 9, -1, 0.6)]
    s.append(put(330, 1880, 0.95, arjuna(t, 'raise' if t > tn else 'stand', look=4)))
    s.append(put(780, 1880, 0.9, krishna(t, pose='point')))
    over = ''
    if t < tm:
        k = clamp((t - a - 0.3) / 0.5)
        over += f'<g opacity="{k:.2f}">' + label('कर्मण्येवाधिकारस्ते', 380, 1, 86, '#FFE7B0') + label('मा फलेषु कदाचन', 500, clamp((t - when('मा फलेषु')) / 0.4), 86, '#FFD54A') + '</g>'
        over += source_card('गीता 2.47', popscale(t, a + 0.5), y=680)
    elif t < tn:
        over += action_icon(320, 520, popscale(t, when('कर्म', 'karma')), t)
        over += tag('कर्म', 320, 700, popscale(t, when('कर्म', 'karma')), 52)
        tf = when('फल', 'karma')
        over += fruit_icon(760, 520, popscale(t, tf), clamp((t - tf - 0.5) / 0.3))
        over += tag('फल', 760, 700, popscale(t, tf), 52)
    else:
        over += tag('कर्म न छोड़ो', 540, 340, popscale(t, tn), 60)
        over += action_icon(540, 600, popscale(t, tn + 0.3) * 1.2, t)
    return S.frame('karma', t, ''.join(s), over)


def person(t, i, pose='stand'):
    if i % 2:
        return woman(t, ['#D9A877', '#C98F62', '#E6B88E'][i % 3], ['#3E8E5A', '#8E4AA6', '#C8362E'][i % 3], '#E2A93B', seed=i, look=0)
    return asura(t, ['#D9A877', '#C98F62', '#E6B88E'][i % 3], ['#2F6FB5', '#E8913A', '#7A8A9A'][i % 3], pose, headwear='turban' if i % 4 == 0 else 'none', seed=i)


def scene_why(t):
    a, b = SC['why']['start'], SC['why']['end']
    th = when('हर इंसान')
    s = [sky('#1E2A5A', '#576CBC', '#C8B8E8', 'g_wy'), f'<rect x="0" y="1480" width="1080" height="440" fill="{GROUND}"/>']
    if t < th:
        s.append(put(540, 1880, 1.1, arjuna(t, 'sad', bow_k=0, look=0)))
        over = bubble(540, 560, 'मन उलझ जाए, तो क्या करें?', popscale(t, a + 0.3), 50)
    else:
        for i in range(5):
            x = 140 + i * 200
            k = popscale(t, th + 0.15 * i)
            if k <= 0: continue
            s.append(f'<g transform="translate({x},{1560+30*(i%2)}) scale({0.5*k:.2f})">{person(t, i)}</g>')
        over = ''
        for i in range(5):
            over += qmark(140 + i * 200, 760 + 30 * (i % 2) + 14 * math.sin(t * 3 + i), popscale(t, th + 0.4 + 0.15 * i), 70)
        over += tag('आज भी', 540, 330, popscale(t, th), 60)
    return S.frame('why', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    tv = when('वचन'); tp = when('भाग 2')
    s = [field_bg(t, 'g_en', cols=('#3A2A5A', '#576CBC', '#F2C27A'))]
    s.append(f'<circle cx="540" cy="1150" r="{480+20*math.sin(t*2):.0f}" fill="url(#halo)"/>')
    s.append(rays(540, 1150, t, o=0.3 * clamp((t - a) / 1.0)))
    up = ease((t - tv + 0.2) / 0.8)
    s.append(put(540, 1820, 0.95, in_chariot(t, arjuna(t, 'raise' if up > 0.5 else 'stand', bow_k=1.0, look=4), krishna(t, pose='stand'), 0.0, glow=up)))
    over = source_card('गीता 18.73', popscale(t, a + 0.3), y=330) if t < tp else ''
    if a + 0.3 < t < tv:
        over += tag('मोह नष्ट', 540, 560, popscale(t, when('मोह', 'end')), 56)
    elif tv <= t < tp:
        over += tag('संदेह से मुक्त', 540, 560, popscale(t, tv), 56)
    if t >= tp:
        over += label('भाग 2: कल', 420, clamp((t - tp) / 0.4), 120, '#FFD54A')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'day': scene_day, 'book': scene_book, 'doubt': scene_doubt, 'disciple': scene_disciple,
          'soul': scene_soul, 'karma': scene_karma, 'why': scene_why, 'end': scene_end}
