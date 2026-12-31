from scenes import *
w=[sky(*RED,'g_cv'), '<rect x="0" y="1400" width="1080" height="520" fill="#3A1A1A"/>', rays(540, 1250, 0.3, o=0.18),
   put(800, 1880, 0.82, narasimha(0.3, 'raise', roar=0.6, glow=0.5)), put(330, 1880, 0.62, prahlad(0.3, glow=0.6, look=4)),
   flames(0.3, 60, 560, 1900, 240)]
cover('Cover_Prahlad','नरसिंह अवतार कथा','जिसे आग भी न जला सकी,','उसे किसने बचाया?',''.join(w),sub='भागवत पुराण, स्कंध 7')
