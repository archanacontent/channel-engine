import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Datta Jayanti: Anasuya's test, 23 Dec 2026 AM. Date: Drik Panchang (Dattatreya Jayanti, Wed 23 Dec 2026, Margashirsha Purnima).
# Scripture beats: Bhagavata Purana 4.1.15 to 4.1.33 (vedabase.io): Atri and Anasuya go to the Riksha mountain by the river
# Nirvindhya; Atri stands on one leg for a hundred years; Brahma, Vishnu and Shiva appear; their portions are born as
# Soma (Brahma), Dattatreya (Vishnu) and Durvasa (Shiva).
# Folk beats (told as कथा): en.wikipedia.org/wiki/Anasuya, "a legend that is not featured in the primary Puranas":
# Narada praises Anasuya before Saraswati, Lakshmi and Parvati; they ask the Trimurti to test her; the three come as
# sages while Atri is bathing and ask her to serve food without clothes; she sprinkles water and turns them into infants,
# feeds them, in some versions puts them in a cradle; the goddesses come and ask for their husbands back; she restores
# them; the Trimurti offer a boon and she asks that they be born as her sons. Some traditions: one three-headed Dattatreya.
# Festival: en.wikipedia.org/wiki/Datta_Jayanti (Margashirsha Purnima, especially Maharashtra).
SAYFIX={}
SCRIPT=[
 ("hook",["*त्रिदेव* एक साथ *नन्हे बालक* कैसे बन गए?", "और क्या है *दत्त जयंती* का महत्व?"]),
 ("tapas",["*भागवत पुराण* के चौथे स्कंध में, *अत्रि मुनि* और उनकी पत्नी *अनसूया* की कथा आती है।",
           "अत्रि मुनि ने *ऋक्ष पर्वत* पर, *निर्विंध्या* नदी के पास, कठोर *तप* किया।",
           "वे सौ वर्ष तक, *एक पैर* पर खड़े रहे।"]),
 ("appear",["तब *ब्रह्मा*, *विष्णु* और *महेश*, तीनों उनके आश्रम में *प्रकट* हुए।",
            "उन्होंने कहा, हमारे *अंश*, तुम्हारे *पुत्र* बनकर जन्म लेंगे।"]),
 ("folk",["बालक बनने वाली कथा, *लोक परंपरा* में मिलती है, और इसके कई रूप हैं।"]),
 ("narada",["कथा है कि *नारद मुनि* ने, *सरस्वती*, *लक्ष्मी* और *पार्वती* के सामने, अनसूया के *पतिव्रत* की बहुत *प्रशंसा* की।",
            "तब तीनों देवियों ने, अपने पतियों से अनसूया की *परीक्षा* लेने को कहा।"]),
 ("test",["जब अत्रि मुनि *स्नान* के लिए गए थे, तब त्रिदेव *साधु* बनकर आश्रम पहुँचे।",
          "उन्होंने *भोजन* माँगा, और एक कठिन *शर्त* रखी।",
          "कि अनसूया *बिना वस्त्र* के भोजन परोसें।"]),
 ("water",["अनसूया ने ध्यान किया, और तीनों साधुओं पर *जल* छिड़का।",
           "उसी पल, तीनों देव *नन्हे बालक* बन गए।",
           "अनसूया ने *माँ* की तरह उन्हें भोजन कराया, और *पालने* में सुला दिया।"]),
 ("devis",["जब देवियाँ अपने पतियों को खोजती हुई आश्रम आईं, तो उन्होंने अनसूया से *विनती* की।",
           "अनसूया ने त्रिदेव को, उनका *असली रूप* लौटा दिया।"]),
 ("boon",["प्रसन्न होकर त्रिदेव ने, *वर* माँगने को कहा।",
          "अनसूया ने माँगा, आप तीनों मेरे *पुत्र* बनकर जन्म लें।"]),
 ("sons",["भागवत पुराण के अनुसार, ब्रह्मा के अंश से *सोम*, विष्णु के अंश से *दत्तात्रेय*, और शिव के अंश से *दुर्वासा* जन्मे।",
          "कई परंपराओं में, *तीन मुख* वाले दत्तात्रेय को, त्रिदेव का *एक रूप* माना जाता है।"]),
 ("answer",["*मार्गशीर्ष पूर्णिमा* को, इन्हीं *दत्तात्रेय* का जन्म, *दत्त जयंती* के रूप में मनाया जाता है।"]),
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
