import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Somnath and the moon, 7 Dec 2026. Source: Shiva Purana, Koti Rudra Samhita, ch. 14 (Somanatha, the first jyotirlinga).
# Lines with *word* are highlighted.
SCRIPT=[
 ("hook",["पहला *ज्योतिर्लिंग*, *चंद्रमा के श्राप* से, कैसे जुड़ा है?",
          "और *शिव पुराण* के अनुसार, चाँद, *घटता-बढ़ता* क्यों है?"]),
 ("daughters",["शिव पुराण की, *कोटिरुद्र संहिता* में, यह कथा है।",
               "*दक्ष प्रजापति* ने, अपनी *सत्ताईस बेटियों* का विवाह, *चंद्रदेव* से किया।",
               "पर चंद्रदेव, केवल *रोहिणी* से, सबसे अधिक प्रेम करते थे।"]),
 ("complain",["बाकी पत्नियाँ, दुखी होकर, पिता *दक्ष* के पास गईं।",
              "दक्ष ने, चंद्रदेव को समझाया, कि सब पत्नियों से, *एक जैसा* व्यवहार करो।",
              "चंद्रदेव ने, यह बात, *नहीं मानी*।"]),
 ("curse",["तब दक्ष ने, *श्राप* दिया, कि तुम, *क्षीण* होते जाओगे।",
           "उसी क्षण, चंद्रमा, *घटने* लगे, और चारों ओर, *हाहाकार* मच गया।"]),
 ("brahma",["देवता, और *वसिष्ठ* आदि ऋषि, *ब्रह्मा जी* की शरण में गए।",
            "ब्रह्मा जी ने कहा, जो हो चुका, वह टल नहीं सकता, पर एक उपाय है।",
            "*प्रभास क्षेत्र* में जाकर, *मृत्युंजय* विधि से, शिव की पूजा करो।"]),
 ("tapas",["चंद्रदेव ने, प्रभास में, *छह महीने*, तप किया।",
           "उन्होंने, *मृत्युंजय मंत्र* का, *दस करोड़* बार, जप किया।"]),
 ("boon",["*भगवान शिव*, प्रसन्न होकर, प्रकट हुए।",
          "शिव ने वर दिया, कि *कृष्ण पक्ष* में, तुम्हारी कला, रोज़ *घटेगी*, और *शुक्ल पक्ष* में, रोज़ *बढ़ेगी*।",
          "शिव पुराण के अनुसार, इसीलिए चंद्रमा, *घटता और बढ़ता* है।"]),
 ("linga",["देवताओं की प्रार्थना पर, शिव, *देवी उमा* के साथ, वहीं रहने लगे।",
           "वहाँ वे, *चंद्रशेखर* कहलाए, और वह लिंग, *सोमेश्वर* नाम से, प्रसिद्ध हुआ।",
           "देवताओं ने वहाँ, *चंद्रकुंड* भी बनाया।"]),
 ("today",["आज यह स्थान, *गुजरात* में, समुद्र के किनारे, *सोमनाथ* के नाम से जाना जाता है।",
           "*द्वादश ज्योतिर्लिंग स्तोत्र* भी, *सौराष्ट्र के सोमनाथ* से, शुरू होता है।",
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
