import sys, math, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_dr = _load('drscenes', '/home/claude/draupadi/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_sh = _load('shscenes', '/home/claude/shivaratri/scenes.py')
_lk = _load('lkscenes', '/home/claude/lakshmi/scenes.py')
_dh = _load('dhscenes', '/home/claude/dhruva/scenes.py')
_ek = _load('ekscenes', '/home/claude/ekalavya/scenes.py')
krishna, rishi, tree, hut, gold_palace, seated, figure = _dr.krishna, _pr.rishi, _pr.tree, _sh.hut, _lk.gold_palace, _dh.seated, _ek.figure

S = Story('/home/claude/sudama/timing.json')
SC, when, TM = S.SC, S.when, S.TM


def _cam(name, t, cx=540, cy=1000, pan=40):
    """Story.cam with enough extra zoom that the side pan never shows the frame edge."""
    a, b = SC[name]['start'], SC[name]['end']
    u = (t - a) / (b - a)
    z = 1.0 + pan / 540 + 0.01 + 0.10 * (1 - ease((t - a) / 0.6)) + 0.05 * ease(u)
    dx = pan * math.sin(u * math.pi - math.pi / 2)
    return f'translate({cx+dx:.1f} {cy}) scale({z:.4f}) translate({-cx} {-cy})'


S.cam = _cam

# krishna palette (brand.yaml); sages was used for the previous video
SKY = ('#0E1438', '#1E3A8A', '#2E7DBA')
GROUND, ACCENT = '#2E6B4A', '#F2C230'
DAY = ('#1E3A8A', '#2E7DBA', '#BFE0F0')
NIGHT = ('#04061A', '#0E1438', '#1E2A5A')
SU_SKIN, SU_CLOTH = '#C99A70', '#E2D6BC'
WIFE_SKIN = '#C98F62'


# ---------------- characters (reusable) ----------------
def sudama(t, pose='stand', look=0, head_down=0.0, patches=True):
    """Sudama, Krishna's poor brahmin friend: shaved head with a shikha, worn off-white dhoti with patches. Feet at 0,0."""
    g = f'<g transform="rotate({8*head_down:.1f} 0 -620)">' if head_down else '<g>'
    g += figure(t, SU_SKIN, SU_CLOTH, pose, hair='bald', look=look, seed=4) + '</g>'
    g += f'<path d="M-84 -590 L84 -410" stroke="#F4F1EA" stroke-width="10"/>'  # sacred thread
    if patches:
        g += f'<rect x="-60" y="-330" width="40" height="34" fill="#B8A88A" stroke="{O}" stroke-width="3" transform="rotate(-8 -40 -313)"/>'
        g += f'<rect x="30" y="-270" width="34" height="30" fill="#A8987A" stroke="{O}" stroke-width="3" transform="rotate(6 47 -255)"/>'
    return g


def wife(t, rich=False, **kw):
    """Sudama's wife: plain brown saree, later (rich=True) a red silk saree with jewellery."""
    if rich:
        return woman(t, WIFE_SKIN, '#C8202E', '#E2A93B', glow=0.4, **kw)
    return woman(t, WIFE_SKIN, '#8A6A4A', '#C8A060', **kw)


def rukmini(t, **kw):
    return woman(t, '#F2C9A0', '#C8202E', '#E2A93B', crown=True, **kw)


def potli(x, y, s, open_k=0.0):
    """Small bundle of flat rice tied in a torn cloth."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    g += f'<path d="M-60 0 Q-70 -70 0 -76 Q70 -70 60 0 Q0 20 -60 0Z" fill="#CDBB98" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-20 -76 L0 -110 L20 -76" fill="#CDBB98" stroke="{O}" stroke-width="5"/><path d="M-26 -74 L26 -74" stroke="#7A5A3A" stroke-width="8"/>'
    g += f'<path d="M20 -30 l14 10 l-6 14" fill="none" stroke="#7A5A3A" stroke-width="4"/>'  # tear
    if open_k > 0:
        for i in range(8):
            g += f'<ellipse cx="{-40+i*11}" cy="{-80-14*open_k*math.sin(i)}" rx="7" ry="4" fill="#F4E8C8" stroke="{O}" stroke-width="2" opacity="{open_k:.2f}"/>'
    return g + '</g>'


def rice_heap(x, y, s):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M-50 0 Q0 -60 50 0Z" fill="#F4E8C8" stroke="{O}" stroke-width="4"/>'
            + ''.join(f'<ellipse cx="{-26+i*13}" cy="{-12-(i%2)*14}" rx="6" ry="3" fill="#E2D0A0"/>' for i in range(5)) + '</g>')


def chamara(x, y, s, t):
    """Yak-tail fan (chamara), swinging."""
    a = 25 * math.sin(t * 4)
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.1f}) scale({s})"><rect x="-8" y="-20" width="16" height="140" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
            f'<path d="M0 -20 Q-60 -140 0 -260 Q60 -140 0 -20Z" fill="#F7F4EC" stroke="{O}" stroke-width="4"/></g>')


def couch(x, y, s):
    """Krishna's palace bed (palang)."""
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-300" y="-170" width="600" height="80" rx="20" fill="#E8D2F0" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-320" y="-110" width="640" height="40" rx="10" fill="#C8362E" stroke="{O}" stroke-width="5"/>'
            + ''.join(f'<rect x="{x0-16}" y="-80" width="32" height="80" fill="#E2A93B" stroke="{O}" stroke-width="5"/>' for x0 in (-280, 280))
            + f'<path d="M-320 -170 Q-320 -300 -250 -300 L-230 -170Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/></g>')


