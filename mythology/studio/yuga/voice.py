import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# The four yugas, 31 Dec 2026 AM.
# Scripture: Vishnu Purana, Book 1, ch. 3 (Wilson, sacred-texts.com vp037): Krita 4,000 divine years, Treta 3,000,
#  Dvapara 2,000, Kali 1,000; the sandhya before each age has as many hundreds as the age has thousands, and the
#  sandhyamsha after it the same; the four ages make 12,000 divine years, a great age; the northern ayana is a day of
#  the gods and the southern a night; a thousand great ages are a day of Brahma; a manvantara is seventy-one great
#  ages and a little more. Wilson's note: divine years are multiplied by 360 to give human years.
# Manusmriti 1.67: a human year is a day and a night of the gods. 1.81 to 1.83 (hindubooks.org, Buhler): in Krita,
#  dharma stands on four feet; in each later age it loses one foot; in Krita men live 400 years, and in each later
#  age life is lessened by a quarter.
# Vishnu Purana, Book 5, ch. 38 (sacred-texts.com vp155): Kali came on the same day that Krishna left the earth.
# Left out: the 3102 BCE date (not checked against a primary source), any claim of when Kali ends.
SAYFIX={}
SCRIPT=[
 ("hook",["*सतयुग* से *कलियुग* तक, युग कैसे *गिने* जाते हैं? और कौन सा युग, कितना *लंबा* है?"]),
 ("four",["*विष्णु पुराण* और *मनुस्मृति* में, *चार युग* बताए गए हैं।",
          "*कृत युग*, जिसे *सतयुग* भी कहते हैं, फिर *त्रेता*, फिर *द्वापर*, और फिर *कलियुग*।"]),
 ("divine",["ये युग, इंसानों के नहीं, *देवताओं के वर्षों* में गिने जाते हैं।",
            "सूर्य का *उत्तरायण*, देवताओं का *दिन* है, और *दक्षिणायन*, उनकी *रात*।",
            "यानी इंसानों का *एक साल*, देवताओं का *एक दिन-रात*। इसलिए, देवताओं का एक वर्ष, इंसानों के *तीन सौ साठ* वर्ष माना जाता है।"]),
 ("lengths",["अब गिनती। *सतयुग*, *चार हज़ार* दिव्य वर्ष।",
             "*त्रेता*, *तीन हज़ार*। *द्वापर*, *दो हज़ार*। और *कलियुग*, सिर्फ़ *एक हज़ार*।"]),
 ("sandhya",["हर युग से पहले, *संध्या* आती है, और उसके बाद, *संध्यांश*।",
             "जितने *हज़ार* वर्ष का युग, उतने *सौ* वर्ष की संध्या।",
             "इसलिए सतयुग के दोनों ओर, *चार-चार सौ* वर्ष जुड़ते हैं, और कलियुग के दोनों ओर, *सौ-सौ*।"]),
 ("total",["सब जोड़ें, तो चारों युग मिलकर, *बारह हज़ार* दिव्य वर्ष के होते हैं। इसे कहते हैं, *महायुग*।",
           "इंसानों के वर्षों में, यह है, *तैंतालीस लाख बीस हज़ार* वर्ष।",
           "और अकेला कलियुग, *चार लाख बत्तीस हज़ार* वर्ष।"]),
 ("dharma",["*मनुस्मृति* कहती है, सतयुग में *धर्म*, *चारों पैरों* पर खड़ा था।",
            "हर अगले युग में, धर्म का *एक पैर* कम होता गया।"]),
 ("life",["सतयुग में मनुष्य, *चार सौ वर्ष* जीते थे।",
          "और हर अगले युग में, आयु, *एक चौथाई* घटती गई।"]),
 ("brahma",["*एक हज़ार* महायुग मिलकर, *ब्रह्मा जी* का *एक दिन* बनता है।",
            "और *इकहत्तर* महायुग से कुछ अधिक का, एक *मन्वंतर*।"]),
 ("kali",["विष्णु पुराण के अनुसार, जिस दिन *श्रीकृष्ण* ने धरती छोड़ी, उसी दिन, *कलियुग* आया।",
          "*मान्यता* है, कि आज भी, वही *कलियुग* चल रहा है।"]),
 ("end",["यानी हर अगला युग, पिछले से *छोटा*, और धर्म में *कमज़ोर*।",
         "सतयुग से कलियुग तक, यही है, *युगों की गिनती*।"]),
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
