from scenes import *
w=[sky(*NIGHT,'g_cv'), pole_sky(2.0,540,1080,1.0,speed=0.06,rmax=480),
   f'<path d="M0 1500 Q540 1420 1080 1500 V1920 H0Z" fill="#0E1A3A"/>',
   put(330,1800,0.52,dhruva_oneleg(0,glow=0.8)),
   put(760,1800,0.5,vis(1.0,pose='point',prop='chakra'))]
cover('Cover_Dhruva','भागवत कथा','पाँच साल के बालक को','अटल स्थान कैसे मिला?',''.join(w),sub='ध्रुव की कथा')
