from scenes import *
w=[night_pond(0,'g_cv'), '<circle cx="520" cy="1400" r="420" fill="url(#halo)" opacity=".7"/>',
   linga(520,1640,0.8,0,glow=0.7),
   bilva_tree(TREE_X,1700,1.0,0), put(TREE_X+20,1700-520+20,0.46,hunter(0,'stand',1.0,25,look=4)), leaves_front(TREE_X+20,1200,1.0,0),
   falling(1.3,0.0,520,1250,1500,10,3), deer(0,860,1720,0.75,'doe')]
cover('Cover_Shivaratri','मासिक शिवरात्रि की शुभकामनाएँ','अनजाने में की पूजा से','शिकारी को मोक्ष कैसे?',''.join(w))
