import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Vamana and Bali. 2 Jan 2027 PM. Scripture: Bhagavata Purana, Canto 8 (vedabase.io, Prabhupada translation).
#  8.15 Bali conquers the heavenly planets; 8.16 Aditi's payo-vrata; 8.17 the Lord agrees to become Aditi's son.
#  8.18.1, 11: born of Aditi and Kashyapa. 8.18.5-6: Shravana dvadashi, bright fortnight of Bhadra.
#  8.18.14: Brihaspati gave the sacred thread; 8.18.16: Brahma the waterpot; 8.18.17: Kuvera the begging pot.
#  8.18.20-21: Bali's ashvamedha at Bhrigukaccha, on the northern bank of the Narmada.
#  8.19.16: "three paces of land, to the measurement of My steps". 8.19.20: Bali offers far more land.
#  8.19.24: be satisfied with what comes by destiny. 8.19.30, 32: Shukracharya: this is Vishnu, come to take
#   away all your land, wealth, beauty, power, fame. 8.20.3: Bali: how can I withdraw my promise out of greed?
#  8.20.15: Shukra's curse: you shall soon be bereft of all opulence. 8.20.18: Bali washes the Lord's feet.
#  8.20.21: the Lord grows until the universe is within His body. 8.20.33-34: first step the earth, second the
#   heavenly planets and beyond, no place left for the third. 8.21.26: Garuda binds Bali with Varuna's ropes.
#  8.21.29: where should I put My third step? 8.22.2: place it on my head. 8.22.12: Prahlada arrives.
#  8.22.21: Brahma asks the Lord to release Bali. 8.22.31: Bali to be Indra in the Savarni manvantara.
#  8.22.32-33: Sutala. 8.22.35: "I shall always be with you and give you protection in all respects."
SAYFIX={'8':'आठ'}
SCRIPT=[
 ("hook",["तीन कदम ज़मीन में, राजा *बलि* ने *सब कुछ* कैसे दे दिया?",
          "यह कथा, *भागवत पुराण* के *आठवें स्कंध* में है।"]),
 ("bali",["दैत्यराज *बलि*, भक्त *प्रह्लाद* के पोते थे।",
          "उन्होंने *स्वर्ग* जीत लिया था, और *इंद्र* समेत देवताओं को, स्वर्ग छोड़ना पड़ा।",
          "तब देवताओं की माता *अदिति* ने, भगवान *विष्णु* का व्रत और आराधना की।",
          "और भगवान ने, उनके *पुत्र* बनकर आने का वचन दिया।"]),
 ("birth",["भाद्रपद शुक्ल *द्वादशी* को, *अदिति* और *कश्यप* के घर, भगवान *वामन* रूप में प्रकट हुए।",
           "*जनेऊ* संस्कार पर, *बृहस्पति* ने यज्ञोपवीत दिया, *ब्रह्मा* जी ने *कमंडल*, और *कुबेर* ने *भिक्षा पात्र*।"]),
 ("yagna",["उधर बलि, *नर्मदा* के उत्तरी तट पर, *भृगुकच्छ* में, *अश्वमेध यज्ञ* कर रहे थे।",
           "छोटे से ब्राह्मण बालक को देखकर, बलि ने उनसे, मनचाहा *दान* माँगने को कहा।"]),
 ("ask",["वामन ने माँगी, बस *तीन कदम* ज़मीन, अपने ही कदमों से नापकर।",
         "बलि ने, इससे कहीं *ज़्यादा* ज़मीन देनी चाही।",
         "पर वामन बोले, जो मिले, उसी में *संतोष* सुख देता है।"]),
 ("shukra",["तभी गुरु *शुक्राचार्य* ने, बलि को रोका।",
            "ये साक्षात *विष्णु* हैं, और तुम्हारा *सब कुछ* लेने आए हैं।",
            "बलि बोले, जब मैं *वचन* दे चुका हूँ, तो लालच में उसे कैसे तोड़ूँ?",
            "नाराज़ शुक्राचार्य ने *श्राप* दिया, कि तुम जल्द ही, सारा *वैभव* खो दोगे।"]),
 ("steps",["बलि ने वामन के *चरण* धोए, और दान का *संकल्प* किया।",
           "तभी वामन का शरीर *बढ़ने* लगा, इतना कि पूरा *ब्रह्मांड* उनमें समा गया।",
           "*पहले कदम* में, पूरी *धरती* नप गई।",
           "*दूसरे कदम* में, *स्वर्ग* और उसके ऊपर के सारे *लोक*।",
           "और *तीसरे कदम* के लिए, कोई *जगह* नहीं बची।"]),
 ("head",["*गरुड़* ने, बलि को *वरुण* के पाश से बाँध दिया।",
          "भगवान ने पूछा, अब *तीसरा कदम* कहाँ रखूँ?",
          "बलि ने सिर झुकाया, और कहा, तीसरा कदम, *मेरे सिर* पर रखिए।"]),
 ("reward",["तभी वहाँ *प्रह्लाद* आए, और *ब्रह्मा* जी ने, बलि को छोड़ने की विनती की।",
            "भगवान ने बलि को, *सुतल* लोक दिया, और कहा, कि *सावर्णि* मनु के समय, वे *इंद्र* बनेंगे।",
            "और वचन दिया, मैं *सदा* तुम्हारे साथ रहूँगा, और तुम्हारी *रक्षा* करूँगा।"]),
 ("end",["तीन कदम में, बलि ने *राज्य* खोया, पर अपना *वचन* नहीं तोड़ा।",
         "और भगवान स्वयं, उनके *रक्षक* बन गए।"]),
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
            for a_,b_ in SAYFIX.items(): say=say.replace(a_,b_)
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
