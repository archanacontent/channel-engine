from scenes import *
w=[mithila(0,'g_cv',SKY), '<circle cx="540" cy="1350" r="520" fill="url(#halo)" opacity=".95"/>',
   put(400,1840,0.86,rama(0.2,pose='namaste',look=4)), put(690,1840,0.84,sita(0.2,pose='namaste',look=-4)),
   calendar(880,1000,0.6,1.0,cross=1.0), petals(1.0,seed=3,n=16)]
cover('Cover_Panchami','विवाह पंचमी की शुभकामनाएँ','राम सीता विवाह के दिन','विवाह क्यों नहीं?',''.join(w),sub='मिथिला की मान्यता')
