import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Markandeya and Yama, 6 Dec 2026 PM. The Yama episode is tradition (Tevaram, Thirukkadaiyur; Puranic Encyclopaedia).
# Scripture: Bhagavata Purana 12.10.36 (Shiva's boon: freedom from old age and death till the end of the creation cycle).
# Each line is said as written (without *). Captions split after commas and dandas; *word* is highlighted.
SCRIPT=[
 ("hook",["एक *सोलह साल* के बालक के लिए, *भगवान शिव* ने, *यमराज* को क्यों रोका?"]),
 ("boon",["कथा है, कि *ऋषि मृकंडु* को, बहुत समय तक, संतान नहीं हुई।",
          "उन्होंने, *शिव जी* का तप किया।",
          "शिव जी ने, उन्हें एक *चुनाव* दिया।",
          "*गुणी और ज्ञानी* पुत्र, जिसकी आयु, केवल *सोलह वर्ष* होगी, या लंबी आयु वाला, पर *गुणहीन* पुत्र।",
          "मृकंडु ने, *गुणी पुत्र* चुना।"]),
 ("boy",["बालक का नाम पड़ा, *मार्कंडेय*।",
         "वह, *वेदों* में निपुण हुआ।",
         "पर जैसे जैसे, *सोलहवाँ वर्ष* पास आया, माता पिता, *उदास* रहने लगे।"]),
 ("tapas",["कारण जानकर, मार्कंडेय ने, *शिवलिंग* की पूजा, और कठोर *तप* शुरू किया।"]),
 ("yama",["कथा में, *यमदूत*, उसके तेज के कारण, पास नहीं जा सके।",
          "तब स्वयं, *यमराज* आए।",
          "मार्कंडेय ने, शिवलिंग को, *कसकर पकड़* लिया।",
          "यमराज का *पाश*, बालक के साथ, *शिवलिंग* पर भी, जा पड़ा।"]),
 ("shiva",["तभी शिवलिंग से, *भगवान शिव*, प्रकट हुए।",
           "उन्होंने, यमराज पर, *प्रहार* किया, और यमराज, गिर पड़े।",
           "इसी से, शिव का एक नाम पड़ा, *कालांतक*, यानी, *काल का अंत* करने वाले।"]),
 ("revive",["कथा आगे कहती है, कि यमराज के बिना, संसार में, *मृत्यु रुक* गई।",
            "*देवताओं* की प्रार्थना पर, शिव जी ने, यमराज को, *फिर से जीवित* किया।",
            "और मार्कंडेय को, वरदान मिला, कि वे, *सदा सोलह वर्ष* के ही रहेंगे।"]),
 ("temple",["तमिलनाडु के, *तिरुक्कडैयूर* मंदिर को, इसी घटना का, स्थान माना जाता है।"]),
 ("purana",["*भागवत पुराण* के, बारहवें स्कंध, अध्याय दस में, भगवान शिव, मार्कंडेय को, वर देते हैं।",
            "कि इस सृष्टि के अंत तक, उन्हें, *बुढ़ापा और मृत्यु*, नहीं छुएँगे।"]),
 ("end",["मार्कंडेय की कथा कहती है, कि सच्ची *भक्ति* के आगे, *काल* भी रुक जाता है।",
         "*ॐ नमः शिवाय*।"]),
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
