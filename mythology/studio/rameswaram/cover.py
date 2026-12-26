from scenes import *
w=[shore(0,'g_cv'), setu(0, 7, 1120, 560), '<circle cx="540" cy="1500" r="560" fill="url(#halo)" opacity=".9"/>',
   linga(330, 1640, 0.85, 0.3, glow=0.6), sand_linga(760, 1640, 0.8, 0.3, 1.0, glow=0.5), put(540, 1900, 0.62, rama(0.3, 'namaste'))]
cover('Cover_Rameswaram','मंदिर कथा','श्रीराम ने शिवलिंग','क्यों स्थापित किया?',''.join(w),sub='रामेश्वरम की कथा')
