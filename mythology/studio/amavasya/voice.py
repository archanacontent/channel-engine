import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Margashirsha Amavasya, 8 Dec 2026 AM (Drik Panchang: Amavasya from 04:12 IST on 8 Dec to 06:21 IST on 9 Dec).
# Scripture: Manusmriti 1.66 (a month is a day and night of the pitrs; krishna paksha is their day),
# Shatapatha Brahmana 2.4.2 (Pinda Pitri Yajna on the new moon, in the afternoon, three rice pindas, water),
# Bhagavad Gita 10.35 (masanam margashirsho'ham). Tarpan with water, til and kusha is tradition (मान्यता).
SCRIPT=[
 ("hook",["अमावस्या के दिन, *पितरों* का *तर्पण*, क्यों किया जाता है?",
          "और *मार्गशीर्ष अमावस्या* का, क्या महत्व है?"]),
 ("today",["आज, *मार्गशीर्ष अमावस्या* है।",
           "इस दिन, *चंद्रमा*, आकाश में, दिखाई नहीं देता।"]),
 ("manu",["*मनुस्मृति* के, पहले अध्याय में, लिखा है,",
          "कि मनुष्यों का *एक महीना*, पितरों का, *एक दिन और एक रात* होता है।",
          "*कृष्ण पक्ष*, उनका दिन है, *कर्म* के लिए।",
          "और *शुक्ल पक्ष*, उनकी रात है, *विश्राम* के लिए।",
          "अमावस्या, इसी *कृष्ण पक्ष* का, अंतिम दिन है।"]),
 ("vedic",["*शतपथ ब्राह्मण* में, *पिंड पितृ यज्ञ* का, वर्णन है।",
           "यह यज्ञ, उस दिन होता है, जब चंद्रमा, न पूर्व में दिखे, न पश्चिम में।",
           "यानी, *अमावस्या* को।"]),
 ("time",["ग्रंथ कहता है, कि दिन का *पूर्वाह्न*, देवताओं का है।",
          "*मध्याह्न*, मनुष्यों का।",
          "और *अपराह्न*, पितरों का।",
          "इसलिए, यह यज्ञ, *दोपहर के बाद* होता है।"]),
 ("pinda",["*पिता*, *दादा* और *परदादा* के लिए, चावल के, *तीन पिंड* रखे जाते हैं।",
           "और उनके हाथ धुलाने के लिए, *जल* अर्पित किया जाता है।"]),
 ("tarpan",["*तर्पण* शब्द, *तृप्* धातु से बना है, जिसका अर्थ है, *तृप्त* करना।",
            "मान्यता है, कि *जल*, *तिल* और *कुश* से किया गया तर्पण, पितरों तक पहुँचता है।"]),
 ("gita",["मार्गशीर्ष महीने का, अपना अलग महत्व है।",
          "*भगवद्गीता* के, दसवें अध्याय में, श्रीकृष्ण कहते हैं,",
          "*मासानां मार्गशीर्षोऽहम्*।",
          "यानी, महीनों में, मैं *मार्गशीर्ष* हूँ।"]),
 ("end",["इसलिए, इस महीने की अमावस्या को, *स्नान*, *दान* और *तर्पण* के लिए, शुभ माना जाता है।",
         "यह दिन, उन *पूर्वजों* को, याद करने का दिन है, जिनसे, हमारा जीवन चला।"]),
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
