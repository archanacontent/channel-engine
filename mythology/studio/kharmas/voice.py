import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Dhanu Sankranti and Kharmas, 16 Dec 2026 AM. No scripture; everything is मान्यता or लोक कथा.
# Date: Dhanu Sankranti 16 Dec 2026, 10:29 AM New Delhi (Drik Panchang sankranti list 2026); 10:21 AM Ujjain (prokerala).
# Kharmas 16 Dec 2026 to 14 Jan 2027, auspicious work resumes after Makar Sankranti 15 Jan (freepressjournal.in,
# navbharatlive.com, thedailyjagran.com). Jupiter rules Dhanu and Meen, Sun in them weakens Guru's favour, so weddings,
# griha pravesh, mundan are put off (thedailyjagran.com, navbharatlive.com). Khar = donkey; Surya's seven horses tire and
# thirst, chariot cannot stop, two donkeys at a pond yoked, donkeys go slowly so Surya's tej is less, at Makar Sankranti he
# rides his horses again (thedailyjagran.com "according to legend", bhaktibharat.com). Recommended: water to the Sun,
# Vishnu worship, daan (all three sources).
SAYFIX={}
SCRIPT=[
 ("hook",["खरमास में *शादी-ब्याह* क्यों नहीं होते? और *धनु संक्रांति* से, इसका क्या नाता है?"]),
 ("today",["आज सुबह, लगभग *साढ़े दस बजे*, *सूर्य देव* *धनु राशि* में प्रवेश करेंगे, जिसे *धनु संक्रांति* कहते हैं।",
           "आज से *मकर संक्रांति* तक, लगभग *एक महीना*, *खरमास* माना जाता है।"]),
 ("guru",["ज्योतिष की मान्यता है, कि *धनु* और *मीन*, दोनों राशियों के स्वामी, *देवगुरु बृहस्पति* हैं।",
          "और गुरु को, *विवाह* और शुभ कामों का, *कारक* माना जाता है।"]),
 ("weak",["मान्यता है, कि जब सूर्य, गुरु की राशि में होते हैं, तो गुरु का *शुभ प्रभाव* कम हो जाता है।",
          "इसीलिए इस महीने, *विवाह*, *गृह प्रवेश* और *मुंडन* जैसे काम, टाले जाते हैं।"]),
 ("chariot",["इस नाम के पीछे, एक *लोक कथा* भी है।",
             "कथा है, कि सूर्य देव का रथ, *सात घोड़े* खींचते हैं, और यह रथ, कभी *रुकता* नहीं।"]),
 ("tired",["एक बार, लगातार चलते-चलते, घोड़े *थक* गए, और उन्हें *प्यास* लगी।",
           "पर रथ रुकता, तो *दिन और रात* का चक्र भी रुक जाता।"]),
 ("donkeys",["तभी सूर्य देव को, एक *तालाब* के किनारे, *दो गधे* दिखे।",
             "उन्होंने घोड़ों को, पानी पीने और आराम के लिए छोड़ा, और रथ में, *गधों* को जोत दिया।"]),
 ("slow",["गधे *धीमी चाल* से रथ खींचते रहे, इसलिए मान्यता है, कि इस महीने, सूर्य का *तेज* कम रहता है।",
          "संस्कृत में, गधे को *खर* कहते हैं, और इसीलिए, यह महीना कहलाया, *खरमास*।"]),
 ("return",["कथा है, कि *मकर संक्रांति* पर, सूर्य देव फिर से, अपने *सात घोड़ों* वाले रथ पर, आगे बढ़ते हैं।"]),
 ("do",["खरमास में, सुबह *सूर्य देव को जल*, *भगवान विष्णु* की पूजा, और *दान* का, बड़ा महत्व माना जाता है।"]),
 ("end",["*धनु संक्रांति की शुभकामनाएँ*।"]),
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
