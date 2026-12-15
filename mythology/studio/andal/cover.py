from scenes import *
w=[sky(*SKY,'g_cv'), stars(1.0, 3, 60, 900), f'<rect x="0" y="1500" width="1080" height="420" fill="{GROUND}"/>',
   '<circle cx="540" cy="1350" r="560" fill="url(#halo)" opacity=".95"/>',
   put(540, 1880, 1.1, kodai(1.0, 'namaste', garland=1.0, parrot_on=True))]
cover('Cover_Andal','धनुर्मास की शुभकामनाएँ','भगवान से ही','विवाह का व्रत?',''.join(w),sub='आंडाल की कथा')
