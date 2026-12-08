from scenes import *
w=[path_bg(0,'g_cv'), '<circle cx="540" cy="1250" r="520" fill="url(#halo)" opacity=".45"/>',
   putf(320,1650,0.78,yama(0,'raise',expr='calm',glow=0.5),1),
   put(770,1700,0.78,savitri(0,hermit=True,pose='namaste',look=-6,glow=0.5)),
   ''.join(boon_card(i+1,220+i*160,1780,0.75,done=True) for i in range(5))]
cover('Cover_Savitri2','महाभारत कथा','सावित्री ने यमराज को','वचन में कैसे बाँधा?',''.join(w),sub='सावित्री और सत्यवान, भाग 2')
