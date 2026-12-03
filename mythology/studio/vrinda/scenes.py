import json, math, random, sys
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, asura, shiva_stand, place, moon

TM = json.load(open('/home/claude/vrinda/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
XDEFS = ('<defs><radialGradient id="shield"><stop offset=".7" stop-color="#9FE8FF" stop-opacity="0"/><stop offset=".92" stop-color="#9FE8FF" stop-opacity=".55"/><stop offset="1" stop-color="#9FE8FF" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="blueaura"><stop offset="0" stop-color="#7FB8FF" stop-opacity=".6"/><stop offset="1" stop-color="#7FB8FF" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="cursglow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".7"/><stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FA3C7"/><stop offset="1" stop-color="#1F5F86"/></linearGradient></defs>')

VR = dict(skin='#E8B88A', saree='#2E8B57', border='#E2A93B')
JS, JD = '#7A4E8E', '#C8362E'


def when(scene, word, end=False):
    for c in SC[scene]['caps']:
        if word in c['text'].replace('*', ''):
            return c['end'] if end else c['start']
    print('MISSING', scene, word); return 1e9


def captions(scene, t):
    cur = None
    for c in SC[scene]['caps']:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start']) if cur else ''


def prog(scene, t):
    a, b = SC[scene]['start'], SC[scene]['end']
    return clamp((t - a) / (b - a))


def frame(scene, t, world, over='', z=(1.0, 1.05), c=(540, 1000)):
    zz = z[0] + (z[1] - z[0]) * ease(prog(scene, t))
    return svg(XDEFS + f'<g transform="translate({c[0]} {c[1]}) scale({zz:.4f}) translate({-c[0]} {-c[1]})">{world}</g>{over}{captions(scene, t)}')


def tag(text, x, y, k, size=44, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 64
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def vrinda(t, **kw): return woman(t, VR['skin'], VR['saree'], VR['border'], crown=True, **kw)
def parvati(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def jal(t, pose='stand', expr='calm', **kw): return asura(t, JS, JD, pose, expr=expr, **kw)
def vis(t, **kw): return deity(t, 'vis', **kw)


def shaligram(x, y, s, glow=0.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<circle cx="0" cy="-60" r="{160}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<ellipse cx="0" cy="-60" rx="80" ry="64" fill="#26222E" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-20 -60 a20 20 0 1 1 20 20 a30 30 0 1 1 -40 -30" fill="none" stroke="#E2A93B" stroke-width="4"/>'
    g += f'<ellipse cx="-30" cy="-90" rx="16" ry="8" fill="#FFFFFF" opacity=".25"/>'
    return g + '</g>'


def tulsi_plant(x, y, s, grow=1.0, t=0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    h = 260 * grow
    g += f'<path d="M0 0 L0 {-h:.0f}" stroke="#4E7A3A" stroke-width="10" stroke-linecap="round"/>'
    r = random.Random(3)
    for i in range(14):
        k = clamp(grow * 14 - i)
        if k <= 0: continue
        yy = -20 - i * 17 * grow; side = 1 if i % 2 else -1
        sw = 4 * math.sin(t * 2 + i)
        g += f'<g transform="translate(0 {yy:.0f}) rotate({side*(40+sw):.0f}) scale({k:.2f})"><ellipse cx="0" cy="-32" rx="16" ry="32" fill="#4FA14A" stroke="{O}" stroke-width="3"/></g>'
    if grow >= 1:
        for i in range(3): g += f'<ellipse cx="{(i-1)*14}" cy="{-h-14+abs(i-1)*8:.0f}" rx="7" ry="22" fill="#8E5AA6" stroke="{O}" stroke-width="2"/>'
    return g + '</g>'


def tulsi_chaura(x, y, s, t, grow=1.0, chunri=False):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += f'<path d="M-120 0 L-100 -220 L100 -220 L120 0Z" fill="#E8D6B8" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-130" y="-250" width="260" height="36" rx="8" fill="#D9C2A0" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-40 -110 q40 -50 80 0 q-40 50 -80 0z" fill="#C8362E"/><circle cx="0" cy="-110" r="10" fill="#FFD54A"/>'
    g += tulsi_plant(0, -250, 1.0, grow, t)
    if chunri:
        g += f'<path d="M-90 -380 Q0 -470 90 -380 L70 -300 Q0 -340 -70 -300Z" fill="#E8302E" opacity=".85" stroke="{O}" stroke-width="3"/>'
        g += ''.join(f'<circle cx="{-70+i*20}" cy="{-300-(i%2)*6}" r="5" fill="#FFD54A"/>' for i in range(8))
    return g + '</g>'


def flames(cx, cy, w, t, n=9, h=260):
    out = ''
    for i in range(n):
        x = cx - w / 2 + i * w / (n - 1); hh = h * (0.6 + 0.4 * abs(math.sin(t * 6 + i * 1.3)))
        out += (f'<path d="M{x-40:.0f} {cy} Q{x-34:.0f} {cy-hh*0.6:.0f} {x:.0f} {cy-hh:.0f} Q{x+34:.0f} {cy-hh*0.6:.0f} {x+40:.0f} {cy}Z" fill="#FF7A2A" opacity=".9"/>'
                f'<path d="M{x-20:.0f} {cy} Q{x-16:.0f} {cy-hh*0.4:.0f} {x:.0f} {cy-hh*0.65:.0f} Q{x+16:.0f} {cy-hh*0.4:.0f} {x+20:.0f} {cy}Z" fill="#FFD25A"/>')
    return out


def palace_bg(t, gid, night=True):
    s = [sky('#140D33', '#3D2370', '#6B3A8C', gid) if night else sky('#78B4E0', '#BFE0F0', '#F4EAD2', gid)]
    if night: s.append(stars(t, 3, 80, 900))
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#4A2E68"/>')
    for x in (100, 980): s.append(f'<rect x="{x-40}" y="250" width="80" height="900" fill="#8E6AB0" stroke="{O}" stroke-width="5"/><rect x="{x-60}" y="230" width="120" height="40" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    s.append('<path d="M60 250 Q540 80 1020 250" fill="none" stroke="#E2A93B" stroke-width="16"/>')
    return ''.join(s)


def battle_bg(t, gid):
    s = [sky('#2A0A1C', '#6E1A2A', '#C2452E', gid)]
    s.append('<path d="M0 1450 L200 1200 L380 1380 L600 1150 L820 1400 L1080 1250 V1600 H0Z" fill="#4A1A24"/>')
    s.append('<rect x="0" y="1550" width="1080" height="370" fill="#3A1418"/>')
    return ''.join(s)


# ---------------- scenes ----------------
def scene_hook(t):
    tm = when('hook', 'married to Tulsi')
    if t < tm - 0.2:
        k = clamp((t - when('hook', 'wakes')) / 0.8)
        s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_hk')]
        s.append(f'<rect width="1080" height="1920" fill="#F7D9A8" opacity="{0.6*k:.2f}"/>')
        s.append(f'<circle cx="540" cy="1200" r="{300+200*k:.0f}" fill="url(#halo)"/>')
        s.append('<path d="M0 1720 Q540 1660 1080 1720 V1920 H0Z" fill="#3A2A5A"/>')
        s.append(put(540, 1740, 0.95, vis(t, eyes='open' if k > 0.3 else 'closed', pose='stand')))
        over = label('Dev Uthani Ekadashi', 300, clamp((t - when('hook', 'Dev Uthani')) / 0.4), 82) + label('20 November 2026', 400, clamp((t - when('hook', 'Dev Uthani') - 0.3) / 0.4), 46, '#FFFFFF')
        fi = clamp(t / 0.6)
        over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
        return frame('hook', t, ''.join(s), over)
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_hk2')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    s.append(f'<circle cx="540" cy="1250" r="420" fill="url(#halo)"/>')
    s.append(tulsi_chaura(400, 1720, 1.4, t, chunri=True))
    s.append(shaligram(760, 1720, 1.2, glow=0.6))
    s.append(diya(220, 1800, 1.0, t, 1) + diya(920, 1800, 1.0, t, 2))
    over = label('This is why', 330, clamp((t - when('hook', 'This is why')) / 0.3), 90)
    return frame('hook', t, ''.join(s), over)


def scene_birth(t):
    tg = when('birth', 'Jalandhara')
    if t < tg - 0.2:
        s = [sky('#1A1440', '#3A2A6A', '#6A4A8A', 'g_bi'), stars(t, 5, 80, 900)]
        s.append('<rect x="0" y="1300" width="1080" height="620" fill="url(#sea)"/>')
        for k in range(6):
            y = 1330 + k * 50; off = (t * 40 + k * 90) % 200
            s.append(f'<path d="M{-200+off:.0f} {y} ' + ' '.join('q50 -14 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".6"/>')
        s.append(place(300, 1250, 0.62, shiva_stand(t)))
        tf = when('birth', 'fire'); to = when('birth', 'ocean'); tc = when('birth', 'became a child')
        if t > tf:
            k = clamp((t - tf) / max(0.4, to - tf + 0.3))
            x0, y0 = 300, 1250 - (1662 - 937) * 0.62
            x1, y1 = 780, 1380
            bx, by = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - 200 * math.sin(math.pi * k)
            if k < 1:
                s.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="40" fill="url(#redglow)"/><circle cx="{bx:.0f}" cy="{by:.0f}" r="18" fill="#FFD25A"/>')
            else:
                g = clamp((t - tc) / 0.6)
                s.append(f'<circle cx="780" cy="1380" r="{120+80*g:.0f}" fill="url(#halo)"/>')
                if g > 0: s.append(f'<g opacity="{g:.2f}"><ellipse cx="780" cy="1380" rx="70" ry="44" fill="#FFF3D6" stroke="{O}" stroke-width="4"/><circle cx="780" cy="1350" r="34" fill="{JS}" stroke="{O}" stroke-width="4"/></g>')
        return frame('birth', t, ''.join(s))
    s = [battle_bg(t, 'g_bi2')]
    s.append(put(540, 1760, 0.95, jal(t, 'evil', expr='evil')))
    for i in range(4):
        ph = ((t - tg) * 0.4 + i / 4) % 1
        s.append(f'<g opacity="{(1-ph):.2f}"><circle cx="{900+ph*300:.0f}" cy="{600-ph*300+i*60:.0f}" r="26" fill="#FFE08A"/></g>')
    over = label('Jalandhara', 330, clamp((t - tg) / 0.3), 96, '#FFB0A0')
    return frame('birth', t, ''.join(s), over)


def scene_vrinda(t):
    tu = when('vrinda', 'unbeatable')
    if t < tu - 0.6:
        s = [palace_bg(t, 'g_vr')]
        s.append(f'<circle cx="780" cy="1300" r="260" fill="url(#halo)"/>')
        s.append(put(780, 1500, 0.45, vis(t)))
        s.append(f'<rect x="680" y="1500" width="200" height="60" rx="10" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        s.append(diya(620, 1560, 0.9, t, 1) + diya(940, 1560, 0.9, t, 2))
        s.append(put(330, 1780, 0.85, vrinda(t, pose='namaste', look=5)))
        over = label('Vrinda', 330, clamp((t - when('vrinda', 'Vrinda')) / 0.4), 90)
        return frame('vrinda', t, ''.join(s), over)
    s = [palace_bg(t, 'g_vr2')]
    s.append(put(320, 1780, 0.8, vrinda(t, pose='namaste', look=5, glow=0.4)))
    k = clamp((t - tu + 0.6) / 0.6)
    s.append(f'<circle cx="720" cy="1360" r="{380*k:.0f}" fill="url(#shield)"/>')
    s.append(f'<circle cx="720" cy="1360" r="{360*k:.0f}" fill="none" stroke="#BFF0FF" stroke-width="6" opacity="{0.7*k:.2f}"/>')
    s.append(put(720, 1780, 0.85, jal(t, 'stand', look=-3)))
    over = tag('Unbeatable', 540, 400, popscale(t, tu), 62)
    return frame('vrinda', t, ''.join(s), over)


def scene_war(t):
    tw = when('war', 'went to war')
    if t < tw - 0.2:
        s = [palace_bg(t, 'g_wa', night=True)]
        s.append(put(330, 1780, 0.9, jal(t, 'stand', look=5)))
        k = popscale(t, when('war', 'Goddess Parvati'))
        if k > 0:
            s.append(f'<g transform="translate(720 820) scale({k:.2f})"><ellipse rx="260" ry="330" fill="#FFF" stroke="{O}" stroke-width="5"/>{put(0, 300, 0.62, parvati(t, pose="namaste"))}</g>')
            s.append(f'<circle cx="520" cy="1120" r="{24*k:.0f}" fill="#FFF" stroke="{O}" stroke-width="4"/><circle cx="470" cy="1190" r="{14*k:.0f}" fill="#FFF" stroke="{O}" stroke-width="4"/>')
        return frame('war', t, ''.join(s))
    s = [battle_bg(t, 'g_wa2')]
    s.append(place(270, 1760, 0.66, shiva_stand(t)))
    held = t < SC['war']['end']
    s.append(f'<circle cx="760" cy="1380" r="380" fill="url(#shield)"/><circle cx="760" cy="1380" r="360" fill="none" stroke="#BFF0FF" stroke-width="6" opacity=".7"/>')
    s.append(put(760, 1780, 0.82, jal(t, 'evil', expr='evil', seed=2)))
    tc = when('war', 'could not kill him')
    if t > tc:
        k = clamp((t - tc) / 0.3)
        s.append(f'<circle cx="560" cy="1300" r="{60+80*abs(math.sin(t*12)):.0f}" fill="#FFF3C4" opacity="{0.6*k:.2f}"/>')
    return frame('war', t, ''.join(s))


def scene_trick(t):
    tf = when('trick', "Jalandhara's own form")
    s = [palace_bg(t, 'g_tr')]
    s.append(put(320, 1780, 0.85, vrinda(t, pose='stand' if t < tf else 'namaste', look=5, mouth='sad' if t < tf else 'smile')))
    tv = when('trick', 'vision')
    if t < tf - 0.2:
        s.append(put(760, 1780, 0.85, ascetic(t, pose='staff', look=-4)))
        k = popscale(t, tv) * (1 - clamp((t - tf + 0.6) / 0.4))
        if k > 0:
            s.append(f'<g transform="translate(560 760) scale({k:.2f})"><ellipse rx="260" ry="200" fill="#3A1A2A" stroke="{O}" stroke-width="5"/>'
                     f'<path d="M-120 60 L-60 -20 L-10 50 L40 -40 L110 60Z" fill="#6E1A2A"/>'
                     f'<g transform="translate(0 40) rotate(28)"><path d="M-58 0 L-62 -70 L-30 -42 L0 -90 L30 -42 L62 -70 L58 0Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/></g></g>')
    else:
        k = clamp((t - tf + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}"><circle cx="760" cy="1300" r="380" fill="url(#blueaura)"/>{put(760, 1780, 0.85, jal(t, "stand", look=-4))}</g>')
    over = tag('In disguise', 540, 400, popscale(t, when('trick', 'in disguise')) * (1 - clamp((t - tv) / 0.3)), 56)
    return frame('trick', t, ''.join(s), over)


def shards(cx, cy, k, seed=0, col='#BFF0FF'):
    r = random.Random(seed); out = ''
    for i in range(22):
        a = r.uniform(0, 6.28); d = 360 + r.uniform(0, 400) * k
        x = cx + math.cos(a) * d; y = cy + math.sin(a) * d * 0.9 + 400 * k * k
        out += f'<polygon points="{x:.0f},{y:.0f} {x+20:.0f},{y+34:.0f} {x-16:.0f},{y+26:.0f}" fill="{col}" opacity="{0.9*(1-k):.2f}" stroke="#FFF" stroke-width="2"/>'
    return out


def scene_vow(t):
    tb = when('vow', 'her vow broke'); ts = when('vow', 'struck Jalandhara')
    if t < ts - 0.3:
        s = [palace_bg(t, 'g_vw')]
        k = clamp((t - when('vow', 'embraced')) / 0.8)
        s.append(f'<circle cx="540" cy="1300" r="380" fill="url(#blueaura)"/>')
        s.append(put(330 + 120 * k, 1780, 0.85, vrinda(t, pose='namaste' if k < 1 else 'give', look=5)))
        s.append(put(760 - 60 * k, 1780, 0.85, jal(t, 'stand', look=-4)))
        over = ''
        if t > tb:
            bk = clamp((t - tb) / 1.0)
            over += f'<circle cx="540" cy="1100" r="{360+200*bk:.0f}" fill="none" stroke="#BFF0FF" stroke-width="{8*(1-bk)+1:.1f}" opacity="{1-bk:.2f}"/>' + shards(540, 1100, bk)
            over += label('The vow breaks', 330, clamp((t - tb) / 0.3), 76, '#BFF0FF')
        return frame('vow', t, ''.join(s), over)
    s = [battle_bg(t, 'g_vw2')]
    s.append(place(270, 1760, 0.66, shiva_stand(t)))
    k = clamp((t - ts) / 0.8)
    s.append(f'<g opacity="{1-k:.2f}" transform="rotate({20*k:.0f} 760 1780)">{put(760, 1780, 0.82, jal(t, "stand", expr="evil", seed=2))}</g>')
    fl = 0.8 * (1 - clamp((t - ts - 0.1) / 0.5))
    over = f'<rect width="{W}" height="{H}" fill="#FFF8E0" opacity="{fl:.2f}"/>' if t > ts and fl > 0 else ''
    return frame('vow', t, ''.join(s), over)


def scene_curse(t):
    s = [palace_bg(t, 'g_cu')]
    s.append(f'<circle cx="320" cy="1300" r="{420+30*math.sin(t*3):.0f}" fill="url(#cursglow)"/>' if t > when('curse', 'cursed') else '')
    tc = when('curse', 'cursed')
    s.append(put(320, 1780, 0.88, vrinda(t, pose='curse' if t > tc else 'stand', brows='angry' if t > tc else None, mouth='open' if t > tc else 'sad', look=5)))
    s.append(f'<circle cx="760" cy="1300" r="300" fill="url(#blueaura)"/>')
    s.append(put(760, 1780, 0.86, vis(t, mood='sad', eyes='open')))
    over = label('Become a stone.', 330, clamp((t - when('curse', 'Become a stone')) / 0.3), 92, '#FFB0A0')
    return frame('curse', t, ''.join(s), over)


def river_bg(t, gid):
    s = [sky('#78B4E0', '#BFE0F0', '#E8F2E4', gid)]
    s.append('<path d="M0 1000 L180 760 L360 920 L560 700 L760 900 L940 760 L1080 860 V1200 H0Z" fill="#9FB89A"/>')
    s.append('<path d="M0 1200 Q300 1150 540 1220 T1080 1180 V1920 H0Z" fill="#86B868"/>')
    s.append('<path d="M-50 1400 Q300 1330 600 1420 T1130 1400 L1130 1560 Q800 1520 540 1580 T-50 1560Z" fill="#4F9AC0" stroke="#2B1B3A" stroke-width="4"/>')
    for k in range(4):
        off = (t * 50 + k * 120) % 300
        s.append(f'<path d="M{-100+off+k*250:.0f} {1450+k*25} q40 -10 80 0" fill="none" stroke="#DFF3FA" stroke-width="4"/>')
    return ''.join(s)


def scene_stone(t):
    s = [river_bg(t, 'g_st')]
    ta = when('stone', 'Shaligram')
    k = clamp((t - when('stone', 'accepted it') - 0.6) / 1.2)
    s.append(f'<circle cx="540" cy="1500" r="{300+200*k:.0f}" fill="url(#halo)" opacity="{0.5+0.5*k:.2f}"/>')
    if k < 1: s.append(f'<g opacity="{1-k:.2f}">{put(540, 1720, 0.85, vis(t, eyes="closed", pose="namaste"))}</g>')
    if k > 0: s.append(f'<g opacity="{k:.2f}">{shaligram(540, 1720, 1.6 * (0.6 + 0.4 * k), glow=0.5)}</g>')
    s.append(sparkles(t, 8, 16, (100, 980, 600, 1500)))
    over = label('Shaligram', 330, clamp((t - ta) / 0.4), 96) + label('Gandaki river', 430, clamp((t - when('stone', 'Gandaki')) / 0.4), 50, '#FFFFFF')
    return frame('stone', t, ''.join(s), over)


def scene_lakshmi(t):
    tf = when('lakshmi', 'relented')
    if t < tf - 0.2:
        s = [river_bg(t, 'g_lk')]
        s.append(shaligram(540, 1500, 0.8, glow=0.4))
        s.append(put(300, 1790, 0.85, lakshmi(t, pose='namaste', look=5, mouth='sad')))
        s.append(put(800, 1790, 0.85, vrinda(t, look=-5, mouth='sad')))
        return frame('lakshmi', t, ''.join(s))
    s = [sky('#1A0A22', '#5A1A3A', '#A8402E', 'g_lk2'), stars(t, 6, 60, 900)]
    s.append('<rect x="0" y="1550" width="1080" height="370" fill="#3A1A2A"/>')
    k = clamp((t - tf - 0.4) / 2.5)
    s.append(f'<g opacity="{1-k:.2f}">{put(540, 1700, 0.8, vrinda(t, pose="namaste", glow=0.6))}</g>')
    s.append(flames(540, 1760, 700, t, 10, 300 + 200 * k))
    return frame('lakshmi', t, ''.join(s))


def scene_tulsi(t):
    s = [sky('#F2B66B', '#F7D9A8', '#F4EAD2', 'g_tu')]
    s.append('<rect x="0" y="1300" width="1080" height="620" fill="#C9A878"/>')
    g = ease((t - SC['tulsi']['start'] - 0.3) / 2.5)
    s.append(f'<ellipse cx="540" cy="1700" rx="170" ry="34" fill="#8A8076"/>')
    s.append(f'<circle cx="540" cy="1450" r="{200+150*g:.0f}" fill="url(#halo)"/>')
    s.append(tulsi_plant(540, 1700, 1.5, g, t))
    tb = when('tulsi', 'blessed')
    if t > tb - 0.3:
        k = clamp((t - tb + 0.3) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(860, 1790, 0.75, vis(t, pose="reach"))}</g>')
    over = tag('No offering without Tulsi', 540, 360, popscale(t, when('tulsi', 'your leaves')), 46)
    tm = when('tulsi', 'marry you')
    if t > tm - 0.3:
        over = f'<g opacity="{1-clamp((t-tm+0.3)/0.3):.2f}">{over}</g>' + tag('Every year, a wedding', 540, 360, popscale(t, tm), 52)
    return frame('tulsi', t, ''.join(s), over)


def scene_rama(t):
    s = [sky('#78B4E0', '#BFE0F0', '#E8F2E4', 'g_ra')]
    s.append('<path d="M0 1000 L180 780 L360 920 L560 720 L760 900 L940 780 L1080 860 V1200 H0Z" fill="#8FAF8A"/>')
    s.append('<rect x="0" y="1200" width="1080" height="720" fill="#86B868"/>')
    tr = when('rama', 'Lord Rama')
    s.append(put(330, 1780, 0.82, prince(t, RAMA, look=4, mouth='sad' if t < tr else 'smile')))
    if t > when('rama', 'monkeys') - 0.2:
        k = clamp((t - when('rama', 'monkeys') + 0.2) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{put(780, 1780, 0.8, hanuman(t, pose="namaste", look=-5))}</g>')
    over = ''
    if t < when('rama', 'lose your wife'):
        over += f'<rect x="160" y="200" width="760" height="190" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6" opacity="{clamp((t-SC["rama"]["start"])/0.4):.2f}"/>'
        over += f'<g opacity="{clamp((t-SC["rama"]["start"])/0.4):.2f}"><text x="540" y="290" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="58" fill="#5A2A10">Shiva Purana</text>'
        over += '<text x="540" y="355" text-anchor="middle" font-family="Poppins" font-weight="600" font-size="38" fill="#7A4A26">The second curse</text></g>'
    over += label('As Lord Rama', 330, clamp((t - tr) / 0.4), 86)
    return frame('rama', t, ''.join(s), over)


def sugarcane(x, y, h, lean):
    out = ''
    for i in range(6):
        yy = y - i * h / 6
        out += f'<line x1="{x+lean*i/6:.0f}" y1="{yy:.0f}" x2="{x+lean*(i+1)/6:.0f}" y2="{yy-h/6+6:.0f}" stroke="#6E9A4A" stroke-width="22" stroke-linecap="round"/>'
        out += f'<line x1="{x+lean*i/6-14:.0f}" y1="{yy:.0f}" x2="{x+lean*i/6+14:.0f}" y2="{yy:.0f}" stroke="#4E7A3A" stroke-width="5"/>'
    tx, ty = x + lean, y - h
    out += f'<path d="M{tx} {ty} q-80 -60 -140 -20 M{tx} {ty} q80 -60 140 -20 M{tx} {ty} q-20 -90 -60 -120" fill="none" stroke="#4FA14A" stroke-width="12" stroke-linecap="round"/>'
    return out


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky('#5A2A3A', '#8A3E3A', '#C9764A', 'g_en')]
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="#B8603A"/>')
    s.append(f'<circle cx="540" cy="1350" r="460" fill="url(#halo)"/>')
    s.append(sugarcane(200, 1800, 900, 200) + sugarcane(880, 1800, 900, -200))
    s.append(tulsi_chaura(420, 1760, 1.15, t, chunri=True))
    s.append(shaligram(700, 1760, 1.0, glow=0.5))
    for i, x in enumerate((150, 300, 780, 930)): s.append(diya(x, 1850, 0.9, t, i))
    over = label('Happy Dev Uthani Ekadashi', 300, clamp((t - when('end', 'Happy')) / 0.4), 70)
    over += label('Tulsi Vivah', 400, clamp((t - a - 0.3) / 0.4), 56, '#FFFFFF')
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'birth': scene_birth, 'vrinda': scene_vrinda, 'war': scene_war, 'trick': scene_trick, 'vow': scene_vow,
          'curse': scene_curse, 'stone': scene_stone, 'lakshmi': scene_lakshmi, 'tulsi': scene_tulsi, 'rama': scene_rama, 'end': scene_end}
