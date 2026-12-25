import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Kumbhakarna's sleep, 26 Dec 2026 AM.
# Valmiki Ramayana, Yuddha Kanda 61 (Vibhishana tells Rama): 61.13 soon after birth, hungry, he ate thousands of
# creatures; 61.14-18 people go to Indra, Indra strikes him with the vajra, he pulls a tusk from Airavata and strikes
# Indra's chest; 61.19-21 gods go to Brahma; 61.24 Brahma: from today you will sleep like the dead; 61.25-27 Ravana
# pleads, asks that a time be fixed for sleep and waking; 61.28 he will sleep six months and wake for one day.
# Uttara Kanda 10: 10.31-34 gods ask Brahma not to give Kumbhakarna a boon, he has eaten sages and men;
# 10.35-38 Brahma thinks of Saraswati, she enters; 10.39 "svaptum varshany anekani" (I wish to sleep many years);
# 10.41 he grieves, "what word has fallen from my mouth today?"
# Yuddha Kanda 60.30-54: rakshasas pile food, blow conches, beat drums, and a thousand elephants run over him till he wakes.
# Indrasana / Nidrasana slip is not in Valmiki: labelled कथा है, लोक कथा.
SCRIPT=[
 ("hook",["कुंभकर्ण *छह महीने* क्यों सोता था? और *वाल्मीकि रामायण*, इसका क्या कारण बताती है?"]),
 ("intro",["*वाल्मीकि रामायण* के युद्धकांड में, *विभीषण*, श्रीराम को, कुंभकर्ण की कथा सुनाते हैं।"]),
 ("born",["जन्म लेते ही, *भूख* से व्याकुल होकर, कुंभकर्ण ने, *हज़ारों प्राणियों* को खा लिया।"]),
 ("indra",["डरे हुए लोग, *इंद्र* की शरण में गए।",
           "इंद्र ने कुंभकर्ण पर, अपना *वज्र* चलाया।"]),
 ("airavata",["तब कुंभकर्ण ने, *ऐरावत* हाथी का, एक *दाँत* उखाड़ लिया,",
              "और उसी से, इंद्र की *छाती* पर वार किया।"]),
 ("curse",["देवता, *ब्रह्मा जी* के पास पहुँचे।",
           "ब्रह्मा जी ने श्राप दिया, आज से तुम, *मरे हुए* की तरह सोते रहोगे।"]),
 ("plea",["तब *रावण* ने विनती की, कि उसके सोने और *जागने* का, कोई समय तय कर दें।"]),
 ("six",["ब्रह्मा जी बोले, यह *छह महीने* सोएगा, और *एक दिन* जागेगा।"]),
 ("uttara",["*उत्तरकांड* में, एक और कथा है।",
            "तप के बाद, जब ब्रह्मा जी *वर* देने आए, तो देवताओं ने कहा,",
            "इसने *ऋषियों* और मनुष्यों को खाया है, इसे वर न दें।"]),
 ("saraswati",["तब ब्रह्मा जी ने, *देवी सरस्वती* को याद किया, और वे कुंभकर्ण की *वाणी* में आ गईं।",
               "कुंभकर्ण ने माँगा, मैं *अनेक वर्षों* तक सोना चाहता हूँ।",
               "ब्रह्मा जी ने कहा, *ऐसा ही हो*।"]),
 ("regret",["बाद में कुंभकर्ण, *दुखी* होकर सोचने लगा,",
            "आज मेरे मुँह से, यह *कैसी बात* निकल गई?"]),
 ("folk",["*कथा है*, कि वह *इंद्रासन* माँगना चाहता था, पर मुँह से *निद्रासन* निकल गया।",
          "यह बात, *लोक कथा* में मिलती है, वाल्मीकि रामायण में नहीं।"]),
 ("wake",["युद्ध के समय, रावण ने उसे *जगवाया*।",
          "राक्षसों ने *शंख* और *नगाड़े* बजाए,",
          "और *हज़ार हाथी* उसके शरीर पर दौड़ाए, तब जाकर, उसकी नींद खुली।",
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
