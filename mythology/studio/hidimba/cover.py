from scenes import *
w=[night_forest(0.3,'g_cv'), banyan(540,1500,0.9,0.3), f'<circle cx="540" cy="1300" r="420" fill="url(#halo)" opacity=".4"/>',
   put(330,1820,0.8,bhima_gada(0.3,'stand',look=5)), put(760,1820,0.76,rakshasi(0.3,'stand',look=-5))]
cover('Cover_Hidimba','महाभारत कथा','भीम ने एक राक्षसी से','विवाह क्यों किया?',''.join(w),sub='आदि पर्व, हिडिम्ब वध')
