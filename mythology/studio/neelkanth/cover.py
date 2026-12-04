from scenes import *
w=[kailash_bg(0,'g_cv','night'), poison_cloud(540,860,300,0,0.55,seed=3),
   '<circle cx="540" cy="1380" r="560" fill="url(#blueaura)" opacity=".8"/>',
   place(540,1900,0.82,shiva(0,'stand',throat=1.0))]
cover('Cover_Neelkanth','भागवत पुराण कथा','शिव जी ने विष को','गले में क्यों रोका?',''.join(w))
