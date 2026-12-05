from scenes import *
w=[linga_scene_bg(0,'g_cv'), '<circle cx="430" cy="1500" r="460" fill="url(#halo)" opacity=".8"/>',
   linga(430,1800,1.0,0,glow=0.6), put(250,1840,0.5,markandeya(0)), hug(430,1800,1.0),
   put(870,1840,0.55,yama(0,'raise',glow=0.5)), noose(870+210*0.55,1840-770*0.55,400,1570,0,1.0,loop=110),
   f'<g opacity=".85">{place(430,1330,0.55,shiva_stand(0))}</g>']
cover('Cover_Markandeya','मार्कंडेय कथा','शिव ने यमराज को','क्यों रोका?',''.join(w))
