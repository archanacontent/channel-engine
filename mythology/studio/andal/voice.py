import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Andal and Margazhi, 16 Dec 2026 PM. Life story is Sri Vaishnava tradition (hagiography), labelled कथा है.
# Margazhi 16 Dec 2026 to 14 Jan 2027 (hindutone.com, from Dhanu Sankranti 16 Dec 10:29 AM, Drik Panchang).
# Tiruppavai: 30 pasurams, usually one a day in Margazhi; Pavai vow, pre-dawn bathing of unmarried girls, gopis of
# Ayarpadi as the setting (hindutone.com, livehistoryindia.com, Wikipedia: Andal). Found under a tulasi plant in the temple
# garden at Srivilliputhur by Vishnuchittar (Periyalvar), named Kothai/Godai; wore the garland before it went to the deity;
# father saw it and did not offer it that day; Vishnu asked in a dream for the garland she had worn; Soodi-kodutta
# Nachiyar; vowed to marry only Ranganatha of Srirangam; procession to Srirangam, merged with Ranganatha in the sanctum;
# Andal = she who rules the Lord (livehistoryindia.com, Wikipedia: Andal). Only woman among the Alvars (thenewsminute.com).
# Scripture: Bhagavata Purana 10.22.1, unmarried girls of Nanda's Vraja keep the Katyayani vow in the first month of
# Hemanta (vedabase.io, wisdomlib.org).
SAYFIX={'मार्गळि':'मार्गड़ि','पेरियाळ्वार':'पेरियालवार','आळ्वार':'आलवार'}
SCRIPT=[
 ("hook",["एक बालिका ने, *भगवान* से ही, विवाह का *व्रत* क्यों लिया?"]),
 ("today",["आज से तमिल महीना, *मार्गळि* शुरू हुआ है, जिसे *धनुर्मास* भी कहते हैं।",
           "इस पूरे महीने, *आंडाल* की रचना, *तिरुप्पावै* के, *तीस पद* गाए जाते हैं।"]),
 ("found",["कथा है, कि तमिलनाडु के *श्रीविल्लिपुत्तूर* में, विष्णु भक्त *पेरियाळ्वार* को, मंदिर के बगीचे में, *तुलसी* के पौधे के नीचे, एक *बच्ची* मिली।",
           "उन्होंने उसका नाम रखा, *कोदै*।"]),
 ("garland",["पेरियाळ्वार रोज़, भगवान के लिए, *फूलों की माला* बनाते थे।",
             "कथा है, कि कोदै, वह माला पहले *खुद पहनकर* देखती थीं, फिर वह भगवान को चढ़ती थी।"]),
 ("caught",["एक दिन पिता ने यह *देख* लिया, और उस दिन, वह माला भगवान को *नहीं चढ़ाई*।"]),
 ("dream",["उसी रात, भगवान ने *सपने* में आकर पूछा, कि कोदै की *पहनी हुई माला*, क्यों नहीं आई?",
           "तभी से कोदै को कहते हैं, *सूडिकोडुत्त नाच्चियार*, यानी, पहनकर माला देने वाली देवी।"]),
 ("vow",["कोदै ने *व्रत* लिया, कि वे विवाह करेंगी, तो सिर्फ *श्रीरंगम* के, *भगवान रंगनाथ* से।"]),
 ("pavai",["*तिरुप्पावै* में, वे खुद को, *गोकुल* की एक *गोपी* मानकर, सहेलियों को *भोर* में जगाती हैं, ताकि सब मिलकर, *पावै व्रत* करें।",
           "*भागवत पुराण* के, दशम स्कंध, अध्याय 22 में भी, गोकुल की कुमारियाँ, हेमंत के पहले महीने में, *कात्यायनी व्रत* करती हैं।"]),
 ("wedding",["कथा है, कि भगवान के आदेश पर, कोदै को *पालकी* में, *श्रीरंगम* ले जाया गया।",
             "*गर्भगृह* में पहुँचकर, वे भगवान रंगनाथ में *लीन* हो गईं।"]),
 ("name",["तभी से उन्हें कहते हैं, *आंडाल*, यानी, जिसने भगवान पर भी *राज* किया।",
          "बारह *आळ्वार* संतों में, वे *अकेली स्त्री* हैं।"]),
 ("end",["*धनुर्मास की शुभकामनाएँ*।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।?])\s+',line)
    return [p.strip() for p in parts if p.strip()]

if __name__=='__main__':
    k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
    for scene,sents in SCRIPT:
        sc={'scene':scene,'start':t,'caps':[]}
        for i,line in enumerate(sents):
            say=line.replace('*','')
            for a,b_ in SAYFIX.items(): say=say.replace(a,b_)
            s,sr=k.create(say,voice='hf_alpha',speed=1.0,lang='hi'); s=trim(np.asarray(s,np.float32))
            ch=chunks(line); d=len(s)/SR; L_=[len(c.replace('*',''))+4 for c in ch]; tot=sum(L_); c0=t
            for c,l in zip(ch,L_):
                dd=d*l/tot; sc['caps'].append({'text':c,'start':round(c0,3),'end':round(c0+dd,3)}); c0+=dd
            gap=0.3 if i<len(sents)-1 else 0.55
            parts+=[s,np.zeros(int(SR*gap),np.float32)]; t+=d+gap
        sc['end']=t; out.append(sc)
    parts.append(np.zeros(int(SR*1.2),np.float32)); t+=1.2; out[-1]['end']=t
    v=np.concatenate(parts); v=v/(np.max(np.abs(v))+1e-9)*0.89
    sf.write('audio/voice.wav',v,SR); json.dump(out,open('timing.json','w'),indent=1,ensure_ascii=False)
    for sc in out: print(sc['scene'],round(sc['start'],2),round(sc['end'],2))
