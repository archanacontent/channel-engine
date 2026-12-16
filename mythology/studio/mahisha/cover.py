from scenes import *
w=[sky(*DUSK,'g_cv'), stars(1.0, 3, 60, 900), ground(1560),
   '<circle cx="540" cy="1350" r="600" fill="url(#halo)" opacity=".8"/>',
   buffalo(1.0, 760, 1880, 0.8, glow=0.3), put(300, 1900, 0.82, mahisha(1.0, 'evil', look=6, glow=0.5))]
cover('Cover_Mahisha','दुर्गा सप्तशती कथा','कोई देवता इसे','क्यों नहीं मार सका?',''.join(w),sub='महिषासुर की कथा')
