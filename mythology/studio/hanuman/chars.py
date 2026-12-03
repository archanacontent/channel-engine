import sys, math
sys.path.insert(0, '/home/claude/tripura')
from draw import *

RAMA = '#6F9BD8'
LAKSH = '#F0C49A'
BARK = '#9C6A3C'


def _legs(t, skin, walk=0.0, w=34, top=-190):
    a = math.sin(t * 6) * 0.35 * walk
    lx1, lx2 = -26 + 70 * math.sin(a), 26 - 70 * math.sin(a)
    s = ln(-24, top, lx1 - 6, -12, w, skin) + ln(24, top, lx2 + 6, -12, w, skin)
    s += f'<ellipse cx="{lx1-16:.0f}" cy="-2" rx="32" ry="14" fill="{skin}" stroke="{O}" stroke-width="5"/><ellipse cx="{lx2+16:.0f}" cy="-2" rx="32" ry="14" fill="{skin}" stroke="{O}" stroke-width="5"/>'
    return s


def _human_head(t, skin, hy=-700, hair='jata', tilak=True, look=0, eyes='open', seed=0, mouth='smile'):
    sadm = mouth == 'sad'
    s = []
    s.append(f'<ellipse cx="-62" cy="{hy+8}" rx="13" ry="19" fill="{skin}" stroke="{O}" stroke-width="5"/><ellipse cx="62" cy="{hy+8}" rx="13" ry="19" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="-62" cy="{hy+30}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/><circle cx="62" cy="{hy+30}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
    s.append(f'<ellipse cx="0" cy="{hy}" rx="62" ry="72" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if hair == 'jata':
        s.append(f'<path d="M-64 {hy-4} Q-68 {hy-78} 0 {hy-78} Q68 {hy-78} 64 {hy-4} Q48 {hy-48} 0 {hy-50} Q-48 {hy-48} -64 {hy-4}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<path d="M-40 {hy-66} Q-52 {hy-130} -16 {hy-168} Q0 {hy-186} 16 {hy-168} Q52 {hy-130} 40 {hy-66}Z" fill="#2E211B" stroke="{O}" stroke-width="5"/>')
        s.append(f'<rect x="-44" y="{hy-84}" width="88" height="13" rx="6" fill="#7A5232" stroke="{O}" stroke-width="4"/>')
        for k in (-14, 6): s.append(f'<path d="M{k} {hy-80} Q{k-6} {hy-125} {k} {hy-160}" fill="none" stroke="#4A372C" stroke-width="5"/>')
    elif hair == 'shaved':
        s.append(f'<path d="M-58 {hy-24} Q-50 {hy-74} 0 {hy-74} Q50 {hy-74} 58 {hy-24}" fill="none" stroke="#000" stroke-opacity=".08" stroke-width="10"/>')
        s.append(f'<path d="M4 {hy-70} q16 -26 4 -46 q20 18 4 48z" fill="#2E211B" stroke="{O}" stroke-width="3"/>')
    if tilak:
        s.append(f'<path d="M-12 {hy-58} L-4 {hy-26} L4 {hy-26} L12 {hy-58}" fill="none" stroke="#F4F1EA" stroke-width="5" stroke-linecap="round"/><line x1="0" y1="{hy-56}" x2="0" y2="{hy-30}" stroke="#D0353A" stroke-width="5" stroke-linecap="round"/>')
    elif hair == 'shaved':
        for k in (-10, 0, 10): s.append(f'<line x1="-26" y1="{hy-40+k*0.8:.0f}" x2="26" y2="{hy-40+k*0.8:.0f}" stroke="#F4F1EA" stroke-width="3.5" stroke-linecap="round"/>')
    blink = ((t + seed * 1.7) % 4.3) < 0.13
    for ex in (-23, 23):
        if eyes == 'closed' or blink:
            s.append(f'<path d="M{ex-11} {hy+2} q11 8 22 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            s.append(f'<ellipse cx="{ex}" cy="{hy+2}" rx="10.5" ry="9" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy+1}" r="5.3" fill="{O}"/>')
        s.append(f'<path d="M{ex-12} {hy-14} q12 -7 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path d="M-2 {hy+12} q-6 14 4 18" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="4" stroke-linecap="round"/>')
    if mouth == 'open':
        s.append(f'<ellipse cx="0" cy="{hy+44}" rx="{10+4*abs(math.sin(t*14)):.1f}" ry="{6+5*abs(math.sin(t*14)):.1f}" fill="#7A2A2A" stroke="{O}" stroke-width="3"/>')
    elif mouth == 'wow':
        s.append(f'<ellipse cx="0" cy="{hy+44}" rx="9" ry="11" fill="#7A2A2A" stroke="{O}" stroke-width="3"/>')
    elif sadm:
        s.append(f'<path d="M-14 {hy+46} q14 -9 28 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M-15 {hy+40} q15 8 30 -2" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    return ''.join(s)


def prince(t, skin, pose='stand', walk=0.0, look=0, seed=0, mouth='smile', bow=True):
    """Rama / Lakshmana in exile: bark cloth, matted hair, bow. feet at 0,0; ~ 880 tall"""
    s = []
    bob = -abs(math.sin(t * 6)) * 10 * walk
    s.append(f'<g transform="translate(0 {bob:.1f})">')
    if bow:  # quiver behind
        s.append(f'<g transform="rotate(-18 -40 -560)"><rect x="-70" y="-640" width="44" height="190" rx="10" fill="#7A4A26" stroke="{O}" stroke-width="5"/>'
                 + ''.join(f'<path d="M{x} -640 l-8 -36 l8 8 l8 -8z" fill="#E9E2D0" stroke="{O}" stroke-width="3"/>' for x in (-60, -48, -36)) + '</g>')
    s.append(_legs(t, skin, walk))
    s.append(f'<path d="M-76 -410 L76 -410 L88 -205 Q44 -186 0 -222 Q-44 -186 -88 -205Z" fill="{BARK}" stroke="{O}" stroke-width="5"/>')
    for x in (-50, -20, 15, 48): s.append(f'<path d="M{x} -400 q-6 90 2 180" fill="none" stroke="#6E4625" stroke-width="5"/>')
    s.append(f'<path d="M-78 -595 Q-86 -480 -70 -402 L70 -402 Q86 -480 78 -595 Q0 -620 -78 -595Z" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M28 -585 Q74 -490 64 -406 L70 -402 Q86 -480 78 -595Z" fill="#000" opacity=".1"/>')
    s.append(f'<path d="M-70 -592 L70 -440 L76 -470 L-50 -600Z" fill="#B0814D" stroke="{O}" stroke-width="4"/>')
    s.append(f'<rect x="-80" y="-424" width="160" height="22" rx="8" fill="#6E4625" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-46 -590 Q0 -545 46 -590" fill="none" stroke="#7A3E22" stroke-width="7" stroke-dasharray="3 9" stroke-linecap="round"/>')
    s.append(f'<rect x="-20" y="-640" width="40" height="52" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    sw = math.sin(t * 6) * 30 * walk
    if pose == 'talk':
        g = 10 * math.sin(t * 5)
        armL = [(-76, -575), (-104, -480), (-96, -400)]; armR = [(76, -575), (150, -520), (190 + g, -600)]
        hands = [(-96, -398), (196 + g, -612)]
    elif pose == 'namaste':
        armL = [(-76, -575), (-104, -480), (-14, -500)]; armR = [(76, -575), (104, -480), (14, -500)]
        hands = [(-10, -505), (10, -505)]
    else:
        armL = [(-76, -575), (-100 - sw * 0.3, -480), (-92 - sw, -400)]; armR = [(76, -575), (100, -480), (104, -404)]
        hands = [(-92 - sw, -398), (104, -400)]
    for a in (armL, armR): s.append(poly(a, 30, skin))
    if bow and pose != 'talk' and pose != 'namaste':
        bx = 104
        s.append(f'<line x1="{bx+10}" y1="-760" x2="{bx+10}" y2="-60" stroke="#F3E7C9" stroke-width="3"/>')
        bp = f'M{bx+10} -760 Q{bx+120} -410 {bx+10} -60'
        s.append(f'<path d="{bp}" fill="none" stroke="{O}" stroke-width="20" stroke-linecap="round"/><path d="{bp}" fill="none" stroke="#C98A3A" stroke-width="11" stroke-linecap="round"/>')
    for hx, hy in hands: s.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="20" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    for x in (-88, 88): s.append(f'<rect x="{x-17}" y="-530" width="34" height="11" rx="5" fill="#7A5232" stroke="{O}" stroke-width="3"/>')
    s.append(_human_head(t, skin, look=look, seed=seed, mouth=mouth))
    s.append('</g>')
    return ''.join(s)


def ascetic(t, pose='namaste', bowing=0.0, look=0, glow=0.0, silhouette=False):
    skin = '#D9A877'; robe = '#E8802E'; robe2 = '#C9631E'
    s = []
    if glow > 0:
        s.append(f'<ellipse cx="0" cy="-420" rx="{260*glow+60:.0f}" ry="{480*glow+80:.0f}" fill="url(#halo)" opacity="{glow:.2f}"/>')
    s.append(f'<g transform="rotate({-14*bowing:.1f} 0 -300)">')
    # staff
    s.append(ln(140, -820, 140, -10, 12, '#8A5A2E'))
    s.append(f'<ellipse cx="0" cy="-4" rx="70" ry="14" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-82 -590 Q-100 -300 -96 -20 L96 -20 Q100 -300 82 -590 Q0 -615 -82 -590Z" fill="{robe}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-82 -590 L60 -380 L96 -20 L60 -20 L30 -380 L-70 -560Z" fill="{robe2}" opacity=".55"/>')
    for x in (-50, -10, 40): s.append(f'<path d="M{x} -300 q-4 140 0 270" fill="none" stroke="{robe2}" stroke-width="5"/>')
    s.append(f'<path d="M-50 -588 Q0 -540 50 -588" fill="none" stroke="#7A3E22" stroke-width="7" stroke-dasharray="3 9" stroke-linecap="round"/>')
    s.append(f'<rect x="-20" y="-640" width="40" height="52" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if pose == 'namaste':
        arms = [[(-80, -570), (-106, -470), (-14, -495)], [(80, -570), (106, -470), (14, -495)]]
        hands = [(-10, -500), (10, -500)]
    else:
        arms = [[(-80, -570), (-104, -470), (-90, -390)], [(80, -570), (126, -480), (140, -470)]]
        hands = [(-90, -388), (140, -470)]
    for a in arms: s.append(poly(a, 30, robe))
    for hx, hy in hands: s.append(f'<circle cx="{hx}" cy="{hy}" r="19" fill="{skin}" stroke="{O}" stroke-width="5"/>')
    if pose != 'namaste':
        s.append(f'<path d="M-118 -390 Q-120 -330 -90 -320 Q-60 -330 -62 -390Z" fill="#8E5A30" stroke="{O}" stroke-width="4"/>')
    s.append(_human_head(t, skin, hy=-700, hair='shaved', tilak=False, look=look, eyes='open'))
    s.append('</g>')
    out = ''.join(s)
    if silhouette:
        out = f'<g filter="url(#sil)">{out}</g>'
    return out


def monkey(t, fur, face, dhoti, pose='stand', crown=False, look=0, seed=0, mouth='smile', tailsway=1.0, shake=0.0):
    s = []
    sx = shake * 6 * math.sin(t * 40)
    s.append(f'<g transform="translate({sx:.1f} 0)">')
    sw = 20 * math.sin(t * 2 + seed) * tailsway
    tp = f'M60 -260 Q220 -240 210 -420 Q200 -560 {280+sw:.0f} -620 Q{320+sw:.0f} -650 {300+sw:.0f} -690'
    s.append(f'<path d="{tp}" fill="none" stroke="{O}" stroke-width="30" stroke-linecap="round"/><path d="{tp}" fill="none" stroke="{fur}" stroke-width="20" stroke-linecap="round"/>')
    s.append(_legs(t, fur, 0, 40, -200))
    s.append(f'<path d="M-82 -400 L82 -400 L92 -220 Q46 -196 0 -232 Q-46 -196 -92 -220Z" fill="{dhoti}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M-86 -600 Q-98 -480 -78 -396 L78 -396 Q98 -480 86 -600 Q0 -628 -86 -600Z" fill="{fur}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<ellipse cx="0" cy="-480" rx="50" ry="78" fill="{face}" opacity=".85"/>')
    s.append(f'<rect x="-86" y="-414" width="172" height="22" rx="8" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append(f'<rect x="-24" y="-648" width="48" height="56" fill="{fur}" stroke="{O}" stroke-width="5"/>')
    if pose == 'scared':
        arms = [[(-84, -575), (-130, -620), (-70, -700)], [(84, -575), (130, -620), (70, -700)]]
        hands = [(-70, -702), (70, -702)]
    elif pose == 'point':
        arms = [[(-84, -575), (-110, -480), (-100, -400)], [(84, -575), (190, -520), (290, -470)]]
        hands = [(-100, -398), (296, -468)]
    elif pose == 'namaste':
        arms = [[(-84, -575), (-112, -480), (-14, -500)], [(84, -575), (112, -480), (14, -500)]]
        hands = [(-10, -505), (10, -505)]
    elif pose == 'carry':
        arms = [[(-84, -575), (-170, -600), (-180, -700)], [(84, -575), (170, -600), (180, -700)]]
        hands = [(-180, -706), (180, -706)]
    else:
        arms = [[(-84, -575), (-112, -480), (-102, -400)], [(84, -575), (112, -480), (102, -400)]]
        hands = [(-102, -398), (102, -398)]
    for a in arms: s.append(poly(a, 34, fur))
    for hx, hy in hands: s.append(f'<circle cx="{hx}" cy="{hy}" r="22" fill="{face}" stroke="{O}" stroke-width="5"/>')
    for a in arms: s.append(f'<rect x="{a[0][0]*1.15-18:.0f}" y="-540" width="36" height="12" rx="5" fill="#E2A93B" stroke="{O}" stroke-width="3"/>')
    hy = -712
    for ex in (-70, 70): s.append(f'<circle cx="{ex}" cy="{hy+4}" r="24" fill="{fur}" stroke="{O}" stroke-width="5"/><circle cx="{ex}" cy="{hy+4}" r="12" fill="{face}"/>')
    s.append(f'<circle cx="0" cy="{hy}" r="72" fill="{fur}" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M0 {hy-30} Q-26 {hy-62} -48 {hy-36} Q-62 {hy+10} -40 {hy+40} Q0 {hy+66} 40 {hy+40} Q62 {hy+10} 48 {hy-36} Q26 {hy-62} 0 {hy-30}Z" fill="{face}"/>')
    s.append(f'<ellipse cx="0" cy="{hy+36}" rx="40" ry="28" fill="{face}" stroke="{O}" stroke-width="4"/>')
    s.append(f'<ellipse cx="-8" cy="{hy+22}" rx="4" ry="3" fill="{O}"/><ellipse cx="8" cy="{hy+22}" rx="4" ry="3" fill="{O}"/>')
    blink = ((t + seed * 1.1) % 3.7) < 0.13
    for ex in (-22, 22):
        if blink:
            s.append(f'<path d="M{ex-10} {hy-6} q10 8 20 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            r = 11 if mouth == 'wow' or pose == 'scared' else 9.5
            s.append(f'<ellipse cx="{ex}" cy="{hy-6}" rx="{r}" ry="{r}" fill="#FFF" stroke="{O}" stroke-width="3"/><circle cx="{ex+look}" cy="{hy-6}" r="5" fill="{O}"/>')
        tilt = -4 if pose == 'scared' else 0
        s.append(f'<path d="M{ex-12} {hy-24+tilt} q12 -6 24 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    if mouth == 'wow' or pose == 'scared':
        s.append(f'<ellipse cx="0" cy="{hy+44}" rx="9" ry="8" fill="#7A2A2A"/>')
    elif mouth == 'open':
        s.append(f'<ellipse cx="0" cy="{hy+44}" rx="11" ry="{4+5*abs(math.sin(t*14)):.1f}" fill="#7A2A2A"/>')
    else:
        s.append(f'<path d="M-16 {hy+42} q16 10 32 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
    if crown:
        s.append(f'<path d="M-50 {hy-56} L-54 {hy-110} L-26 {hy-84} L0 {hy-124} L26 {hy-84} L54 {hy-110} L50 {hy-56} Q0 {hy-72} -50 {hy-56}Z" fill="#E2A93B" stroke="{O}" stroke-width="5"/>')
    s.append('</g>')
    return ''.join(s)


HAN = ('#D9772B', '#F3C58F', '#E9B23A')
SUG = ('#9C7048', '#EBCB9F', '#6E9A4A')


def hanuman(t, **kw): return monkey(t, *HAN, **kw)
def sugriva(t, **kw): return monkey(t, *SUG, crown=True, **kw)
