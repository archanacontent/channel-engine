import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Hidimba and Ghatotkacha, 30 Dec 2026 AM. Scripture: Mahabharata, Adi Parva, Hidimba-vadha Parva
# (Ganguli sections CLIII to CLVII). Checked against: sacred-texts.com Ganguli sections CLIV to CLVII;
# Wikipedia "Hidimbi" and "Ghatotkacha"; hindutone.com "Hidimbi in the Mahabharata".
# Beats: after the house of lac the Pandavas and Kunti sleep in the forest, Bhima keeps watch (CLIII);
# Hidimba smells men and sends his sister to bring them (CLIV); she sees Bhima, wants him as husband,
# takes a beautiful human form, tells him the truth and offers to carry them away (CLIV to CLV);
# Bhima refuses to wake or leave his family (CLIV); Hidimba comes, Bhima drags him away from the sleepers,
# the noise wakes them, Arjuna urges speed, Bhima kills Hidimba (CLV to CLVI); Bhima tells Hidimbi to go,
# Yudhishthira stops him (a woman must not be slain), she pleads before Kunti and Yudhishthira (CLVII);
# Yudhishthira's condition: with her by day, back every nightfall; Bhima's: only until a son is born (CLVII);
# the son grows to youth the hour he is born, head like a pot (ghata), named Ghatotkacha, promises to come
# when needed and goes north (CLVII). Ghatotkacha fights for the Pandavas at Kurukshetra (Drona Parva).
SCRIPT=[
 ("hook",["*भीम* ने, एक *राक्षसी* से, *विवाह* क्यों किया? और उनके पुत्र का नाम, *घटोत्कच* क्यों पड़ा?"]),
 ("intro",["यह कथा, *महाभारत* के *आदि पर्व* से है, *हिडिम्ब वध पर्व* में।"]),
 ("forest",["*लाक्षागृह* से बचकर, *पांडव* और माता *कुंती*, एक घने *वन* में पहुँचे।",
            "सब थककर *सो* गए, और *भीम*, *पहरा* देने लगे।"]),
 ("hidimba",["पास ही, *हिडिम्ब* नाम का एक *राक्षस* रहता था।",
             "मनुष्यों की *गंध* पाकर, उसने अपनी बहन *हिडिम्बा* को भेजा, कि उन्हें मारकर ले आओ।"]),
 ("love",["पर हिडिम्बा ने, *भीम* को देखा, और मन ही मन, उन्हें *पति* मान लिया।",
          "वह एक *सुंदर स्त्री* का रूप लेकर, भीम के पास आई।"]),
 ("warn",["उसने भीम को, अपने भाई का *सच* बता दिया।",
          "और कहा, मैं तुम सबको, *आकाश मार्ग* से, दूर ले जा सकती हूँ।"]),
 ("refuse",["भीम ने *मना* कर दिया।",
            "बोले, मैं सोते हुए *भाइयों* और *माँ* को, जगाऊँगा भी नहीं। कोई राक्षस, मेरा कुछ नहीं बिगाड़ सकता।"]),
 ("fight",["तभी, *क्रोधित हिडिम्ब*, वहाँ आ पहुँचा।",
           "भीम उसे, सोते परिवार से *दूर* खींच ले गए, और भयंकर *युद्ध* हुआ।"]),
 ("kill",["शोर से सब *जाग* गए, और *अर्जुन* ने कहा, देर मत करो।",
          "भीम ने, *हिडिम्ब* का *वध* कर दिया।"]),
 ("plea",["हिडिम्बा, पांडवों के पीछे चल पड़ी। भीम ने उसे भी *जाने* को कहा।",
          "पर *युधिष्ठिर* ने रोका, स्त्री का *वध* नहीं करना चाहिए।",
          "हिडिम्बा ने, माता *कुंती* और युधिष्ठिर के आगे, हाथ जोड़कर *विनती* की।"]),
 ("condition",["युधिष्ठिर ने, एक *शर्त* के साथ, *अनुमति* दी।",
               "भीम *दिन* भर, हिडिम्बा के साथ रहेंगे, पर हर *रात*, उन्हें लौटा लाना होगा।",
               "और भीम ने कहा, मैं केवल, *पुत्र* होने तक, साथ रहूँगा।"]),
 ("birth",["हिडिम्बा ने, एक *पुत्र* को जन्म दिया, जो जन्म की उसी *घड़ी*, *युवा* हो गया।",
           "उसका *सिर*, *घड़े* जैसा था, इसलिए नाम पड़ा, *घटोत्कच*।"]),
 ("end",["घटोत्कच ने, पिता को *वचन* दिया, जब भी ज़रूरत होगी, मैं आऊँगा।",
         "और *कुरुक्षेत्र* के युद्ध में, वह *पांडवों* की ओर से लड़ा।",
         "भीम का यह विवाह, हिडिम्बा के *प्रेम*, उसकी *विनती*, और बड़े भाई की *अनुमति* से हुआ।"]),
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
