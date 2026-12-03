import sys, math, random
sys.path.insert(0, '/home/claude')
from common_v import *
from draw import asura, shiva_stand, place

S = Story('/home/claude/brahma/timing.json')
SC, when, TM = S.SC, S.when, S.TM
BSK = '#F2C79A'


def brahma(t, pose='stand', expr='calm', look=0, glow=0.0):
    side = ''
    for sx in (-1, 1):
        side += (f'<g transform="translate({sx*96},-730) scale(0.8)"><ellipse rx="52" ry="62" fill="{BSK}" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-44 -40 L-48 -100 L-22 -76 L0 -112 L22 -76 L48 -100 L44 -40Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>'
                 f'<path d="M-40 10 Q-40 90 0 110 Q40 90 40 10 Q20 40 0 40 Q-20 40 -40 10Z" fill="#F2EEE6" stroke="{O}" stroke-width="4"/></g>')
    g = ''
    if glow: g += f'<ellipse cx="0" cy="-420" rx="{300*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>'
    return g + side + asura(t, BSK, '#C8362E', pose, beard=True, headwear='crown', expr=expr, seed=4, look=look)


def savitri(t, **kw): return woman(t, '#F2D3B0', '#FAFAF6', '#E2A93B', crown=True, **kw)
def gayatri(t, **kw): return woman(t, '#D9A877', '#E8913A', '#2E8B57', **kw)


def lotus(x, y, s, o=1.0):
    p = ''.join(f'<g transform="rotate({a})"><path d="M0 0 Q-16 -28 0 -58 Q16 -28 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/></g>' for a in (-56, -28, 0, 28, 56))
    return f'<g opacity="{o:.2f}" transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="4" rx="40" ry="10" fill="#5E9A52"/>{p}</g>'


def desert(t, gid, cols=('#F2A86A', '#F7D0A0', '#FBEBD0')):
    s = [sky(*cols, gid)]
    s.append('<path d="M0 1000 Q200 860 420 960 T820 900 T1080 940 V1250 H0Z" fill="#D9A86A"/>')
    s.append('<path d="M0 1150 Q300 1080 600 1140 T1080 1110 V1920 H0Z" fill="#E8C68A"/>')
    return ''.join(s)


def lake(cx, cy, k, t):
    if k <= 0: return ''
    g = f'<ellipse cx="{cx}" cy="{cy}" rx="{380*k:.0f}" ry="{110*k:.0f}" fill="url(#river)" stroke="{O}" stroke-width="5"/>'
    for i in range(3):
        g += f'<path d="M{cx-200+i*140+(t*20)%40:.0f} {cy-20+i*20} q30 -8 60 0" fill="none" stroke="#DFF3FA" stroke-width="4" opacity="{k:.2f}"/>'
    return g