def lota(x, y, s, tilt=0.0, t=0.0):
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({-60*tilt:.1f}) scale({s})"><path d="M-40 0 Q-60 -50 -30 -80 L-26 -100 L26 -100 L30 -80 Q60 -50 40 0Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/></g>'
    if tilt > 0.5:
        for i in range(5):
            u = ((t * 2 + i / 5) % 1)
            g += f'<circle cx="{x-60*s-10*u:.0f}" cy="{y-80*s+160*u:.0f}" r="{7*s+2:.1f}" fill="#9AD8F0" opacity="{1-u:.2f}"/>'
    return g


def bubble(x, y, r, inner, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><circle r="{r}" fill="#FFF8E0" stroke="{O}" stroke-width="6"/>'
            f'<circle cx="{-r*0.7:.0f}" cy="{r*1.1:.0f}" r="22" fill="#FFF8E0" stroke="{O}" stroke-width="5"/><circle cx="{-r*0.95:.0f}" cy="{r*1.45:.0f}" r="12" fill="#FFF8E0" stroke="{O}" stroke-width="4"/>'
            f'<clipPath id="bc{x}{y}"><circle r="{r-8}"/></clipPath><g clip-path="url(#bc{x}{y})">{inner}</g></g>')


def village(t, gid, cols=DAY, rich=0.0):
    s = [sky(*cols, gid)]
    s.append(f'<path d="M0 1180 Q300 1120 600 1160 T1080 1140 V1920 H0Z" fill="{GROUND}"/>')
    for x, sc in ((70, 0.9), (1010, 1.0)):
        s.append(tree(x, 1200, sc, t, '#3E8A5A'))
    if rich < 1: s.append(f'<g opacity="{1-rich:.2f}">{hut(540, 1260, 1.5)}</g>')
    if rich > 0: s.append(f'<g opacity="{rich:.2f}" transform="translate(540 1260) scale(1 {rich:.3f}) translate(-540 -1260)">{gold_palace(540, 1260, 1.25, t)}</g>')
    s.append(f'<path d="M0 1720 Q540 1690 1080 1720 V1920 H0Z" fill="#24563A"/>')
    return ''.join(s)


