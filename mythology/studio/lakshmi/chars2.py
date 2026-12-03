import sys, math
sys.path.insert(0, '/home/claude/hanuman')
from chars import *
from chars import _legs, _human_head

JAG = ('#2A2430', '#F2C230', '#C8362E')    # skin, robe, sash
BAL = ('#F1EEE6', '#2F6FB5', '#E2A93B')
LAK_SKIN = '#F2C79A'


def _deity_head(t, skin, hy=-720, mood='smile', brows=None, crown=True, iris='#C8362E'):
    s = []
    s.append(f'<ellipse cx="0" cy="{hy}" rx="86" ry="90" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    blink = (t % 4.7) < 0.12
    for ex in (-38, 38):
        if blink:
            s.append(f'<path d="M{ex-26} {hy-10} q26 14 52 0" fill="none" stroke="#FFF" stroke-width="6" stroke-linecap="round"/>')
        else:
            s.append(f'<circle cx="{ex}" cy="{hy-10}" r="29" fill="#FFFFFF" stroke="{O}" stroke-width="4"/>'
                     f'<circle cx="{ex}" cy="{hy-10}" r="17" fill="none" stroke="{iris}" stroke-width="5"/><circle cx="{ex}" cy="{hy-10}" r="11" fill="#111"/>'
                     f'<circle cx="{ex-4}" cy="{hy-14}" r="3.5" fill="#FFF"/>')
    if brows == 'angry':
        s.append(f'<path d="M-70 {hy-58} L-14 {hy-40}" stroke="{O if skin != JAG[0] else "#FFF"}" stroke-width="8" stroke-linecap="round"/><path d="M70 {hy-58} L14 {hy-40}" stroke="{O if skin != JAG[0] else "#FFF"}" stroke-width="8" stroke-linecap="round"/>')
    elif brows == 'sad':
        s.append(f'<path d="M-66 {hy-44} L-16 {hy-58}" stroke="{O if skin != JAG[0] else "#FFF"}" stroke-width="7" stroke-linecap="round"/><path d="M66 {hy-44} L16 {hy-58}" stroke="{O if skin != JAG[0] else "#FFF"}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<path d="M-10 {hy-80} L0 {hy-46} L10 {hy-80}Z" fill="#E8913A"/><circle cx="0" cy="{hy-40}" r="5" fill="#D0353A"/>')
    if mood == 'sad':
        s.append(f'<path d="M-40 {hy+58} Q0 {hy+34} 40 {hy+58}" fill="none" stroke="#C8362E" stroke-width="10" stroke-linecap="round"/>')
    elif mood == 'open':
        s.append(f'<path d="M-46 {hy+34} Q0 {hy+84+10*abs(math.sin(t*12)):.0f} 46 {hy+34}Z" fill="#C8362E" stroke="{O}" stroke-width="3"/>')
    elif mood == 'angry':
        s.append(f'<path d="M-40 {hy+50} L40 {hy+50}" stroke="#C8362E" stroke-width="10" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M-52 {hy+30} Q0 {hy+78} 52 {hy+30}" fill="none" stroke="#C8362E" stroke-width="11" stroke-linecap="round"/>')
    if crown:
        s.append(f'<path d="M-74 {hy-62} L-80 {hy-150} Q-40 {hy-120} 0 {hy-200} Q40 {hy-120} 80 {hy-150} L74 {hy-62} Q0 {hy-90} -74 {hy-62}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<circle cx="0" cy="{hy-120}" r="14" fill="#C8362E" stroke="{O}" stroke-width="3"/><circle cx="-44" cy="{hy-100}" r="8" fill="#3E8E5A"/><circle cx="44" cy="{hy-100}" r="8" fill="#3E8E5A"/>')
    return ''.join(s)


VIS = ('#5F8FD6', '#F2C230', '#C8362E')


def deity(t, who='jag', pose='stand', mood='smile', brows=None, torn=False, walk=0.0, umbrella=False, seed=0, prop=None, eyes='open'):
    skin, robe, sash = {'jag': JAG, 'bal': BAL, 'vis': VIS}[who]
    if torn:
        robe = '#B8A890' if who == 'jag' else '#8C98A6'
    s = []
    bob = -abs(math.sin(t * 6)) * 10 * walk
    s.append(f'<g transform="translate(0 {bob:.1f})">')
    s.append(_legs(t, skin, walk))
    s.append(f'<path d="M-84 -420 L84 -420 L96 -190 Q48 -170 0 -205 Q-48 -170 -96 -190Z" fill="{robe}" stroke="{O}" stroke-width="5"/>')
    if torn:
        s.append(f'<path d="M-96 -190 l20 -26 l14 22 l18 -30 l16 28" fill="none" stroke="{O}" stroke-width="4"/>'
                 f'<rect x="-50" y="-340" width="34" height="30" fill="#9C8A70" stroke="{O}" stroke-width="3" transform="rotate(8 -33 -325)"/>')
    s.append(f'<path d="M-84 -600 Q-94 -490 -78 -410 L78 -410 Q94 -490 84 -600 Q0 -628 -84 -600Z" fill="{robe}" stroke="{O}" stroke-width="5"/>')
    if not torn:
        s.append(f'<path d="M-80 -598 L78 -430 L82 -462 L-60 -606Z" fill="{sash}" stroke="{O}" stroke-width="4"/>')
        s.append(f'<path d="M-52 -596 Q0 -540 52 -596" fill="none" stroke="#E2A93B" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<rect x="-88" y="-432" width="176" height="22" rx="8" fill="{sash if not torn else "#6E5E52"}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<rect x="-22" y="-648" width="44" height="50" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    g = 10 * math.sin(t * 5 + seed)
    if pose == 'point':
        arms = [[(-84, -575), (-110, -480), (-100, -400)], [(84, -575), (190, -560), (280 + g, -600)]]; hands = [(-100, -398), (286 + g, -604)]
    elif pose == 'beg':
        arms = [[(-84, -575), (-100, -470), (-30, -430)], [(84, -575), (100, -470), (30, -430)]]; hands = [(-24, -428), (24, -428)]
    elif pose == 'belly':
        arms = [[(-84, -575), (-120, -480), (-40, -440)], [(84, -575), (120, -480), (40, -440)]]; hands = [(-40, -440), (40, -440)]
    elif pose == 'eat':
        k = abs(math.sin(t * 4 + seed))
        arms = [[(-84, -575), (-104, -480), (-60, -430)], [(84, -575), (130, -500), (40 + 30 * k, -620 + 120 * k)]]; hands = [(-60, -430), (40 + 30 * k, -620 + 120 * k)]
    elif pose == 'smash':
        k = math.sin(t * 9 + seed)
        arms = [[(-84, -575), (-150, -660), (-120 + 20 * k, -780 + 40 * k)], [(84, -575), (150, -660), (120 - 20 * k, -780 + 40 * k)]]; hands = [(-120 + 20 * k, -785 + 40 * k), (120 - 20 * k, -785 + 40 * k)]
    elif pose == 'namaste':
        arms = [[(-84, -575), (-112, -480), (-14, -500)], [(84, -575), (112, -480), (14, -500)]]; hands = [(-10, -505), (10, -505)]
    elif pose == 'reach':
        arms = [[(-84, -575), (-110, -480), (-100, -400)], [(84, -575), (170, -520), (250, -500)]]; hands = [(-100, -398), (256, -500)]
    else:
        sw = math.sin(t * 6) * 30 * walk
        arms = [[(-84, -575), (-112 - sw * 0.3, -480), (-102 - sw, -400)], [(84, -575), (112 + sw * .3, -480), (102 + sw, -400)]]
        hands = [(-102 - sw, -398), (102 + sw, -398)]
    for a in arms: s.append(poly(a, 32, skin))
    for hx, hy in hands: s.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="21" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if umbrella:
        ux = hands[1][0]; uy = hands[1][1]
        s.append(ln(ux, uy, ux, uy - 420, 8, '#6E4625'))
        s.append(f'<path d="M{ux-190} {uy-400} Q{ux} {uy-560} {ux+190} {uy-400} L{ux+120} {uy-410} L{ux+80} {uy-380} L{ux+30} {uy-420} L{ux-40} {uy-395} L{ux-100} {uy-420} L{ux-150} {uy-392}Z" fill="#6E5E8A" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M{ux+20} {uy-500} l40 50 l-30 10z" fill="#9FB8D8" opacity=".6"/>')
    if prop == 'chakra':
        hx, hy = hands[1]
        s.append(f'<g transform="translate({hx},{hy-50}) rotate({t*200%360:.0f})"><circle r="46" fill="#FFE08A" stroke="{O}" stroke-width="5"/>' + ''.join(f'<path d="M0 -46 L10 -64 L-10 -64Z" fill="#FFE08A" stroke="{O}" stroke-width="3" transform="rotate({a})"/>' for a in range(0, 360, 30)) + f'<circle r="16" fill="#E8913A" stroke="{O}" stroke-width="4"/></g>')
    if who == 'vis':
        s.append(_human_head(t, skin, hy=-700, hair='none', tilak=True, eyes=eyes, mouth='sad' if mood == 'sad' else ('wow' if mood == 'open' else 'smile')))
        hy = -700
        s.append(f'<path d="M-62 {hy-4} Q-66 {hy-74} 0 {hy-76} Q66 {hy-74} 62 {hy-4} Q50 {hy-44} 0 {hy-48} Q-50 {hy-44} -62 {hy-4}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M-58 {hy-50} L-62 {hy-150} Q-30 {hy-130} 0 {hy-200} Q30 {hy-130} 62 {hy-150} L58 {hy-50} Q0 {hy-72} -58 {hy-50}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<circle cx="0" cy="{hy-110}" r="13" fill="#C8362E" stroke="{O}" stroke-width="3"/><path d="M14 {hy-190} q30 -40 50 -10 q-26 -6 -40 20z" fill="#2E8B57" stroke="{O}" stroke-width="3"/>')
    else:
        s.append(_deity_head(t, skin, mood=mood, brows=brows, crown=not torn))
    if torn:
        s.append(f'<path d="M-74 -782 Q0 -830 74 -782" fill="none" stroke="#E2A93B" stroke-width="12" stroke-linecap="round"/>')
    s.append('</g>')
    return ''.join(s)


def woman(t, skin=LAK_SKIN, saree='#C8202E', border='#E2A93B', pose='stand', crown=False, old=False, look=0, mouth='smile',
          walk=0.0, seed=0, prop=None, glow=0.0, hair='#2E211B', brows=None):
    s = []
    if glow > 0:
        s.append(f'<ellipse cx="0" cy="-420" rx="{280*glow+60:.0f}" ry="{500*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
    bob = -abs(math.sin(t * 6)) * 8 * walk
    s.append(f'<g transform="translate(0 {bob:.1f})">')
    if old: hair = '#D8D4CC'
    # hair back (bun / braid)
    s.append(f'<circle cx="0" cy="-760" r="58" fill="{hair}" stroke="{O}" stroke-width="5"/>' if not crown else '')
    feet = 10 * math.sin(t * 6) * walk
    s.append(f'<ellipse cx="{-34-feet:.0f}" cy="-4" rx="30" ry="12" fill="{skin}" stroke="{O}" stroke-width="5"/><ellipse cx="{34+feet:.0f}" cy="-4" rx="30" ry="12" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-70 -440 Q-110 -200 -100 -14 L100 -14 Q110 -200 70 -440Z" fill="{saree}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-100 -40 L100 -40 L100 -14 L-100 -14Z" fill="{border}" stroke="{O}" stroke-width="4"/>')
    for x in (-40, 0, 40): s.append(f'<path d="M{x} -420 q-6 200 {x*0.3:.0f} 380" fill="none" stroke="#000" stroke-opacity=".15" stroke-width="5"/>')
    s.append(f'<path d="M-72 -600 Q-80 -500 -66 -430 L66 -430 Q80 -500 72 -600 Q0 -622 -72 -600Z" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-72 -600 Q-80 -520 -70 -470 L66 -470 Q78 -520 72 -600 Q0 -622 -72 -600Z" fill="{border if old else "#7A2A6A"}" stroke="{O}" stroke-width="5"/>')
    # pallu over left shoulder
    s.append(f'<path d="M50 -606 L86 -590 L60 -300 L0 -150 L-40 -180 L10 -440Z" fill="{saree}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M60 -300 L0 -150 L-14 -162 L46 -310Z" fill="{border}"/>')
    s.append(f'<rect x="-18" y="-650" width="36" height="52" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if not old:
        s.append(f'<path d="M-44 -598 Q0 -548 44 -598" fill="none" stroke="#E2A93B" stroke-width="9" stroke-linecap="round"/>')
    g = 8 * math.sin(t * 4 + seed)
    if pose == 'namaste':
        arms = [[(-70, -580), (-100, -480), (-12, -500)], [(70, -580), (100, -480), (12, -500)]]; hands = [(-9, -505), (9, -505)]
    elif pose == 'curse':
        arms = [[(-70, -580), (-100, -480), (-90, -400)], [(70, -580), (170, -640), (240 + g, -760)]]; hands = [(-90, -398), (244 + g, -766)]
    elif pose == 'give':
        arms = [[(-70, -580), (-60, -470), (60, -460)], [(70, -580), (120, -480), (180, -470)]]; hands = [(60, -460), (186, -470)]
    elif pose == 'serve':
        arms = [[(-70, -580), (-30, -490), (110, -480)], [(70, -580), (150, -500), (210, -490)]]; hands = [(110, -480), (210, -490)]
    elif pose == 'bless':
        arms = [[(-70, -580), (-100, -480), (-90, -400)], [(70, -580), (150, -560), (170 + g * 0.3, -650)]]; hands = [(-90, -398), (172, -660)]
    elif pose == 'stick':
        arms = [[(-70, -580), (-100, -480), (-90, -400)], [(70, -580), (110, -480), (130, -440)]]; hands = [(-90, -398), (130, -440)]
    elif pose == 'surrender':
        arms = [[(-70, -580), (-150, -680), (-170 + g * 0.4, -830)], [(70, -580), (150, -680), (170 - g * 0.4, -830)]]; hands = [(-170 + g * 0.4, -836), (170 - g * 0.4, -836)]
    elif pose == 'hold':
        arms = [[(-70, -580), (-110, -470), (-30, -420)], [(70, -580), (110, -470), (30, -420)]]; hands = [(-26, -420), (26, -420)]
    elif pose == 'ask':
        arms = [[(-70, -580), (-100, -480), (-90, -400)], [(70, -580), (160, -540), (230 + g, -560)]]; hands = [(-90, -398), (234 + g, -562)]
    else:
        sw = math.sin(t * 6) * 26 * walk
        arms = [[(-70, -580), (-96 - sw * .3, -480), (-86 - sw, -400)], [(70, -580), (96, -480), (86 + sw, -400)]]; hands = [(-86 - sw, -398), (86 + sw, -398)]
    if pose == 'stick':
        s.append(ln(132, -460, 150, -10, 10, '#8A5A2E'))
    for a in arms: s.append(poly(a, 26, skin))
    for hx, hy in hands: s.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="18" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if not old:
        for a in arms: s.append(f'<rect x="{a[2][0]-14:.0f}" y="{a[2][1]-30:.0f}" width="28" height="10" rx="4" fill="#E2A93B" stroke="{O}" stroke-width="2"/>')
    if prop == 'plate':
        s.append(f'<ellipse cx="160" cy="-492" rx="90" ry="22" fill="#D9DEE6" stroke="{O}" stroke-width="5"/><ellipse cx="140" cy="-512" rx="40" ry="22" fill="#FFF8E6" stroke="{O}" stroke-width="3"/>'
                 f'<circle cx="190" cy="-508" r="14" fill="#E8913A" stroke="{O}" stroke-width="3"/><circle cx="105" cy="-505" r="12" fill="#6E9A4A" stroke="{O}" stroke-width="3"/>')
    if prop == 'veena':
        s.append(f'<g transform="rotate(-30 0 -480)"><rect x="-220" y="-492" width="420" height="20" rx="8" fill="#8A5A2E" stroke="{O}" stroke-width="4"/>'
                 f'<circle cx="-210" cy="-482" r="48" fill="#C98A3A" stroke="{O}" stroke-width="5"/><circle cx="190" cy="-482" r="38" fill="#C98A3A" stroke="{O}" stroke-width="5"/></g>')
    if prop == 'lotus':
        hx, hy = hands[1]
        s.append(''.join(f'<g transform="translate({hx},{hy-10}) rotate({a})"><path d="M0 0 Q-14 -24 0 -50 Q14 -24 0 0Z" fill="#F7A8C8" stroke="{O}" stroke-width="3"/></g>' for a in (-40, -20, 0, 20, 40)))
    # head
    hy = -712
    s.append(f'<ellipse cx="0" cy="{hy}" rx="58" ry="66" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-60 {hy+4} Q-66 {hy-74} 0 {hy-74} Q66 {hy-74} 60 {hy+4} Q50 {hy-40} 4 {hy-48} Q-50 {hy-40} -60 {hy+4}Z" fill="{hair}" stroke="{O}" stroke-width="5"/>')
    if old:
        s.append(f'<path d="M-66 {hy+10} Q-70 {hy-90} 0 {hy-92} Q70 {hy-90} 66 {hy+10} L58 {hy+60} Q60 {hy-50} 0 {hy-56} Q-60 {hy-50} -58 {hy+60}Z" fill="{border}" stroke="{O}" stroke-width="4" opacity=".95"/>')
    for ex in (-58, 58): s.append(f'<circle cx="{ex}" cy="{hy+22}" r="8" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    blink = ((t + seed * 1.3) % 4.1) < 0.13
    for ex in (-21, 21):
        if blink:
            s.append(f'<path d="M{ex-10} {hy+4} q10 7 20 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{ex}" cy="{hy+4}" rx="10" ry="9" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy+4}" r="5" fill="{O}"/>')
            s.append(f'<path d="M{ex-11} {hy-2} q11 -6 22 0" fill="none" stroke="{O}" stroke-width="3.5"/>')
        if brows == 'angry':
            s.append(f'<path d="M{ex-12 if ex<0 else ex-10} {hy-22 if ex<0 else hy-12} L{ex+10 if ex<0 else ex+12} {hy-12 if ex<0 else hy-22}" stroke="{O}" stroke-width="5" stroke-linecap="round"/>')
        else:
            s.append(f'<path d="M{ex-11} {hy-16} q11 -6 22 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    if old:
        s.append(f'<path d="M-30 {hy+30} q8 6 16 0 M14 {hy+30} q8 6 16 0" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="3"/>')
    s.append(f'<circle cx="0" cy="{hy-26}" r="6" fill="#D0353A"/>')
    s.append(f'<path d="M-2 {hy+14} q-5 12 4 15" fill="none" stroke="#000" stroke-opacity=".2" stroke-width="4" stroke-linecap="round"/>')
    if mouth == 'open':
        s.append(f'<ellipse cx="0" cy="{hy+40}" rx="10" ry="{4+5*abs(math.sin(t*14)):.1f}" fill="#9A2A3A"/>')
    elif mouth == 'sad':
        s.append(f'<path d="M-13 {hy+44} q13 -8 26 0" fill="none" stroke="#9A2A3A" stroke-width="4" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M-14 {hy+38} q14 9 28 0" fill="none" stroke="#9A2A3A" stroke-width="4.5" stroke-linecap="round"/>')
    if crown:
        s.append(f'<path d="M-56 {hy-48} L-60 {hy-120} L-30 {hy-92} L0 {hy-140} L30 {hy-92} L60 {hy-120} L56 {hy-48} Q0 {hy-66} -56 {hy-48}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<circle cx="0" cy="{hy-90}" r="10" fill="#C8202E" stroke="{O}" stroke-width="3"/>')
    s.append('</g>')
    return ''.join(s)


def lakshmi(t, **kw): return woman(t, LAK_SKIN, '#C8202E', '#E2A93B', crown=True, **kw)
def lakshmi_old(t, **kw): return woman(t, '#E6B88E', '#F4F1EA', '#C8A060', old=True, **kw)
def shriya(t, **kw): return woman(t, '#B07A50', '#3F6FA8', '#E8913A', **kw)
def saraswati(t, **kw): return woman(t, '#F2D3B0', '#FAFAF6', '#E2A93B', crown=True, **kw)
def maid(t, i=0, **kw): return woman(t, ['#D9A877', '#C98F62'][i % 2], ['#3E8E5A', '#8E4AA6'][i % 2], '#E2A93B', **kw)


def vetala(t, x, y, s, seed=0, sack=True):
    bob = 14 * math.sin(t * 5 + seed)
    g = f'<g transform="translate({x:.0f},{y+bob:.0f}) scale({s})">'
    g += f'<path d="M-60 0 Q-70 -160 0 -170 Q70 -160 60 0 L40 -20 L20 0 L0 -20 L-20 0 L-40 -20Z" fill="#7FD3B8" stroke="{O}" stroke-width="5" opacity=".92"/>'
    g += f'<ellipse cx="-20" cy="-110" rx="10" ry="14" fill="{O}"/><ellipse cx="20" cy="-110" rx="10" ry="14" fill="{O}"/><path d="M-14 -70 q14 10 28 0" fill="none" stroke="{O}" stroke-width="4"/>'
    if sack:
        g += f'<path d="M40 -120 Q110 -150 120 -90 Q130 -30 70 -30 Q30 -40 40 -120Z" fill="#C9A26A" stroke="{O}" stroke-width="4"/><path d="M60 -126 l10 -20 l10 20" fill="none" stroke="{O}" stroke-width="4"/>'
    return g + '</g>'
