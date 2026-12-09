import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Dhruva, 10 Dec 2026 AM. Scripture: Bhagavata Purana, Skandha 4, Adhyaya 8 and 9.
# 4.8.7-9 Uttanapada, Suniti and Suruchi (Suruchi dearer), Uttama on the lap, the King does not welcome Dhruva.
# 4.8.11-13 Suruchi: not born of my womb, so not fit; do tapas to the Lord and by His grace be born of my womb.
# 4.8.14 the King silent, Dhruva goes weeping to his mother. 4.8.19-23 Suniti: worship the Lord's feet, only He can remove your sorrow.
# 4.8.25-27 Narada touches his head, "you are only a boy"; 4.8.32 go home; 4.8.37 a place no one in the three worlds has had.
# 4.8.42 Madhuvana on the Yamuna; 4.8.54 twelve-syllable mantra. 4.8.65 "only five years old".
# 4.8.72-76 month by month: fruits every 3rd day, grass and leaves every 6th, water every 9th, air every 12th, one leg in the 5th.
# 4.8.78-81 three worlds tremble, big toe presses half the earth (elephant on a boat), devas choke and go to the Lord.
# 4.9.1-2 Lord on Garuda; the form vanishes from Dhruva's heart, he opens his eyes. 4.9.4 conch touched to his cheek (kapole), prayers.
# 4.9.20 Dhruvaloka, the polestar, luminaries circle it, remains after dissolution. 4.9.22 rule for 36,000 years.
SCRIPT=[
 ("hook",["पाँच साल के एक बालक को, आसमान में, *अटल स्थान* कैसे मिला?"]),
 ("lap",["*भागवत पुराण* के, चौथे स्कंध में, राजा *उत्तानपाद* की, दो रानियाँ थीं, *सुनीति* और *सुरुचि*।",
         "राजा को, सुरुचि, अधिक *प्रिय* थीं।",
         "एक दिन, सुरुचि का पुत्र *उत्तम*, राजा की *गोद* में बैठा था।",
         "सुनीति का पुत्र *ध्रुव*, भी गोद में बैठना चाहता था, पर राजा ने, उसे *नहीं* उठाया।"]),
 ("insult",["सुरुचि बोलीं, तुम मेरी *कोख* से नहीं जन्मे, इसलिए, इस गोद के *योग्य* नहीं हो।",
            "यह स्थान चाहिए, तो भगवान की *तपस्या* करो, और उनकी कृपा से, मेरी कोख से जन्म लो।",
            "राजा, *चुप* रहे।"]),
 ("mother",["ध्रुव, *रोते* हुए, माँ के पास पहुँचा।",
            "सुनीति ने कहा, बेटा, भगवान के *चरणों* की, पूजा करो।",
            "तुम्हारा दुख, *भगवान के सिवा*, कोई दूर नहीं कर सकता।"]),
 ("narada",["ध्रुव, घर छोड़कर, निकल पड़ा।",
            "*नारद मुनि* ने, उसके *सिर* पर हाथ रखा, और कहा, तुम अभी, *छोटे बालक* हो, घर लौट जाओ।",
            "ध्रुव बोला, मुझे वह *स्थान* चाहिए, जो *तीनों लोकों* में, आज तक, किसी को नहीं मिला।"]),
 ("mantra",["नारद ने, उसे *यमुना* किनारे, *मधुवन* भेजा।",
            "और, *बारह अक्षर* का मंत्र दिया, *ॐ नमो भगवते वासुदेवाय*।"]),
 ("tapas",["पहले महीने, ध्रुव ने, हर *तीसरे दिन*, केवल *फल* खाए।",
           "दूसरे महीने, हर *छठे दिन*, सूखी *घास* और *पत्ते*।",
           "तीसरे महीने, हर *नौवें दिन*, केवल *जल*।",
           "चौथे महीने, हर *बारहवें दिन*, केवल *वायु*।",
           "पाँचवें महीने, वह, *एक पैर* पर खड़ा हो गया।"]),
 ("tremble",["*तीनों लोक*, काँपने लगे।",
             "उसके *अँगूठे* के भार से, आधी *धरती* झुक गई, जैसे, नाव पर चढ़ा *हाथी*, नाव को डुला देता है।",
             "देवताओं की *साँस* रुकने लगी, और वे, भगवान की *शरण* में गए।"]),
 ("vishnu",["भगवान *विष्णु*, *गरुड़* पर बैठकर, मधुवन पहुँचे।",
            "ध्रुव के *हृदय* से, वह रूप, अचानक *ओझल* हुआ।",
            "उसने आँखें खोलीं, तो भगवान, *सामने* खड़े थे।",
            "भगवान ने, अपना *शंख*, उसके *गाल* से छुआया, और ध्रुव के मुख से, *स्तुति* निकल पड़ी।"]),
 ("boon",["भगवान ने कहा, मैं तुम्हें, *ध्रुवलोक* देता हूँ।",
          "सारे *ग्रह* और *तारे*, उसकी *परिक्रमा* करते हैं, और वह, *प्रलय* के बाद भी, बना रहता है।",
          "उससे पहले, तुम, *छत्तीस हज़ार वर्ष*, पृथ्वी पर राज करोगे।"]),
 ("end",["यह कथा, *भागवत पुराण*, स्कंध चार, अध्याय *आठ और नौ* में है।",
         "आज भी, उत्तर दिशा का वह तारा, जो अपनी जगह पर *टिका* दिखता है, *ध्रुव तारा* कहलाता है।"]),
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