def hall(t, gid):
    """Inside Krishna's palace at Dvaraka."""
    s = [sky('#3A1A10', '#8A4A1E', '#E0A050', gid)]
    s.append('<rect x="0" y="1250" width="1080" height="670" fill="#C8A070"/>')
    for x in (90, 990):
        s.append(f'<rect x="{x-34}" y="500" width="68" height="760" fill="#F2C14E" stroke="{O}" stroke-width="5"/><rect x="{x-50}" y="470" width="100" height="36" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    s.append(f'<path d="M60 520 Q540 300 1020 520" fill="none" stroke="#F2C14E" stroke-width="26"/>')
    for i in range(6):
        x = 200 + i * 136
        s.append(f'<path d="M{x} 380 q20 {50+8*math.sin(t*2+i):.0f} 40 0" fill="none" stroke="#E8735A" stroke-width="8"/>')
    return ''.join(s)


def dwarka_bg(t, gid):
    s = [sky(*DAY, gid)]
    s.append('<rect x="0" y="1060" width="1080" height="200" fill="#2E7DBA"/>')
    for k in range(3):
        off = (t * 40 + k * 70) % 160
        s.append(f'<path d="M{-160+off:.0f} {1090+k*50} ' + ' '.join('q40 -12 80 0' for _ in range(16)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".7"/>')
    s.append(gold_palace(540, 1240, 1.3, t))
    s.append('<path d="M0 1240 Q540 1210 1080 1240 V1920 H0Z" fill="#E8D2B0"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    a = SC['hook']['start']
    tm = when('मित्र', 'hook')
    s = [hall(t, 'g_hk')]
    s.append(f'<circle cx="540" cy="1100" r="{380+20*math.sin(t*3):.0f}" fill="url(#halo)" opacity=".6"/>')
    s.append(put(540, 1700, 0.85, krishna(t, pose='eat')))
    s.append(potli(400, 1400, 0.9, open_k=1.0))
    s.append(put(880, 1720, 0.78, sudama(t, 'pray', look=-5)))
    inner = gold_palace(0, 60, 0.18, t)
    s.append(bubble(250, 720, 120, inner, popscale(t, tm)))
    s.append(sparkles(t, seed=3, n=10, area=(300, 760, 800, 1100)))
    over = tag('एक मुट्ठी चिवड़ा', 540, 470, popscale(t, a + 0.4), 70, '#FFD54A')
    return S.frame('hook', t, ''.join(s), over)


def scene_intro(t):
    a = SC['intro']['start']
    tb, ts, tg = when('ब्राह्मण मित्र'), when('सुदामा', 'intro'), when('गरीब')
    s = [village(t, 'g_in')]
    s.append(put(780, 1720, 0.85, sudama(t, 'stand', look=-3)))
    if t > tg:
        k = popscale(t, tg)
        s.append(f'<g transform="translate(330 1560) scale({k:.2f})"><path d="M-90 0 Q0 80 90 0Z" fill="#8A5A3A" stroke="{O}" stroke-width="6"/><ellipse cx="0" cy="0" rx="90" ry="20" fill="#5A3A22" stroke="{O}" stroke-width="5"/></g>')
    over = source_card('भागवत पुराण, स्कंध 10', popscale(t, a + 0.2) * (1 - clamp((t - tb + 0.3) / 0.3)), 470)
    over += tag('श्रीकृष्ण के ब्राह्मण मित्र', 540, 470, popscale(t, tb) * (1 - clamp((t - ts + 0.3) / 0.3)), 54)
    over += tag('परंपरा में: सुदामा', 540, 470, popscale(t, ts) * (1 - clamp((t - tg + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('ज्ञानी, शांत, पर गरीब', 540, 470, popscale(t, tg), 58)
    return S.frame('intro', t, ''.join(s), over)


def scene_wife(t):
    a = SC['wife']['start']
    td, tdr = when('द्वारका', 'wife'), when('दर्शन')
    s = [village(t, 'g_wf')]
    s.append(put(330, 1720, 0.82, wife(t, pose='ask')))
    s.append(put(780, 1720, 0.85, sudama(t, 'pray' if t > tdr else 'stand', look=-4)))
    s.append(bubble(300, 700, 150, '<circle r="150" fill="#BFE0F0"/>' + gold_palace(0, 90, 0.26, t), popscale(t, td) * (1 - clamp((t - tdr + 0.3) / 0.3))))
    if t > tdr:
        s.append(bubble(820, 680, 150, f'<circle r="140" fill="#FFF3C4"/>' + put(0, 330, 0.5, krishna(t)), popscale(t, tdr)))
    over = tag('द्वारका जाइए', 540, 470, popscale(t, td) * (1 - clamp((t - tdr + 0.3) / 0.3)), 62)
    over += tag('कृष्ण के दर्शन तो होंगे', 540, 470, popscale(t, tdr), 56, '#FFD54A')
    return S.frame('wife', t, ''.join(s), over)


def scene_gift(t):
    a = SC['gift']['start']
    tc, tf = when('चार मुट्ठी'), when('फटे कपड़े')
    s = [village(t, 'g_gf')]
    s.append(put(780, 1720, 0.85, sudama(t, 'stand', look=-4)))
    s.append(put(330, 1720, 0.82, wife(t, pose='give' if t > tf else 'hold')))
    for i in range(4):
        k = popscale(t, tc + i * 0.25) * (1 - clamp((t - tf - 0.4) / 0.4))
        if k > 0: s.append(rice_heap(380 + i * 110, 1520, k * 1.1))
    if t > tf:
        u = ease(clamp((t - tf - 0.4) / 1.2))
        s.append(potli(470 + 220 * u, 1430 + 20 * u, 0.9))
    over = tag('मित्र के लिए भेंट?', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - tc + 0.3) / 0.3)), 58)
    over += tag('चार मुट्ठी चिवड़ा', 540, 470, popscale(t, tc) * (1 - clamp((t - tf + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('फटे कपड़े की पोटली', 540, 470, popscale(t, tf), 58)
    return S.frame('gift', t, ''.join(s), over)


def scene_dwarka(t):
    a = SC['dwarka']['start']
    tp, tg = when('पलंग', 'dwarka'), when('गले')
    s = [dwarka_bg(t, 'g_dw')]
    w = ease(clamp((t - a) / 3.0))
    sx = -100 + 640 * w if t < tp else 660
    s.append(put(sx, 1720 - 10 * abs(math.sin(t * 6)) * (0 < w < 1), 0.8, sudama(t, 'stand' if t < tg else 'pray', look=-4)))
    s.append(potli(sx + 90, 1420, 0.6))
    if t > tp:
        r = ease(clamp((t - tp) / 1.4))
        s.append(put(200 + 280 * r, 1720 - 12 * abs(math.sin(t * 9)) * (r < 1), 0.86, krishna(t, pose='reach' if t > tg else 'stand', walk=1.0 if r < 1 else 0)))
    if t > tg:
        k = ease(clamp((t - tg) / 0.6))
        s.append(f'<circle cx="590" cy="1150" r="{300*k:.0f}" fill="url(#halo)" opacity=".8"/>')
        for i in range(2):
            u = ((t * 1.2 + i * 0.5) % 1)
            s.append(f'<path d="M{486+i*8} {1135+60*u:.0f} q-8 14 0 20 q8 -6 0 -20Z" fill="#9AD8F0" opacity="{1-u:.2f}"/>')
        s.append(sparkles(t, seed=8, n=10, area=(380, 900, 820, 1200)))
    over = tag('द्वारका', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - tp + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('दौड़कर गले लगाया', 540, 470, popscale(t, tg), 60, '#FFD54A')
    return S.frame('dwarka', t, ''.join(s), over)


def scene_honor(t):
    a = SC['honor']['start']
    tf, tr = when('पैर धोए'), when('रुक्मिणी', 'honor')
    s = [hall(t, 'g_hn')]
    s.append(couch(520, 1560, 1.0))
    s.append(put(470, 1560, 0.82, seated(sudama(t, 'pray', patches=False), SU_CLOTH, SU_SKIN)))
    kneel = ease(clamp((t - a - 0.3) / 0.8))
    s.append(put(800, 1760 + 120 * kneel, 0.8, krishna(t, pose='reach' if t > tf else 'stand')))
    if t > tf: s.append(lota(700, 1360, 0.9, 1.0, t))
    if t > tr:
        e = ease(clamp((t - tr) / 1.0))
        s.append(put(150 + 40 * e, 1700, 0.78, rukmini(t, pose='hold')))
        s.append(chamara(260 + 40 * e, 1150, 0.9, t))
    over = tag('अपने पलंग पर बिठाया', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - tf + 0.3) / 0.3)), 56)
    over += tag('स्वयं पैर धोए', 540, 470, popscale(t, tf) * (1 - clamp((t - tr + 0.3) / 0.3)), 62, '#FFD54A')
    over += tag('देवी रुक्मिणी चँवर करती रहीं', 540, 470, popscale(t, tr), 52)
    return S.frame('honor', t, ''.join(s), over)


def scene_memory(t):
    a = SC['memory']['start']
    tw, ts, tm, tb = when('लकड़ी'), when('आँधी'), when('सुबह', 'memory'), when('आशीर्वाद')
    if t < tm:
        night = t > ts
        s = [sky(*(NIGHT if night else DAY), 'g_mm')]
        s.append(f'<path d="M0 1180 Q300 1120 600 1160 T1080 1140 V1920 H0Z" fill="{"#1E3A2A" if night else GROUND}"/>')
        for x, sc in ((90, 1.0), (980, 1.1), (330, 0.7), (760, 0.75)):
            sw = 14 * math.sin(t * 5 + x) if night else 0
            s.append(f'<g transform="rotate({sw:.1f} {x} 1200)">{tree(x, 1200, sc, t, "#2E6A4A" if night else "#3E8A5A")}</g>')
        bob = 8 * abs(math.sin(t * 6))
        for x, who in ((420, krishna(t, walk=1.0)), (650, sudama(t, 'raise', patches=False))):
            s.append(put(x, 1700 - bob, 0.62, who))
        if t > tw:
            for x in (420, 650):
                s.append(f'<g transform="translate({x} {1700-560-bob:.0f})"><rect x="-90" y="-30" width="180" height="30" rx="12" fill="#8A5A2E" stroke="{O}" stroke-width="4"/><rect x="-80" y="-56" width="160" height="28" rx="12" fill="#A06A3A" stroke="{O}" stroke-width="4"/></g>')
        if night:
            for i in range(40):
                x = (i * 137 + t * 900) % 1200 - 60; y = (i * 263 + t * 1500) % 1920
                s.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x-24:.0f}" y2="{y+60:.0f}" stroke="#BFD8F0" stroke-width="4" opacity=".6"/>')
            if (t * 2.3) % 3 < 0.15:
                s.append('<rect width="1080" height="1920" fill="#FFFFFF" opacity=".35"/><path d="M700 200 L640 420 L700 420 L620 700" fill="none" stroke="#FFF8C0" stroke-width="12"/>')
        world = ''.join(s)
    else:
        s = [sky('#1E3A8A', '#E8A07A', '#FFE0A0', 'g_mm2')]
        k = ease(clamp((t - tm) / 1.5))
        s.append(f'<circle cx="540" cy="{1250-200*k:.0f}" r="110" fill="#FFD27A"/><circle cx="540" cy="{1250-200*k:.0f}" r="260" fill="url(#halo)"/>')
        s.append(f'<path d="M0 1180 Q300 1120 600 1160 T1080 1140 V1920 H0Z" fill="{GROUND}"/>')
        s.append(put(300, 1720, 0.82, rishi(t, 'stand', glow=0.5 if t > tb else 0)))
        s.append(put(620, 1700, 0.66, krishna(t, pose='namaste')))
        s.append(put(840, 1700, 0.66, sudama(t, 'pray', patches=False)))
        if t > tb: s.append(sparkles(t, seed=11, n=12, area=(450, 900, 980, 1250)))
        world = ''.join(s)
    over = tag('गुरु सांदीपनि का आश्रम', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - tw + 0.3) / 0.3)), 56)
    over += tag('वन से लकड़ी', 540, 470, popscale(t, tw) * (1 - clamp((t - ts + 0.3) / 0.3)), 60)
    over += tag('रात में आँधी-बारिश', 540, 470, popscale(t, ts) * (1 - clamp((t - tm + 0.3) / 0.3)), 58, '#BFD8F0')
    over += tag('गुरु का आशीर्वाद', 540, 470, popscale(t, tb), 60, '#FFD54A')
    return S.frame('memory', t, world, over)


def scene_bundle(t):
    a = SC['bundle']['start']
    tp, tl, tk = when('प्रेम', 'bundle'), when('संकोच', 'bundle'), when('पोटली', 'bundle')
    s = [hall(t, 'g_bd')]
    s.append(put(330, 1720, 0.86, krishna(t, pose='reach' if t > tk else 'point')))
    s.append(put(780, 1720, 0.84, sudama(t, 'stand', look=-4, head_down=1.0 if t > tl else 0)))
    u = ease(clamp((t - tk - 0.3) / 1.0))
    s.append(potli(860 - 380 * u, 1420 - 40 * u, 0.7))
    icons = [f'<path d="M0 30 Q-40 -10 0 -50 Q40 -10 0 30Z" fill="#4E9A5A" stroke="{O}" stroke-width="5"/>',
             ''.join(f'<ellipse cx="{22*math.cos(a2):.0f}" cy="{22*math.sin(a2):.0f}" rx="20" ry="14" fill="#F28AB8" stroke="{O}" stroke-width="4" transform="rotate({math.degrees(a2):.0f} {22*math.cos(a2):.0f} {22*math.sin(a2):.0f})"/>' for a2 in [i * 1.2566 for i in range(5)]) + f'<circle r="12" fill="#FFD54A" stroke="{O}" stroke-width="3"/>',
             f'<circle r="38" fill="#E8913A" stroke="{O}" stroke-width="5"/><path d="M0 -38 q10 -20 24 -22" fill="none" stroke="#4E9A5A" stroke-width="6"/>',
             f'<path d="M0 -44 Q-34 0 -30 18 Q-24 44 0 44 Q24 44 30 18 Q34 0 0 -44Z" fill="#9AD8F0" stroke="{O}" stroke-width="5"/>']
    if tp < t < tl:
        for i, ic in enumerate(icons):
            k = popscale(t, tp + 0.5 + i * 0.4)
            s.append(f'<g transform="translate({240+i*200} 800) scale({k*1.3:.2f})"><circle r="70" fill="#FFF8E0" stroke="{O}" stroke-width="5"/>{ic}</g>')
    over = tag('पत्ता, फूल, फल, जल', 540, 470, popscale(t, tp) * (1 - clamp((t - tl + 0.3) / 0.3)), 60, '#FFD54A')
    over += tag('संकोच में सुदामा', 540, 470, popscale(t, tl) * (1 - clamp((t - tk + 0.3) / 0.3)), 58)
    over += tag('कृष्ण ने पोटली खींच ली', 540, 470, popscale(t, tk), 56)
    return S.frame('bundle', t, ''.join(s), over)


def scene_eat(t):
    a = SC['eat']['start']
    td, th, tsm = when('दूसरी'), when('हाथ', 'eat'), when('संपदा')
    s = [hall(t, 'g_et')]
    s.append(potli(700, 1440, 0.8, open_k=1.0))
    pose = 'eat' if t < td else 'reach'
    s.append(put(560, 1720, 0.86, krishna(t, pose=pose)))
    if t < td:
        for i in range(6):
            u = ((t * 1.5 + i / 6) % 1)
            s.append(f'<circle cx="{560+40*math.sin(i*2):.0f}" cy="{1110-80*u:.0f}" r="6" fill="#FFE08A" opacity="{1-u:.2f}"/>')
    if t > th - 1.0:
        e = ease(clamp((t - th + 1.0) / 1.0))
        s.append(put(-100 + 360 * e, 1720, 0.82, rukmini(t, pose='ask' if t > th else 'stand')))
    if t > th:
        k = ease(clamp((t - th) / 0.5))
        s.append(f'<circle cx="470" cy="1330" r="{90*k:.0f}" fill="url(#aglow)" opacity=".9"/>')
    if t > tsm:
        s.append(bubble(840, 760, 150, '<circle r="150" fill="#BFE0F0"/>' + gold_palace(0, 90, 0.26, t), popscale(t, tsm)))
    over = tag('एक मुट्ठी', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - th + 0.3) / 0.3)), 66, '#FFD54A')
    over += tag('रुक्मिणी ने हाथ थामा', 540, 470, popscale(t, th) * (1 - clamp((t - tsm + 0.3) / 0.3)), 58)
    over += tag('एक मुट्ठी ही काफ़ी', 540, 470, popscale(t, tsm), 62, '#FFD54A')
    return S.frame('eat', t, ''.join(s), over)


