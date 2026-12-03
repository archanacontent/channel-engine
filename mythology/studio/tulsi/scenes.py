import json, math, random, sys, os, importlib.util
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT, asura
_spec = importlib.util.spec_from_file_location('vscenes', '/home/claude/vrinda/scenes.py')
vs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(vs)
shaligram, tulsi_plant, sugarcane = vs.shaligram, vs.tulsi_plant, vs.sugarcane

TM = json.load(open('/home/claude/tulsi/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
ALL = [(s['scene'], c) for s in TM for c in s['caps']]


def when(word, scene=None):
    for sc, c in ALL:
        if (scene is None or sc == scene) and word in c['text'].replace('*', ''):
            return c['start']
    print('MISSING', word); return 1e9


def captions(t):
    cur = None
    for _, c in ALL:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start']) if cur else ''


def tag(text, x, y, k, size=44, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 56
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def home_bg(gid='g_home', warm=True):
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', gid)]
    s.append('<rect x="0" y="1180" width="1080" height="740" fill="#B8603A"/>')
    for i in range(14):
        x = 60 + i * 74; s.append(f'<path d="M{x} 120 q37 50 74 0" fill="none" stroke="#2E8B57" stroke-width="10"/><circle cx="{x+37}" cy="150" r="14" fill="#F2A33A" stroke="#2B1B3A" stroke-width="3"/>')
    return ''.join(s)


def rangoli(cx, cy, k):
    if k <= 0: return ''
    out = f'<g transform="translate({cx},{cy}) scale({k:.2f} {0.42*k:.2f})">'
    cols = ['#E8302E', '#F2A33A', '#2E8B57', '#3E6FB5', '#FFFFFF']
    for ring, r in enumerate((300, 230, 160, 90)):
        for i in range(16):
            a = i / 16 * 6.283 + ring * 0.2
            out += f'<ellipse cx="{math.cos(a)*r:.0f}" cy="{math.sin(a)*r:.0f}" rx="40" ry="18" fill="{cols[(i+ring)%5]}" transform="rotate({math.degrees(a):.0f} {math.cos(a)*r:.0f} {math.sin(a)*r:.0f})"/>'
    out += '<circle r="50" fill="#FFD54A"/>'
    return out + '</g>'


def chaura(x, y, s, t, chunri=0, bangles=0, bindi=0, mangal=0, haldi=0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-120 0 L-100 -220 L100 -220 L120 0Z" fill="#E8D6B8" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-130" y="-250" width="260" height="36" rx="8" fill="#D9C2A0" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-40 -110 q40 -50 80 0 q-40 50 -80 0z" fill="#C8362E"/><circle cx="0" cy="-110" r="10" fill="#FFD54A"/>'
    if chunri:
        g += f'<g opacity="{chunri:.2f}"><path d="M0 -560 Q-150 -470 -130 -250 L130 -250 Q150 -470 0 -560Z" fill="#E8302E" stroke="{O}" stroke-width="4"/>'
        g += ''.join(f'<circle cx="{-120+i*24}" cy="-256" r="5" fill="#FFD54A"/>' for i in range(11)) + '</g>'
    g += tulsi_plant(0, -250, 1.0, 1.0, t)
    if bindi:
        g += f'<circle cx="0" cy="-160" r="{14*bindi:.0f}" fill="#D0153A" stroke="{O}" stroke-width="3"/>'
    if bangles:
        for i in range(6):
            g += f'<ellipse cx="{-90+i*36}" cy="-232" rx="{16*bangles:.0f}" ry="{8*bangles:.0f}" fill="none" stroke="{["#E8302E","#2E8B57","#F2A33A"][i%3]}" stroke-width="7"/>'
    if mangal:
        pts = ' '.join(f'{-80+i*10},{-200+12*math.sin(i/16*math.pi)*mangal:.0f}' for i in range(17))
        g += f'<polyline points="{pts}" fill="none" stroke="#1A1A1A" stroke-width="6" stroke-dasharray="4 6" opacity="{mangal:.2f}"/><circle cx="0" cy="-186" r="{9*mangal:.0f}" fill="#FFD54A" stroke="{O}" stroke-width="2"/>'
    if haldi:
        r = random.Random(4)
        for i in range(18):
            g += f'<circle cx="{r.uniform(-110,110):.0f}" cy="{r.uniform(-240,-10):.0f}" r="7" fill="#F2C230" opacity="{haldi:.2f}"/>'
    return g + '</g>'


def groom(x, y, s, t, cloth=0, janeu=0, chandan=0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<rect x="-130" y="-90" width="260" height="90" rx="10" fill="#8A5A2E" stroke="{O}" stroke-width="5"/>'
    if cloth: g += f'<path d="M-140 -92 L140 -92 L120 {-92+70*cloth:.0f} L-120 {-92+70*cloth:.0f}Z" fill="#F2C230" stroke="{O}" stroke-width="4"/>'
    g += shaligram(0, -86, 1.0, glow=0.4)
    if janeu: g += f'<path d="M-50 -190 Q0 {-120} 60 -110" fill="none" stroke="#FFFFFF" stroke-width="5" opacity="{janeu:.2f}"/>'
    if chandan: g += f'<path d="M-10 -200 L0 -170 L10 -200" fill="none" stroke="#F4E2B0" stroke-width="7" opacity="{chandan:.2f}"/><circle cx="0" cy="-168" r="5" fill="#D0353A" opacity="{chandan:.2f}"/>'
    return g + '</g>'


ITEMS = [('आंवला', '#9CC34A'), ('बेर', '#C8642E'), ('सिंघाड़ा', '#3A2A2A'), ('शकरकंद', '#B0487A'), ('गन्ना', '#6E9A4A')]


def bowl(x, y, col, k, i):
    if k <= 0: return ''
    g = f'<g transform="translate({x},{y}) scale({k:.2f})"><path d="M-60 0 Q0 50 60 0Z" fill="#D9A23A" stroke="{O}" stroke-width="4"/>'
    if i == 4:
        g += ''.join(f'<rect x="{-30+j*20}" y="-70" width="14" height="70" rx="5" fill="{col}" stroke="{O}" stroke-width="3"/>' for j in range(3))
    elif i == 3:
        g += ''.join(f'<ellipse cx="{-24+j*24}" cy="-14" rx="26" ry="14" fill="{col}" stroke="{O}" stroke-width="3" transform="rotate({-20+j*20} {-24+j*24} -14)"/>' for j in range(3))
    else:
        g += ''.join(f'<circle cx="{-30+j*15}" cy="{-12-(j%2)*14}" r="15" fill="{col}" stroke="{O}" stroke-width="3"/>' for j in range(5))
    return g + '</g>'


def altar(t):
    """cumulative altar scene, elements appear with narration"""
    s = [home_bg()]
    s.append(rangoli(540, 1720, popscale(t, when('रंगोली'))))
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    mk = popscale(t, when('मंडप'))
    if mk > 0:
        s.append(f'<g opacity="{min(1,mk):.2f}">{sugarcane(150, 1720, 1000 * mk, 220)}{sugarcane(930, 1720, 1000 * mk, -220)}</g>')
        if t > when('फूलों'):
            k = clamp((t - when('फूलों')) / 0.6)
            s.append(''.join(f'<circle cx="{200+i*68}" cy="{760+40*math.sin(i/10*math.pi):.0f}" r="{16*k:.0f}" fill="#F2A33A" stroke="#2B1B3A" stroke-width="3"/>' for i in range(11)))
    s.append(chaura(400, 1620, 1.25, t, chunri=clamp((t - when('लाल चुनरी')) / 0.5), bangles=popscale(t, when('चूड़ियाँ')), bindi=popscale(t, when('बिंदी')),
                    mangal=clamp((t - when('मंगलसूत्र', 'rites')) / 0.6), haldi=clamp((t - when('हल्दी', 'rites')) / 0.6)))
    if t > when('शालिग्राम', 'groom') - 0.2:
        k = clamp((t - when('शालिग्राम', 'groom') + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}">' + groom(760, 1630, 1.05, t, cloth=clamp((t - when('पीले वस्त्र')) / 0.5), janeu=clamp((t - when('जनेऊ')) / 0.5), chandan=clamp((t - when('चंदन')) / 0.5)) + '</g>')
    for i, (name, col) in enumerate(ITEMS):
        tt = when(name, 'bhog')
        s.append(bowl(170 + i * 185, 1860, col, popscale(t, tt), i))
    over = ''
    if SC['bhog']['start'] < t < SC['bhog']['end']:
        for i, (name, col) in enumerate(ITEMS):
            over += tag(name, 170 + i * 185, 1760, popscale(t, when(name, 'bhog')), 30)
    return ''.join(s), over


def scene_hook(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_hk')]
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)"/>')
    s.append('<path d="M0 1720 Q540 1660 1080 1720 V1920 H0Z" fill="#3A2A5A"/>')
    tb = when('तुलसी माता')
    s.append(put(320, 1740, 0.85, deity(t, 'vis', eyes='open')))
    if t > tb - 0.2:
        k = clamp((t - tb + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{chaura(760, 1720, 1.15, t, chunri=1)}</g>')
    over = label('तुलसी विवाह', 300, clamp((t - when('विवाह')) / 0.4), 110)
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return s, over


def scene_date(t):
    s = [home_bg('g_dt')]
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    s.append(chaura(540, 1700, 1.4, t))
    k = popscale(t, when('21 नवंबर'))
    over = ''
    if k > 0:
        over += (f'<g transform="translate(540 560) scale({k:.2f})"><rect x="-230" y="-230" width="460" height="460" rx="40" fill="#FFF6E6" stroke="{O}" stroke-width="6"/>'
                 f'<rect x="-230" y="-230" width="460" height="110" rx="40" fill="#E8302E"/><rect x="-230" y="-160" width="460" height="40" fill="#E8302E"/>'
                 f'<text x="0" y="-150" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#FFF">नवंबर 2026</text>'
                 f'<text x="0" y="110" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="210" fill="#2B1B3A">21</text></g>')
    over += tag('कार्तिक शुक्ल द्वादशी', 540, 300, popscale(t, when('कार्तिक शुक्ल')), 50)
    if t > when('प्रदोष काल'):
        over = tag('शाम, प्रदोष काल', 540, 300, popscale(t, when('प्रदोष काल')), 56)
        s.append(f'<rect width="1080" height="1920" fill="#2A1040" opacity="{0.35*clamp((t-when("प्रदोष काल"))/0.8):.2f}"/>')
        s.append(diya(240, 1820, 1.2, t, 1) + diya(840, 1820, 1.2, t, 2))
    return s, over


def scene_altar(t):
    w, over = altar(t)
    sc = None
    for s_ in TM:
        if s_['start'] <= t: sc = s_['scene']
    labs = {'bride': ('दुल्हन', 'सबसे पहले'), 'groom': ('दूल्हा', 'शालिग्राम'), 'mandap': ('गन्ने का मंडप', 'गन्नों'), 'bhog': ('भोग', 'भोग में')}
    if sc in labs:
        txt, key = labs[sc]
        over = label(txt, 300, clamp((t - when(key, sc)) / 0.4), 96) + over
    return [w], over


def phere(t, t0, k):
    out = ''
    if k <= 0: return out
    for i in range(3):
        ph = (t - t0) * 0.6 + i / 3
        x = 580 + 330 * math.cos(ph * 6.283); y = 1600 + 90 * math.sin(ph * 6.283)
        out += diya(x, y, 0.9, t, i)
    return f'<ellipse cx="580" cy="1600" rx="330" ry="90" fill="none" stroke="#FFD54A" stroke-width="4" stroke-dasharray="12 12" opacity="{0.7*k:.2f}"/>' + out


def scene_rites(t):
    w, _ = altar(t)
    s = [w]
    tk = when('कन्यादान', 'rites'); tp = when('फेरे', 'rites')
    if t > tk - 0.2:
        k = clamp((t - tk + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(160, 1880, 0.62, woman(t, "#E6B88E", "#E8913A", "#C8202E", pose="namaste", look=4))}</g>')
    s.append(phere(t, tp, clamp((t - tp) / 0.4) * (1 - clamp((t - when('बेटी नहीं') + 0.3) / 0.3))))
    over = ''
    for i, (txt, key) in enumerate([('हल्दी', 'हल्दी'), ('मंगलसूत्र', 'मंगलसूत्र'), ('कन्यादान', 'कन्यादान'), ('फेरे', 'फेरे')]):
        over += tag(txt, 540, 300 + i * 105, popscale(t, when(key, 'rites')) * (1 - clamp((t - when('मान्यता')) / 0.3)), 46)
    if t > when('मान्यता'):
        over += label('तुलसी कन्यादान', 300, clamp((t - when('मान्यता')) / 0.4), 90) + tag('वही पुण्य', 540, 430, popscale(t, when('पुण्य')), 52)
    return s, over


def palki(x, y, t):
    g = f'<g transform="translate({x:.0f},{y:.0f})">'
    g += f'<rect x="-330" y="-20" width="660" height="22" rx="10" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
    g += f'<rect x="-130" y="-230" width="260" height="210" rx="16" fill="#E8302E" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-150 -230 Q0 -340 150 -230Z" fill="#F2C230" stroke="{O}" stroke-width="5"/>'
    g += f'<rect x="-90" y="-200" width="180" height="160" rx="12" fill="#FFF3C4"/>'
    g += put(0, -50, 0.17, deity(t, 'vis'))
    g += ''.join(f'<circle cx="{-120+i*30}" cy="-20" r="9" fill="#F2A33A"/>' for i in range(9))
    return g + '</g>'


def amla_tree(x, y, s, t):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-22" y="-260" width="44" height="270" fill="#7A5232" stroke="{O}" stroke-width="5"/>'
    for cx, cy, r in [(0, -380, 160), (-130, -300, 110), (130, -300, 110), (-60, -470, 90), (70, -470, 90)]:
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#4E8F4A" stroke="{O}" stroke-width="5"/>'
    rr = random.Random(2)
    for i in range(18): g += f'<circle cx="{rr.uniform(-200,200):.0f}" cy="{rr.uniform(-520,-240):.0f}" r="13" fill="#C9E07A" stroke="{O}" stroke-width="2"/>'
    return g + '</g>'


def scene_regions(t):
    ts = when('सौराष्ट्र'); ta = when('आंध्र')
    if t < ts - 0.2:
        s = [home_bg('g_mh')]
        s.append(chaura(330, 1640, 1.1, t, chunri=1, bangles=1, bindi=1, mangal=1))
        s.append(groom(790, 1640, 1.0, t, 1, 1, 1))
        k = clamp((t - when('अंतरपट') + 0.2) / 0.6)
        if k > 0:
            s.append(f'<rect x="{560-90*k:.0f}" y="1120" width="{180*k:.0f}" height="560" fill="#FFFFFF" stroke="{O}" stroke-width="4"/>')
            s.append(f'<path d="M{560-90*k:.0f} 1130 l{180*k:.0f} 0" stroke="#E8302E" stroke-width="8"/>')
        s.append(put(170, 1900, 0.5, woman(t, '#E6B88E', '#2E8B57', '#E2A93B', mouth='open' if t > when('मंगलाष्टक') else 'smile')))
        s.append(put(930, 1900, 0.5, woman(t, '#D9A877', '#8E4AA6', '#E2A93B', mouth='open' if t > when('मंगलाष्टक') else 'smile', seed=2)))
        over = label('महाराष्ट्र', 300, clamp((t - SC['regions']['start'] - 0.1) / 0.4), 96) + tag('मंगलाष्टक', 540, 420, popscale(t, when('मंगलाष्टक')), 52)
        return s, over
    if t < ta - 0.2:
        s = [sky('#F2B66B', '#F7D9A8', '#F4EAD2', 'g_sr')]
        s.append('<rect x="0" y="1250" width="1080" height="670" fill="#D8BE94"/>')
        p = clamp((t - ts) / (ta - ts))
        x = -200 + 1100 * p
        s.append(palki(x, 1350 + 8 * math.sin(t * 6), t))
        for dx in (-280, 280):
            s.append(put(x + dx, 1760, 0.55, asura(t, '#D9A877', '#F2EEE6', 'raise', headwear='turban', seed=int(dx))))
        r = random.Random(1)
        for i in range(10):
            ph = ((t - ts) * 0.5 + i / 10) % 1
            s.append(f'<circle cx="{r.uniform(80,1000):.0f}" cy="{200+1200*ph:.0f}" r="10" fill="{["#F2A33A","#E8302E","#FFD54A"][i%3]}"/>')
        over = label('सौराष्ट्र', 300, clamp((t - ts) / 0.4), 96) + tag('लालजी की बारात', 540, 420, popscale(t, when('लालजी')), 52)
        return s, over
    s = [sky('#78B4E0', '#BFE0F0', '#E8F2E4', 'g_ap')]
    s.append('<rect x="0" y="1250" width="1080" height="670" fill="#86B868"/>')
    s.append(amla_tree(420, 1640, 1.2, t))
    s.append(chaura(820, 1700, 0.9, t, chunri=1))
    for i, x in enumerate((180, 300, 600, 960)): s.append(diya(x, 1800, 1.0, t, i))
    over = label('आंध्र और तेलंगाना', 300, clamp((t - ta) / 0.4), 82) + tag('क्षीराब्धि द्वादशी', 540, 420, popscale(t, when('क्षीराब्धि')), 52)
    return s, over


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    w, _ = altar(t)
    s = [w]
    k = clamp((t - a) / 0.6)
    ang = (t - a) * 3
    tx, ty = 580 + 170 * math.cos(ang), 1350 + 170 * math.sin(ang)
    s.append(f'<g opacity="{k:.2f}" transform="translate({tx:.0f},{ty:.0f})"><ellipse rx="110" ry="26" fill="#D9A23A" stroke="{O}" stroke-width="4"/>{diya(0, -6, 0.9, t, 3)}</g>')
    over = label('तुलसी विवाह की', 280, clamp((t - when('तुलसी विवाह', 'end')) / 0.4), 86) + label('हार्दिक शुभकामनाएँ', 390, clamp((t - when('हार्दिक')) / 0.4), 76, '#FFFFFF')
    if t < when('तुलसी विवाह', 'end'):
        over += tag('शादियों का मौसम शुरू', 540, 330, popscale(t, when('शादियों का मौसम')), 52)
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return s, over


SCENEFN = {'hook': scene_hook, 'date': scene_date, 'bride': scene_altar, 'groom': scene_altar, 'mandap': scene_altar, 'bhog': scene_altar,
           'rites': scene_rites, 'regions': scene_regions, 'end': scene_end}


def make(name):
    def f(t):
        s, over = SCENEFN[name](t)
        a, b = SC[name]['start'], SC[name]['end']
        z = 1.0 + 0.04 * ease((t - a) / (b - a))
        return svg(f'<g transform="translate(540 1000) scale({z:.4f}) translate(-540 -1000)">{"".join(s)}</g>{over}{captions(t)}')
    return f


SCENES = {n: make(n) for n in SCENEFN}
