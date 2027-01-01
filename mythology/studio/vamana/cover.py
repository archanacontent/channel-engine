from scenes import *
w=[cosmos(0.3,'g_cv'), rays(540,1250,0.3,18,120,900,0.3), globe(540,1240,170,0.3),
   giant_foot(880, 1020, 0.45, 1.0, glow=0.6),
   put(300, 1900, 0.95, bali(0.3, 'pray', look=4)), put(760, 1900, 0.66, vamana(0.3, look=-4))]
cover('Cover_Vamana','वामन अवतार कथा','तीन कदम में राजा बलि ने','सब कुछ कैसे दिया?',''.join(w),sub='भागवत पुराण, स्कंध 8')
