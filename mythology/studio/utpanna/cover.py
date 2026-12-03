from scenes import *
w=[sky(*NIGHT,'g_cv'), stars(0,seed=2,ymax=1000),
   '<circle cx="540" cy="1250" r="560" fill="url(#sunglow)" opacity=".6"/>',
   put(470,1860,0.86,devi(0,pose='curse',glow=0.8,look=-4)), trishul(470+244*0.86,1860-766*0.86,0.85),
   put(900,1880,0.5,mura(0))]
cover('Cover_Utpanna','उत्पन्ना एकादशी की शुभकामनाएँ','एकादशी देवी कौन हैं?','किस असुर का किया वध?',''.join(w))
