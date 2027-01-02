from scenes import *
w=[forest_hills(0.3,'g_cv'), '<circle cx="540" cy="1250" r="460" fill="url(#halo)" opacity=".5"/>',
   put(540, 1880, 0.92, devotee(0.3, 1, 'pray')), irumudi(540, 1880 - 0.92 * 830, 0.85, 0.3),
   coconut(170, 1250, 1.0, 0.3, ghee=0.85), coconut(910, 1250, 1.0, 0.3, ghee=0.85)]
cover('Cover_Ayyappa3','अय्यप्पा कथा, भाग 3','इरुमुडी में क्या होता है,','नारियल में घी क्यों?',''.join(w),sub='केट्टुनिरा और नेय्याभिषेकम्')
