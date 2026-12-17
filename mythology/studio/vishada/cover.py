from scenes import *
w=[sky(*SKY,'g_cv'), '<circle cx="540" cy="1250" r="620" fill="url(#halo)" opacity=".7"/>',
   f'<rect x="0" y="1500" width="1080" height="420" fill="{GROUND}"/>', army(0, -40, 1120, 1500, 2, '#C8362E', 3, 1, 0.7),
   put(540, 1980, 1.15, in_chariot(0.4, arjuna(0.4, 'sad', bow_k=0, look=0), krishna(0.4), 0.0, horses=1)),
   f'<g transform="translate(330,1560) rotate(-30)">{bow(0, 0, 1.1, 0)}</g>']
cover('Cover_Vishada','भगवद गीता कथा','अर्जुन ने लड़ने से','मना क्यों किया?',''.join(w),sub='कुरुक्षेत्र, गीता अध्याय 1')
