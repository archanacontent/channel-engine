import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Rameswaram, 27 Dec 2026 PM.
# Ramcharitmanas, Lanka Kand, doha 1 to 3 (bhaktibharat.com, ramcharit.in): vanaras bring rocks, Nala and Nila place
# them; ch.2 "करिहउँ इहाँ संभु थापना। मोरे हृदयँ परम कलपना"; ch.3 Sugriva sends messengers, the best sages come,
# the linga is installed and worshipped, "सिव समान प्रिय मोहि न दूजा"; ch.4 "सिव द्रोही मम भगत कहावा। सो नर सपनेहुँ
# मोहि न पावा"; after doha 2, ch.1 "जे रामेस्वर दरसनु करिहहिं। ते तनु तजि मम लोक सिधरिहहिं"।
# Temple tradition (Tamil Nadu Tourism, Incredible India, Wikipedia Ramanathaswamy Temple; brahmahatya per Wikipedia
# Brahmahatya citing Hiltebeitel): after the war Rama wants to atone; Hanuman sent for a linga, delayed; Sita makes a
# sand linga (Ramalingam), Rama worships it; Hanuman's linga from Kailash is the Vishwalingam, worshipped first by
# Rama's instruction, still followed. Labelled मान्यता है / मंदिर की परंपरा.
# Rameswaram is one of the twelve Jyotirlingas (Wikipedia).
SCRIPT=[
 ("hook",["श्रीराम ने लंका जाने से पहले, *शिवलिंग* क्यों स्थापित किया? और रामेश्वरम में, *दो शिवलिंग* क्यों हैं?"]),
 ("intro",["*तुलसीदास जी* के *रामचरितमानस* में, लंकाकांड की शुरुआत, इसी कथा से होती है।"]),
 ("setu",["समुद्र किनारे, वानर, बड़े-बड़े *पत्थर* लाने लगे,",
          "और *नल और नील*, उनसे *सेतु* बनाने लगे।"]),
 ("wish",["तब श्रीराम ने कहा,",
          "मैं यहाँ, *भगवान शिव* की स्थापना करूँगा, यह मेरे मन की *गहरी इच्छा* है।"]),
 ("munis",["*सुग्रीव* ने दूत भेजे, और वे *श्रेष्ठ मुनियों* को बुला लाए।",
           "विधि से *शिवलिंग* स्थापित हुआ, और उसकी *पूजा* हुई।"]),
 ("dear",["श्रीराम बोले, *शिव के समान*, मुझे कोई *प्रिय* नहीं।",
          "जो शिव से *द्रोह* करे, और मेरा भक्त कहलाए, वह मुझे *सपने में भी* नहीं पाता।"]),
 ("darshan",["और जो *रामेश्वर* के दर्शन करेगा, वह शरीर छोड़कर, *मेरे लोक* में जाएगा।"]),
 ("temple",["पर *रामेश्वरम मंदिर* की परंपरा, एक और कथा बताती है।",
            "*मान्यता है*, कि रावण वध के बाद, श्रीराम, उस पाप का *प्रायश्चित* करना चाहते थे,",
            "क्योंकि रावण, *ब्राह्मण* कुल का था।"]),
 ("hanuman",["उन्होंने *हनुमान जी* को, *शिवलिंग* लाने भेजा।",
             "पर हनुमान जी को, लौटने में *देर* हो गई।"]),
 ("sand",["तब *सीता जी* ने, समुद्र की *रेत* से, शिवलिंग बनाया,",
          "और श्रीराम ने, उसी की *पूजा* की।",
          "यही *रामलिंगम* कहलाता है।"]),
 ("vishwa",["हनुमान जी, *कैलाश* से जो लिंग लाए, वह *विश्वलिंगम* कहलाया।",
            "श्रीराम ने कहा, पहले *विश्वलिंगम* की पूजा होगी।",
            "यह परंपरा, मंदिर में *आज भी* चलती है।"]),
 ("end",["रामेश्वरम, *बारह ज्योतिर्लिंगों* में से एक है।",
         "*मंदिर कथा*।"]),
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
