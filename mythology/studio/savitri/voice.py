import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Savitri and Satyavan, Part 1, 9 Dec 2026 AM. Scripture: Mahabharata, Aranyaka (Vana) Parva, Pativrata Mahatmya,
# Critical Edition 3.277-281 (Ganguli 3.293-297). Markandeya tells it to Yudhishthira.
# 277 Ashvapati's 18-year worship of goddess Savitri, daughter granted, no suitor dares, father says choose yourself, golden chariot.
# 278 Satyavan son of blind exiled Dyumatsena of Shalva; Narada: dies one year from today; father asks her to choose again;
#     "sakrd vrto maya bharta" (once chosen, long-lived or short-lived); Narada approves. 279 marriage, bark clothes, service.
# 280 three-night standing vow four days before; forest with axe; 281 headache, lap, Yama in red with noose,
#     thumb-sized person drawn out, goes south; "where my husband is taken, there I go".
SCRIPT=[
 ("hook",["एक स्त्री, *यमराज* के, *पीछे-पीछे* क्यों चल पड़ी?"]),
 ("birth",["*महाभारत* के *वन पर्व* में, *मार्कण्डेय* ऋषि, *युधिष्ठिर* को, यह कथा सुनाते हैं।",
           "*मद्र देश* के राजा, *अश्वपति* की, कोई संतान नहीं थी।",
           "उन्होंने, *अठारह वर्ष* तक, *देवी सावित्री* की, आराधना की।",
           "देवी ने, उन्हें, एक *पुत्री* का वर दिया।",
           "देवी के नाम पर ही, उसका नाम रखा गया, *सावित्री*।"]),
 ("choose",["सावित्री इतनी *तेजस्वी* थी, कि कोई भी, उससे *विवाह* माँगने का, साहस नहीं करता था।",
            "तब पिता ने कहा, *अपना पति, तुम स्वयं चुनो*।",
            "सावित्री, *स्वर्ण रथ* में, मंत्रियों के साथ, *आश्रमों* और वनों में गई।"]),
 ("satyavan",["लौटकर उसने बताया, मैंने, *सत्यवान* को चुना है।",
              "सत्यवान, *शाल्व देश* के राजा, *द्युमत्सेन* के पुत्र थे।",
              "द्युमत्सेन, *अंधे* हो गए थे, और एक *शत्रु* ने, उनका राज्य छीन लिया था।",
              "अब वे, पत्नी और पुत्र के साथ, *वन* में रहते थे।"]),
 ("narada",["उस समय, *नारद मुनि* भी, वहाँ थे।",
            "नारद ने कहा, सत्यवान, *गुणवान* हैं।",
            "पर उनमें, *एक ही दोष* है।",
            "आज से *एक वर्ष* बाद, उनकी *मृत्यु* हो जाएगी।"]),
 ("firm",["पिता ने कहा, *कोई दूसरा* पति चुन लो।",
          "सावित्री ने कहा, उनकी आयु *लंबी* हो, या *छोटी*,",
          "मैंने, *एक बार*, उन्हें पति चुन लिया है।",
          "नारद ने भी, उसकी *दृढ़ता* को सराहा, और *विवाह* हो गया।"]),
 ("hermit",["सावित्री ने, *गहने* उतार दिए, और *वल्कल* पहन लिए।",
            "वह, सास-ससुर और पति की, *सेवा* करती रही।",
            "पर नारद की बात, उसके मन में, *दिन-रात* रहती थी।"]),
 ("fast",["जब *चार दिन* बचे, तो उसने, *तीन रात* का *व्रत* लिया।",
          "वह, *दिन-रात*, *खड़ी* रही।"]),
 ("forest",["चौथे दिन, सत्यवान, *कुल्हाड़ी* लेकर, *लकड़ी* काटने, वन में चले।",
            "सावित्री भी, *साथ* गई।",
            "लकड़ी काटते हुए, सत्यवान के *सिर में दर्द* हुआ।",
            "वे, सावित्री की *गोद* में, *सिर रखकर*, लेट गए।"]),
 ("yama",["तभी, *लाल वस्त्र* और *मुकुट* पहने, एक *तेजस्वी पुरुष* प्रकट हुए।",
          "रंग *साँवला*, आँखें *लाल*, और हाथ में *पाश*।",
          "वे थे, *यमराज*।",
          "उन्होंने, सत्यवान के शरीर से, *अँगूठे भर* का पुरुष, *पाश* में बाँधकर, खींच लिया।",
          "और *दक्षिण दिशा* की ओर, चल पड़े।"]),
 ("follow",["सावित्री, उनके *पीछे-पीछे* चल पड़ी।",
            "यमराज ने कहा, *लौट जाओ*।",
            "सावित्री ने कहा, जहाँ मेरे *पति* को ले जाया जा रहा है, मैं भी, *वहीं* जाऊँगी।",
            "*भाग 2*, *आज शाम*।"]),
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
