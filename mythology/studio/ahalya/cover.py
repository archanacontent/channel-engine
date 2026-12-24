from scenes import *
w=[gautama_ashram(0,'g_cv',DAWN,wild=0.5), '<circle cx="540" cy="1320" r="520" fill="url(#halo)" opacity=".95"/>',
   stone_woman(330,1820,0.72,1.0), put(700,1820,0.8,ahalya(0.3,'namaste',look=-4,glow=0.6)),
   sparkles(1.0,seed=7,n=18,area=(380,1000,950,1700))]
cover('Cover_Ahalya','रामायण कथा','एक पत्थर फिर से','स्त्री कैसे बनी?',''.join(w),sub='अहल्या की कथा')