def yajna(x, y, t, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-120" y="-60" width="240" height="60" fill="#B8603A" stroke="{O}" stroke-width="5"/>'
    for i in range(6):
        xx = -70 + i * 28; h = 80 + 40 * abs(math.sin(t * 7 + i))
        g += f'<path d="M{xx-18} -60 Q{xx-14} {-60-h*0.6:.0f} {xx} {-60-h:.0f} Q{xx+14} {-60-h*0.6:.0f} {xx+18} -60Z" fill="#FFB040"/>'
    return g + f'<circle cy="-120" r="150" fill="url(#fireglow)" opacity=".6"/></g>'


def scene_hook(t):
    s = [sky('#1A1440', '#4A3A8A', '#F2A86A', 'g_hk'), f'<circle cx="540" cy="1200" r="480" fill="url(#halo)"/>', '<path d="M0 1720 Q540 1660 1080 1720 V1920 H0Z" fill="#3A2A5A"/>']
    s.append(put(540, 1760, 0.9, brahma(t, look=0)))
    over = label('ब्रह्मा जी', 300, clamp((t - 0.3) / 0.5), 110)
    k = popscale(t, when('मंदिर गिनती'))
    if k > 0:
        over += tag('मंदिर: गिनती के', 540, 430, k, 54)
        over += tag('घरों में पूजा: नहीं', 540, 560, popscale(t, when('पूजा नहीं')), 54, '#FFB0A0')
    over += label('क्यों?', 760, clamp((t - when('क्यों?')) / 0.3), 130, '#FFB0A0')
    return S.frame('hook', t, ''.join(s), over)


def scene_lotus(t):
    s = [desert(t, 'g_lt')]
    tl = when('कमल', 'lotus'); tp = when('पंखुड़ियाँ'); tk = when('पुष्कर झील')
    s.append(lake(540, 1420, ease((t - tk + 0.3) / 1.0), t))
    k = ease((t - tl) / 1.6)
    if t < tp + 0.6:
        s.append(lotus(540, 300 + 1050 * k, 2.4))
    else:
        r = random.Random(3)
        for i in range(10):
            u = clamp((t - tp - 0.6) / 1.2)
            x = 540 + r.uniform(-300, 300) * u; y = 1350 + r.uniform(-40, 80) * u
            s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="18" ry="30" fill="#F7A8C8" stroke="{O}" stroke-width="3" opacity="{1-u*0.7:.2f}" transform="rotate({r.uniform(0,180):.0f} {x:.0f} {y:.0f})"/>')
    s.append(put(860, 1820, 0.6, brahma(t, pose='raise', look=-4)))
    over = tag('पद्म पुराण', 540, 300, popscale(t, SC['lotus']['start'] + 0.1), 52) + label('पुष्कर', 440, clamp((t - tk) / 0.4), 110)
    return S.frame('lotus', t, ''.join(s), over)


def scene_yajna(t):
    s = [desert(t, 'g_yj', ('#3A1A10', '#8A4A1E', '#E0A050'))]
    s.append(lake(540, 1330, 1, t))
    s.append(yajna(540, 1700, t, 1.2))
    s.append(put(260, 1860, 0.62, brahma(t, pose='pray', look=4)))
    tw = when('सावित्री', 'yajna')
    if t > when('पत्नी का साथ') - 0.2:
        k = clamp((t - when('पत्नी का साथ') + 0.2) / 0.5)
        s.append(f'<g opacity="{0.5*k:.2f}"><ellipse cx="830" cy="1600" rx="90" ry="240" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-dasharray="16 14"/></g>')
        if t > tw: s.append(f'<text x="830" y="1640" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="150" fill="#FFFFFF" opacity=".8">?</text>')
    over = tag('एकादशी से पूर्णिमा', 540, 300, popscale(t, when('एकादशी')) * (1 - clamp((t - when('पत्नी का साथ')) / 0.3)), 52)
    over += tag('महायज्ञ', 540, 420, popscale(t, when('महायज्ञ')) * (1 - clamp((t - when('पत्नी का साथ')) / 0.3)), 60)
    over += tag('सावित्री: देर', 540, 300, popscale(t, tw), 56, '#FFB0A0')
    return S.frame('yajna', t, ''.join(s), over)


def scene_gayatri(t):
    s = [desert(t, 'g_gy', ('#3A1A10', '#8A4A1E', '#E0A050'))]
    s.append(lake(540, 1330, 1, t))
    s.append(yajna(540, 1700, t, 1.2))
    s.append(put(260, 1860, 0.62, brahma(t, pose='pray', look=4)))
    a = SC['gayatri']['start']
    p = ease((t - when('गायत्री')) / 1.4)
    s.append(put(1200 - 370 * p, 1860, 0.62, gayatri(t, walk=1 if p < 1 else 0, pose='namaste' if p >= 1 else 'stand', look=-4)))
    if t > when('यज्ञ पूरा'):
        s.append(sparkles(t, 7, 18, (100, 1000, 900, 1500)))
    over = label('गायत्री', 300, clamp((t - when('गायत्री')) / 0.4), 110) + tag('मुहूर्त', 540, 440, popscale(t, a + 0.2) * (1 - clamp((t - when('गायत्री')) / 0.3)), 56)
    return S.frame('gayatri', t, ''.join(s), over)


def scene_curse(t):
    ta = when('मनाया')
    if t < ta - 0.3:
        s = [desert(t, 'g_cu', ('#2A0A1C', '#6E1A2A', '#C2452E'))]
        s.append(f'<circle cx="760" cy="1300" r="{420+30*math.sin(t*3):.0f}" fill="url(#cursglow)"/>')
        s.append(put(240, 1860, 0.6, brahma(t, look=4)) + put(440, 1870, 0.58, gayatri(t, look=4, mouth='sad')))
        tc = when('श्राप', 'curse')
        s.append(put(800, 1860, 0.68, savitri(t, pose='curse' if t > tc else 'stand', brows='angry', mouth='open' if t > tc else 'sad', look=-5)))
        over = label('पुष्कर के सिवा कहीं नहीं', 330, clamp((t - when('पुष्कर के सिवा')) / 0.4), 76, '#FFB0A0')
        return S.frame('curse', t, ''.join(s), over)
    s = [desert(t, 'g_cu2')]
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)"/>')
    s.append(put(380, 1860, 0.66, savitri(t, pose='namaste', look=5)) + put(700, 1860, 0.66, gayatri(t, pose='namaste', look=-5)))
    s.append(sparkles(t, 8, 16, (100, 1000, 300, 1200)))
    over = tag('बहन', 540, 380, popscale(t, when('बहन')), 70)
    return S.frame('curse', t, ''.join(s), over)


