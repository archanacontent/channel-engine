from scenes import *
w=[palace(0.3,'g_cv'), '<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".5"/>', throne(320,1560,0.85),
   put(320,1860,0.86,dhritarashtra(0.3,look=4)), put(770,1860,0.86,vidura(0.3,'raise',look=-5,glow=0.3))]
cover('Cover_Vidura','महाभारत कथा','धृतराष्ट्र ने विदुर की','कौन सी सलाह ठुकराई?',''.join(w),sub='उद्योग पर्व, विदुर नीति')
