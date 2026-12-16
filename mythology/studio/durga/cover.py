from scenes import *
w=[sky(*SKY,'g_cv'), stars(1.0, 3, 60, 900), ground(1500),
   '<circle cx="540" cy="1300" r="600" fill="url(#halo)" opacity=".95"/>', rays(540, 1300, 1.0, o=0.2),
   put(540, 1900, 1.05, durga(1.0, glow=0.4))]
cover('Cover_Durga','मासिक दुर्गाष्टमी की शुभकामनाएँ','देवताओं के तेज से','कैसे जन्मीं दुर्गा?',''.join(w),sub='दुर्गा सप्तशती की कथा')
