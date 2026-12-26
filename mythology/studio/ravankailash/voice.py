import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ravana lifts Kailash, 27 Dec 2026 AM.
# Valmiki Ramayana, Uttara Kanda 15: Ravana defeats Kubera and takes the Pushpaka vimana.
# Uttara Kanda 16 (Critical Edition numbering, sanskritdocuments.org): Pushpaka stops over the mountain; v.7-11 Nandishvara
# tells him Shankara is on the mountain, turn back; v.12 Ravana mocks his monkey-like face; v.13-16 Nandi's curse:
# vanaras of my form will be born to destroy your race; v.18 "I will uproot this mountain"; v.21 Shiva presses the
# mountain with his toe and crushes Ravana's arms; v.23 his cry fills the three worlds; v.25-26 Shiva, pleased with his
# valour, frees his arms; v.27 "the three worlds were made to cry (ravitam), so your name is Ravana".
# Vulgate (Shastri translation, wisdomlib): hymns for a thousand years, the sword Chandrahasa. Not in the Critical
# Edition, so labelled "कई संस्करणों में".
# Shiva Tandava Stotra: attributed to Ravana by tradition, not in Valmiki. Labelled मान्यता है.
SCRIPT=[
 ("hook",["रावण ने *कैलाश पर्वत* उठाया, फिर वह *शिव का भक्त* कैसे बना?"]),
 ("intro",["यह कथा, *वाल्मीकि रामायण* के *उत्तरकांड* में मिलती है।"]),
 ("kubera",["अपने भाई *कुबेर* को हराकर, रावण, उनका *पुष्पक विमान* ले आया।"]),
 ("stop",["लौटते समय, एक पर्वत के ऊपर, *पुष्पक विमान* अचानक *रुक गया*।"]),
 ("nandi",["तभी शिव के गण, *नंदीश्वर* सामने आए, और बोले,",
           "लौट जाओ, इस पर्वत पर, *भगवान शिव* विराजमान हैं।"]),
 ("mock",["रावण ने, नंदी के *वानर जैसे मुख* का, *मज़ाक* उड़ाया।"]),
 ("curse",["क्रोधित नंदी ने श्राप दिया,",
           "मेरे जैसे रूप वाले *वानर*, तुम्हारे *कुल का नाश* करेंगे।"]),
 ("lift",["रावण बोला, तो मैं, इस *पर्वत को ही उखाड़* दूँगा।",
          "उसने अपनी *भुजाएँ*, पर्वत के नीचे लगाईं, और *कैलाश* हिलने लगा।"]),
 ("toe",["तब भगवान शिव ने, अपने *पैर के अँगूठे* से, पर्वत को *दबा* दिया।",
         "रावण की भुजाएँ, पर्वत के नीचे *दब गईं*।"]),
 ("cry",["दर्द से रावण ने, ऐसी *भयानक चीख* मारी,",
         "कि *तीनों लोक* काँप उठे।"]),
 ("name",["शिव जी, उसके *पराक्रम* से प्रसन्न हुए, और उसकी भुजाएँ *छोड़ दीं*।",
          "बोले, तुमने *तीनों लोकों* को रुला दिया, इसलिए, तुम्हारा नाम होगा, *रावण*।"]),
 ("versions",["रामायण के *कई संस्करणों* में यह भी है,",
              "कि रावण ने, *हज़ार वर्ष* तक, शिव की *स्तुति* की,",
              "और शिव जी ने उसे, *चंद्रहास* तलवार दी।"]),
 ("stotra",["*मान्यता है*, कि प्रसिद्ध *शिव तांडव स्तोत्र*, रावण ने ही रचा।",
            "इसीलिए रावण को, शिव का *बड़ा भक्त* माना जाता है।",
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
