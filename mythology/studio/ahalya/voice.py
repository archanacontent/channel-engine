import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ahalya, 25 Dec 2026 PM. Valmiki Ramayana, Bala Kanda 48 to 49.
# 48.11-16: near Mithila Rama sees an old, deserted ashram; Vishvamitra says it was Gautama's, where he lived with Ahalya.
# 48.17-19: Indra, in Gautama's form, comes when the sage is away; Ahalya knows it is Indra and consents.
# 48.23-25: Gautama returns from the river with samidh and kusha. 48.27-28: he curses Indra.
# 48.29-30: Ahalya is to stay here many thousands of years, living on air, without food, lying in ashes,
# unseen by all beings. 48.31-32: when Rama, son of Dasharatha, comes and she welcomes him, she will be purified
# and regain her form. 48.33: Gautama goes to the Himalaya for tapas.
# 49.11-16: Vishvamitra tells Rama to enter; Ahalya is seen radiant from tapas, like fire veiled in smoke.
# 49.17-18: Rama and Lakshmana touch her feet; she offers them guest worship. 49.19-21: flowers rain, gods praise her,
# Gautama returns and is reunited with her.
# Stone form: later texts (Ramcharitmanas Bala Kand, Adhyatma Ramayana, Skanda Purana). Labelled as such.
SCRIPT=[
 ("hook",["एक *पत्थर*, फिर से *स्त्री* कैसे बनी? और क्या वाल्मीकि रामायण में, अहल्या सच में *पत्थर* बनी थीं?"]),
 ("intro",["*वाल्मीकि रामायण* के बालकांड में, विश्वामित्र जी, राम और लक्ष्मण को लेकर, *मिथिला* जा रहे थे।",
           "नगर के पास, राम ने एक *सूना आश्रम* देखा, और पूछा, यह किसका है?"]),
 ("gautama",["विश्वामित्र जी ने बताया, यह *गौतम ऋषि* का आश्रम था,",
             "जहाँ वे अपनी पत्नी *अहल्या* के साथ, बरसों तप करते रहे।"]),
 ("indra",["एक दिन, जब गौतम आश्रम में नहीं थे, *इंद्र* उनका *रूप* धरकर आए।",
           "वाल्मीकि लिखते हैं, अहल्या ने इंद्र को *पहचान* लिया, फिर भी उनकी बात मान ली।"]),
 ("return",["इंद्र जाने ही वाले थे, कि नदी से स्नान करके, *गौतम ऋषि* लौट आए।",
            "क्रोध में उन्होंने, पहले *इंद्र* को *श्राप* दिया।"]),
 ("curse",["फिर अहल्या से कहा, तुम *हज़ारों साल* यहीं रहोगी,",
           "सिर्फ *हवा* पीकर, *राख* में लेटी, और सबकी आँखों से *ओझल*।"]),
 ("promise",["जब *दशरथ पुत्र राम*, इस वन में आएँगे, और तुम उनका सत्कार करोगी,",
             "तब तुम *पवित्र* होकर, फिर अपने रूप में आओगी।",
             "यह कहकर, गौतम ऋषि, *हिमालय* पर तप करने चले गए।"]),
 ("enter",["विश्वामित्र जी के कहने पर, राम ने आश्रम में *प्रवेश* किया।",
           "वहाँ अहल्या, तप से ऐसे *चमक* रही थीं, जैसे *धुएँ* में घिरी आग।"]),
 ("free",["श्राप खत्म हुआ, और राम लक्ष्मण ने, अहल्या के *चरण छुए*।",
          "अहल्या ने उनका *अतिथि सत्कार* किया, और आकाश से *फूल* बरसे।",
          "*गौतम ऋषि* भी लौट आए, और अहल्या से फिर मिले।"]),
 ("stone",["तो *पत्थर* वाली कथा कहाँ से आई?",
           "*रामचरितमानस* और *अध्यात्म रामायण* जैसे बाद के ग्रंथों में, अहल्या *शिला* बन जाती हैं,",
           "और राम के *चरणों के स्पर्श* से, फिर स्त्री बनती हैं।",
           "*रामायण कथा*।"]),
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
