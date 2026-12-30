from scenes import *
w=[cosmos(0.3,'g_cv',NIGHT,140), '<circle cx="540" cy="1250" r="560" fill="url(#halo)" opacity=".6"/>',
   yuga_wheel(540,1250,420,0.3,spin=20), put(540,1890,0.85,brahma(0.3,'stand',glow=0.4)), lotus(540,1900,4.0)]
cover('Cover_Yuga','विष्णु पुराण कथा','सतयुग से कलियुग तक','युग कैसे गिने जाते हैं?',''.join(w),sub='विष्णु पुराण और मनुस्मृति')
