import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Karna's armour, 19 Dec 2026 AM (moved up from the 21 Dec PM row: Mokshada Ekadashi falls on 20 Dec 2026 per Drik Panchang).
# Mahabharata, Vana Parva, Kundala-harana (KMG sections CCXCVIII to CCCX, sacred-texts.com m03298, m03300, m03308):
# 13th year of the Pandavas' exile; Indra resolves to beg Karna's ear-rings and mail. Surya warns Karna in a dream that Indra
# will come as a Brahmana and wants Arjuna to slay Karna. Karna: he never refuses in charity; "Death itself is not fraught with
# such terrors for me as untruth". Surya: ask for an infallible dart in exchange.
# Sec. CCCVIII: Indra as a Brahmana; Karna offers gold, damsels, villages, kine, then his kingdom; the Brahmana wants only the
# mail and ear-rings. Karna asks for the dart. Indra: in Karna's hand it will slay only one powerful enemy and return.
# Karna peels off the natural armour and cuts off the ear-rings without showing pain; Indra promises no scar; gods roar,
# flowers fall. Born with armour and ear-rings as Surya's son by Kunti: Adi Parva (KMG CXI).
# Drona Parva (KMG CLXXVII): the dart is spent on Ghatotkacha; Krishna says Karna is now like a man.
SAYFIX={}
SCRIPT=[
 ("hook",["*कर्ण* ने अपने *कवच-कुंडल*, *इंद्र* को क्यों दे दिए?"]),
 ("birth",["महाभारत के *आदि पर्व* में, *कुंती* के पुत्र कर्ण, *सूर्य देव* से, *कवच* और *कुंडल* के साथ ही जन्मे थे।",
           "यह कवच शरीर का ही हिस्सा था, और उन्हें *अजेय* बनाता था।"]),
 ("indra",["*वन पर्व* में, पांडवों के *वनवास* के *तेरहवें साल*, *इंद्र* ने यह कवच माँगने की ठानी।",
           "इंद्र, *अर्जुन* के पिता थे, और चाहते थे कि युद्ध में अर्जुन, कर्ण को हरा सके।"]),
 ("dream",["तब *सूर्य देव* ने, कर्ण को *सपने* में चेताया।",
           "इंद्र *ब्राह्मण* बनकर आएँगे, कवच-कुंडल *मत देना*।"]),
 ("vow",["कर्ण ने कहा, मैं *दान* में किसी को *मना* नहीं करता।",
         "मुझे *मृत्यु* से भी ज़्यादा डर, *असत्य* से लगता है।",
         "तब सूर्य ने कहा, तो बदले में इंद्र से, एक *अचूक शक्ति* माँग लेना।"]),
 ("brahmin",["इंद्र, *ब्राह्मण* के वेश में आए।",
             "कर्ण ने *सोना*, *गाँव*, *गायें*, और फिर पूरा *राज्य* देना चाहा।",
             "पर ब्राह्मण ने, सिर्फ *कवच* और *कुंडल* माँगे।"]),
 ("deal",["कर्ण ने कहा, बदले में मुझे अपनी *अचूक शक्ति* दीजिए।",
          "इंद्र ने शक्ति दी, पर शर्त रखी। कर्ण के हाथ से यह सिर्फ *एक* बड़े शत्रु को मारेगी, और फिर लौट आएगी।"]),
 ("cut",["तब कर्ण ने, *बिना दर्द दिखाए*, कवच को शरीर से *उतारा*, और *कुंडल* काटकर दे दिए।",
         "इंद्र ने वचन दिया, कि उनके शरीर पर *कोई निशान* नहीं रहेगा।",
         "आकाश से *फूल* बरसे।"]),
 ("later",["*द्रोण पर्व* में, कर्ण ने यही शक्ति, *घटोत्कच* पर चलाई।",
           "उसके बाद, अर्जुन के लिए, कर्ण के पास वह *अचूक अस्त्र* नहीं बचा।"]),
 ("answer",["तो कर्ण ने कवच-कुंडल क्यों दिए? क्योंकि वे *दान* में मना नहीं करते थे।",
            "पिता सूर्य की *चेतावनी* के बाद भी, उन्होंने अपना *वचन* नहीं तोड़ा।"]),
]
def chunks(line):
    parts=re.split(r'(?<=[,।?!])\s+',line)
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