def temple(x, y, s, col='#D9363E'):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-200" y="-240" width="400" height="240" fill="#F1E4CC" stroke="{O}" stroke-width="5"/>'
    g += f'<path d="M-130 -240 Q-130 -480 0 -600 Q130 -480 130 -240Z" fill="{col}" stroke="{O}" stroke-width="5"/>'
    for k in range(6): g += f'<path d="M{-120+k*12} {-260-k*50} Q0 {-275-k*50} {120-k*12} {-260-k*50}" fill="none" stroke="#8A1A20" stroke-width="4"/>'
    g += f'<path d="M0 -600 L0 -680" stroke="{O}" stroke-width="5"/><path d="M0 -680 l60 14 l-60 14z" fill="#E8602A"/>'
    g += f'<path d="M-60 0 L-60 -130 Q0 -190 60 -130 L60 0Z" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>'
    g += f'<g transform="translate(0 -210)"><ellipse rx="40" ry="24" fill="#FFF" stroke="{O}" stroke-width="4"/><path d="M30 -6 Q50 -50 30 -70" fill="none" stroke="#FFF" stroke-width="12"/><path d="M30 -6 Q50 -50 30 -70" fill="none" stroke="{O}" stroke-width="3" opacity=".3"/></g>'
    return g + '</g>'


def scene_temple(t):
    s = [desert(t, 'g_tm')]
    s.append('<path d="M640 1000 Q820 620 1000 1000Z" fill="#B8865A" stroke="#2B1B3A" stroke-width="5"/>')
    s.append(temple(820, 830, 0.35, "#F4F1EA"))
    s.append(lake(380, 1400, 1, t))
    s.append(temple(380, 1250, 0.75))
    over = tag('ब्रह्मा मंदिर, पुष्कर', 380, 380, popscale(t, when('ब्रह्मा मंदिर')), 50)
    over += tag('सावित्री मंदिर', 820, 500, popscale(t, when('सावित्री माता')), 44) + tag('रत्नागिरी पहाड़ी', 820, 380, popscale(t, when('रत्नागिरी')), 40)
    return S.frame('temple', t, ''.join(s), over)


def swan(x, y, s, t):
    f = 20 * math.sin(t * 8)
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s})"><ellipse rx="70" ry="38" fill="#FFF" stroke="{O}" stroke-width="5"/>'
            f'<path d="M50 -10 Q90 -60 70 -110" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M50 -10 Q90 -60 70 -110" fill="none" stroke="#FFF" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M70 -112 l26 6 l-24 8z" fill="#F2A33A"/><circle cx="72" cy="-112" r="4" fill="{O}"/>'
            f'<path d="M-20 -20 Q-60 {-90-f:.0f} -110 {-60-f:.0f} Q-60 -30 -20 -10Z" fill="#F4F1EA" stroke="{O}" stroke-width="4"/></g>')


def boar(x, y, s, t):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s}) rotate(90)"><ellipse rx="90" ry="50" fill="#5F8FD6" stroke="{O}" stroke-width="5"/>'
            f'<path d="M80 -20 L140 0 L80 25Z" fill="#5F8FD6" stroke="{O}" stroke-width="5"/><path d="M110 10 q10 -24 24 -26" fill="none" stroke="#FFF" stroke-width="6"/><circle cx="72" cy="-14" r="5" fill="{O}"/></g>')


