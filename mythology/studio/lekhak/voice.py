import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ganesha writes the Mahabharata, 13 Dec 2026 PM. Mahabharata, Adi Parva, chapter 1 of the vulgate (Ganguli translation).
# Vyasa has composed the poem and wonders how to teach it; Brahma appears: "Let Ganesa be thought of for the purpose
# of writing the poem." Ganesha: "provided my pen do not for a moment cease writing." Vyasa: "Wherever there be anything
# you dost not comprehend, cease to continue writing." Ganesha, though omniscient, pauses to work out the knotted verses;
# meanwhile Vyasa composes more. Sauti: "I am acquainted with eight thousand and eight hundred verses, and so is Suka,
# and perhaps Sanjaya." The Critical Edition (BORI, Pune) does not keep the episode in its main text.
SCRIPT=[
 ("hook",["महाभारत लिखने से पहले, गणेश जी ने क्या *शर्त* रखी?",
          "और व्यास जी ने, उसका *तोड़* कैसे निकाला?"]),
 ("intro",["*महाभारत* के आदि पर्व के, पहले अध्याय में, यह कथा मिलती है।",
           "महर्षि *व्यास* ने, मन ही मन, एक विशाल *काव्य* रच लिया था।"]),
 ("brahma",["वे सोच रहे थे, इसे *संसार* तक कैसे पहुँचाएँ।",
            "तब *ब्रह्मा जी* प्रकट हुए, और बोले, इसे लिखने के लिए, *गणेश जी* का स्मरण करो।"]),
 ("arrive",["व्यास जी ने *स्मरण* किया, और गणेश जी आ गए।"]),
 ("cond1",["गणेश जी बोले, मैं *लिखूँगा*, पर मेरी *लेखनी*, एक पल के लिए भी, *नहीं रुकनी* चाहिए।"]),
 ("cond2",["व्यास जी बोले, ठीक है, पर जहाँ *अर्थ* समझ न आए, वहाँ आप *लिखना रोक* दें।",
           "गणेश जी *मान* गए।"]),
 ("knots",["व्यास जी ने, बीच बीच में, ऐसे *कठिन श्लोक* रचे, कि सब कुछ जानने वाले गणेश जी को भी, उनका अर्थ समझने में, *एक पल* ठहरना पड़ता।",
           "उसी बीच, व्यास जी, आगे के *ढेरों* श्लोक रच लेते।"]),
 ("count",["सौति कहते हैं, ऐसे *आठ हज़ार आठ सौ* श्लोक, मैं जानता हूँ, *शुक* जानते हैं, और शायद *संजय*।"]),
 ("edition",["पुणे के *भंडारकर संस्थान* ने, जब महाभारत का *समीक्षित संस्करण* तैयार किया, तो इस प्रसंग को, बाद में जुड़ा अंश मानकर, *मुख्य पाठ* में नहीं रखा।"]),
 ("end",["फिर भी परंपरा में, गणेश जी, महाभारत के *लेखक* के रूप में पूजे जाते हैं।",
         "*महाभारत कथा*।"]),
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
