from scenes import *
w=[ashram_bg(0.5,'g_cv'), '<circle cx="540" cy="1350" r="400" fill="url(#halo)"/>',
   put(540, 1860, 1.0, avadhuta(0.5, 'namaste', glow=0.5)),
   pigeon(220, 1180, 1.5, 0.3, flap=0.6), bee(860, 1120, 2.0, 0.2)]
cover('Cover_Gurus','भागवत कथा','कबूतर और मधुमक्खी','गुरु क्यों बने?',''.join(w),sub='दत्तात्रेय के 24 गुरु')
