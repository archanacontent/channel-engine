import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Masik Shivaratri, 7 Dec 2026 (Drik Panchang: Krishna Chaturdashi through the night of 7 Dec, IST).
# Source: Shiva Purana, Koti Rudra Samhita, ch. 40 (the hunter Gurudruha). Lines with *word* are highlighted.
SCRIPT=[
 ("hook",["अनजाने में की गई पूजा से, एक *शिकारी* को, मोक्ष कैसे मिला?",
          "और *शिव पुराण* की, शिवरात्रि कथा, क्या कहती है?"]),
 ("today",["आज *मासिक शिवरात्रि* है।",
           "हर महीने, *कृष्ण पक्ष* की, *चतुर्दशी* को, यह व्रत रखा जाता है।",
           "इस बार, यह *सोमवार* को है।"]),
 ("hunter",["शिव पुराण की, *कोटिरुद्र संहिता* में, *गुरुद्रुह* नाम के, एक *भील शिकारी* की कथा है।",
            "वह रोज़, *हिरणों* का शिकार करता था, और उसने, कभी कोई, अच्छा काम नहीं किया था।",
            "एक दिन, उसके माता-पिता, और पत्नी, *भूख* से व्याकुल थे।",
            "वह धनुष लेकर, पूरे वन में घूमा, पर उसे, *कोई शिकार* नहीं मिला।"]),
 ("tree",["उस दिन, *शिवरात्रि* थी, पर उसे, यह पता नहीं था।",
          "शाम को, वह एक *सरोवर* के किनारे, *बेल के पेड़* पर, चढ़कर बैठ गया।",
          "उसके पास, *पानी* भी था।",
          "उसने सोचा, जो भी जीव, पानी पीने आएगा, उसे मार दूँगा।"]),
 ("doe",["रात के *पहले पहर* में, एक प्यासी *हिरणी* आई।",
         "शिकारी ने, तीर चढ़ाया, तो पेड़ से, *पानी* और *बेलपत्र*, नीचे गिरे।",
         "नीचे, एक *शिवलिंग* था।",
         "अनजाने में, *पहले पहर की पूजा*, हो गई।"]),
 ("promise",["हिरणी बोली, मुझे पहले, अपने *बच्चों* को, बहन को सौंप आने दो।",
             "फिर मैं, *लौट आऊँगी*।",
             "उसने, *सत्य की शपथ* ली, और शिकारी ने, उसे जाने दिया।"]),
 ("others",["*दूसरे पहर* में, उसकी *बहन* आई, और *तीसरे पहर* में, एक *हिरण*।",
            "हर बार, धनुष उठाते ही, बेलपत्र और पानी, *शिवलिंग* पर गिरे।",
            "दोनों ने भी, लौटने का *वचन* दिया, और चले गए।"]),
 ("back",["*चौथे पहर* में, तीनों, अपना वचन निभाने, *साथ लौटे*।",
          "उनके *बच्चे* भी, पीछे-पीछे आ गए।",
          "शिकारी ने, फिर धनुष उठाया, और *चौथे पहर की पूजा*, भी पूरी हो गई।"]),
 ("change",["उसी क्षण, उसके *पाप* जल गए, और उसे, *ज्ञान* मिला।",
            "उसने, अपने पापी जीवन पर, *पछतावा* किया।",
            "उसने *तीर* रोक लिया, और हिरणों से कहा, *तुम धन्य हो*।"]),
 ("shiva",["तभी *भगवान शिव*, प्रकट हुए।",
           "शिव ने, उसका नाम रखा, *गुह*, और वर दिया, कि *श्रृंगवेरपुर* में, उसके घर, *श्रीराम* आएँगे।",
           "शिव के दर्शन से, हिरणों को भी, पशु योनि से *मुक्ति* मिली, और वे, *विमान* में, स्वर्ग गए।"]),
 ("end",["शिव पुराण के अनुसार, शिव वहाँ, *व्याधेश्वर* नाम से, प्रकट हुए।",
         "यही ग्रंथ, शिवरात्रि व्रत को, *व्रतों का राजा* कहता है।",
         "*हर हर महादेव*।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।])\s+',line)
    return [p.strip() for p in parts if p.strip()]

if __name__=='__main__':
    k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
    for scene,sents in SCRIPT:
        sc={'scene':scene,'start':t,'caps':[]}
        for i,line in enumerate(sents):
            say=line.replace('*','')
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
