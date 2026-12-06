import sys, math, random, importlib.util
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place, diya


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


_hh = _load('hhscenes', '/home/claude/harihara/scenes.py')
_pr = _load('prscenes', '/home/claude/pradosh/scenes.py')
_nk = _load('nkscenes', '/home/claude/neelkanth/scenes.py')
_sk = _load('skscenes', '/home/claude/sankashti/scenes.py')
_br = _load('brscenes', '/home/claude/brahma/scenes.py')
_ut = _load('utscenes', '/home/claude/utpanna/scenes.py')
linga, bilva = _hh.linga, _hh.bilva
rishi, water, throne = _pr.rishi, _pr.water, _pr.throne
ocean, chandra = _nk.ocean, _sk.chandra
brahma, blotus, palace = _br.brahma, _br.lotus, _ut.palace

S = Story('/home/claude/somnath/timing.json')
SC, when, TM = S.SC, S.when, S.TM

# temple palette (brand.yaml); the morning video used shiva
SKY = ('#3A2E2A', '#7A6250', '#D9B07A')
GROUND, ACCENT = '#8A6A4A', '#E8C060'
NIGHT = ('#0E0A22', '#1E1A40', '#3A2E5A')
HALL = ('#2A1A10', '#6A4A2E', '#C9A070')


# ---------------- characters (reusable) ----------------
def chandradev(t, pose='stand', glow=0.0, fade=0.0, look=0, expr='calm'):
    """Chandra as a person: pale skin, white and silver cloth, crown, a crescent behind the head. Feet at 0,0.
    fade 0..1 dims him as the curse takes hold."""
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#moonglow)" opacity="{glow:.2f}"/>'
    g += (f'<path d="M-130 -760 A150 150 0 1 0 130 -760 A120 120 0 1 1 -130 -760Z" fill="#FFF4D2" stroke="{O}" stroke-width="5" '
          f'transform="rotate(180 0 -700)"/>')
    g += asura(t, '#F2EAD8', '#D8E2F0', pose, headwear='crown', expr=expr, seed=11, look=look)
    if fade > 0: g = f'<g opacity="{1-0.6*fade:.2f}">{g}</g>'
    return g


def daksha(t, pose='stand', expr='calm', look=0, glow=0.0):
    """Daksha Prajapati: white beard, crown, deep red cloth. Feet at 0,0."""
    g = f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#redglow)" opacity="{glow:.2f}"/>' if glow else ''
    return g + asura(t, '#E6B88E', '#8E1B2A', pose, beard=True, headwear='crown', expr=expr, seed=6, look=look)


WIFE_SAREES = ['#3E6FB5', '#2E8B57', '#8E4AA6', '#E8913A', '#2AA0A0', '#B8502A', '#5A6AB8']


def wife(t, i, **kw): return woman(t, ['#F2D3B0', '#E6B88E', '#D9A877'][i % 3], WIFE_SAREES[i % len(WIFE_SAREES)], '#E2A93B', **kw)
def rohini(t, **kw): return woman(t, '#F2D3B0', '#C8202E', '#F2C230', crown=True, **kw)
def uma(t, **kw): return woman(t, '#F2C79A', '#2E7D4F', '#E2A93B', crown=True, **kw)
def deva(t, i, pose='pray', **kw): return asura(t, '#E8B88A', ['#3E6FB5', '#E2A93B', '#2E8B57'][i % 3], pose, headwear='crown', seed=i, **kw)


