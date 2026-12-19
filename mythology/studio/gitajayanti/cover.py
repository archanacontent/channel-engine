from scenes import *
w=[field_bg(0,'g_cv',cols=('#0B2447','#19376D','#576CBC'),sun=False), '<circle cx="540" cy="1300" r="620" fill="url(#halo)" opacity=".8"/>',
   rays(540,1300,0.5,o=0.3), put(540,1980,1.15,in_chariot(0.4,arjuna(0.4,'pray',look=4),krishna(0.4,pose='point'),0.0,horses=1,glow=0.6))]
cover('Cover_GitaJayanti','गीता जयंती की शुभकामनाएँ','युद्ध के मैदान का उपदेश','आज भी क्यों पढ़ते हैं?',''.join(w),sub='भगवद गीता, भाग 1')
