import math, random, os
from PIL import ImageFont
FONT = os.environ.get('VFONT', 'Poppins')
FONT_PATH = {'Poppins': '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 'Hind': os.path.expanduser('~/.fonts/Hind-Bold.ttf')}[FONT]

W, H = 1080, 1920
O = '#2B1B3A'
SK, SKD = '#8DB6E3', '#6E97C6'
DEFS = '''<defs>
<radialGradient id="moonglow"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".55"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient>
<radialGradient id="aglow"><stop offset="0" stop-color="#FFE9A0" stop-opacity=".95"/><stop offset="1" stop-color="#FFB84D" stop-opacity="0"/></radialGradient>
<radialGradient id="bglow"><stop offset="0" stop-color="#BFEBFF" stop-opacity=".95"/><stop offset="1" stop-color="#5FB8FF" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="#FFF3C4" stop-opacity=".75"/><stop offset=".6" stop-color="#FFD27A" stop-opacity=".25"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient>
<radialGradient id="flame"><stop offset="0" stop-color="#FFF8D6"/><stop offset=".5" stop-color="#FFC94A"/><stop offset="1" stop-color="#FF7A1A"/></radialGradient>
<radialGradient id="lampglow"><stop offset="0" stop-color="#FFD27A" stop-opacity=".7"/><stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient>
<radialGradient id="redglow"><stop offset="0" stop-color="#FF8A3D" stop-opacity=".6"/><stop offset="1" stop-color="#FF5A2A" stop-opacity="0"/></radialGradient>
<radialGradient id="lotusglow"><stop offset="0" stop-color="#FFE3F0" stop-opacity=".9"/><stop offset="1" stop-color="#FF9CC8" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFE38A" stop-opacity=".0"/><stop offset=".3" stop-color="#FFE38A" stop-opacity=".4"/><stop offset="1" stop-color="#FFE38A" stop-opacity="0"/></linearGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF4D6" stop-opacity=".55"/><stop offset="1" stop-color="#FFF4D6" stop-opacity="0"/></linearGradient>
<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="blur2"><feGaussianBlur stdDeviation="14"/></filter>
</defs>'''


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{body}</svg>'


def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def pop(t, t0, d=0.35):
    """0..1 overshoot scale for an element appearing at t0"""
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return 1 + 0.25 * math.sin(math.pi * x) * (1 - x) + (x - 1) * (1 - x) * 0  # gentle
def popscale(t, t0, d=0.35):
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x) * (1 + 0.18 * math.sin(math.pi * x))


def ln(x1, y1, x2, y2, w, c):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{O}" stroke-width="{w+8}" stroke-linecap="round"/>'
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')


def poly(pts, w, c):  # thick rounded polyline (limb with elbow)
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{O}" stroke-width="{w+8}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def sky(c1, c2, c3, gid):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></linearGradient>'
            f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>')


def stars(t, seed=1, n=130, ymax=1300):
    r = random.Random(seed); out = []
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, ymax); rad = r.choice([1.5, 2, 2.5, 3.5])
        ph = r.uniform(0, 6.28); o = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(t * r.uniform(1, 3) + ph))
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="#FFF" opacity="{o:.2f}"/>')
    return ''.join(out)


def spark(x, y, r, o): return f'<path d="M{x:.1f} {y-r:.1f} Q{x:.1f} {y:.1f} {x+r:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y+r:.1f} Q{x:.1f} {y:.1f} {x-r:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y-r:.1f}Z" fill="#FFF4C2" opacity="{o:.2f}"/>'


def sparkles(t, seed=3, n=18, area=(40, 1040, 80, 1500), avoid=None):
    r = random.Random(seed); out = []
    for _ in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
        if avoid and avoid[0] < x < avoid[1] and avoid[2] < y < avoid[3]: continue
        ph = r.uniform(0, 6.28); sp = r.uniform(1.2, 2.6)
        o = 0.5 + 0.5 * math.sin(t * sp + ph)
        s = r.choice([8, 12, 16]) * (0.6 + 0.4 * o)
        out.append(spark(x, y - 6 * t % 40 * 0, s, 0.25 + 0.65 * o))
    return ''.join(out)


