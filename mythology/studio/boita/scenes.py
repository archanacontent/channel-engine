import sys, math, random
sys.path.insert(0, '/home/claude')
from common_v import *

S = Story('/home/claude/boita/timing.json')
SC, when = S.SC, S.when


def mini_boat(x, y, s, t, i, items=4):
    g = f'<g transform="translate({x:.0f},{y+6*math.sin(t*2+i):.0f}) scale({s:.2f}) rotate({4*math.sin(t*1.5+i):.1f})">'
    col = ['#E8E0C8', '#F2C230', '#E8302E', '#3EC1D3'][i % 4]
    g += f'<path d="M-90 0 L90 0 L60 40 L-60 40Z" fill="{col}" stroke="{O}" stroke-width="4"/>'
    g += f'<line x1="0" y1="0" x2="0" y2="-90" stroke="{O}" stroke-width="4"/><path d="M4 -86 L60 -20 L4 -20Z" fill="#FFF6E6" stroke="{O}" stroke-width="3"/>'
    if items > 0: g += diya(-45, 2, 0.55, t, i)
    if items > 1: g += f'<path d="M-18 -4 q10 -24 22 0z" fill="#4E9A3A" stroke="{O}" stroke-width="2"/>'
    if items > 2: g += f'<circle cx="28" cy="-6" r="7" fill="#B8862B" stroke="{O}" stroke-width="2"/>'
    if items > 3: g += ''.join(f'<ellipse cx="{44+j*6}" cy="-4" rx="3" ry="2" fill="#FFF"/>' for j in range(4))
    return g + '</g>'


def ship(x, y, s, t):
    rock = 3 * math.sin(t * 1.4)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f}) rotate({rock:.1f})">'
    g += f'<path d="M-300 0 Q-320 -40 -280 -50 L300 -50 Q340 -60 330 -20 L280 60 L-250 60Z" fill="#8A5A2E" stroke="{O}" stroke-width="6"/>'
    g += f'<path d="M-260 -10 L290 -10" stroke="#C98A3A" stroke-width="10"/>'
    g += f'<circle cx="270" cy="-20" r="16" fill="#FFF" stroke="{O}" stroke-width="4"/><circle cx="274" cy="-20" r="7" fill="{O}"/>'
    for mx, h in ((-80, 380), (120, 320)):
        g += f'<line x1="{mx}" y1="-50" x2="{mx}" y2="{-50-h}" stroke="{O}" stroke-width="8"/>'
        billow = 18 * math.sin(t * 2 + mx)
        g += f'<path d="M{mx} {-50-h+20} Q{mx+150+billow:.0f} {-50-h/2:.0f} {mx} -70 Z" fill="#F4EAD2" stroke="{O}" stroke-width="5"/>'
        g += f'<path d="M{mx} {-50-h} l50 14 l-50 14z" fill="#E8302E"/>'
    return g + '</g>'


def sea(t, y0=1250, gid='g_sea', cols=('#F2A86A', '#F7D0A0', '#FBEBD0')):
    s = [sky(*cols, gid), f'<rect x="0" y="{y0}" width="1080" height="{1920-y0}" fill="url(#river)"/>']
    for k in range(8):
        y = y0 + 30 + k * 70; off = (t * 50 + k * 90) % 200
        s.append(f'<path d="M{-200+off:.0f} {y} ' + ' '.join('q50 -14 100 0' for _ in range(14)) + '" fill="none" stroke="#DFF3FA" stroke-width="4" opacity=".6"/>')
    return ''.join(s)


def scene_hook(t):
    s = [sky('#2A1E5A', '#C9765A', '#F2C08A', 'g_hk'), f'<circle cx="540" cy="900" r="120" fill="#FFE8B0"/><circle cx="540" cy="900" r="340" fill="url(#sunglow)"/>']
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="url(#dawnriver)"/>')
    for i in range(9):
        x = (80 + i * 130 + t * 25 * (1 + i % 3)) % 1250 - 80
        s.append(mini_boat(x, 1260 + (i % 3) * 170, 0.8 + 0.2 * (i % 2), t, i))
    over = label('बोइत बंदाण', 300, clamp((t - 0.3) / 0.5), 110)
    if t > when('भूले हुए'):
        over += tag('भूला हुआ समुद्री इतिहास', 540, 440, popscale(t, when('भूले हुए')), 52)
    return S.frame('hook', t, ''.join(s), over)


ROUTES = [('श्रीलंका', 330, 1180), ('सुमात्रा', 620, 1150), ('जावा', 780, 1300), ('बाली', 930, 1330)]


