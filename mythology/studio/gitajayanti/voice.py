import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Gita Jayanti, Part 1, 20 Dec 2026 AM. Ekadashi tithi 19 Dec 22:09 to 20 Dec 20:15 IST (Prokerala, Ujjain); Gita Jayanti
# and Mokshada Ekadashi on 20 Dec in India (Prokerala, Daily Jagran citing Drik Panchang).
# Gita Jayanti on Margashirsha Shukla Ekadashi: tradition (मान्यता). 18 chapters, 700 verses, part of Bhishma Parva
# (New World Encyclopedia; 700 in the recension Shankara commented on).
# Gita 1.47 Arjuna sets down bow and arrows. 2.7 he is confused about his duty and asks Krishna, as his disciple, to
# say what is best (holy-bhagavad-gita.org). 2.20 the self is never born and never dies. 2.22 worn-out clothes and
# new ones (shlokam.org). 2.47 karmany evadhikaras te ma phaleshu kadachana; right to action, not to its fruits, no
# attachment to inaction (vedabase, shlokam.org). 18.73 Arjuna: my delusion is gone, I am free of doubt and will act on
# your word (holy-bhagavad-gita.org). Part 2 (Vishwaroop, ch. 11) posts 21 Dec AM.
SAYFIX={}
SCRIPT=[
 ("hook",["युद्ध के मैदान में दिया गया एक उपदेश, आज भी क्यों पढ़ा जाता है?"]),
 ("day",["*मान्यता* है, कि *मार्गशीर्ष* महीने की *शुक्ल एकादशी* को, श्रीकृष्ण ने अर्जुन को *गीता* का उपदेश दिया था।",
         "इसीलिए आज, *गीता जयंती* मनाई जाती है।"]),
 ("book",["*भगवद गीता*, *महाभारत* के *भीष्म पर्व* का हिस्सा है।",
          "इसमें *अठारह अध्याय*, और *सात सौ श्लोक* हैं।"]),
 ("doubt",["कुरुक्षेत्र में, *अपनों* को सामने देखकर, अर्जुन *धनुष* रख देते हैं।",
           "उन्हें समझ नहीं आता, कि उनका *धर्म* क्या है।"]),
 ("disciple",["दूसरे अध्याय में, अर्जुन कहते हैं, मैं आपका *शिष्य* हूँ।",
              "मुझे *साफ़* बताइए, कि मेरे लिए क्या *सही* है।"]),
 ("soul",["श्रीकृष्ण कहते हैं, *आत्मा* न कभी *जन्म* लेती है, न कभी *मरती* है।",
          "जैसे इंसान *पुराने कपड़े* छोड़कर, *नए* पहनता है, वैसे ही आत्मा, पुराना *शरीर* छोड़कर, नया शरीर लेती है।"]),
 ("karma",["फिर आता है यह श्लोक, *कर्मण्येवाधिकारस्ते*, *मा फलेषु* कदाचन।",
           "यानी, तुम्हारा अधिकार सिर्फ़ *कर्म* पर है, उसके *फल* पर नहीं।",
           "और कर्म *न करने* से भी, *मोह* मत रखो।"]),
 ("why",["अर्जुन का सवाल था, जब मन *उलझ* जाए, तब क्या करें?",
         "यही सवाल, आज भी *हर इंसान* के सामने आता है।"]),
 ("end",["अठारहवें अध्याय के अंत में, अर्जुन कहते हैं, मेरा *मोह* नष्ट हो गया, अब मैं *संदेह* से मुक्त हूँ।",
         "मैं आपके *वचन* का पालन करूँगा।",
         "*भाग 2*: कल।"]),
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
