from scenes import *
w=[field_bg(0.5,'g_cv'), army(0.5, -40, 360, 1240, 3, '#C8362E', 2, 1, 0.55), army(0.5, 720, 1120, 1240, 3, '#2E5FA8', 3, -1, 0.55),
   hill(540, 1700, 1.1), put(540, 1660, 0.75, barbarik(0.5, 'raise', glow=0.7)), three_arrows(860, 1500, 0.9, 0.5)]
cover('Cover_Barbarik','महाभारत कथा','बर्बरीक ने अपना','सिर क्यों दे दिया?',''.join(w),sub='खाटू श्याम की कथा')