def ketaki(x, y, s):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">' + ''.join(f'<ellipse cx="0" cy="-30" rx="14" ry="44" fill="#F4F0C8" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in (-40, -15, 15, 40)) + '</g>')


def scene_pillar(t):
    s = [sky('#07061C', '#1B1450', '#3A1F6A', 'g_pl'), stars(t, 9, 150, 1920)]
    w = 150 + 10 * math.sin(t * 4)
    s.append(f'<rect x="{540-w*1.6:.0f}" y="0" width="{w*3.2:.0f}" height="1920" fill="url(#fireglow)" opacity=".35"/>')
    s.append(f'<rect x="{540-w/2:.0f}" y="0" width="{w:.0f}" height="1920" fill="#FFB040"/><rect x="{540-w/4:.0f}" y="0" width="{w/2:.0f}" height="1920" fill="#FFF3C4"/>')
    a = SC['pillar']['start']
    u = (t - a) / 2.5
    s.append(swan(760, 1300 - 900 * clamp(u), 1.0, t))
    s.append(boar(300, 900 + 900 * clamp(u), 0.9, t))
    tk = when('केतकी का फूल')
    if t > when('झूठ') - 0.6:
        k = clamp((t - when('झूठ') + 0.6) / 0.6)
        s.append(f'<g opacity="{k:.2f}">{put(780, 1820, 0.6, brahma(t, look=-3))}</g>')
    if t > tk - 0.3:
        s.append(ketaki(900, 1240, 1.4))
    ts = when('शिव ने कहा')
    if t > ts - 0.3:
        k = clamp((t - ts + 0.3) / 0.5)
        s.append(f'<g opacity="{k:.2f}">{place(540, 1500, 0.66, shiva_stand(t))}</g>')
    over = tag('शिव पुराण', 540, 260, popscale(t, a + 0.1) * (1 - clamp((t - when('झूठ')) / 0.3)), 52)
    over += tag('झूठ', 540, 400, popscale(t, when('झूठ')) * (1 - clamp((t - ts) / 0.3)), 70, '#FFB0A0')
    if t > ts:
        over += tag('पूजा नहीं', 540, 300, popscale(t, when('पूजा नहीं', 'pillar')), 60, '#FFB0A0')
        over += tag('केतकी: कभी नहीं', 540, 430, popscale(t, when('केतकी', 'pillar') if when('केतकी', 'pillar') > ts else ts + 1.4), 52)
    return S.frame('pillar', t, ''.join(s), over)


def scene_end(t):
    s = [sky('#2A1E5A', '#C9765A', '#F2C08A', 'g_en'), '<circle cx="540" cy="820" r="120" fill="#FFE8B0"/><circle cx="540" cy="820" r="340" fill="url(#sunglow)"/>']
    s.append('<rect x="0" y="1100" width="1080" height="820" fill="#E8C68A"/>')
    s.append('<rect x="0" y="1200" width="1080" height="420" fill="url(#river)"/>')
    for i in range(6): s.append(f'<rect x="0" y="{1620+i*40}" width="1080" height="40" fill="{["#D9B88A","#E8C68A"][i%2]}"/>')
    s.append(temple(860, 1180, 0.5))
    for i, x in enumerate((180, 420, 650)):
        s.append(put(x, 1700 + 20 * math.sin(t * 2 + i), 0.45, woman(t, ['#C98F62', '#E6B88E', '#D9A877'][i], ['#E8302E', '#F2C230', '#2E8B57'][i], '#E2A93B', pose='namaste', seed=i)))
    for i in range(6): s.append(diya(120 + i * 170, 1640, 0.8, t, i))
    over = label('पुष्कर स्नान', 300, clamp((t - when('पुष्कर सरोवर')) / 0.4), 100)
    if t > when('कार्तिक पूर्णिमा', 'end') + 0.5:
        over = label('कार्तिक पूर्णिमा की शुभकामनाएँ', 330, clamp((t - when('शुभकामनाएँ')) / 0.4), 66) + label('पुष्कर स्नान', 200, 1, 80)
    over += source_card('स्रोत: पद्म पुराण, शिव पुराण, परंपरा', clamp((t - (S.END - 2.4)) / 0.4), 560)
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'lotus': scene_lotus, 'yajna': scene_yajna, 'gayatri': scene_gayatri, 'curse': scene_curse, 'temple': scene_temple, 'pillar': scene_pillar, 'end': scene_end}