def moon(x, y, r=72):
    return (f'<circle cx="{x}" cy="{y}" r="{r*2.6:.0f}" fill="url(#moonglow)"/><circle cx="{x}" cy="{y}" r="{r}" fill="#FFF4D2"/>'
            f'<circle cx="{x-r*0.28:.0f}" cy="{y-r*0.25:.0f}" r="{r*0.17:.0f}" fill="#EFE2BC"/><circle cx="{x+r*0.36:.0f}" cy="{y+r*0.36:.0f}" r="{r*0.11:.0f}" fill="#EFE2BC"/>')


def label(text, y, o=1, size=64, color='#FFE7B0'):
    return (f'<g opacity="{o:.2f}"><text x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" '
            f'fill="#FFB54A" opacity=".55" filter="url(#blur)">{text}</text>'
            f'<text x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{color}" '
            f'stroke="#3A1A08" stroke-width="7" stroke-linejoin="round" paint-order="stroke">{text}</text></g>')


# ---------- caption ----------
_font = {}
def _f(size):
    if size not in _font:
        _font[size] = ImageFont.truetype(FONT_PATH, size)
    return _font[size]


def caption(text, t, t0, y=1350):
    parts = []; hl = False
    for i, seg in enumerate(text.split('*')):
        if seg: parts.append((seg, i % 2 == 1))
    plain = text.replace('*', '')
    size = 60
    while _f(size).getlength(plain) > 960 and size > 36: size -= 2
    k = clamp((t - t0) / 0.14)
    sc = 0.88 + 0.12 * ease(k)
    out = (f'<g opacity="{ease(k):.2f}" transform="translate(540 {y}) scale({sc:.3f}) translate(-540 {-y})">'
           f'<text xml:space="preserve" x="540" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" '
           f'stroke="#1A1030" stroke-width="11" stroke-linejoin="round" paint-order="stroke">')
    for seg, h in parts:
        out += f'<tspan fill="{"#FFD54A" if h else "#FFFFFF"}">{seg}</tspan>'
    return out + '</text></g>'


# ---------- props ----------
def city(cx, cy, sc, cols, glow=0.0, o=1.0):
    main, light, dark = cols
    g = [f'<g opacity="{o:.2f}" transform="translate({cx:.1f},{cy:.1f}) scale({sc:.3f})">']
    g.append(f'<ellipse cx="0" cy="-20" rx="{130+60*glow:.0f}" ry="{70+40*glow:.0f}" fill="{main}" opacity="{0.2+0.5*glow:.2f}" filter="url(#blur2)"/>')
    g.append(f'<path d="M-110 10 L110 10 L60 70 L20 120 L0 150 L-25 110 L-70 60Z" fill="#4A3560" stroke="{O}" stroke-width="5"/>')
    g.append('<path d="M-110 10 L110 10 L95 26 L-95 26Z" fill="#6B5285"/>')
    for bx_, bw, bh in [(-85, 40, 55), (-40, 46, 90), (10, 50, 120), (62, 38, 65)]:
        g.append(f'<rect x="{bx_}" y="{10-bh}" width="{bw}" height="{bh}" fill="{main}" stroke="{O}" stroke-width="5"/>')
        g.append(f'<rect x="{bx_+bw-12}" y="{10-bh}" width="12" height="{bh}" fill="{dark}" opacity=".6"/>')
        g.append(f'<path d="M{bx_-2} {10-bh} Q{bx_+bw/2} {10-bh-bw*0.9} {bx_+bw+2} {10-bh}Z" fill="{light}" stroke="{O}" stroke-width="5"/>')
        g.append(f'<line x1="{bx_+bw/2}" y1="{10-bh-bw*0.45}" x2="{bx_+bw/2}" y2="{10-bh-bw*0.45-28}" stroke="{O}" stroke-width="4"/><circle cx="{bx_+bw/2}" cy="{10-bh-bw*0.45-30}" r="5" fill="#FFD54A"/>')
        for wy in range(int(10 - bh + 18), 0, 26):
            g.append(f'<rect x="{bx_+bw/2-6}" y="{wy}" width="12" height="14" rx="6" fill="#FFE9A0"/>')
    g.append('</g>')
    return ''.join(g)


