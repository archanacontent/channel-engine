import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ayyappa, Part 3/14: the Irumudi. 3 Jan 2027 AM. Sabarimala tradition, not scripture.
#  Kerala Tourism, Sabarimala rituals (keralatourism.org/sabarimala/rituals): Irumudi kettu is a small bag with two
#   compartments; front munmudi holds offerings and pooja items, back pinmudi the devotee's belongings. Kettunirakkal on
#   the eve of the visit under a Guru Swamy; ghee filled into a coconut after the water is drained, "the draining out of
#   worldly pleasures and replacing them with spiritual thoughts". No devotee without Irumudi may climb the 18 steps.
#  Kerala Tourism, special poojas: Neyyabhishekam 4 AM to Ucha Pooja; ghee "considered akin to the human soul", merges
#   with Lord Ayyappa; the coconut without ghee "signifies a lifeless body", placed in the aazhi in front of the temple.
#  sabarimala.com, sacred irumudi: front holds the ghee coconut and offerings incl. coconuts, jaggery, camphor,
#   turmeric, kumkum, rice; back holds journey food and supplies.
#  Hinduism Today, "My Sabarimala Pilgrimage" (2023): irumudi means "two knots"; guruswami helps pour ghee at kettunira.
SAYFIX={'18':'अठारह','भाग 3':'भाग तीन','भाग 4':'भाग चार'}
SCRIPT=[
 ("hook",["सिर पर रखी *इरुमुडी* में क्या होता है, और नारियल में *घी* क्यों भरते हैं?"]),
 ("series",["यह है, *अय्यप्पा कथा*, *भाग 3*।",
            "कल हमने, व्रत के *काले वस्त्र*, *माला*, और *स्वामी* नाम की बात की थी।",
            "आज बात उस *गठरी* की, जिसे हर भक्त सिर पर रखकर, *सबरीमला* जाता है।",
            "यह सब, केरल की मंदिर परंपरा है, यानी *मान्यता*।"]),
 ("name",["*इरुमुडी* का अर्थ है, *दो गाँठें*।",
          "यह कपड़े की एक थैली है, जिसके *दो हिस्से* होते हैं।",
          "आगे वाले हिस्से को *मुन्मुडी*, और पीछे वाले को *पिन्मुडी* कहते हैं।"]),
 ("front",["मुन्मुडी में, भगवान के लिए *पूजा सामग्री* और *चढ़ावा* होता है।",
           "जैसे *घी से भरा नारियल*, *चावल*, *गुड़*, *कपूर*, *हल्दी* और *कुमकुम*।",
           "पिन्मुडी में, भक्त का अपना *सामान*, और *रास्ते का भोजन* होता है।"]),
 ("kettu",["यात्रा से पहले, *केट्टुनिरा* नाम का अनुष्ठान होता है।",
           "इसमें, *गुरुस्वामी* की देखरेख में, इरुमुडी भरी जाती है।",
           "नारियल का *पानी* निकालकर, उसमें *घी* भरा जाता है।",
           "केरल पर्यटन विभाग के अनुसार, यह *सांसारिक सुख* निकालकर, मन को *आध्यात्मिक विचारों* से भरने का प्रतीक है।"]),
 ("ghee",["सबरीमला पहुँचकर, नारियल *तोड़ा* जाता है, और उसका घी, भगवान अय्यप्पा के *अभिषेक* के लिए दिया जाता है।",
          "इसे *नेय्याभिषेकम्* कहते हैं।",
          "मान्यता है कि घी, मनुष्य की *आत्मा* जैसा है, जो भगवान में *मिल* जाता है।",
          "और खाली नारियल, *शरीर* का प्रतीक है, जिसे मंदिर के सामने, बड़े *अग्निकुंड* में डाल दिया जाता है।"]),
 ("steps",["एक नियम और: *इरुमुडी* के बिना, कोई भक्त, *18 पवित्र सीढ़ियाँ* नहीं चढ़ सकता।"]),
 ("end",["अगले भाग में: सबरीमला यात्री, *एरुमेली* में रंग लगाकर क्यों *नाचते* हैं।",
         "*भाग 4*, कल सुबह। ज़रूर लौटिए।"]),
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
            for a_,b_ in SAYFIX.items(): say=say.replace(a_,b_)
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
