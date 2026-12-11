from scenes import *
w=[hall(0,'g_cv'), '<circle cx="540" cy="1150" r="420" fill="url(#halo)" opacity=".7"/>',
   put(470,1700,0.86,krishna(0,pose='eat')), potli(300,1330,1.0,open_k=1.0), put(860,1640,0.86,sudama(0,'pray',look=-5)),
   bubble(860,880,110,'<circle r="110" fill="#BFE0F0"/>'+gold_palace(0,60,0.18,0),1.0)]
cover('Cover_Sudama','भागवत कथा','एक मुट्ठी चिवड़े में','कृष्ण ने क्या दिया?',''.join(w),sub='सुदामा')
