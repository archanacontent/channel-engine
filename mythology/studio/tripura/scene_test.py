import math, random
W,H=1080,1920
random.seed(7)
O='#2B1B3A'  # outline
def ln(x1,y1,x2,y2,w,c): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{O}" stroke-width="{w+8}" stroke-linecap="round"/><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#140D33"/><stop offset=".55" stop-color="#3D2370"/><stop offset="1" stop-color="#6B3A8C"/></linearGradient>
<radialGradient id="moonglow"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".55"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient>
<radialGradient id="aglow"><stop offset="0" stop-color="#FFE9A0" stop-opacity=".9"/><stop offset="1" stop-color="#FFB84D" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FFE38A" stop-opacity=".0"/><stop offset=".3" stop-color="#FFE38A" stop-opacity=".35"/><stop offset="1" stop-color="#FFE38A" stop-opacity="0"/></linearGradient>
<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter>
</defs>''',
f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
for _ in range(140):
    x,y=random.uniform(0,W),random.uniform(0,1300); r=random.choice([1.5,2,2.5,3.5])
    s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#FFFFFF" opacity="{random.uniform(.35,.95):.2f}"/>')
s.append('<circle cx="170" cy="250" r="190" fill="url(#moonglow)"/><circle cx="170" cy="250" r="72" fill="#FFF4D2"/><circle cx="150" cy="232" r="12" fill="#EFE2BC"/><circle cx="196" cy="276" r="8" fill="#EFE2BC"/>')
# distant hills
s.append(f'<path d="M0 1560 Q200 1440 420 1520 T820 1480 T1080 1500 V1920 H0Z" fill="#3A2266"/>')
s.append(f'<path d="M0 1650 Q260 1600 520 1660 T1080 1630 V1920 H0Z" fill="#24163F"/>')
# arrow line geometry
hx,hy=560,960; d=(0.428,-0.904); p=(0.904,0.428)
def along(t): return hx+d[0]*t, hy+d[1]*t
# beam toward cities
bx,by=along(950); ax0,ay0=along(90)
ang=math.degrees(math.atan2(d[1],d[0]))+90
s.append(f'<g transform="translate({ax0},{ay0}) rotate({ang})"><path d="M-14 0 L14 0 L40 -900 L-40 -900Z" fill="url(#beam)"/></g>')
def city(cx,cy,sc,main,light,dark):
    g=[f'<g transform="translate({cx},{cy}) scale({sc})">']
    g.append(f'<ellipse cx="0" cy="0" rx="120" ry="60" fill="{main}" opacity=".18" filter="url(#blur)"/>')
    g.append(f'<path d="M-110 10 L110 10 L60 70 L20 120 L0 150 L-25 110 L-70 60Z" fill="#4A3560" stroke="{O}" stroke-width="5"/>')
    g.append(f'<path d="M-110 10 L110 10 L95 26 L-95 26Z" fill="#6B5285"/>')
    for bx_,bw,bh in [(-85,40,55),(-40,46,90),(10,50,120),(62,38,65)]:
        g.append(f'<rect x="{bx_}" y="{10-bh}" width="{bw}" height="{bh}" fill="{main}" stroke="{O}" stroke-width="5"/>')
        g.append(f'<rect x="{bx_+bw-12}" y="{10-bh}" width="12" height="{bh}" fill="{dark}" opacity=".6"/>')
        g.append(f'<path d="M{bx_-2} {10-bh} Q{bx_+bw/2} {10-bh-bw*0.9} {bx_+bw+2} {10-bh}Z" fill="{light}" stroke="{O}" stroke-width="5"/>')
        g.append(f'<line x1="{bx_+bw/2}" y1="{10-bh-bw*0.45}" x2="{bx_+bw/2}" y2="{10-bh-bw*0.45-28}" stroke="{O}" stroke-width="4"/><circle cx="{bx_+bw/2}" cy="{10-bh-bw*0.45-30}" r="5" fill="#FFD54A"/>')
        for wy in range(int(10-bh+18), 0, 26):
            g.append(f'<rect x="{bx_+bw/2-6}" y="{wy}" width="12" height="14" rx="6" fill="#FFE9A0"/>')
    g.append('</g>'); return ''.join(g)
for t,sc,cols in [(880,0.62,('#F2C14E','#FFE08A','#B8862B')),(660,0.8,('#C9D3E0','#EEF2F7','#8E99A8')),(420,1.0,('#7C808C','#A3A7B2','#4B4F5A'))]:
    cx,cy=along(t); s.append(city(cx,cy,sc,*cols))
# --- Shiva ---
SK='#8DB6E3'; SKD='#6E97C6'
X=270
# legs
s.append(ln(X-30,1470,X-38,1650,40,SK)+ln(X+30,1470,X+40,1650,40,SK))
s.append(f'<ellipse cx="{X-48}" cy="1662" rx="38" ry="16" fill="{SK}" stroke="{O}" stroke-width="5"/><ellipse cx="{X+52}" cy="1662" rx="38" ry="16" fill="{SK}" stroke="{O}" stroke-width="5"/>')
# tiger skin
s.append(f'<path d="M{X-78} 1280 L{X+78} 1280 L{X+92} 1490 L{X+40} 1470 L{X} 1500 L{X-40} 1470 L{X-92} 1490Z" fill="#E8913A" stroke="{O}" stroke-width="5"/>')
for i,(a,b) in enumerate([(-60,1320),(-20,1360),(30,1330),(60,1400),(-55,1420),(10,1440)]):
    s.append(f'<path d="M{X+a} {b} q10 6 20 0 q10 -6 18 2" fill="none" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
s.append(f'<rect x="{X-82}" y="1270" width="164" height="22" rx="8" fill="#5A3A2A" stroke="{O}" stroke-width="5"/>')
# torso
s.append(f'<path d="M{X-72} 1085 Q{X-80} 1200 {X-66} 1282 L{X+66} 1282 Q{X+80} 1200 {X+72} 1085 Q{X} 1060 {X-72} 1085Z" fill="{SK}" stroke="{O}" stroke-width="5"/>')
s.append(f'<path d="M{X+30} 1095 Q{X+70} 1190 {X+60} 1278 L{X+66} 1282 Q{X+80} 1200 {X+72} 1085Z" fill="{SKD}" opacity=".5"/>')
# rudraksha
for i in range(15):
    a=math.radians(180*i/14); s.append(f'<circle cx="{X-58*math.cos(a):.0f}" cy="{1105+75*math.sin(a):.0f}" r="7" fill="#7A3E22" stroke="{O}" stroke-width="2"/>')
# neck
s.append(f'<rect x="{X-20}" y="1035" width="40" height="55" fill="{SK}" stroke="{O}" stroke-width="5"/>')
# snake around neck
s.append(f'<path d="M{X-60} 1088 Q{X} 1125 {X+60} 1088" fill="none" stroke="{O}" stroke-width="24" stroke-linecap="round"/><path d="M{X-60} 1088 Q{X} 1125 {X+60} 1088" fill="none" stroke="#4E9C62" stroke-width="16" stroke-linecap="round"/>')
s.append(f'<path d="M{X+60} 1088 Q{X+92} 1060 {X+86} 1020" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M{X+60} 1088 Q{X+92} 1060 {X+86} 1020" fill="none" stroke="#4E9C62" stroke-width="14" stroke-linecap="round"/>')
s.append(f'<ellipse cx="{X+88}" cy="1010" rx="22" ry="16" fill="#4E9C62" stroke="{O}" stroke-width="5"/><circle cx="{X+94}" cy="1005" r="3.5" fill="{O}"/>')
# arms: bow arm (viewer right) and draw arm (viewer left)
dhx,dhy=hx-d[0]*150,hy-d[1]*150
s.append(ln(X-62,1100,X+20,1150,30,SK)+ln(X+20,1150,dhx,dhy,28,SK))
s.append(ln(X+62,1100,hx,hy,30,SK))
for (ax,ay) in [(X+110,1050)]: pass
s.append(f'<circle cx="{dhx:.0f}" cy="{dhy:.0f}" r="20" fill="{SK}" stroke="{O}" stroke-width="5"/>')
# bow
L=185
t1=(hx+p[0]*L-d[0]*55, hy+p[1]*L-d[1]*55); t2=(hx-p[0]*L-d[0]*55, hy-p[1]*L-d[1]*55)
c=(2*hx-(t1[0]+t2[0])/2, 2*hy-(t1[1]+t2[1])/2)
s.append(f'<line x1="{t1[0]:.0f}" y1="{t1[1]:.0f}" x2="{dhx:.0f}" y2="{dhy:.0f}" stroke="#F3E7C9" stroke-width="3"/><line x1="{t2[0]:.0f}" y1="{t2[1]:.0f}" x2="{dhx:.0f}" y2="{dhy:.0f}" stroke="#F3E7C9" stroke-width="3"/>')
s.append(f'<path d="M{t1[0]:.0f} {t1[1]:.0f} Q{c[0]:.0f} {c[1]:.0f} {t2[0]:.0f} {t2[1]:.0f}" fill="none" stroke="{O}" stroke-width="22" stroke-linecap="round"/><path d="M{t1[0]:.0f} {t1[1]:.0f} Q{c[0]:.0f} {c[1]:.0f} {t2[0]:.0f} {t2[1]:.0f}" fill="none" stroke="#E2A93B" stroke-width="13" stroke-linecap="round"/>')
# arrow
tipx,tipy=along(110)
s.append(f'<circle cx="{tipx:.0f}" cy="{tipy:.0f}" r="70" fill="url(#aglow)"/>')
s.append(f'<line x1="{dhx:.0f}" y1="{dhy:.0f}" x2="{tipx:.0f}" y2="{tipy:.0f}" stroke="{O}" stroke-width="12" stroke-linecap="round"/><line x1="{dhx:.0f}" y1="{dhy:.0f}" x2="{tipx:.0f}" y2="{tipy:.0f}" stroke="#FFF1B8" stroke-width="6" stroke-linecap="round"/>')
ah=f'{tipx+d[0]*34:.0f},{tipy+d[1]*34:.0f} {tipx+p[0]*14:.0f},{tipy+p[1]*14:.0f} {tipx-p[0]*14:.0f},{tipy-p[1]*14:.0f}'
s.append(f'<polygon points="{ah}" fill="#FFD54A" stroke="{O}" stroke-width="4"/>')
s.append(f'<circle cx="{hx}" cy="{hy}" r="21" fill="{SK}" stroke="{O}" stroke-width="5"/>')
# armbands
s.append(f'<circle cx="{X+105}" cy="{1060}" r="0" />')
# head
HY=975
s.append(f'<ellipse cx="{X-66}" cy="{HY+8}" rx="14" ry="20" fill="{SK}" stroke="{O}" stroke-width="5"/><ellipse cx="{X+66}" cy="{HY+8}" rx="14" ry="20" fill="{SK}" stroke="{O}" stroke-width="5"/>')
s.append(f'<circle cx="{X-66}" cy="{HY+32}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/><circle cx="{X+66}" cy="{HY+32}" r="7" fill="#FFD54A" stroke="{O}" stroke-width="3"/>')
s.append(f'<ellipse cx="{X}" cy="{HY}" rx="64" ry="74" fill="{SK}" stroke="{O}" stroke-width="5"/>')
# hair: matted locks + tall bun
s.append(f'<path d="M{X-66} {HY-6} Q{X-70} {HY-80} {X} {HY-80} Q{X+70} {HY-80} {X+66} {HY-6} Q{X+50} {HY-50} {X} {HY-52} Q{X-50} {HY-50} {X-66} {HY-6}Z" fill="#3B2A22" stroke="{O}" stroke-width="5"/>')
s.append(f'<path d="M{X-46} {HY-70} Q{X-60} {HY-150} {X-20} {HY-200} Q{X} {HY-225} {X+20} {HY-200} Q{X+60} {HY-150} {X+46} {HY-70}Z" fill="#3B2A22" stroke="{O}" stroke-width="5"/>')
for k in (-22,0,22): s.append(f'<path d="M{X+k} {HY-75} Q{X+k-8} {HY-140} {X+k} {HY-195}" fill="none" stroke="#5A4234" stroke-width="5"/>')
s.append(f'<path d="M{X-32} {HY-200} q14 -40 54 -30 q-34 0 -40 34z" fill="#FFF4D2" stroke="{O}" stroke-width="3"/>')
s.append(f'<rect x="{X-50}" y="{HY-90}" width="100" height="14" rx="7" fill="#E2A93B" stroke="{O}" stroke-width="4"/>')
# face
for k in (-14,-4,6): s.append(f'<line x1="{X-30}" y1="{HY-38+k*0.9:.0f}" x2="{X+30}" y2="{HY-38+k*0.9:.0f}" stroke="#F4F1EA" stroke-width="3.5" stroke-linecap="round"/>')
s.append(f'<ellipse cx="{X}" cy="{HY-37}" rx="4" ry="9" fill="#D0353A"/>')
for ex in (-24,24):
    s.append(f'<ellipse cx="{X+ex}" cy="{HY+2}" rx="11" ry="9" fill="#FFFFFF" stroke="{O}" stroke-width="3"/><circle cx="{X+ex+4}" cy="{HY+1}" r="5.5" fill="{O}"/>')
    s.append(f'<path d="M{X+ex-13} {HY-14} q13 -7 26 0" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
s.append(f'<path d="M{X-2} {HY+12} q-6 14 4 18" fill="none" stroke="{SKD}" stroke-width="4" stroke-linecap="round"/>')
s.append(f'<path d="M{X-16} {HY+42} q16 8 30 -2" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
# sparkles
def spark(x,y,r,o): return f'<path d="M{x} {y-r} Q{x} {y} {x+r} {y} Q{x} {y} {x} {y+r} Q{x} {y} {x-r} {y} Q{x} {y} {x} {y-r}Z" fill="#FFF4C2" opacity="{o}"/>'
for _ in range(22): s.append(spark(*random.choice([(random.uniform(470,1040),random.uniform(80,1500)),(random.uniform(40,1040),random.uniform(80,700))]),random.choice([8,12,16]),round(random.uniform(.4,.9),2)))
# caption
def cap(parts,y):
    out=f'<text xml:space="preserve" x="540" y="{y}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="54" stroke="#1A1030" stroke-width="10" stroke-linejoin="round" paint-order="stroke">'
    for t,c in parts: out+=f'<tspan fill="{c}">'+t+'</tspan>'
    return out+'</text>'
s.append(cap([('One arrow. ','#FFFFFF'),('Three cities.','#FFD54A'),(' Gone.','#FFFFFF')],1360))
s.append('</svg>')
open('scene_test.svg','w').write('\n'.join(s))
