import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Kubera's feast, 29 Dec 2026 PM. Folk tradition, no Purana source: told as कथा throughout.
# Checked against: Amar Chitra Katha "How Kubera Learnt Humility"; Vedantu "Ganesha and Kubera";
# Indianetzone "Legend of Lord Ganesha and Kubera". Common core used here: Kubera, proud of his wealth, holds a grand
# feast and invites Shiva and Parvati; they send Ganesha instead; Kubera thinks one child can't eat much (Indianetzone);
# Ganesha eats everything and asks for more; in some tellings he eats the plates and furnishings too (Vedantu,
# Indianetzone); Kubera asks Shiva for help; Shiva gives a handful of roasted / puffed rice to offer with love and
# humility (ACK, Vedantu); Ganesha is satisfied; Kubera's pride breaks and he asks forgiveness (ACK, Indianetzone).
# Left out: details found in only one telling (Ganesha threatening to eat Kubera, the 500 dishes).
SCRIPT=[
 ("hook",["*कुबेर* के *भोज* में, *गणेश जी* ने, *सब कुछ* क्यों खा लिया? और उनकी *भूख*, आखिर किस चीज़ से मिटी?"]),
 ("intro",["यह कथा, किसी *पुराण* से नहीं, *लोक परंपरा* से आती है, और कई रूपों में सुनाई जाती है।"]),
 ("kubera",["*कुबेर*, धन के देवता, और उनकी नगरी, *अलकापुरी*।",
            "कथा है कि, कुबेर को, अपने *धन* पर, बड़ा *अभिमान* हो गया।"]),
 ("invite",["अपना *वैभव* दिखाने के लिए, उन्होंने एक *भव्य भोज* रखा।",
            "और *कैलाश* जाकर, *शिव जी* और *पार्वती जी* को न्योता दिया।"]),
 ("send",["शिव जी, कुबेर का अभिमान *समझ* गए।",
          "बोले, हम नहीं आ पाएँगे, पर हमारा पुत्र, *गणेश*, आएगा।",
          "कुबेर ने सोचा, एक *बालक*, कितना ही खाएगा?"]),
 ("feast",["भोज में, गणेश जी ने, *पहला थाल* खाया, फिर *दूसरा*, फिर *पूरी रसोई*।",
           "रसोइए *नया भोजन* बनाते, और गणेश जी, वह भी खा जाते।"]),
 ("more",["कुछ कथाओं में तो, गणेश जी, महल के *बर्तन* और *सामान* भी खाने लगे।",
          "और बोले, मुझे *अभी भी भूख* लगी है।"]),
 ("run",["घबराए *कुबेर*, *कैलाश* पहुँचे, और शिव जी से *सहायता* माँगी।"]),
 ("rice",["शिव जी ने, कुबेर को, *मुट्ठी भर* भुने हुए *चावल* दिए।",
          "बोले, इसे *अभिमान* से नहीं, *प्रेम* और *विनम्रता* से खिलाना।"]),
 ("full",["कुबेर ने, वही मुट्ठी भर चावल, प्रेम से, गणेश जी को खिलाए।",
          "और गणेश जी की भूख, उसी पल *शांत* हो गई।"]),
 ("end",["कुबेर ने, गणेश जी से *क्षमा* माँगी, और उनका *अभिमान* टूट गया।",
         "*भूख*, भोजन के ढेर से नहीं, *भाव* से मिटती है।"]),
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
