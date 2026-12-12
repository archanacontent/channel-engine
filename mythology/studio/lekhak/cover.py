from scenes import *
w=[ashram(0,'g_cv',NIGHT,1.0), '<circle cx="430" cy="1340" r="460" fill="url(#halo)" opacity=".9"/>',
   put(430,1700,0.82,ganesha_writes(0.1,writing=0.0,progress=0.7,look=6)), put(870,1800,0.7,vyasa(0,'raise',look=-6)),
   verse_leaf(820,1000,-15,0.8), verse_leaf(700,900,10,0.6)]
cover('Cover_Lekhak','महाभारत कथा','महाभारत लिखने से पहले','गणेश जी की शर्त',''.join(w),sub='और व्यास जी का तोड़')
