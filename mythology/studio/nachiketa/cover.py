from scenes import *
w=[yama_gate(0,'g_cv'), '<circle cx="540" cy="1150" r="520" fill="url(#halo)" opacity=".5"/>',
   put(740,1480,0.85,yama(0,'raise',expr='calm',glow=0.5)), put(300,1480,0.65,nachiketa(0,'namaste',look=6)),
   boon_card(1,300,1640,0.9), boon_card(2,540,1640,0.9), boon_card(3,780,1640,0.9)]
cover('Cover_Nachiketa','कठ उपनिषद कथा','नचिकेता ने यमराज से','कौन से तीन वर माँगे?',''.join(w))