GOLD = ('#F2C14E', '#FFE08A', '#B8862B')
SILVER = ('#C9D3E0', '#EEF2F7', '#8E99A8')
IRON = ('#7C808C', '#A3A7B2', '#4B4F5A')


def diya(x, y, s, t, seed=0, glow=True):
    f = 1 + 0.12 * math.sin(t * 9 + seed * 1.7) + 0.06 * math.sin(t * 23 + seed)
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">'
    if glow: g += f'<circle cx="0" cy="-26" r="{60*f:.1f}" fill="url(#lampglow)"/>'
    g += (f'<path d="M-30 -8 Q0 26 30 -8 Q34 -14 26 -14 L-26 -14 Q-34 -14 -30 -8Z" fill="#C8642E" stroke="{O}" stroke-width="3.5"/>'
          f'<path d="M-24 -14 Q0 -6 24 -14" fill="none" stroke="#8E3C1A" stroke-width="3"/>'
          f'<g transform="translate(0 -16) scale(1 {f:.3f})"><path d="M0 -36 Q12 -16 8 -4 Q0 4 -8 -4 Q-12 -16 0 -36Z" fill="url(#flame)"/></g></g>')
    return g


def cloud(x, y, s, col='#F4EEFF', o=1):
    return (f'<g opacity="{o}" transform="translate({x},{y}) scale({s})"><path d="M-160 30 Q-170 -20 -110 -20 Q-100 -70 -40 -60 Q-10 -100 40 -70 '
            f'Q100 -80 110 -30 Q170 -30 160 30Z" fill="{col}"/></g>')


# ---------- Shiva (model space: body x=270, feet y=1662) ----------
HX, HY = 560, 960
D = (0.428, -0.904); P = (0.904, 0.428)
def along(t): return HX + D[0] * t, HY + D[1] * t


