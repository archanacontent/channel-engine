from scenes import *
w=[sky(*NIGHT,'g_cv'), stars(0,2,120,900), vaikuntha_gate(540,1840,1.0,0.5,open_k=1.0,light=1.0),
   f'<rect x="0" y="1840" width="1080" height="80" fill="{GROUND}"/>', put(540,1830,0.56,vis(0.5,pose='namaste')),
   put(120,1900,0.36,devotee(0.5,1)), put(960,1900,0.36,devotee(0.5,0))]
cover('Cover_Vaikuntha','वैकुंठ एकादशी की शुभकामनाएँ','आज वैकुंठ द्वार','क्यों खुलता है?',''.join(w),sub='उत्तर द्वार की कथा')
