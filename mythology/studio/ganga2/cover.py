from scenes import *
w=[sky(*SKY,'g_cv'), stars(0.3, 3, 60, 900), f'<path d="M0 1500 Q540 1440 1080 1500 V1920 H0Z" fill="{GROUND}"/>',
   cloud(540, 820, 2.2, '#D8E8FF'), ganga_fall(540, 860, 1180, 0.3, 1.0, 180),
   shiva_jata(540, 1980, 0.95, 0.3, 1.0)]
cover('Cover_Ganga2','गंगा अवतरण कथा, भाग 2','शिव जी ने गंगा को','जटाओं में क्यों बाँधा?',''.join(w),sub='वाल्मीकि रामायण')
