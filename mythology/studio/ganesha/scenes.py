import json, math, random, sys, os, importlib.util
os.environ.setdefault('VFONT', 'Hind')
sys.path.insert(0, '/home/claude/lakshmi')
from chars2 import *
from draw import _f, FONT, asura
_spec = importlib.util.spec_from_file_location('vscenes', '/home/claude/vrinda/scenes.py')
vs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(vs)
tulsi_plant, tulsi_chaura = vs.tulsi_plant, vs.tulsi_chaura

TM = json.load(open('/home/claude/ganesha/timing.json'))
TM[0]['start'] = 0.0
SC = {s['scene']: s for s in TM}
ALL = [(s['scene'], c) for s in TM for c in s['caps']]
GSK, GSD = '#F2A37A', '#D9825A'
XDEFS = ('<defs><radialGradient id="cursglow"><stop offset="0" stop-color="#FF6A3D" stop-opacity=".6"/><stop offset="1" stop-color="#FF6A3D" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="river" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6FB8D8"/><stop offset="1" stop-color="#2F7598"/></linearGradient></defs>')


def when(word, scene=None):
    for sc, c in ALL:
        if (scene is None or sc == scene) and word in c['text'].replace('*', ''):
            return c['start']
    print('MISSING', word); return 1e9


def captions(t):
    cur = None
    for _, c in ALL:
        if c['start'] <= t: cur = c
    return caption(cur['text'], t, cur['start'], y=1640) if cur else ''


def tag(text, x, y, k, size=48, col='#FFE7B0'):
    if k <= 0: return ''
    w = _f(size).getlength(text) + 56
    return (f'<g transform="translate({x},{y}) scale({k:.3f})"><rect x="{-w/2:.0f}" y="{-size*0.95:.0f}" width="{w:.0f}" height="{size*1.85:.0f}" rx="22" fill="#3C2668" stroke="#FFD54A" stroke-width="5"/>'
            f'<text x="0" y="{size*0.36:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="{size}" fill="{col}">{text}</text></g>')