def scene_return(t):
    a, b = SC['return']['start'], SC['return']['end']
    tg = when('घमंड')
    s = [sky(*DAY, 'g_rt')]
    s.append(f'<path d="M0 1160 Q300 1100 600 1140 T1080 1120 V1920 H0Z" fill="{GROUND}"/>')
    off = (t - a) * 60
    for i in range(5):
        x = (i * 260 - off) % 1400 - 160
        s.append(tree(x, 1180, 0.7, t, '#3E8A5A'))
    s.append('<path d="M0 1560 Q540 1500 1080 1560 L1080 1760 Q540 1700 0 1760Z" fill="#C8A878"/>')
    s.append(put(520, 1700 - 10 * abs(math.sin(t * 6)), 0.84, sudama(t, 'stand', look=3)))
    if t > tg:
        s.append(bubble(800, 760, 150, f'<circle r="140" fill="#FFF3C4"/>' + put(0, 330, 0.5, krishna(t)), popscale(t, tg)))
    over = tag('बिना कुछ माँगे', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - tg + 0.3) / 0.3)), 62)
    over += tag('ताकि घमंड न हो', 540, 470, popscale(t, tg), 60, '#FFD54A')
    return S.frame('return', t, ''.join(s), over)


def scene_home(t):
    a = SC['home']['start']
    tm, tw = when('महल', 'home'), when('गहनों')
    r = ease(clamp((t - tm) / 1.6))
    s = [village(t, 'g_hm', rich=r)]
    if r > 0: s.append(sparkles(t, seed=13, n=14, area=(160, 700, 920, 1260)))
    s.append(put(800, 1720, 0.84, sudama(t, 'stand' if t < tw else 'pray', look=-4)))
    if t > tw:
        e = ease(clamp((t - tw) / 1.2))
        s.append(put(-80 + 380 * e, 1720, 0.82, wife(t, rich=True, pose='namaste')))
    over = tag('झोपड़ी की जगह महल', 540, 470, popscale(t, tm) * (1 - clamp((t - tw + 0.3) / 0.3)), 58, '#FFD54A')
    over += tag('गहनों से सजी पत्नी', 540, 470, popscale(t, tw), 58)
    return S.frame('home', t, ''.join(s), over)