def scene_sadhaba(t):
    a = SC['sadhaba']['start']
    tm = when('बाली', 'sadhaba')
    if t < tm - 0.3:
        s = [sea(t, 1300, 'g_sd')]
        p = (t - a) / (tm - a)
        s.append(ship(250 + 500 * p, 1360, 0.9, t))
        over = label('साधब', 300, clamp((t - a - 0.1) / 0.4), 110) + tag('बोइत', 540, 440, popscale(t, when('बोइत', 'sadhaba')), 64)
        return S.frame('sadhaba', t, ''.join(s), over)
    s = [sky('#5FA8D8', '#8FC6E8', '#CFE8F4', 'g_map')]
    s.append('<path d="M60 300 L420 280 L470 520 L380 800 L300 1000 L250 860 L180 620 L80 520Z" fill="#E8D6A8" stroke="#2B1B3A" stroke-width="5"/>')
    s.append('<ellipse cx="330" cy="1180" rx="50" ry="70" fill="#E8D6A8" stroke="#2B1B3A" stroke-width="4"/>')
    s.append('<path d="M540 1000 L700 1120 L680 1200 L520 1080Z" fill="#E8D6A8" stroke="#2B1B3A" stroke-width="4"/>')
    s.append('<path d="M700 1290 L880 1300 L870 1330 L700 1320Z" fill="#E8D6A8" stroke="#2B1B3A" stroke-width="4"/>')
    s.append('<ellipse cx="930" cy="1335" rx="30" ry="16" fill="#E8D6A8" stroke="#2B1B3A" stroke-width="4"/>')
    s.append(f'<circle cx="400" cy="560" r="16" fill="#E8302E" stroke="{O}" stroke-width="4"/>')
    over = tag('कलिंग', 400, 500, 1, 44)
    for i, (name, x, y) in enumerate(ROUTES):
        tt = when(name, 'sadhaba') if name != 'बाली' else tm
        k = clamp((t - tt + 0.2) / 0.8)
        if k <= 0: continue
        cx, cy = (400 + x) / 2 + 80, (560 + y) / 2
        s.append(f'<path d="M400 560 Q{cx:.0f} {cy:.0f} {400+(x-400)*k:.0f} {560+(y-560)*k:.0f}" fill="none" stroke="#C8362E" stroke-width="7" stroke-dasharray="16 12" stroke-linecap="round"/>')
        if k >= 1:
            over += tag(name, x, y - 70, popscale(t, tt + 0.6), 40)
    return S.frame('sadhaba', t, ''.join(s), over)


def scene_women(t):
    s = [sea(t, 1250, 'g_wm', ('#2A1E5A', '#C9765A', '#F2C08A'))]
    a, b = SC['women']['start'], SC['women']['end']
    p = (t - a) / (b - a)
    s.append(ship(700 + 300 * p, 1240, 0.35 - 0.1 * p, t))
    s.append('<path d="M0 1560 Q300 1520 540 1560 T1080 1540 V1920 H0Z" fill="#E8D6A8"/>')
    for i, x in enumerate((200, 480, 760)):
        s.append(put(x, 1880, 0.62, woman(t, ['#C98F62', '#E6B88E', '#D9A877'][i], ['#E8302E', '#F2C230', '#2E8B57'][i], '#E2A93B', pose='serve' if i == 1 else 'namaste', prop='plate' if i == 1 else None, look=4, seed=i)))
    over = tag('सुरक्षित वापसी', 540, 320, popscale(t, when('सुरक्षित वापसी')), 58)
    return S.frame('women', t, ''.join(s), over)


def scene_today(t):
    s = [sky('#5A2A3A', '#8A3E3A', '#D98A4A', 'g_td'), '<rect x="0" y="1200" width="1080" height="720" fill="#B8603A"/>']
    s.append(f'<circle cx="540" cy="1200" r="460" fill="url(#halo)" opacity=".7"/>')
    tb = when('केले के तने')
    k = popscale(t, tb)
    if k > 0:
        n = 0
        for w in ('दीया', 'पान', 'सुपारी', 'चावल'):
            if t > when(w, 'today'): n += 1
        s.append(f'<g transform="translate(540 1250) scale({2.4*k:.2f})">{mini_boat(0, 0, 1.0, t, 0, n)}</g>')
    over = label('बोइत बंदाण', 300, clamp((t - SC['today']['start']) / 0.4), 110)
    for i, w in enumerate(('केले के तने', 'कॉर्क', 'कागज़')):
        over += tag(w, 230 + i * 310, 470, popscale(t, when(w, 'today')) * (1 - clamp((t - when('दीया', 'today')) / 0.3)), 44)
    for i, w in enumerate(('दीया', 'पान', 'सुपारी', 'चावल')):
        over += tag(w, 180 + i * 240, 470, popscale(t, when(w, 'today')), 44)
    return S.frame('today', t, ''.join(s), over)


