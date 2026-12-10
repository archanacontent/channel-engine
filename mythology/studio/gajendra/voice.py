import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Gajendra Moksha, 11 Dec 2026 AM. Scripture: Bhagavata Purana, Skandha 8, Adhyaya 2 to 4.
# 8.2 Trikuta in the milk ocean; Varuna's garden Ritumat and its lake; the elephant king bathes with the she-elephants
# and stirs the water; the strong crocodile seizes his leg in anger; the others cannot help; they fight a thousand years;
# in water the crocodile grows stronger and the elephant weaker; with no other shelter he turns to the Lord.
# 8.3.1-2 he remembers a prayer learned in his past life: "om namo bhagavate tasmai ...".
# 8.3.30 he names no particular deity, so Brahma, Shiva and the others do not come; Hari comes.
# 8.3.31 Hari arrives quickly on Garuda with His disc. 8.3.32 Gajendra lifts a lotus with his trunk and bows.
# 8.3.33 the Lord gets down, pulls both out of the water and cuts the crocodile's mouth off with the disc.
# 8.4.3-4 the crocodile was the Gandharva Huhu, cursed by Devala for pulling his leg; freed.
# 8.4.6 Gajendra gets a four-armed form like the Lord's. 8.4.7-10 he was Indradyumna, king of the Dravida country,
# absorbed in worship, did not receive Agastya, cursed to be an elephant. 8.4.13 taken to the Lord's abode.
# 8.4.15 hearing and remembering the story: liberation (summary).
SCRIPT=[
 ("hook",["मगरमच्छ के मुँह में फँसे, एक *हाथी* को, किसने बचाया?"]),
 ("lake",["*भागवत पुराण* के, आठवें स्कंध में, क्षीरसागर के बीच, *त्रिकूट* नाम का पर्वत है।",
          "उसकी घाटी में, वरुण देव का, *ऋतुमत* नाम का उद्यान था, और उसमें, एक सुंदर *सरोवर*।"]),
 ("bathe",["एक दिन, हाथियों का राजा *गजेंद्र*, अपनी हथिनियों के साथ, उस सरोवर में *नहाने* उतरा।",
           "उसकी हलचल से, सरोवर का जल, *उथल-पुथल* हो गया।"]),
 ("grab",["तभी, सरोवर के एक बलवान *मगरमच्छ* ने, गुस्से में, उसका *पैर* पकड़ लिया।",
          "साथ के हाथी, उसे *छुड़ा* न सके।"]),
 ("fight",["दोनों, *एक हज़ार वर्ष* तक, लड़ते रहे।",
           "जल में, मगरमच्छ की ताकत *बढ़ती* गई, और गजेंद्र की, *घटती* गई।"]),
 ("pray",["जब कोई उपाय नहीं बचा, तो गजेंद्र को, पिछले जन्म में सीखी, एक *स्तुति* याद आई।",
          "उसने, भगवान को पुकारा, *ॐ नमो भगवते तस्मै*।",
          "उसने, किसी एक *देवता* का नाम नहीं लिया, इसलिए, ब्रह्मा और शिव जैसे देवता, नहीं आए।"]),
 ("arrive",["तब, भगवान *विष्णु* स्वयं, *गरुड़* पर बैठकर, *चक्र* लिए, तुरंत पहुँचे।",
            "गजेंद्र ने, दर्द में भी, सूँड़ से एक *कमल* उठाकर, उन्हें *प्रणाम* किया।"]),
 ("rescue",["भगवान, गरुड़ से उतरे, और गजेंद्र को, मगरमच्छ समेत, जल से *बाहर* खींच लिया।",
            "फिर, *सुदर्शन चक्र* से, मगरमच्छ का *मुख*, अलग कर दिया।"]),
 ("huhu",["वह मगरमच्छ, पिछले जन्म में, *हूहू* नाम का *गंधर्व* था।",
          "*देवल ऋषि* का पैर खींचने पर, उसे, मगरमच्छ बनने का *श्राप* मिला था, और आज, वह *मुक्त* हो गया।"]),
 ("king",["और गजेंद्र, पिछले जन्म में, द्रविड़ देश के राजा, *इंद्रद्युम्न* थे।",
          "एक बार, पूजा में डूबे राजा ने, *अगस्त्य ऋषि* का स्वागत नहीं किया, तो ऋषि ने, उन्हें *हाथी* बनने का श्राप दिया।",
          "भगवान के स्पर्श से, वह भी मुक्त हुए, और *चार भुजाओं* वाला रूप पाकर, भगवान के *धाम* गए।"]),
 ("end",["यह कथा, *भागवत पुराण*, स्कंध आठ, अध्याय *दो से चार* में है।",
         "भागवत के अनुसार, जो इस कथा को *सुनता* है, उसे भी, *मुक्ति* का अवसर मिलता है।"]),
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
