from scenes import *
w=[sky(*DUSK,'g_cv'), f'<path d="M0 1150 Q540 1110 1080 1150 V1920 H0Z" fill="{SAND}"/>',
   '<circle cx="540" cy="1450" r="560" fill="url(#halo)" opacity=".6"/>',
   trinity(1.0, 540, 1560, 0.62, 1.0, glow=0.6, sud=False)]
cover('Cover_Jagannath','मंदिर कथा','पुरी में जगन्नाथ की मूर्ति','अधूरी क्यों है?',''.join(w),sub='भगवान जगन्नाथ की कथा')
