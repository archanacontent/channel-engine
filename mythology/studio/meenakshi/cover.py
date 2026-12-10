from scenes import *
w=[madurai_bg(1.0,'g_cv',NIGHT), stars(1.0,4,50,700), f'<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".7"/>',
   put(360,1660,0.7,meenakshi(1.0,'namaste',look=6)), place(730,1680,0.8,shiva(1.0,look=-4)), petals(3.0,2,22)]
cover('Cover_Meenakshi','मंदिर कथा','मीनाक्षी के विवाह में','शिव कैसे आए?',''.join(w),sub='मीनाक्षी कल्याणम')
