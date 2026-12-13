from scenes import *
w=[mithila(0,'g_cv',DUSK), '<circle cx="540" cy="1300" r="520" fill="url(#halo)" opacity=".95"/>',
   '<g transform="translate(540 1130) scale(.8)">'+pinaka(0,820,bend=0.3,broken=0.12,glow=0.6)+'</g>',
   put(540,1800,0.8,rama(0.3,pose='grip',look=0)), put(170,1880,0.5,king(0,0,'evil')), put(910,1880,0.5,king(0,1,'evil'))]
cover('Cover_Dhanush','विवाह पंचमी की शुभकामनाएँ','जिस धनुष को कोई हिला न सका','राम ने कैसे तोड़ा?',''.join(w),sub='वाल्मीकि रामायण की कथा')