def _head(X, HY_, t, eyes='open', look=4):
    s = []
    s.append(f'<ellipse cx="{X-66}" cy="{HY_+8}" rx="14" ry="20" fill="{SK}" stroke="{O}" stroke-width="5"/><ellipse cx="{X+66}" cy="{HY_+8}" rx="14" ry="20" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="{X-66}" cy="{HY_+32}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/><circle cx="{X+66}" cy="{HY_+32}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    s.append(f'<ellipse cx="{X}" cy="{HY_}" rx="64" ry="74" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M{X-66} {HY_-6} Q{X-70} {HY_-80} {X} {HY_-80} Q{X+70} {HY_-80} {X+66} {HY_-6} Q{X+50} {HY_-50} {X} {HY_-52} Q{X-50} {HY_-50} {X-66} {HY_-6}Z" fill="#3B2A22" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M{X-46} {HY_-70} Q{X-60} {HY_-150} {X-20} {HY_-200} Q{X} {HY_-225} {X+20} {HY_-200} Q{X+60} {HY_-150} {X+46} {HY_-70}Z" fill="#3B2A22" stroke="{O}" stroke-width="5"/>')
    for k in (-22, 0, 22): s.append(f'<path d="M{X+k} {HY_-75} Q{X+k-8} {HY_-140} {X+k} {HY_-195}" fill="none" stroke="#5A4234" stroke-width="5"/>')
    s.append(f'<path d="M{X-32} {HY_-200} q14 -40 54 -30 q-34 0 -40 34z" fill="#FFF4D2" stroke="{O}" stroke-width="3"/>')
    s.append(f'<rect x="{X-50}" y="{HY_-90}" width="100" height="14" rx="7" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    for k in (-14, -4, 6): s.append(f'<line x1="{X-30}" y1="{HY_-38+k*0.9:.0f}" x2="{X+30}" y2="{HY_-38+k*0.9:.0f}" stroke="#F4F1EA" stroke-width="3.5" stroke-linecap="round"/>')
    s.append(f'<ellipse cx="{X}" cy="{HY_-37}" rx="4" ry="9" fill="#D0353A"/>')
    blink = (t % 3.9) < 0.13
    for ex in (-24, 24):
        if eyes == 'closed' or blink:
            s.append(f'<path d="M{X+ex-12} {HY_+2} q12 9 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{X+ex}" cy="{HY_+2}" rx="11" ry="9" fill="#FFFFFF" stroke="{O}" stroke-width="3"/><circle cx="{X+ex+look}" cy="{HY_+1}" r="5.5" fill="{O}"/>')
        s.append(f'<path d="M{X+ex-13} {HY_-14} q13 -7 26 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path d="M{X-2} {HY_+12} q-6 14 4 18" fill="none" stroke="{SKD}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path d="M{X-16} {HY_+42} q16 8 30 -2" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    return ''.join(s)


def _torso(X, dy=0):
    s = []
    s.append(f'<path d="M{X-72} {1085+dy} Q{X-80} {1200+dy} {X-66} {1282+dy} L{X+66} {1282+dy} Q{X+80} {1200+dy} {X+72} {1085+dy} Q{X} {1060+dy} {X-72} {1085+dy}Z" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M{X+30} {1095+dy} Q{X+70} {1190+dy} {X+60} {1278+dy} L{X+66} {1282+dy} Q{X+80} {1200+dy} {X+72} {1085+dy}Z" fill="{SKD}" opacity=".5"/>')
    for i in range(15):
        a = math.radians(180 * i / 14)
        s.append(f'<circle cx="{X-58*math.cos(a):.0f}" cy="{1105+dy+75*math.sin(a):.0f}" r="7" fill="#7A3E22" stroke="{O}" stroke-width="2"/>')
    s.append(f'<rect x="{X-20}" y="{1035+dy}" width="40" height="55" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    sn = f'M{X-60} {1088+dy} Q{X} {1125+dy} {X+60} {1088+dy}'
    s.append(f'<path d="{sn}" fill="none" stroke="{O}" stroke-width="24" stroke-linecap="round"/><path d="{sn}" fill="none" stroke="#4E9C62" stroke-width="16" stroke-linecap="round"/>')
    sn2 = f'M{X+60} {1088+dy} Q{X+92} {1060+dy} {X+86} {1020+dy}'
    s.append(f'<path d="{sn2}" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="{sn2}" fill="none" stroke="#4E9C62" stroke-width="14" stroke-linecap="round"/>')
    s.append(f'<ellipse cx="{X+88}" cy="{1010+dy}" rx="22" ry="16" fill="#4E9C62" stroke="{O}" stroke-width="5"/><circle cx="{X+94}" cy="{1005+dy}" r="3.5" fill="{O}"/>')
    return ''.join(s)


def _lower(X):
    s = [ln(X-30, 1470, X-38, 1650, 40, SK), ln(X+30, 1470, X+40, 1650, 40, SK)]
    s.append(f'<ellipse cx="{X-48}" cy="1662" rx="38" ry="16" fill="{SK}" stroke="{O}" stroke-width="5"/><ellipse cx="{X+52}" cy="1662" rx="38" ry="16" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M{X-78} 1280 L{X+78} 1280 L{X+92} 1490 L{X+40} 1470 L{X} 1500 L{X-40} 1470 L{X-92} 1490Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
    for a, b in [(-60, 1320), (-20, 1360), (30, 1330), (60, 1400), (-55, 1420), (10, 1440)]:
        s.append(f'<path d="M{X+a} {b} q10 6 20 0 q10 -6 18 2" fill="none" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<rect x="{X-82}" y="1270" width="164" height="22" rx="8" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>')
    return ''.join(s)


def trishul(x, y0, y1):
    s = ln(x, y0, x, y1, 12, '#C9A25A')
    s += (f'<path d="M{x-40} {y0-20} Q{x-42} {y0-80} {x-28} {y0-110} Q{x-30} {y0-60} {x-10} {y0-30} L{x} {y0-140} L{x+10} {y0-30} '
          f'Q{x+30} {y0-60} {x+28} {y0-110} Q{x+42} {y0-80} {x+40} {y0-20}Z" fill="#D9DEE6" stroke="{O}" stroke-width="5"/>')
    s += f'<rect x="{x-44}" y="{y0-24}" width="88" height="16" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="4"/>'
    s += f'<circle cx="{x}" cy="{y0+40}" r="16" fill="#C8642E" stroke="{O}" stroke-width="4"/>'
    return s


def shiva_stand(t, eyes='open', look=0):
    X = 270
    s = [_lower(X), _torso(X)]
    s.append(poly([(X-66, 1100), (X-92, 1200), (X-88, 1290)], 30, SK))
    s.append(f'<circle cx="{X-88}" cy="1296" r="19" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(trishul(X+150, 860, 1660))
    s.append(poly([(X+66, 1100), (X+110, 1200), (X+150, 1180)], 30, SK))
    s.append(f'<circle cx="{X+150}" cy="1180" r="20" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    for cx in (X-80, X+86): s.append(f'<rect x="{cx-18}" y="1140" width="36" height="12" rx="5" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    s.append(_head(X, 975, t, eyes, look))
    return ''.join(s)


def shiva_meditate(t, eyes='closed'):
    X = 270; dy = 0
    s = []
    # crossed legs
    s.append(f'<path d="M{X-170} 1330 Q{X-160} 1270 {X} 1280 Q{X+160} 1270 {X+170} 1330 Q{X+120} 1375 {X} 1365 Q{X-120} 1375 {X-170} 1330Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
    for a, b in [(-120, 1320), (-50, 1335), (40, 1330), (110, 1318)]:
        s.append(f'<path d="M{X+a} {b} q10 6 20 0 q10 -6 18 2" fill="none" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<ellipse cx="{X-60}" cy="1338" rx="34" ry="14" fill="{SK}" stroke="{O}" stroke-width="5"/><ellipse cx="{X+60}" cy="1338" rx="34" ry="14" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(_torso(X))
    s.append(f'<path d="M{X-74} 1262 L{X+74} 1262 L{X+150} 1300 Q{X} 1330 {X-150} 1300Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
    s.append(f'<rect x="{X-82}" y="1258" width="164" height="22" rx="8" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>')
    s.append(poly([(X-66, 1100), (X-110, 1200), (X-140, 1300)], 30, SK))
    s.append(poly([(X+66, 1100), (X+110, 1200), (X+140, 1300)], 30, SK))
    for hx in (X-140, X+140): s.append(f'<circle cx="{hx}" cy="1302" r="19" fill="{SK}" stroke="{O}" stroke-width="5"/><circle cx="{hx}" cy="1302" r="6" fill="none" stroke="{O}" stroke-width="3"/>')
    s.append(_head(X, 975, t, eyes, 0))
    return ''.join(s)


def shiva_archer(t, released=False, bow=True, arrow=True, arrow_glow='aglow', bowcol='#E2A93B'):
    X = 270
    s = [_lower(X), _torso(X)]
    pull = 0 if released else 150
    dhx, dhy = HX - D[0] * 150, HY - D[1] * 150
    if released:
        dhx, dhy = X + 70, 1150
    s.append(poly([(X-62, 1100), (X+20, 1150), (dhx, dhy)], 28, SK))
    s.append(ln(X+62, 1100, HX, HY, 30, SK))
    s.append(f'<circle cx="{dhx:.0f}" cy="{dhy:.0f}" r="20" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    if bow:
        L = 185
        t1 = (HX + P[0] * L - D[0] * 55, HY + P[1] * L - D[1] * 55); t2 = (HX - P[0] * L - D[0] * 55, HY - P[1] * L - D[1] * 55)
        c = (2 * HX - (t1[0] + t2[0]) / 2, 2 * HY - (t1[1] + t2[1]) / 2)
        if released:
            s.append(f'<line x1="{t1[0]:.0f}" y1="{t1[1]:.0f}" x2="{t2[0]:.0f}" y2="{t2[1]:.0f}" stroke="#F3E7C9" stroke-width="3"/>')
        else:
            s.append(f'<line x1="{t1[0]:.0f}" y1="{t1[1]:.0f}" x2="{dhx:.0f}" y2="{dhy:.0f}" stroke="#F3E7C9" stroke-width="3"/><line x1="{t2[0]:.0f}" y1="{t2[1]:.0f}" x2="{dhx:.0f}" y2="{dhy:.0f}" stroke="#F3E7C9" stroke-width="3"/>')
        bp = f'M{t1[0]:.0f} {t1[1]:.0f} Q{c[0]:.0f} {c[1]:.0f} {t2[0]:.0f} {t2[1]:.0f}'
        s.append(f'<path d="{bp}" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="{bp}" fill="none" stroke="{bowcol}" stroke-width="13" stroke-linecap="round"/>')
    if arrow and not released:
        s.append(arrow_svg(*along(110), glow=arrow_glow, tail=(dhx, dhy)))
    s.append(f'<circle cx="{HX}" cy="{HY}" r="21" fill="{SK}" stroke="{O}" stroke-width="5"/>')
    s.append(_head(X, 975, t, 'open', 4))
    return ''.join(s)


def arrow_svg(tipx, tipy, glow='aglow', tail=None, length=None):
    if tail is None:
        L = length or 285
        tail = (tipx - D[0] * L, tipy - D[1] * L)
    s = f'<circle cx="{tipx:.0f}" cy="{tipy:.0f}" r="70" fill="url(#{glow})"/>'
    s += f'<line x1="{tail[0]:.0f}" y1="{tail[1]:.0f}" x2="{tipx:.0f}" y2="{tipy:.0f}" stroke="{O}" stroke-width="12" stroke-linecap="round"/><line x1="{tail[0]:.0f}" y1="{tail[1]:.0f}" x2="{tipx:.0f}" y2="{tipy:.0f}" stroke="#FFF1B8" stroke-width="6" stroke-linecap="round"/>'
    ah = f'{tipx+D[0]*34:.0f},{tipy+D[1]*34:.0f} {tipx+P[0]*14:.0f},{tipy+P[1]*14:.0f} {tipx-P[0]*14:.0f},{tipy-P[1]*14:.0f}'
    s += f'<polygon points="{ah}" fill="#FFD54A" stroke="{O}" stroke-width="4"/>'
    return s


def place(x, y, s, inner, mx=270, my=1662):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f}) translate({-mx},{-my})">{inner}</g>'


# ---------- Asura (local: feet centre at 0,0) ----------
def asura(t, skin, dhoti, pose='stand', beard=False, headwear='crown', expr='calm', seed=0, look=0):
    sd = '#00000022'
    s = []
    bob = 0
    s.append(ln(-28, -190, -34, -12, 38, skin) + ln(28, -190, 34, -12, 38, skin))
    s.append(f'<ellipse cx="-44" cy="-2" rx="36" ry="15" fill="{skin}" stroke="{O}" stroke-width="5"/><ellipse cx="44" cy="-2" rx="36" ry="15" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-80 -405 L80 -405 L92 -200 Q46 -180 0 -215 Q-46 -180 -92 -200Z" fill="{dhoti}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 -400 L-8 -215" stroke="{O}" stroke-width="4" opacity=".5"/>')
    s.append(f'<path d="M-84 -595 Q-92 -480 -74 -398 L74 -398 Q92 -480 84 -595 Q0 -620 -84 -595Z" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M30 -585 Q80 -490 68 -402 L74 -398 Q92 -480 84 -595Z" fill="#000" opacity=".12"/>')
    s.append(f'<rect x="-86" y="-420" width="172" height="24" rx="9" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-50 -585 Q0 -530 50 -585" fill="none" stroke="#E2A93B" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<rect x="-22" y="-640" width="44" height="55" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    # arms
    if pose == 'pray':
        arms = [[(-80, -575), (-110, -480), (-14, -500)], [(80, -575), (110, -480), (14, -500)]]
        hands = [(-10, -505), (10, -505)]
    elif pose == 'evil':
        w = 8 * math.sin(t * 9 + seed)
        arms = [[(-80, -575), (-160, -640), (-170 + w, -760)], [(80, -575), (160, -640), (170 - w, -760)]]
        hands = [(-170 + w, -770), (170 - w, -770)]
    elif pose == 'raise':
        arms = [[(-80, -575), (-110, -470), (-100, -400)], [(80, -575), (170, -640), (210, -760)]]
        hands = [(-100, -398), (210, -770)]
    else:
        arms = [[(-80, -575), (-110, -480), (-100, -400)], [(80, -575), (110, -480), (100, -400)]]
        hands = [(-100, -398), (100, -398)]
    for a in arms: s.append(poly(a, 32, skin))
    for hx, hy in hands: s.append(f'<circle cx="{hx}" cy="{hy}" r="21" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    for a in arms: s.append(f'<rect x="{a[0][0]*1.18-18:.0f}" y="-540" width="36" height="12" rx="5" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    # head
    hy = -700
    s.append(f'<ellipse cx="-64" cy="{hy+8}" rx="14" ry="20" fill="{skin}" stroke="{O}" stroke-width="5"/><ellipse cx="64" cy="{hy+8}" rx="14" ry="20" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="-64" cy="{hy+32}" r="8" fill="#FFD54A" stroke="{O}" stroke-width="3"/><circle cx="64" cy="{hy+32}" r="8" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    s.append(f'<ellipse cx="0" cy="{hy}" rx="64" ry="72" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if beard:
        s.append(f'<path d="M-58 {hy+10} Q-60 {hy+120} 0 {hy+150} Q60 {hy+120} 58 {hy+10} Q30 {hy+60} 0 {hy+60} Q-30 {hy+60} -58 {hy+10}Z" fill="#F2EEE6" stroke="{O}" stroke-width="5"/>')
    if headwear == 'crown':
        s.append(f'<path d="M-58 {hy-40} L-62 {hy-110} L-30 {hy-80} L0 {hy-130} L30 {hy-80} L62 {hy-110} L58 {hy-40}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<circle cx="0" cy="{hy-78}" r="10" fill="#D0353A" stroke="{O}" stroke-width="3"/>')
        s.append(f'<path d="M-64 {hy-30} Q0 {hy-56} 64 {hy-30}" fill="none" stroke="#3B2A22" stroke-width="16" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M-68 {hy-20} Q-80 {hy-110} 0 {hy-112} Q80 {hy-110} 68 {hy-20} Q0 {hy-50} -68 {hy-20}Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M-50 {hy-60} Q0 {hy-100} 50 {hy-70}" fill="none" stroke="#B85E22" stroke-width="5"/><circle cx="0" cy="{hy-62}" r="9" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    blink = ((t + seed * 1.3) % 4.1) < 0.13
    for ex in (-24, 24):
        if blink:
            s.append(f'<path d="M{ex-12} {hy} q12 8 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{ex}" cy="{hy}" rx="11" ry="10" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy}" r="5.5" fill="{O}"/>')
        if expr == 'evil':
            s.append(f'<path d="M{ex-16 if ex<0 else ex-14} {hy-24 if ex<0 else hy-12} L{ex+14 if ex<0 else ex+16} {hy-12 if ex<0 else hy-24}" stroke="{O}" stroke-width="8" stroke-linecap="round"/>')
        else:
            s.append(f'<path d="M{ex-14} {hy-18} q14 -8 28 0" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
    s.append(f'<path d="M-2 {hy+8} q-6 14 4 18" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="4" stroke-linecap="round"/>')
    mc = '#F2EEE6' if beard else '#2B1B3A'
    s.append(f'<path d="M0 {hy+32} Q-30 {hy+20} -48 {hy+38} Q-30 {hy+32} -16 {hy+42} Q-6 {hy+40} 0 {hy+36} Q6 {hy+40} 16 {hy+42} Q30 {hy+32} 48 {hy+38} Q30 {hy+20} 0 {hy+32}Z" fill="{mc}" stroke="{O}" stroke-width="3"/>')
    if expr == 'evil':
        s.append(f'<path d="M-24 {hy+50} Q0 {hy+72} 24 {hy+50}Z" fill="#5A1020" stroke="{O}" stroke-width="3"/><path d="M-16 {hy+51} l5 9 l5 -8Z M16 {hy+51} l-5 9 l-5 -8Z" fill="#FFF"/>')
    elif not beard:
        s.append(f'<path d="M-12 {hy+54} q12 5 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    return ''.join(s)


def put(x, y, s, inner):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">{inner}</g>'
