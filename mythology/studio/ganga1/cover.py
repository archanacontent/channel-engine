from scenes import *
w=[sky(*DAY,'g_cv'), f'<path d="M0 1240 Q540 1180 1080 1240 V1920 H0Z" fill="{GROUND}"/>', cloud(540, 860, 2.6, '#F4EEFF'),
   ganga_fall(540, 920, 1700, 0.3, 1.0, 300), five_fires(300, 1900, 0.3, 0.0),
   put(260, 1960, 0.78, bhagiratha(0.3, 'tapas', glow=0.6))]
cover('Cover_Ganga1','गंगा अवतरण कथा, भाग 1','गंगा को लाने में','तीन पीढ़ियाँ क्यों लगीं?',''.join(w),sub='वाल्मीकि रामायण')