def ganesha(t, pose='meditate', eyes='open', mood='smile', look=0, glow=0.0):
    s = []
    if glow > 0:
        s.append(f'<ellipse cx="0" cy="-420" rx="{320*glow+60:.0f}" ry="{460*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
    if pose == 'meditate':
        s.append(f'<path d="M-230 -40 Q-220 -150 0 -150 Q220 -150 230 -40 Q160 20 0 10 Q-160 20 -230 -40Z" fill="#F2C230" stroke="{O}" stroke-width="5"/>')
        s.append(f'<ellipse cx="-90" cy="-30" rx="50" ry="22" fill="{GSK}" stroke="{O}" stroke-width="5"/><ellipse cx="90" cy="-30" rx="50" ry="22" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
        base = -120
    else:
        s.append(ln(-40, -200, -46, -12, 46, GSK) + ln(40, -200, 46, -12, 46, GSK))
        s.append(f'<ellipse cx="-56" cy="-2" rx="40" ry="16" fill="{GSK}" stroke="{O}" stroke-width="5"/><ellipse cx="56" cy="-2" rx="40" ry="16" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M-110 -360 L110 -360 L120 -190 Q60 -170 0 -200 Q-60 -170 -120 -190Z" fill="#F2C230" stroke="{O}" stroke-width="5"/>')
        base = -170
    # body + belly
    s.append(f'<path d="M-110 {base-430} Q-170 {base-200} -140 {base} L140 {base} Q170 {base-200} 110 {base-430} Q0 {base-470} -110 {base-430}Z" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<ellipse cx="0" cy="{base-140}" rx="120" ry="120" fill="{GSK}" stroke="{O}" stroke-width="5"/><ellipse cx="0" cy="{base-140}" rx="60" ry="70" fill="#FFFFFF" opacity=".15"/>')
    s.append(f'<path d="M-100 {base-430} L100 {base-240} L110 {base-270} L-80 {base-440}Z" fill="#C8362E" stroke="{O}" stroke-width="4"/>')
    s.append(f'<path d="M-70 {base-420} Q0 {base-370} 70 {base-420}" fill="none" stroke="#E2A93B" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<rect x="-130" y="{base-30}" width="260" height="26" rx="10" fill="#C8362E" stroke="{O}" stroke-width="5"/>')
    # arms
    if pose == 'meditate':
        arms = [[(-110, base - 400), (-190, base - 240), (-150, base - 60)], [(110, base - 400), (190, base - 240), (150, base - 60)]]
        hands = [(-150, base - 56), (150, base - 56)]
    elif pose == 'bless':
        arms = [[(-110, base - 400), (-180, base - 260), (-140, base - 120)], [(110, base - 400), (200, base - 400), (230, base - 520)]]
        hands = [(-140, base - 116), (232, base - 530)]
    elif pose == 'curse':
        g = 8 * math.sin(t * 6)
        arms = [[(-110, base - 400), (-180, base - 260), (-140, base - 120)], [(110, base - 400), (220, base - 430), (300 + g, base - 470)]]
        hands = [(-140, base - 116), (306 + g, base - 474)]
    else:
        arms = [[(-110, base - 400), (-190, base - 260), (-150, base - 120)], [(110, base - 400), (190, base - 260), (150, base - 120)]]
        hands = [(-150, base - 116), (150, base - 116)]
    for a in arms: s.append(poly(a, 40, GSK))
    for hx, hy in hands: s.append(f'<circle cx="{hx}" cy="{hy}" r="26" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
    if pose == 'bless':
        s.append(f'<circle cx="232" cy="{base-530}" r="12" fill="#C8362E"/>')
    for a in arms: s.append(f'<rect x="{a[0][0]*1.35-20:.0f}" y="{base-330}" width="40" height="14" rx="6" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    # head
    hy = base - 560
    flap = 6 * math.sin(t * 2.5)
    for side in (-1, 1):
        s.append(f'<path d="M{side*60} {hy-70} Q{side*(200+flap):.0f} {hy-110} {side*(190+flap):.0f} {hy+10} Q{side*170} {hy+110} {side*70} {hy+60}Z" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M{side*80} {hy-50} Q{side*(170+flap):.0f} {hy-80} {side*(165+flap):.0f} {hy+10} Q{side*150} {hy+80} {side*85} {hy+40}Z" fill="#F7B8B0"/>')
    s.append(f'<ellipse cx="0" cy="{hy}" rx="100" ry="105" fill="{GSK}" stroke="{O}" stroke-width="5"/>')
    sw = 18 * math.sin(t * 1.6)
    trunk = f'M-34 {hy+30} Q-40 {hy+150} 0 {hy+210} Q{40+sw:.0f} {hy+260} {90+sw:.0f} {hy+220}'
    s.append(f'<path d="{trunk}" fill="none" stroke="{O}" stroke-width="58" stroke-linecap="round"/><path d="{trunk}" fill="none" stroke="{GSK}" stroke-width="48" stroke-linecap="round"/>')
    for k in range(5):
        y = hy + 70 + k * 28
        s.append(f'<path d="M-30 {y} q18 6 36 0" fill="none" stroke="{GSD}" stroke-width="4"/>')
    s.append(f'<path d="M-52 {hy+40} Q-80 {hy+90} -66 {hy+120}" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="M-52 {hy+40} Q-80 {hy+90} -66 {hy+120}" fill="none" stroke="#FFF8E6" stroke-width="13" stroke-linecap="round"/>')
    s.append(f'<path d="M52 {hy+40} L60 {hy+60}" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="M52 {hy+40} L60 {hy+60}" stroke="#FFF8E6" stroke-width="13" stroke-linecap="round"/>')
    blink = (t % 4.4) < 0.13
    for ex in (-40, 40):
        if eyes == 'closed' or blink:
            s.append(f'<path d="M{ex-14} {hy-4} q14 10 28 0" fill="none" stroke="{O}" stroke-width="5" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{ex}" cy="{hy-6}" rx="13" ry="12" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy-6}" r="6.5" fill="{O}"/>')
        if mood == 'angry':
            s.append(f'<path d="M{ex-18 if ex<0 else ex-14} {hy-36 if ex<0 else hy-24} L{ex+14 if ex<0 else ex+18} {hy-24 if ex<0 else hy-36}" stroke="{O}" stroke-width="6" stroke-linecap="round"/>')
        else:
            s.append(f'<path d="M{ex-15} {hy-28} q15 -8 30 0" fill="none" stroke="{O}" stroke-width="4.5" stroke-linecap="round"/>')
    s.append(f'<path d="M-16 {hy-80} Q0 {hy-40} 16 {hy-80}" fill="none" stroke="#C8362E" stroke-width="7" stroke-linecap="round"/><circle cx="0" cy="{hy-52}" r="7" fill="#C8362E"/>')
    s.append(f'<path d="M-80 {hy-80} L-86 {hy-200} Q-44 {hy-170} 0 {hy-250} Q44 {hy-170} 86 {hy-200} L80 {hy-80} Q0 {hy-110} -80 {hy-80}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="0" cy="{hy-150}" r="15" fill="#C8362E" stroke="{O}" stroke-width="3"/><circle cx="-50" cy="{hy-125}" r="8" fill="#3E8E5A"/><circle cx="50" cy="{hy-125}" r="8" fill="#3E8E5A"/>')
    return ''.join(s)


def tulsi_devi(t, **kw): return woman(t, '#E8B88A', '#2E8B57', '#E2A93B', crown=True, **kw)


def ganga_bg(t, gid, mood='day'):
    cols = {'day': ('#78B4E0', '#BFE0F0', '#E8F2E4'), 'red': ('#2A0A1C', '#6E1A2A', '#A8402E'), 'dusk': ('#5A2A6A', '#C9765A', '#F2C08A')}[mood]
    s = [sky(*cols, gid)]
    s.append('<path d="M0 1000 L180 800 L360 920 L560 760 L760 900 L940 780 L1080 860 V1150 H0Z" fill="#9FB89A" opacity=".9"/>')
    s.append('<rect x="0" y="1100" width="1080" height="260" fill="url(#river)"/>')
    for k in range(5):
        off = (t * 40 + k * 90) % 200
        s.append(f'<path d="M{-200+off:.0f} {1130+k*45} ' + ' '.join('q50 -12 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".6"/>')
    s.append('<path d="M0 1340 Q300 1300 540 1340 T1080 1320 V1920 H0Z" fill="#86B868"/>')
    for x in (60, 1020): s.append(f'<g transform="translate({x},1500) scale(1.2)"><rect x="-12" y="-120" width="24" height="130" fill="#7A5232" stroke="{O}" stroke-width="4"/><circle cx="0" cy="-170" r="80" fill="#4E8F4A" stroke="{O}" stroke-width="5"/></g>')
    return ''.join(s)


def leaf_x(x, y, k):
    if k <= 0: return ''
    return (f'<g transform="translate({x},{y}) scale({k:.2f})"><ellipse rx="70" ry="120" fill="#4FA14A" stroke="{O}" stroke-width="5" transform="rotate(30)"/>'
            f'<path d="M-110 -110 L110 110 M110 -110 L-110 110" stroke="#E8302E" stroke-width="22" stroke-linecap="round"/></g>')


def frame(name, t, world, over=''):
    a, b = SC[name]['start'], SC[name]['end']
    z = 1.0 + 0.04 * ease((t - a) / (b - a))
    return svg(XDEFS + f'<g transform="translate(540 1000) scale({z:.4f}) translate(-540 -1000)">{world}</g>{over}{captions(t)}')


def scene_hook(t):
    tg = when('गणेश जी', 'hook')
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_hk'), f'<rect x="0" y="1180" width="1080" height="740" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    if t < tg - 0.2:
        s.append(tulsi_chaura(380, 1760, 1.3, t, chunri=True))
        s.append(put(780, 1760, 0.7, deity(t, 'vis')))
        over = label('पवित्र तुलसी', 300, clamp((t - when('पवित्र')) / 0.4), 96)
    else:
        s.append(put(540, 1780, 0.8, ganesha(t, 'stand', look=0)))
        over = leaf_x(540, 620, popscale(t, when('कभी नहीं', 'hook')))
        over += label('क्यों?', 300, clamp((t - when('क्यों?')) / 0.3), 130, '#FFB0A0')
    fi = clamp(t / 0.6)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{1-fi:.2f}"/>' if fi < 1 else ''
    return frame('hook', t, ''.join(s), over)


def scene_tapas(t):
    s = [ganga_bg(t, 'g_tp')]
    s.append(f'<circle cx="540" cy="1300" r="420" fill="url(#halo)"/>')
    s.append(put(540, 1780, 0.78, ganesha(t, 'meditate', eyes='closed', glow=0.5)))
    over = tag('ब्रह्मवैवर्त पुराण', 540, 300, popscale(t, SC['tapas']['start'] + 0.2), 54) + label('गंगा किनारे', 440, clamp((t - when('गंगा किनारे')) / 0.4), 80)
    return frame('tapas', t, ''.join(s), over)


def scene_proposal(t):
    s = [ganga_bg(t, 'g_pr')]
    a = SC['proposal']['start']
    p = clamp((t - a) / 2.5)
    s.append(put(760, 1780, 0.7, ganesha(t, 'meditate', eyes='closed' if t < when('प्रस्ताव') else 'open', look=-5, glow=0.4)))
    s.append(put(-80 + 340 * ease(p), 1800, 0.78, tulsi_devi(t, walk=1 if p < 1 else 0, pose='namaste' if t > when('प्रस्ताव') else 'stand', look=5)))
    over = label('देवी तुलसी', 300, clamp((t - a - 0.2) / 0.4) * (1 - clamp((t - when('प्रस्ताव')) / 0.3)), 90)
    k = popscale(t, when('प्रस्ताव'))
    if k > 0:
        over += f'<g transform="translate(330 860) scale({k:.2f})">' + ''.join(heart(dx, dy, 2.2, 1) for dx, dy in [(-40, 0), (40, -30), (0, -80)]) + '</g>'
        over += tag('विवाह का प्रस्ताव', 540, 380, k, 56)
    return frame('proposal', t, ''.join(s), over)


def heart(x, y, s, o=1, col='#FF5DA2'):
    return f'<path transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" d="M0 12 C-30 -10 -22 -38 0 -24 C22 -38 30 -10 0 12Z" fill="{col}" opacity="{o:.2f}"/>'


def scene_refuse(t):
    s = [ganga_bg(t, 'g_rf')]
    s.append(put(260, 1800, 0.78, tulsi_devi(t, pose='namaste', look=5, mouth='sad' if t > when('मना') else 'smile')))
    s.append(put(760, 1780, 0.7, ganesha(t, 'bless', look=-5)))
    over = tag('मैं ब्रह्मचारी हूँ', 540, 380, popscale(t, when('ब्रह्मचारी')), 58)
    return frame('refuse', t, ''.join(s), over)


def scene_curse1(t):
    s = [ganga_bg(t, 'g_c1', 'red')]
    s.append(f'<circle cx="300" cy="1300" r="{420+30*math.sin(t*3):.0f}" fill="url(#cursglow)"/>')
    s.append(put(280, 1800, 0.8, tulsi_devi(t, pose='curse', brows='angry', mouth='open', look=5)))
    s.append(put(780, 1780, 0.7, ganesha(t, 'meditate', look=-5)))
    over = label('दो विवाह होंगे!', 320, clamp((t - when('दो विवाह')) / 0.3), 96, '#FFB0A0')
    return frame('curse1', t, ''.join(s), over)


def scene_curse2(t):
    s = [ganga_bg(t, 'g_c2', 'red')]
    s.append(f'<circle cx="760" cy="1300" r="{420+30*math.sin(t*3):.0f}" fill="url(#cursglow)"/>')
    s.append(put(260, 1800, 0.78, tulsi_devi(t, look=5, mouth='sad')))
    s.append(put(760, 1780, 0.7, ganesha(t, 'curse', mood='angry', look=-5)))
    over = tag('असुर से विवाह', 540, 340, popscale(t, when('असुर', 'curse2')), 56, '#FFB0A0')
    k = popscale(t, when('पौधा'))
    if k > 0:
        over += tag('पौधा', 540, 460, k, 56, '#BFF0C0')
        over += f'<g transform="translate(260 1020) scale({k:.2f})">{tulsi_plant(0, 0, 0.6, 1.0, t)}</g>'
    return frame('curse2', t, ''.join(s), over)


def scene_sorry(t):
    s = [ganga_bg(t, 'g_so', 'dusk')]
    s.append(put(300, 1800, 0.78, tulsi_devi(t, pose='namaste', look=5, mouth='sad')))
    s.append(put(760, 1780, 0.7, ganesha(t, 'meditate', look=-5)))
    over = tag('क्षमा', 540, 380, popscale(t, when('क्षमा')), 64)
    return frame('sorry', t, ''.join(s), over)


def scene_bless(t):
    s = [ganga_bg(t, 'g_bl', 'dusk')]
    s.append(f'<circle cx="760" cy="1250" r="420" fill="url(#halo)"/>')
    s.append(put(280, 1800, 0.78, tulsi_devi(t, pose='namaste', look=5, glow=0.4 if t > when('अत्यंत प्रिय') else 0)))
    s.append(put(760, 1780, 0.7, ganesha(t, 'bless', look=-5, glow=0.4)))
    over = tag('विष्णुप्रिया', 540, 320, popscale(t, when('अत्यंत प्रिय')), 56) + tag('संसार को पवित्र', 540, 440, popscale(t, when('पवित्र', 'bless')), 50)
    tm = when('मेरी पूजा')
    if t > tm - 0.3:
        over = f'<g opacity="{1-clamp((t-tm+0.3)/0.3):.2f}">{over}</g>' + leaf_x(540, 560, popscale(t, tm)) + tag('मेरी पूजा में नहीं', 540, 300, popscale(t, tm), 56, '#FFB0A0')
    return frame('bless', t, ''.join(s), over)


def scene_fulfil(t):
    ts = when('शंखचूड़'); tr = when('ऋद्धि')
    if t < tr - 0.3:
        s = [sky('#140D33', '#3D2370', '#6B3A8C', 'g_fl'), stars(t, 2, 80, 1000)]
        s.append('<rect x="0" y="1300" width="1080" height="620" fill="#2A1A4F"/>')
        s.append(put(320, 1780, 0.78, tulsi_devi(t, look=5, mouth='sad')))
        if t > ts - 0.2:
            k = clamp((t - ts + 0.2) / 0.5)
            s.append(f'<g opacity="{k:.2f}">{put(760, 1790, 0.85, asura(t, "#6B6FA8", "#C8362E", "stand", expr="calm", look=-4))}</g>')
        over = tag('दोनों श्राप पूरे', 540, 300, popscale(t, when('दोनों श्राप')), 56) + label('शंखचूड़', 440, clamp((t - ts) / 0.4), 90, '#FFB0A0')
        return frame('fulfil', t, ''.join(s), over)
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_fl2'), '<rect x="0" y="1300" width="1080" height="620" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)"/>')
    s.append(put(540, 1800, 0.7, ganesha(t, 'stand', look=0)))
    s.append(put(200, 1820, 0.66, woman(t, '#F2C79A', '#E8302E', '#E2A93B', crown=True, pose='namaste', look=5)))
    s.append(put(880, 1820, 0.66, woman(t, '#E6B88E', '#8E4AA6', '#E2A93B', crown=True, pose='namaste', look=-5, seed=2)))
    over = label('ऋद्धि और सिद्धि', 330, clamp((t - tr) / 0.4), 92)
    return frame('fulfil', t, ''.join(s), over)


def scene_end(t):
    a, b = SC['end']['start'], SC['end']['end']
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_en'), '<rect x="0" y="1180" width="1080" height="740" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>')
    s.append(tulsi_chaura(260, 1780, 1.05, t, chunri=True))
    s.append(put(780, 1790, 0.62, ganesha(t, 'bless', look=-4)))
    tk = when('कुछ क्षेत्रों')
    over = leaf_x(540, 560, popscale(t, when('नहीं चढ़ाई')) * (1 - clamp((t - tk) / 0.3)))
    over += tag('कुछ क्षेत्रों में अपवाद: गणेश चतुर्थी', 540, 380, popscale(t, tk), 44)
    k = clamp((t - (b - 2.6)) / 0.5)
    if k > 0:
        over += f'<g opacity="{k:.2f}"><rect x="170" y="540" width="740" height="150" rx="26" fill="#F4E4C1" stroke="#7A5232" stroke-width="6"/>'
        over += f'<text x="540" y="635" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="54" fill="#5A2A10">स्रोत: ब्रह्मवैवर्त पुराण</text></g>'
    fo = clamp((t - (b - 0.7)) / 0.7)
    over += f'<rect width="{W}" height="{H}" fill="#0E0820" opacity="{fo:.2f}"/>' if fo > 0 else ''
    return frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'tapas': scene_tapas, 'proposal': scene_proposal, 'refuse': scene_refuse, 'curse1': scene_curse1, 'curse2': scene_curse2,
          'sorry': scene_sorry, 'bless': scene_bless, 'fulfil': scene_fulfil, 'end': scene_end}