def somnath_temple(x, y, s, t, glow=0.0):
    """Somnath as it stands today: a tall shikhara on a wide base, flag on top. Base centre at x,y."""
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if glow: g += f'<ellipse cx="0" cy="-420" rx="560" ry="560" fill="url(#halo)" opacity="{glow:.2f}"/>'
    g += f'<rect x="-420" y="-60" width="840" height="60" fill="#D9B07A" stroke="{O}" stroke-width="6"/>'
    g += f'<rect x="-380" y="-260" width="420" height="200" fill="#F0D9A8" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-400 -260 L-160 -400 L80 -260Z" fill="#E8C88A" stroke="{O}" stroke-width="6"/>'
    for i in range(5): g += f'<rect x="{-350+i*80}" y="-220" width="30" height="160" fill="#C9A070" stroke="{O}" stroke-width="3"/>'
    g += f'<path d="M40 -60 L40 -300 Q60 -620 160 -760 Q260 -620 280 -300 L280 -60Z" fill="#F0D9A8" stroke="{O}" stroke-width="6"/>'
    for k in range(6):
        yy = -120 - k * 100
        w = 120 - k * 14
        g += f'<path d="M{160-w} {yy} L{160+w} {yy}" stroke="#C9A070" stroke-width="6"/>'
    g += f'<circle cx="160" cy="-770" r="26" fill="#E2A93B" stroke="{O}" stroke-width="5"/><path d="M160 -790 L160 -900" stroke="{O}" stroke-width="6"/>'
    wv = 10 * math.sin(t * 6)
    g += f'<path d="M160 -900 Q210 {-890+wv:.0f} 260 -880 L160 -850Z" fill="#E8702A" stroke="{O}" stroke-width="4"/>'
    g += f'<path d="M110 -60 L110 -170 Q160 -220 210 -170 L210 -60Z" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>'
    return g + '</g>'


def moon_cycle(cx, y, r, t, k, n=7, gap=None):
    """A row of moons from full to new to full, popping in with k."""
    if k <= 0: return ''
    gap = gap or r * 2.6
    out = ''
    for i in range(n):
        ph = abs((i - (n - 1) / 2) / ((n - 1) / 2))  # 1 at edges .. 0 centre
        kk = clamp(k * n - i)
        if kk <= 0: continue
        x = cx + (i - (n - 1) / 2) * gap
        out += f'<g opacity="{kk:.2f}">{chandra(x, y, r, t, phase=1 - ph if ph < 1 else 0.001, bright=0.9, mid=f"mc{i}")}</g>'
    return out


def counter(n, k, x=860, y=560, sub=''):
    if k <= 0: return ''
    g = (f'<g transform="translate({x},{y}) scale({k:.2f})"><circle r="92" fill="#3A2E2A" stroke="#FFD54A" stroke-width="8"/>'
         f'<text y="34" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{96 if len(str(n)) < 3 else 64}" fill="#FFD54A">{n}</text>')
    if sub: g += f'<text y="140" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="40" fill="#FFE7B0" stroke="#3A2E2A" stroke-width="8" paint-order="stroke">{sub}</text>'
    return g + '</g>'


