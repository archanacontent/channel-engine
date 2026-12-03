import os; os.environ['VFONT']='Hind'
from scenes import *
t=3.0
s=[sky('#0E0B26','#2A1E5A','#6A3A7A','g_cv'), stars(t,6,90,1200)]
s.append(f'<circle cx="540" cy="1150" r="560" fill="url(#halo)"/>')
s.append(linga(790,1760,0.95,t,glow=0.8))
s.append(put(330,1820,0.92,deity(t,'vis',pose='reach')))
s.append(lotus(500,1120,1.3,0.95))
s.append(f'<circle cx="500" cy="1110" r="130" fill="url(#halo)"/>')
T=lambda y,size,txt,col,sw: f'<text x="540" y="{y}" text-anchor="middle" font-family="Hind" font-weight="700" font-size="{size}" fill="{col}" stroke="#1A1030" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke">{txt}</text>'
txt=('<rect x="60" y="150" width="960" height="130" rx="40" fill="#FFD54A" stroke="#1A1030" stroke-width="6"/>'
     '<text x="540" y="240" text-anchor="middle" font-family="Hind" font-weight="700" font-size="70" fill="#2B1055">वैकुंठ चतुर्दशी की शुभकामनाएँ</text>'
     + T(470,124,'विष्णु ने अपनी','#FFFFFF',16) + T(620,150,'आँख क्यों दी?','#FFD54A',18))
badge=('<g transform="translate(540 790)"><rect x="-200" y="-82" width="400" height="152" rx="38" fill="#FF8A8A" stroke="#2B1B3A" stroke-width="6"/>'
       '<text y="42" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="120" fill="#2B1055">999</text></g>'
       + T(960,70,'1000वाँ कमल कहाँ गया?','#FFE7B0',10))
open('cover.svg','w').write(svg(XDEFS+''.join(s)+txt+badge))
