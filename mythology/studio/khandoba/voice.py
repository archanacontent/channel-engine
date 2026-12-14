import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Champa Shashti: Khandoba, 15 Dec 2026 PM. Story from the Malhari Mahatmya (popular text, Sanskrit c. 1460 to 1510,
# claims Brahmanda Purana Kshetra Khanda but not in standard editions), so every story beat is labelled कथा or मान्यता.
# Date: Margashirsha Shukla Shashthi 14 Dec 7:15 PM to 15 Dec 9:19 PM IST, Champa Shashti 15 Dec (Drik Panchang,
# hindutone.com, haindavam.org). Khandoba = form of Shiva, Martanda Bhairava, Malhari; kuladevata in Maharashtra and
# North Karnataka; Mani and Malla, boon from Brahma, tormented sages; Mani gives his white horse and asks to be in every
# shrine; Malla asks for destruction, beheaded, head at the temple stairs; six-day festival Pratipada to Shashthi,
# demons believed slain on the sixth day; Khandoba from khadga, Malhari = Malla + ari; turmeric (Wikipedia: Khandoba,
# citing Sontheimer and Stanley; hindutone.com; lokmattimes.com). Sonyachi Jejuri, 50 km from Pune: Outlook Traveller,
# hindutone.com.
SAYFIX={}
SCRIPT=[
 ("hook",["महाराष्ट्र के *खंडोबा* कौन हैं? और *चंपा षष्ठी* से, उनका क्या नाता है?"]),
 ("today",["आज *मार्गशीर्ष शुक्ल षष्ठी* है, जिसे महाराष्ट्र में *चंपा षष्ठी* कहते हैं।",
           "पुणे के पास, *जेजुरी* में, आज खंडोबा के *छह दिन* के उत्सव का, अंतिम दिन है।"]),
 ("who",["खंडोबा को, भगवान *शिव* का रूप माना जाता है, जिन्हें *मार्तंड भैरव* और *मल्हारी* भी कहते हैं।",
         "महाराष्ट्र और उत्तर कर्नाटक के, बहुत से परिवारों के, वे *कुलदेवता* हैं।"]),
 ("demons",["*मल्हारी माहात्म्य* में कथा है, कि *मणि* और *मल्ल* नाम के, दो असुर भाइयों ने, ब्रह्मा जी से *वरदान* पाया, और धरती पर, ऋषियों को *सताने* लगे।"]),
 ("sages",["ऋषियों ने, शिव जी से *रक्षा* की विनती की।",
           "तब शिव जी ने, *मार्तंड भैरव* का रूप लिया, और असुरों से *युद्ध* किया।"]),
 ("battle",["मान्यता है, कि यह युद्ध, प्रतिपदा से षष्ठी तक, *छह दिन* चला, और *षष्ठी* के दिन, दोनों असुर मारे गए।"]),
 ("mani",["कथा है, कि मरते समय, *मणि* ने, अपना *सफेद घोड़ा* भगवान को दिया, और वर माँगा, कि हर खंडोबा मंदिर में, उसका भी *स्थान* हो।"]),
 ("malla",["पर *मल्ल* ने, संसार के *विनाश* का वर माँगा।",
           "तब भगवान ने उसका *सिर* काट दिया, और मान्यता है, कि वह सिर, मंदिर की *सीढ़ियों* पर गिरा।"]),
 ("names",["इसीलिए उनका नाम पड़ा *मल्हारी*, यानी मल्ल के शत्रु।",
           "और *खड्ग*, यानी तलवार से, नाम आया, *खंडोबा*।"]),
 ("haldi",["खंडोबा की पूजा में, *हल्दी*, यानी *भंडारा* चढ़ता है, और भक्त हवा में हल्दी उड़ाते हैं।",
           "इसीलिए जेजुरी को, *सोन्याची जेजुरी*, यानी *सोने की जेजुरी* कहते हैं।"]),
 ("end",["*चंपा षष्ठी की शुभकामनाएँ*।"]),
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
