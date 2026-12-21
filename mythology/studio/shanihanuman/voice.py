import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Hanuman and Shani, 22 Dec 2026 PM. Folk tradition, not scripture: every beat is told as कथा / मान्यता.
# Checked against hindu-blog.com (2009/11 hanuman-and-shani-story-of-why) and astrotalk.com (why-did-king-ravana-once-
# capture-all-the-9-planets): Ravana kept the planets face down under his feet; Narada advised him to step on their
# chests; Shani's gaze fell on Ravana's face; Ravana shut Shani in a sealed dark cell / closed cage. Years later Hanuman,
# in Lanka on Rama's errand to find Sita, freed him. Shani said he must trouble Hanuman, starting on his head; Hanuman
# agreed; Hanuman struck boulders and trees with his head while fighting, it hurt Shani, who left. Shani said Hanuman was
# the one he could not trouble and offered a boon; Hanuman asked that Shani never trouble his devotees.
# Saturday link: hindu-blog.com (people worship Hanuman on Saturdays to ease Shani's influence) and thedailyjagran.com
# (Shani promised that Hanuman's devotees who worship on Saturday are spared). Oil versions differ between sources: left out.
SAYFIX={}
SCRIPT=[
 ("hook",["*शनिवार* को *हनुमान जी* की पूजा क्यों होती है?", "और *शनि देव* ने हनुमान जी को कौन सा *वचन* दिया?"]),
 ("folk",["यह *लोक परंपरा* की कथा है, और इसके कई रूप मिलते हैं।", "एक लोकप्रिय रूप यह है।"]),
 ("ravana",["मान्यता है कि लंका के राजा *रावण* ने, *नवग्रहों* को *बंदी* बना लिया था।",
            "वह उन्हें *औंधे मुँह* लिटाकर, उनकी *पीठ* पर पैर रखता था।"]),
 ("narada",["तब *नारद मुनि* ने रावण से कहा, ग्रहों की *छाती* पर पैर रखो।",
            "रावण ने ग्रहों को *पलटा*, और *शनि की दृष्टि*, सीधे रावण के *चेहरे* पर पड़ी।"]),
 ("prison",["क्रोधित रावण ने, शनि देव को एक *बंद अँधेरी कोठरी* में डाल दिया।"]),
 ("lanka",["बरसों बाद, *हनुमान जी*, *सीता* माता की खोज में *लंका* पहुँचे।",
           "वहाँ उन्होंने कोठरी तोड़ी, और शनि देव को *मुक्त* कराया।"]),
 ("head",["कथा है कि शनि देव ने कहा, मेरी दृष्टि जिस पर पड़ती है, उसे *कष्ट* मिलता है।",
          "अब मैं आपके *सिर* पर बैठूँगा।", "हनुमान जी ने कहा, *ठीक है*।"]),
 ("rocks",["फिर हनुमान जी, राक्षसों से लड़ते हुए, अपने सिर से *चट्टानें* और *पेड़* तोड़ने लगे।",
           "सिर पर बैठे शनि देव को *चोट* लगने लगी, और वे *उतर गए*।"]),
 ("vow",["शनि देव ने कहा, आप ही वह हैं, जिन्हें मैं *कष्ट नहीं दे सकता*।", "*वर* माँगिए।",
         "हनुमान जी ने माँगा, मेरे *भक्तों* को आप कभी कष्ट न दें।", "शनि देव ने *वचन* दे दिया।"]),
 ("answer",["*शनिवार*, शनि देव का दिन है।",
            "इसलिए मान्यता है कि शनिवार को *हनुमान जी* की पूजा करने से, *शनि* का कष्ट नहीं सताता।"]),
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
