from scenes import *
from draw import _f
g='गणाधिप संकष्टी चतुर्थी की शुभकामनाएँ'
print(_f(70).getlength(g))
w=[night(0,'g_cv',('#1A0A1E','#4A1230','#7A2A3A')), kailash(0),
   '<circle cx="770" cy="1120" r="330" fill="url(#cursglow)"/>',
   chandra(780,1120,170,0,'sad',phase=0.45,mid='mcv'),
   '<circle cx="330" cy="1300" r="400" fill="url(#cursglow)"/>',
   put(320,1840,0.74,ganesha(0,'curse',mood='angry',look=6)),
   tusk(600,1180,1.2,-50)]
cover('Cover_Sankashti', g, 'गणेश जी ने क्यों दिया', 'चंद्रमा को श्राप?', ''.join(w), sub='और क्या है संकष्टी का महत्व?')
