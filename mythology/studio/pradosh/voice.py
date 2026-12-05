import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ravi Pradosh, 6 Dec 2026. Sources: Skanda Purana, Brahma Khanda, Brahmottara Khanda, ch. 6 and 7.
# Each line is said as written (without *). Captions split after commas and dandas; *word* is highlighted.
SCRIPT=[
 ("hook",["प्रदोष काल में, *शिव पूजा* का, इतना महत्व क्यों है?",
          "और *स्कंद पुराण* की, प्रदोष कथा, क्या कहती है?"]),
 ("time",["स्कंद पुराण के, *ब्रह्मोत्तर खंड* में, प्रदोष का महत्व बताया गया है।",
          "*त्रयोदशी* तिथि की, *संध्या* का समय, प्रदोष कहलाता है।",
          "आज *रविवार* को, यह व्रत है, इसलिए इसे, *रवि प्रदोष* कहते हैं।"]),
 ("dance",["स्कंद पुराण कहता है, कि प्रदोष के समय, *भगवान शिव*, कैलाश पर *नृत्य* करते हैं।",
           "*देवी गौरी*, रत्नों से जड़े, *सिंहासन* पर विराजती हैं।"]),
 ("music",["*देवी सरस्वती*, वीणा बजाती हैं, और *इंद्र*, बाँसुरी।",
           "*ब्रह्मा जी*, ताल देते हैं, और *देवी लक्ष्मी*, गाती हैं।",
           "*भगवान विष्णु*, मृदंग बजाते हैं, और सारे देवता, वहाँ उपस्थित रहते हैं।",
           "इसीलिए ग्रंथ कहता है, कि इस समय, *महादेव* की पूजा करें।"]),
 ("war",["इसी खंड में, एक कथा आती है।",
         "*विदर्भ* के राजा *सत्यरथ*, शत्रुओं से युद्ध में, मारे गए।",
         "उनकी *गर्भवती रानी*, वन में भागीं, और एक सरोवर के पास, *पुत्र* को जन्म दिया।",
         "पानी पीते समय, रानी को, एक *मगरमच्छ* ने पकड़ लिया।"]),
 ("uma",["तभी *उमा* नाम की, एक निर्धन *ब्राह्मण विधवा*, अपने बेटे के साथ, वहाँ आई।",
         "उसने *रोते शिशु* को उठाया, और अपने बेटे के साथ, उसे भी पाला।"]),
 ("sage",["*ऋषि शांडिल्य* ने बताया, कि यह बालक, *राजकुमार* है।",
          "पिछले जन्म में, बालक और उसके पिता ने, *प्रदोष की पूजा*, बीच में छोड़ दी थी।"]),
 ("vrat",["ऋषि ने दोनों बालकों, *धर्मगुप्त* और *शुचिव्रत* को, प्रदोष व्रत की, विधि सिखाई।",
          "दोनों ने, श्रद्धा से, *शिव पूजा* की।",
          "चार महीने बाद, नदी किनारे, शुचिव्रत को, *धन से भरा कलश* मिला।"]),
 ("king",["आगे चलकर, *गंधर्वों* की सहायता से, धर्मगुप्त ने, शत्रुओं को हराया, और अपना *राज्य* वापस पाया।"]),
 ("end",["स्कंद पुराण के अनुसार, प्रदोष की पूजा, *संसार सागर* को पार करने की, *नाव* है।",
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
