import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Parashurama and Ganesha's tusk, 26 Dec 2026 PM.
# Brahmanda Purana, Parashurama narrative (Tagare tr., chapters 41 to 43): after defeating Kartavirya Arjuna,
# Parashurama goes to Kailasha to bow to Shiva; Shiva is resting with Uma and Ganesha asks him to wait;
# words, then a hand fight; Skanda separates them; Ganesha lifts him, carries him through the worlds and throws him into water.
# Ch. 42.1-3: humiliated, Rama throws his axe; Ganesha, knowing it was given by his father and not wanting it wasted,
# receives it on his left tusk. 42.4-5 the tusk falls covered in blood, the earth shakes. 42.10-17 Parvati, angry,
# says she will leave. 42.17b-56 and ch. 43: Krishna comes with Radha and reconciles all; 43.32 Rama goes home in joy.
# Brahmavaivarta Purana (Ganapati Khanda): same episode; Ganesha wraps him in his trunk, shows him many worlds,
# flings him into the ocean; the axe gifted by Shiva breaks the tusk.
# Variants (labelled कथा): Ganesha breaks his own tusk to write the Mahabharata, or throws it at the moon.
# "Ekadanta from this day" is not stated in the chapters read: labelled मान्यता है.
SCRIPT=[
 ("hook",["गणेश जी का *एक दाँत* किसने तोड़ा? और वे *एकदंत* क्यों कहलाते हैं?"]),
 ("intro",["*ब्रह्मांड पुराण* में कथा है, *कार्तवीर्य अर्जुन* को हराने के बाद,",
           "*परशुराम*, शिव जी को *प्रणाम* करने, कैलाश पहुँचे।"]),
 ("door",["उस समय शिव जी, देवी पार्वती के साथ, *विश्राम* कर रहे थे।",
          "द्वार पर खड़े *गणेश जी* ने, परशुराम को रोका, और कहा, थोड़ी देर *रुकिए*।"]),
 ("fight",["परशुराम नहीं माने, और *भीतर* जाने लगे।",
           "पहले *बहस* हुई, फिर दोनों में, *हाथापाई* होने लगी।",
           "*कार्तिकेय* ने बीच में आकर, दोनों को अलग किया।"]),
 ("whirl",["पर झगड़ा फिर बढ़ा।",
           "*ब्रह्मवैवर्त पुराण* के अनुसार, गणेश जी ने परशुराम को, *सूँड़* में उठाया,",
           "कई *लोक* घुमाए, और *समुद्र* में फेंक दिया।"]),
 ("axe",["क्रोधित परशुराम ने, अपना *परशु*, गणेश जी पर फेंका।",
         "यह परशु, *शिव जी* ने ही, उन्हें दिया था।"]),
 ("tusk",["गणेश जी जानते थे, कि यह *पिता का दिया* अस्त्र है।",
          "वह *व्यर्थ* न जाए, इसलिए उन्होंने, उसे अपने *बाएँ दाँत* पर झेल लिया।"]),
 ("fall",["दाँत कटकर *ज़मीन* पर गिरा, और *धरती काँप* उठी।"]),
 ("parvati",["यह देखकर, *देवी पार्वती* बहुत क्रोधित हुईं,",
             "और *कैलाश छोड़ने* की बात कहने लगीं।"]),
 ("krishna",["तब *श्रीकृष्ण*, राधा जी के साथ आए, और सबको *शांत* किया।",
             "अंत में परशुराम, सबका *आशीर्वाद* लेकर, खुशी से लौट गए।"]),
 ("end",["*मान्यता है*, तभी से गणेश जी, *एकदंत* कहलाए।",
         "कुछ और कथाओं में, गणेश जी ने खुद, अपना दाँत तोड़ा,",
         "कहीं *महाभारत* लिखने के लिए, तो कहीं *चंद्रमा* पर फेंकने के लिए।",
         "*पुराण कथा*।"]),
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
