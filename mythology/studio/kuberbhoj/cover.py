from scenes import *
w=[hall_bg(0.3,'g_cv'), put(540, 1560, 0.78, ganesha(0.3, 'stand', glow=0.3)),
   table(540, 1440), food_plate(300, 1420, 0.6), food_plate(780, 1420, 0.6), put(170, 1900, 0.5, kubera(0.3, 'raise', look=5))]
cover('Cover_Kubera','गणेश कथा','कुबेर के भोज में गणेश जी ने','सब कुछ क्यों खा लिया?',''.join(w),sub='लोक कथा')
