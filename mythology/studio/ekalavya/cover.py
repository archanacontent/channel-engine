from scenes import *
w=[woods(0,'g_cv',SKY), '<circle cx="540" cy="1080" r="420" fill="url(#halo)" opacity=".6"/>',
   put(250,1560,0.88,drona(0,'raise')), put(830,1560,0.88,ekalavya(0,'pray',bow=False)),
   '<g transform="translate(560 1300) scale(0.6)">'+hand(0,1.0,1.0)+'</g>']
cover('Cover_Ekalavya','महाभारत कथा','गुरु ने शिष्य से','अँगूठा क्यों माँगा?',CLAY+''.join(w),sub='एकलव्य')
