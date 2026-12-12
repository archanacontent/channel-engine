from scenes import *
w=[kailash_day(0,'g_cv',NIGHT,stars_k=1.0), globe(800,1080,150,0.6),
   put(930,1300,0.22,peacock(0.2,1.0,kartikeya(0,spear=False))),
   '<circle cx="470" cy="1300" r="440" fill="url(#halo)" opacity=".9"/>',
   put(470,1820,0.8,ganesha(1.0,'bless',look=6)), mouse(820,1800,0.6,0)]
cover('Cover_Vinayaka','विनायक चतुर्थी की शुभकामनाएँ','पृथ्वी घूमे बिना','गणेश जी कैसे जीते?',''.join(w),sub='शिव पुराण की कथा')
