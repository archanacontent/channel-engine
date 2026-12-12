import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Vinayaka Chaturthi, 13 Dec 2026 AM. Scripture: Shiva Purana, Rudra Samhita, Kumara Khanda, chapters 19 and 20.
# 19: Shiva and Parvati think of their sons' marriages; whoever goes round the earth and returns first marries first.
# 19.19 Kartikeya sets out at once. 19.26 Ganesha circles his parents seven times and bows seven times.
# 19.39-42 worshipping and circling one's parents gives the merit of circling the earth. 19.45 else the Vedas and
# Shastras would be declared false. 19.50 parents: what you said is true. 20.2,13 marries Siddhi and Buddhi, daughters
# of Prajapati Vishvarupa. 20.8,14 sons Kshema and Labha. 20: Kartikeya returns, is hurt, goes to Krauncha mountain.
# Date: Margashirsha Shukla Chaturthi, Sunday 13 Dec 2026 (udaya tithi), Navbharat Live and Prokerala.
SCRIPT=[
 ("hook",["गणेश जी ने, पूरी पृथ्वी की परिक्रमा किए बिना, यह *दौड़* कैसे जीत ली?"]),
 ("intro",["*शिव पुराण* की रुद्र संहिता में कथा है।",
           "शिव जी और पार्वती जी, अपने दोनों पुत्रों, *गणेश* और *कार्तिकेय* के, *विवाह* की सोच रहे थे।",
           "दोनों भाई चाहते थे, कि पहले *मेरा* विवाह हो।"]),
 ("rule",["तब माता-पिता ने कहा, जो पूरी *पृथ्वी* की परिक्रमा करके, *पहले* लौटेगा, उसी का विवाह पहले होगा।"]),
 ("kartik",["यह सुनते ही, कार्तिकेय, अपने *मोर* पर बैठकर, *तुरंत* निकल पड़े।"]),
 ("think",["गणेश जी का वाहन, एक छोटा सा *मूषक* था।",
           "वे वहीं रुके, और *सोचने* लगे।"]),
 ("circle",["फिर वे माता-पिता के सामने आए, उनकी *सात बार* परिक्रमा की, और *सात बार* प्रणाम किया।"]),
 ("reason",["गणेश जी बोले, शास्त्र कहते हैं, जो *माता-पिता* की पूजा और परिक्रमा करता है, उसे *पृथ्वी* की परिक्रमा का फल मिलता है।",
            "अगर यह न माना जाए, तो *वेद* और *शास्त्र*, झूठे ठहरेंगे।"]),
 ("agree",["शिव जी और पार्वती जी *प्रसन्न* हुए, और बोले, तुमने *सच* कहा है।"]),
 ("wedding",["प्रजापति *विश्वरूप* की दो पुत्रियों, *सिद्धि* और *बुद्धि* से, गणेश जी का विवाह हुआ।",
             "आगे चलकर, उनके दो पुत्र हुए, *क्षेम* और *लाभ*।"]),
 ("back",["पृथ्वी घूमकर, कार्तिकेय *लौटे*, तब तक विवाह हो चुका था।",
          "वे *दुखी* होकर, *क्रौंच पर्वत* पर चले गए।"]),
 ("today",["आज मार्गशीर्ष शुक्ल चतुर्थी है, *विनायक चतुर्थी*।",
           "*विनायक चतुर्थी* की शुभकामनाएँ।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।])\s+',line)
    return [p.strip() for p in parts if p.strip()]

if __name__=='__main__':
    k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
    for scene,sents in SCRIPT:
        sc={'scene':scene,'start':t,'caps':[]}
        for i,line in enumerate(sents):
            say=line.replace('*','').replace('ॐ','ओम')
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
