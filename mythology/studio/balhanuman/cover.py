from scenes import *
w=[sky(*DAWN,'g_cv'), red_sun(800, 1000, 150, 0.5), '<path d="M0 1450 L300 1350 L620 1440 L1080 1320 V1920 H0Z" fill="#5A2A14"/>',
   flame_wind(0.5, 420, 1220, 1.0), put(420, 1620, 0.85, bal_hanuman(1.0, 'carry', fly=0.6, look=4, mouth='wow'))]
cover('Cover_BalHanuman','रामायण कथा','बाल हनुमान ने सूर्य को','फल क्यों समझा?',''.join(w),sub='वाल्मीकि रामायण')
