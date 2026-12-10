from scenes import *
w=[sky(*SKY,'g_cv'), f'<circle cx="860" cy="820" r="420" fill="url(#halo)" opacity=".6"/>',
   lotus(140,1500,1.3), put(860,960,0.36,vis(1.0,pose='point',prop='chakra')), garuda(860,1030,0.46,1.0),
   put(420,1560,0.85,gajendra(1.0,'lotus',strain=0.4,look_up=1.0,lotus_k=1.0)),
   water(1.0,1480,LAKE), crocodile(150,1500,1.15,1.0,snap=0.5,flip=-1)]
cover('Cover_Gajendra','भागवत कथा','मगरमच्छ के मुँह में फँसे','हाथी को किसने बचाया?',''.join(w),sub='गजेंद्र मोक्ष')