def scene_end(t):
    a = SC['end']['start']
    ts = when('यह कथा', 'end')
    s = [sky(*SKY, 'g_en'), stars(t, 21, 80, 1000)]
    s.append(f'<path d="M0 1180 Q300 1120 600 1160 T1080 1140 V1920 H0Z" fill="{GROUND}"/>')
    s.append(f'<circle cx="540" cy="760" r="{300+20*math.sin(t*2):.0f}" fill="url(#halo)" opacity=".7"/>')
    s.append(put(540, 1080, 0.55, krishna(t, pose='namaste')))
    s.append(put(540, 1740, 0.82, sudama(t, 'pray', patches=False)))
    s.append(sparkles(t, seed=17, n=10, area=(300, 500, 780, 1000)))
    over = tag('बिना आसक्ति, केवल भक्ति', 540, 470, popscale(t, a + 0.3) * (1 - clamp((t - ts + 0.3) / 0.3)), 56, '#FFD54A')
    over += source_card('भागवत पुराण 10.80 और 10.81', popscale(t, ts), 470)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'intro': scene_intro, 'wife': scene_wife, 'gift': scene_gift, 'dwarka': scene_dwarka,
          'honor': scene_honor, 'memory': scene_memory, 'bundle': scene_bundle, 'eat': scene_eat, 'return': scene_return,
          'home': scene_home, 'end': scene_end}
