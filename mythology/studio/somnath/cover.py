from scenes import *
w=[sea_night(0,'g_cv'), chandra(290,1000,150,0,mood='sad',phase=0.6,bright=1.0,mid='m_cv'),
   somnath_temple(640,1560,0.95,0,glow=0.5),
   put(230,1820,0.5,chandradev(0,'pray',glow=0.5))]
cover('Cover_Somnath','शिव पुराण कथा','पहला ज्योतिर्लिंग','चंद्रमा से कैसे जुड़ा?',''.join(w))
