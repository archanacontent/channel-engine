from scenes import *
w=[yagna_hall(0.3,'g_cv', fire_s=1.8), put(540, 1900, 0.95, sati(0.3, pose='namaste', mouth='sad', glow=0.5)),
   flames(540, 1900, 1.1, 0.3, 0.45), place(900, 1900, 0.6, shiva_stand(0.3, look=-4)), put(180, 1900, 0.66, daksha(0.3, 'stand', expr='evil', look=4))]
cover('Cover_Sati','पुराण कथा','सती ने पिता के यज्ञ में','देह क्यों त्यागी?',''.join(w),sub='दक्ष यज्ञ की कथा')
