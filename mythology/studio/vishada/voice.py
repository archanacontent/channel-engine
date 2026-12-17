import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Arjuna drops his bow, 18 Dec 2026 AM.
# Bhagavad Gita ch. 1 (Bhishma Parva, KMG section XXV, sacred-texts.com; Gita verse numbers per holy-bhagavad-gita.org):
# 1.1 Dhritarashtra asks Sanjaya what his sons and the Pandavas did at Kurukshetra. 1.14-15 on a great chariot yoked to
# white horses, Krishna blows Panchajanya, Arjuna Devadatta. 1.20 Arjuna is kapidhvaja (Hanuman on the banner), lifts his
# bow. 1.21-22 asks Krishna to place the chariot between the two armies so he can see whom he must fight. 1.24-25 Krishna
# places it before Bhishma and Drona. 1.26 Arjuna sees fathers, grandfathers, teachers, maternal uncles, brothers, sons,
# grandsons, friends, fathers-in-law. 1.28-30 mouth dries, body trembles, hair stands on end, Gandiva slips, skin burns.
# 1.32 no desire for victory, kingdom or pleasures. 1.35 not even for the three worlds. 1.47 casts aside bow and arrows
# and sits down in the chariot. 2.9 "na yotsya" (I will not fight) and falls silent. 2.10 Krishna, as if smiling, speaks.
SAYFIX={}
SCRIPT=[
 ("hook",["कुरुक्षेत्र में, *अर्जुन* ने लड़ने से *मना* क्यों किया?"]),
 ("field",["*भगवद गीता* के *पहले अध्याय* में, *धृतराष्ट्र*, *संजय* से पूछते हैं, कि कुरुक्षेत्र में क्या हुआ।",
           "दोनों सेनाएँ, *आमने-सामने* खड़ी हैं।"]),
 ("conch",["*सफ़ेद घोड़ों* वाले रथ पर, श्रीकृष्ण *पांचजन्य* शंख बजाते हैं, और अर्जुन *देवदत्त*।",
           "अर्जुन के रथ की *ध्वजा* पर, *हनुमान जी* हैं।"]),
 ("ask",["अर्जुन *धनुष* उठाकर कहते हैं, मेरा रथ, *दोनों सेनाओं के बीच* ले चलो।",
         "मैं देखना चाहता हूँ, मुझे किन से *लड़ना* है।"]),
 ("see",["श्रीकृष्ण रथ को, *भीष्म* और *द्रोण* के सामने खड़ा करते हैं।",
         "सामने अर्जुन देखते हैं, *दादा*, *गुरु*, *मामा*, *भाई*, *बेटे*, *पोते*, ससुर और *मित्र*।"]),
 ("body",["अर्जुन का *मुँह सूख* जाता है, शरीर *काँपने* लगता है, और *रोंगटे* खड़े हो जाते हैं।",
          "हाथ से *गांडीव* धनुष *फिसलने* लगता है, और *त्वचा* जलने लगती है।"]),
 ("refuse",["वे कहते हैं, हे कृष्ण, मुझे न *जीत* चाहिए, न *राज्य*, न *सुख*।",
            "अपनों को मारकर, *तीनों लोकों* का राज्य भी मिले, तो भी नहीं।"]),
 ("sit",["पहले अध्याय के *आख़िरी श्लोक* में, अर्जुन *धनुष* और *बाण* छोड़कर, रथ में *बैठ* जाते हैं।",
         "दूसरे अध्याय में वे साफ़ कहते हैं, *मैं नहीं लड़ूँगा*, और *चुप* हो जाते हैं।"]),
 ("end",["तब श्रीकृष्ण *मुस्कुराते* हुए बोलते हैं।",
         "और यहीं से शुरू होता है, *गीता का उपदेश*।"]),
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