def scene_chant(t):
    s = [sky('#2A1E5A', '#C9765A', '#F2C08A', 'g_ch'), f'<circle cx="540" cy="820" r="110" fill="#FFE8B0"/><circle cx="540" cy="820" r="320" fill="url(#sunglow)"/>']
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="url(#dawnriver)"/>')
    for i in range(7):
        x = (100 + i * 160 + t * 30 * (1 + i % 3)) % 1250 - 80
        s.append(mini_boat(x, 1240 + (i % 3) * 120, 0.7, t, i))
    s.append('<path d="M0 1620 Q540 1580 1080 1620 V1920 H0Z" fill="#6A5A4A"/>')
    for i, x in enumerate((180, 400, 640, 880)):
        s.append(put(x, 1900, 0.5, woman(t, ['#C98F62', '#E6B88E', '#D9A877', '#B07A50'][i], ['#E8302E', '#F2C230', '#2E8B57', '#8E4AA6'][i], '#E2A93B', pose='give', mouth='open', seed=i)))
    over = label('आ का मा बै', 300, clamp((t - when('आ का मा बै')) / 0.4), 110)
    return S.frame('chant', t, ''.join(s), over)


def stall(x, y, col):
    return (f'<g transform="translate({x},{y})"><rect x="-90" y="-120" width="180" height="120" fill="#F4EAD2" stroke="{O}" stroke-width="4"/>'
            f'<path d="M-110 -120 L110 -120 L90 -170 L-90 -170Z" fill="{col}" stroke="{O}" stroke-width="4"/>'
            + ''.join(f'<circle cx="{-70+i*28}" cy="-125" r="6" fill="#FFD54A"/>' for i in range(6)) + '</g>')


def wheel(x, y, r, t):
    g = f'<g transform="translate({x},{y})"><line x1="-80" y1="{r+80}" x2="0" y2="0" stroke="{O}" stroke-width="10"/><line x1="80" y1="{r+80}" x2="0" y2="0" stroke="{O}" stroke-width="10"/>'
    g += f'<g transform="rotate({t*20%360:.1f})"><circle r="{r}" fill="none" stroke="#E2A93B" stroke-width="10"/>'
    for i in range(10):
        a = i / 10 * 6.283
        g += f'<line x1="0" y1="0" x2="{r*math.cos(a):.0f}" y2="{r*math.sin(a):.0f}" stroke="#E2A93B" stroke-width="5"/><circle cx="{r*math.cos(a):.0f}" cy="{r*math.sin(a):.0f}" r="16" fill="{["#E8302E","#3EC1D3","#F2C230"][i%3]}" stroke="{O}" stroke-width="3"/>'
    return g + '</g><circle r="16" fill="#FFF"/></g>'


def scene_bali(t):
    td = when('24 नवंबर')
    s = [sky('#140D33', '#3D2370', '#6B3A8C', 'g_bj'), stars(t, 4, 80, 900)]
    s.append('<rect x="0" y="1200" width="1080" height="200" fill="url(#river)"/>')
    s.append('<rect x="0" y="1400" width="1080" height="520" fill="#4A3A2A"/>')
    s.append(wheel(820, 950, 230, t))
    for i, x in enumerate((140, 360, 580)):
        s.append(stall(x, 1560, ['#E8302E', '#2E8B57', '#3E6FB5'][i]))
    r = random.Random(2)
    for i in range(18):
        x = r.uniform(40, 1040); y = r.uniform(1620, 1880)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{["#C98F62","#E6B88E","#B07A50"][i%3]}"/><rect x="{x-14:.0f}" y="{y+14:.0f}" width="28" height="40" rx="10" fill="{["#E8302E","#F2C230","#2E8B57","#3E6FB5"][i%4]}"/>')
    for i in range(14):
        ph = (t * 0.5 + i / 14) % 1
        s.append(f'<circle cx="{(i*79)%1080}" cy="{700-ph*500:.0f}" r="5" fill="#FFD54A" opacity="{1-ph:.2f}"/>')
    over = label('बाली जात्रा', 300, clamp((t - when('बाली जात्रा')) / 0.4), 110) + tag('कटक · महानदी', 540, 440, popscale(t, when('कटक')), 52)
    if t > td - 0.3:
        over = label('बाली जात्रा 2026', 300, 1, 96) + tag('24 नवंबर से 1 दिसंबर', 540, 440, popscale(t, td), 60)
    return S.frame('bali', t, ''.join(s), over)


def scene_end(t):
    s = [sky('#2A1E5A', '#C9765A', '#F2C08A', 'g_en'), f'<circle cx="540" cy="900" r="130" fill="#FFE8B0"/><circle cx="540" cy="900" r="360" fill="url(#sunglow)"/>']
    s.append('<rect x="0" y="1150" width="1080" height="770" fill="url(#dawnriver)"/>')
    for i in range(10):
        x = (60 + i * 120 + t * 25 * (1 + i % 3)) % 1250 - 80
        s.append(mini_boat(x, 1260 + (i % 3) * 170, 0.85, t, i))
    over = label('बोइत बंदाण', 280, 1, 110) + label('कार्तिक पूर्णिमा की शुभकामनाएँ', 400, clamp((t - SC['end']['start'] - 0.2) / 0.4), 64, '#FFFFFF')
    return S.frame('end', t, ''.join(s), over)


SCENES = {'hook': scene_hook, 'sadhaba': scene_sadhaba, 'women': scene_women, 'today': scene_today, 'chant': scene_chant, 'bali': scene_bali, 'end': scene_end}
TM = S.TM
