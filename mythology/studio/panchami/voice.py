import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Why some families avoid weddings on Vivah Panchami, 14 Dec 2026 PM. Regional custom, labelled मान्यता.
# Custom (Mithila and parts of Nepal; reason: Sita's hardships after marriage; not a scriptural rule, many don't follow):
# hindutone.com Vivah Panchami 2026, ganeshaspeaks.com Vivah Panchami, boldsky.com (2022).
# Hardships, Valmiki Ramayana: Sita chooses to go to the forest (Ayodhya Kanda 27 to 30); Ravana abducts her
# (Aranya Kanda 49); captive in the Ashoka grove (Sundara Kanda); sent to the forest while pregnant, Lava and Kusha born
# in Valmiki's ashram (Uttara Kanda). Date 14 Dec 2026 per Drik Panchang (Panchami 13 Dec 4:47 PM to 14 Dec 7:15 PM IST).
SCRIPT=[
 ("hook",["जिस दिन राम और सीता का *विवाह* हुआ, उसी दिन, कई परिवार, अपनी बेटी का विवाह *क्यों नहीं* करते?"]),
 ("today",["आज *मार्गशीर्ष शुक्ल पंचमी* है, यानी *विवाह पंचमी*।",
           "नेपाल के *जनकपुर* से लेकर, देश भर के राम मंदिरों में, आज राम सीता विवाह का *उत्सव* होता है।"]),
 ("custom",["पर *मिथिला* और *नेपाल* के कुछ हिस्सों में, कई परिवार, इस दिन *बेटी का विवाह* नहीं रखते।",
            "यह किसी शास्त्र का नियम नहीं, एक *लोक मान्यता* है।"]),
 ("why",["मान्यता है, कि विवाह के बाद, सीता जी का जीवन, *कष्टों* से भरा रहा।"]),
 ("forest",["*वाल्मीकि रामायण* के अनुसार, जब राम को *चौदह वर्ष* का वनवास मिला, तो सीता जी ने, *महल* छोड़कर, उनके साथ वन जाना चुना।"]),
 ("ravana",["वन में, *रावण* ने उनका हरण किया, और वे लंका की *अशोक वाटिका* में, बंदी रहीं।"]),
 ("exile",["लौटने के बाद भी, *उत्तरकांड* के अनुसार, लोक निंदा के कारण, राम ने गर्भवती सीता को *वन* भेज दिया।",
           "उनके पुत्र, *लव और कुश*, महर्षि *वाल्मीकि* के आश्रम में जन्मे।"]),
 ("parents",["इसीलिए कई माता पिता, अपनी बेटी के लिए, ऐसा *कष्ट भरा* जीवन नहीं चाहते, और इस दिन, विवाह से *बचते* हैं।"]),
 ("not_all",["पर बहुत से परिवार, यह मान्यता *नहीं मानते*, और यह हर जगह का *नियम* भी नहीं है।",
             "इस दिन, राम सीता की *पूजा* और विवाह का *उत्सव*, पूरे भाव से होता है।"]),
 ("end",["*विवाह पंचमी की शुभकामनाएँ*।"]),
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
