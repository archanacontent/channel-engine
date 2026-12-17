import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Abhimanyu and the chakravyuh, 18 Dec 2026 PM.
# Womb story: later folklore, not in the epic (Wikipedia "Abhimanyu", citing a Radha Krishna Temple article). Told as कथा
# and marked as lok parampara on screen and in the voiceover.
# Mahabharata, Drona Parva, Abhimanyu-vadha Parva (KMG translation, sacred-texts.com m07033, wisdomlib sections XLVI-XLVII):
# 13th day, Drona forms the chakra (circular) array; Arjuna is away fighting the Samsaptakas. Yudhishthira asks Abhimanyu to
# break it. Abhimanyu: "I have been taught by my father the method of (penetrating and) smiting this kind of array. I shall not
# be able, however, to come out if any kind of danger overtakes me." The Pandavas promise to follow him in.
# Jayadratha, by Shiva's boon, holds all the Pandavas at bay for that one day (Wikipedia "Jayadratha", Drona Parva).
# Sec. XLVI: Karna cuts his bow, Kritavarman slays his steeds, Kripa his two Parshni charioteers; Drona cuts his sword at the
# hilt, Karna his shield; he takes up a chariot wheel and rushes at Drona. Sec. XLVII: the wheel is cut to fragments; mace
# fight with Duhshasana's son, both fall, Duhshasana's son rises first and strikes him on the head. Next: Arjuna vows to kill
# Jayadratha the next day before sunset (Drona Parva, Pratijna Parva). Age is left out: the epic text checked does not state it.
SAYFIX={}
SCRIPT=[
 ("hook",["*अभिमन्यु* चक्रव्यूह में *घुसना* जानता था, तो *निकलना* क्यों नहीं?"]),
 ("womb",["*कथा है*, कि जब अभिमन्यु, माँ *सुभद्रा* के *गर्भ* में था, तब अर्जुन ने चक्रव्यूह में *घुसने* का तरीका बताया।",
          "पर *निकलने* का तरीका, वह नहीं सुन पाया।",
          "यह प्रसंग, महाभारत ग्रंथ में नहीं, *लोक परंपरा* में है।"]),
 ("day13",["*महाभारत* के *द्रोण पर्व* में, युद्ध के *तेरहवें दिन*, *द्रोणाचार्य* चक्रव्यूह बनाते हैं।",
           "*अर्जुन* उस समय, *संशप्तकों* से लड़ते हुए, दूर थे।"]),
 ("ask",["*युधिष्ठिर*, अभिमन्यु से व्यूह तोड़ने को कहते हैं।",
         "अभिमन्यु कहता है, पिता ने मुझे इसे *तोड़कर अंदर जाना* सिखाया है।",
         "पर कोई *संकट* आया, तो मैं *बाहर नहीं निकल* पाऊँगा।"]),
 ("enter",["*भीम* और बाकी योद्धा कहते हैं, तुम रास्ता खोलो, हम *पीछे-पीछे* आएँगे।",
           "अभिमन्यु व्यूह *तोड़कर* अंदर घुस जाता है।"]),
 ("jayadratha",["पर *जयद्रथ*, शिव जी के *वरदान* से, उस दिन सभी *पांडवों* को बाहर ही *रोक* देता है।",
                "अंदर अभिमन्यु, *अकेला* रह जाता है।"]),
 ("bow",["तब *कर्ण* उसका *धनुष* काट देता है, *कृतवर्मा* उसके *घोड़े* मारता है, और *कृपाचार्य*, उसके *सारथी*।"]),
 ("wheel",["अभिमन्यु *तलवार* और *ढाल* लेकर लड़ता है। द्रोण तलवार काटते हैं, और कर्ण *ढाल*।",
           "फिर वह *रथ का पहिया* उठाकर, द्रोण की ओर *दौड़ता* है। उस पहिये के भी *टुकड़े* कर दिए जाते हैं।"]),
 ("mace",["आख़िर में *दुःशासन के पुत्र* से उसका *गदा युद्ध* होता है, और दोनों *गिर* पड़ते हैं।",
          "दुःशासन का पुत्र *पहले उठता* है, और अभिमन्यु के *सिर* पर गदा मार देता है।"]),
 ("answer",["महाभारत का उत्तर साफ़ है। अभिमन्यु ने *निकलना* सीखा ही नहीं था।",
            "और जो उसके *पीछे* आने वाले थे, उन्हें *जयद्रथ* ने रोक दिया।",
            "इसीलिए अगले दिन, अर्जुन ने *सूर्यास्त से पहले*, जयद्रथ को मारने की *प्रतिज्ञा* ली।"]),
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