def hall_bg(t, gid, cols=HALL):
    s = [sky(*cols, gid)]
    s.append('<rect x="0" y="1180" width="1080" height="740" fill="#5A3A2A"/>')
    for i in range(6): s.append(f'<rect x="0" y="{1180+i*60}" width="1080" height="4" fill="#000" opacity=".15"/>')
    for x in (70, 1010):
        s.append(f'<rect x="{x-40}" y="260" width="80" height="920" fill="#C9A27A" stroke="{O}" stroke-width="5"/><rect x="{x-58}" y="240" width="116" height="36" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
    s.append('<path d="M30 260 Q540 90 1050 260" fill="none" stroke="#E2A93B" stroke-width="16"/>')
    return ''.join(s)


def sea_night(t, gid, cols=NIGHT):
    s = [sky(*cols, gid), stars(t, 4, 90, 1000)]
    s.append(ocean(t, 1240, '#1E3A6A', '#6FA8D8'))
    s.append('<path d="M0 1460 Q540 1400 1080 1460 V1920 H0Z" fill="#8A7A5A"/>')
    return ''.join(s)


# ---------------- scenes ----------------

def scene_hook(t):
    s = [sea_night(t, 'g_hk')]
    ph = 0.5 - 0.5 * math.cos(t * 0.9)
    s.append(chandra(300, 760, 140, t, phase=max(0.001, ph * 0.95), bright=0.9, mid='m_hk'))
    s.append(somnath_temple(540, 1520, 0.95, t, glow=0.3 + 0.2 * math.sin(t * 2)))
    over = tag('सोमनाथ', 540, 330, popscale(t, 0.4), 72)
    over += tag('पहला ज्योतिर्लिंग', 540, 470, popscale(t, 0.9), 56)
    return S.frame('hook', t, ''.join(s), over)


def scene_daughters(t):
    a = SC['daughters']['start']
    t27, tc, tr = when('सत्ताईस'), when('चंद्रदेव', 'daughters'), when('रोहिणी')
    s = [hall_bg(t, 'g_dt')]
    s.append(palace(540, 1160, 1.4))
    s.append(put(160, 1620, 0.5, daksha(t, 'stand', look=6)))
    for i in range(6):
        k = ease(clamp((t - t27 + 0.2 - i * 0.12) / 0.4))
        if k > 0:
            x = 440 + i * 75
            s.append(f'<g opacity="{k:.2f}">{put(x, 1580 - (i % 2) * 30, 0.3, wife(t, i))}</g>')
    if t > tr - 0.2:
        k = ease(clamp((t - tr + 0.2) / 0.5))
        s.append(f'<circle cx="330" cy="1440" r="{150*k:.0f}" fill="url(#halo)" opacity="{0.8*k:.2f}"/>')
    s.append(put(330, 1600, 0.34, rohini(t)))
    ck = ease(clamp((t - tc + 0.3) / 0.6))
    if ck > 0: s.append(f'<g opacity="{ck:.2f}">{put(930, 1620, 0.46, chandradev(t, glow=0.4, look=-6 if t > tr else 0))}</g>')
    if t > tr:
        for i in range(3):
            u = ((t - tr) * 0.6 + i * 0.33) % 1
            s.append(f'<text x="{690+i*30}" y="{1200-200*u:.0f}" font-size="60" text-anchor="middle" fill="#E84A6A" opacity="{1-u:.2f}">♥</text>')
    over = counter(27, popscale(t, t27), 860, 560, 'बेटियाँ')
    over += tag('दक्ष प्रजापति', 540, 330, popscale(t, when('दक्ष')) * (1 - clamp((t - tr + 0.3) / 0.3)), 62)
    over += tag('रोहिणी', 540, 330, popscale(t, tr), 70)
    over += source_card('शिव पुराण, कोटिरुद्र संहिता 14', popscale(t, a + 0.3) * (1 - clamp((t - t27 + 0.4) / 0.4)), 560)
    return S.frame('daughters', t, ''.join(s), over)


def scene_complain(t):
    a = SC['complain']['start']
    td, tek, tno = when('समझाया'), when('एक जैसा'), when('नहीं मानी')
    s = [hall_bg(t, 'g_cp')]
    s.append(throne(220, 1600, 0.9))
    s.append(put(220, 1640, 0.5, daksha(t, 'raise' if td < t < tno else 'stand', look=6)))
    w = ease(clamp((t - a) / 2.5))
    if t < td:
        for i in range(4):
            s.append(put(900 - 380 * w + i * 70, 1620 - (i % 2) * 20, 0.32, wife(t, i, walk=1 - w, mouth='sad')))
    else:
        s.append(put(700, 1640, 0.46, chandradev(t, look=-6 if t < tno else 6)))
        if t > tno - 0.2:
            k = ease(clamp((t - tno + 0.2) / 0.5))
            s.append(f'<g opacity="{k:.2f}">{put(950, 1640, 0.34, rohini(t))}</g>')
    if tek - 0.2 < t < tno:
        k = popscale(t, tek)
        s.append(f'<g transform="translate(540 800) scale({k:.2f})"><rect x="-260" y="-90" width="520" height="180" rx="30" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<text y="22" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="64" fill="#5A2A10">सबसे एक जैसा</text></g>')
    over = tag('शिकायत', 540, 330, popscale(t, a + 0.3) * (1 - clamp((t - td + 0.3) / 0.3)), 66)
    over += tag('नहीं मानी', 540, 330, popscale(t, tno), 66)
    return S.frame('complain', t, ''.join(s), over)


def scene_curse(t):
    a = SC['curse']['start']
    ts, tg, th = when('श्राप'), when('घटने'), when('हाहाकार')
    s = [sky('#2A0A14', '#5A1A2A', '#8A3A3A', 'g_cs'), stars(t, 2, 40, 900)]
    s.append('<rect x="0" y="1180" width="1080" height="740" fill="#3A1A20"/>')
    wane = ease(clamp((t - tg + 0.2) / 3.0))
    s.append(chandra(780, 640, 140, t, mood='sad' if t > tg else 'calm', phase=max(0.001, 0.85 * wane), bright=1 - 0.4 * wane, mid='m_cs'))
    g = ease(clamp((t - ts) / 0.6))
    s.append(put(260, 1640, 0.52, daksha(t, 'evil' if t > ts else 'raise', expr='evil' if t > ts else 'calm', glow=0.6 * g)))
    if ts < t < ts + 1.2:
        k = clamp((t - ts) / 1.2)
        s.append(f'<circle cx="{380+380*k:.0f}" cy="{1250-500*k:.0f}" r="{60+40*k:.0f}" fill="url(#cursglow)" opacity="{1-k:.2f}"/>')
    s.append(put(760, 1660, 0.46, chandradev(t, fade=wane, expr='calm')))
    if t > th:
        for i, x in enumerate((560, 990)):
            s.append(put(x, 1680, 0.3, deva(t, i, 'evil')))
    over = tag('दक्ष का श्राप', 540, 330, popscale(t, ts), 66)
    over += tag('क्षय', 540, 470, popscale(t, when('क्षीण')), 60)
    return S.frame('curse', t, ''.join(s), over)


def scene_brahma(t):
    a = SC['brahma']['start']
    tb, tu, tp = when('ब्रह्मा जी', 'brahma'), when('उपाय'), when('प्रभास')
    s = [sky('#1A1440', '#4A3A8A', '#E0A07A', 'g_bm'), stars(t, 4, 40, 700)]
    s.append('<path d="M0 1200 Q540 1150 1080 1200 V1920 H0Z" fill="#4A3A6A"/>')
    s.append('<circle cx="720" cy="1250" r="420" fill="url(#halo)" opacity=".6"/>')
    s.append(blotus(720, 1640, 2.4))
    s.append(put(720, 1620, 0.55, brahma(t, 'raise' if t > tu else 'stand', glow=0.3)))
    w = ease(clamp((t - a) / 2.0))
    s.append(put(380 - 160 * (1 - w), 1660, 0.44, rishi(t, 'pray', look=6)))
    for i, x in enumerate((140, 250)):
        s.append(put(x - 160 * (1 - w), 1680, 0.34, deva(t, i, 'pray')))
    s.append(put(60 - 160 * (1 - w), 1690, 0.32, chandradev(t, 'pray', fade=0.8)))
    if t > tp - 0.2:
        k = popscale(t, tp)
        s.append(f'<g transform="translate(540 760) scale({k:.2f})"><rect x="-300" y="-120" width="600" height="240" rx="30" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<text y="-20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="62" fill="#5A2A10">प्रभास क्षेत्र</text>'
                 f'<text y="70" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#2E5A2E">मृत्युंजय पूजा</text></g>')
    over = tag('ब्रह्मा जी', 540, 330, popscale(t, tb) * (1 - clamp((t - tp + 0.3) / 0.3)), 66)
    over += tag('वसिष्ठ', 380, 470, popscale(t, when('वसिष्ठ')) * (1 - clamp((t - tb + 0.3) / 0.3)), 54)
    return S.frame('brahma', t, ''.join(s), over)


def scene_tapas(t):
    a = SC['tapas']['start']
    t6, tm = when('छह महीने'), when('मृत्युंजय मंत्र')
    s = [sky('#2A2440', '#5A4A6A', '#C9A070', 'g_tp')]
    s.append(ocean(t, 1180, '#2E4A7A', '#9AC8E8'))
    s.append('<path d="M0 1420 Q540 1360 1080 1420 V1920 H0Z" fill="#C9A87A"/>')
    s.append(linga(700, 1560, 0.75, t, glow=0.3 + 0.4 * ease(clamp((t - a) / 4))))
    for i, x in enumerate((540, 880)): s.append(diya(x, 1580, 1.2, t, seed=i))
    s.append(put(300, 1640, 0.5, chandradev(t, 'pray', glow=0.3, fade=0.6 - 0.4 * ease(clamp((t - a) / 6)))))
    if t > tm:
        rnd = random.Random(2)
        for i in range(8):
            u = ((t - tm) * 0.5 + i / 8) % 1
            s.append(f'<text x="{300+rnd.uniform(-120,120):.0f}" y="{1200-500*u:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="56" fill="#FFE7B0" opacity="{(1-u)*0.9:.2f}">ॐ</text>')
    over = counter('6', popscale(t, t6), 860, 560, 'महीने तप')
    over += tag('मृत्युंजय मंत्र', 540, 330, popscale(t, tm), 62)
    over += tag('दस करोड़ जप', 540, 470, popscale(t, when('दस करोड़')), 56)
    over += tag('प्रभास', 540, 330, popscale(t, a + 0.2) * (1 - clamp((t - tm + 0.3) / 0.3)), 66)
    return S.frame('tapas', t, ''.join(s), over)


def scene_boon(t):
    a = SC['boon']['start']
    tk, tsk, tw = when('कृष्ण पक्ष'), when('शुक्ल पक्ष'), when('इसीलिए')
    s = [sky('#141238', '#2E2260', '#5A3A7A', 'g_bn'), stars(t, 9, 60, 1000)]
    s.append('<path d="M0 1300 Q540 1250 1080 1300 V1920 H0Z" fill="#3E3A6A"/>')
    burst = ease(clamp((t - a) / 0.8))
    s.append(f'<circle cx="300" cy="1300" r="{200+300*burst:.0f}" fill="url(#halo)" opacity="{0.7*burst:.2f}"/>')
    rise = ease(clamp((t - a - 0.2) / 1.2))
    s.append(f'<g opacity="{rise:.2f}">{place(300, 1660 - 100 * rise, 0.66, shiva_stand(t, look=4))}</g>')
    s.append(put(820, 1660, 0.46, chandradev(t, 'pray', glow=0.5 * ease(clamp((t - tk) / 1)), fade=0.4 * (1 - ease(clamp((t - tk) / 1))))))
    if t < tk:
        pass
    elif t < tw:
        u = clamp((t - tk) / max(1.0, tw - tk))
        ph = u * 2 if u < 0.5 else 2 - u * 2
        s.append(chandra(780, 760, 130, t, phase=max(0.001, ph * 0.95), bright=0.9, mid='m_bn'))
    else:
        s.append(moon_cycle(540, 800, 56, t, clamp((t - tw) / 1.2), 7))
    over = tag('वरदान', 540, 330, popscale(t, a + 0.6) * (1 - clamp((t - tk + 0.3) / 0.3)), 66)
    over += tag('कृष्ण पक्ष: घटना', 540, 330, popscale(t, tk) * (1 - clamp((t - tsk + 0.3) / 0.3)), 60)
    over += tag('शुक्ल पक्ष: बढ़ना', 540, 330, popscale(t, tsk) * (1 - clamp((t - tw + 0.3) / 0.3)), 60)
    over += tag('शिव पुराण के अनुसार', 540, 330, popscale(t, tw), 56)
    return S.frame('boon', t, ''.join(s), over)


def scene_linga(t):
    a = SC['linga']['start']
    tc, tso, tk = when('चंद्रशेखर'), when('सोमेश्वर'), when('चंद्रकुंड')
    s = [sky(*SKY, 'g_lg')]
    s.append('<path d="M0 1250 Q540 1200 1080 1250 V1920 H0Z" fill="#8A6A4A"/>')
    s.append('<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".5"/>')
    if t < tso - 0.3:
        s.append(place(380, 1680, 0.66, shiva_stand(t, look=4)))
        s.append(put(700, 1640, 0.5, uma(t, pose='bless', look=-6)))
        for i, x in enumerate((900, 1010)): s.append(put(x, 1660, 0.34, deva(t, i)))
        if t > tc - 0.2:
            k = popscale(t, tc)
            s.append(f'<g transform="translate(380 {700-20*math.sin(t*2):.0f}) scale({k:.2f})"><path d="M-70 -20 A80 80 0 1 0 70 -20 A64 64 0 1 1 -70 -20Z" fill="#FFF4D2" stroke="{O}" stroke-width="5"/>'
                     f'<circle r="120" fill="url(#moonglow)"/></g>')
    else:
        k = ease(clamp((t - tso + 0.3) / 0.8))
        s.append(linga(540, 1560, 1.0, t, glow=0.6 * k))
        for i, x in enumerate((240, 840)): s.append(diya(x, 1560, 1.5, t, seed=i))
        if t > tk - 0.2:
            kk = ease(clamp((t - tk + 0.2) / 0.8))
            s.append(f'<g opacity="{kk:.2f}"><ellipse cx="540" cy="1760" rx="{420*kk:.0f}" ry="60" fill="#2E6A9A" stroke="{O}" stroke-width="5"/>'
                     f'{water(t, 1730, ("#2E6A9A", "#9AD8F0"), 180, 900, 40)}</g>')
    over = tag('चंद्रशेखर', 540, 330, popscale(t, tc) * (1 - clamp((t - tso + 0.3) / 0.3)), 70)
    over += tag('सोमेश्वर', 540, 330, popscale(t, tso) * (1 - clamp((t - tk + 0.3) / 0.3)), 72)
    over += tag('चंद्रकुंड', 540, 330, popscale(t, tk), 70)
    return S.frame('linga', t, ''.join(s), over)


def scene_today(t):
    a = SC['today']['start']
    tst, th = when('द्वादश'), when('हर हर महादेव')
    s = [sky('#2A3A5A', '#7A8AAA', '#F2C890', 'g_td')]
    s.append(ocean(t, 1300, '#2E5A8A', '#BFE0F0'))
    s.append('<path d="M0 1460 Q300 1420 1080 1440 V1920 H0Z" fill="#D9C8A0"/>')
    s.append(somnath_temple(540, 1520, 1.0, t, glow=0.25))
    if tst - 0.2 < t < th:
        k = popscale(t, tst)
        s.append(f'<g transform="translate(540 1120) scale({k:.2f})"><rect x="-360" y="-90" width="720" height="180" rx="30" fill="#F4E4C1" stroke="{O}" stroke-width="6"/>'
                 f'<text y="20" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="60" fill="#5A2A10">सौराष्ट्रे सोमनाथं च</text></g>')
    if t > th: s.append(sparkles(t, seed=9, n=16, area=(200, 900, 500, 1300)))
    over = tag('सोमनाथ, गुजरात', 540, 330, popscale(t, when('सोमनाथ', 'today')) * (1 - clamp((t - th + 0.3) / 0.3)), 66)
    over += tag('हर हर महादेव', 540, 330, popscale(t, th), 70)
    over += source_card('शिव पुराण, कोटिरुद्र संहिता 14', popscale(t, th), 520)
    return S.frame('today', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'daughters': scene_daughters, 'complain': scene_complain, 'curse': scene_curse,
          'brahma': scene_brahma, 'tapas': scene_tapas, 'boon': scene_boon, 'linga': scene_linga, 'today': scene_today}
