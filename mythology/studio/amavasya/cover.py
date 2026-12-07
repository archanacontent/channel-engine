from scenes import *
w=[ghat(0,'g_cv'), new_moon(860,900,70,0),
   ''.join(put(x,1080,0.34,pitr(0,i,glow=0.6,o=0.7)) for i,x in enumerate((170,350,530))),
   put(680,1500,0.8,devotee(0,'pray')), lota(600,1160,1.2,-60), stream(570,1150,420,1450,0.3,1.0)]
cover('Cover_Amavasya','मार्गशीर्ष अमावस्या','पितरों का तर्पण','अमावस्या को क्यों?',''.join(w))
