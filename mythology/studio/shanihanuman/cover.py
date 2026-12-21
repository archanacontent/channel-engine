from scenes import *
w=[temple_bg(0.5,'g_cv'), '<circle cx="420" cy="1300" r="340" fill="url(#halo)"/>',
   put(420, 1820, 1.0, hanuman(0.5, pose='stand', look=3)), put(820, 1820, 0.8, shani(0.5, 'pray', look=-4, glow=0.6))]
cover('Cover_ShaniHanuman','हनुमान कथा','शनिवार को हनुमान पूजा','क्यों होती है?',''.join(w),sub='लोक परंपरा')
