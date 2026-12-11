import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ekalavya, 12 Dec 2026 AM. Scripture: Mahabharata, Adi Parva, Sambhava Parva (K. M. Ganguli, section 134).
# Drona teaches the Kuru and Pandava princes; he promises Arjuna that no archer in the world will equal him.
# Ekalavya, son of Hiranyadhanus, king of the Nishadas, asks to be taught; Drona refuses him because he is a Nishada.
# Ekalavya touches Drona's feet, goes to the forest, makes a clay image of Drona, treats it as his preceptor,
# practises and becomes highly skilled. On a hunt the princes' dog barks at him; he shoots seven arrows into its
# mouth; the dog returns; the princes find him; he says he is Drona's pupil. Arjuna privately reminds Drona of
# the promise. Drona goes with Arjuna; Ekalavya prostrates; asked for a fee he says there is nothing he would not
# give; Drona asks for the thumb of his right hand; he cuts it off cheerfully and gives it. Afterwards, shooting
# with his remaining fingers, he has lost his former lightness of hand. Arjuna is relieved; Drona's word stays true.
SCRIPT=[
 ("hook",["गुरु ने, शिष्य से, *अँगूठा* ही क्यों माँगा?"]),
 ("school",["*महाभारत* के आदि पर्व में, *द्रोणाचार्य*, कौरवों और पांडवों को, धनुर्विद्या सिखाते थे।",
            "उनमें, *अर्जुन* सबसे आगे था, और द्रोण ने उसे *वचन* दिया था,",
            "मैं ऐसा करूँगा, कि संसार में, कोई धनुर्धर, तुम्हारे *बराबर* न हो।"]),
 ("refuse",["एक दिन, निषादों के राजा *हिरण्यधनु* का पुत्र, *एकलव्य*, द्रोण के पास आया, और शिष्य बनने की विनती की।",
            "पर, *निषाद* होने के कारण, द्रोण ने, उसे शिष्य नहीं बनाया।"]),
 ("clay",["एकलव्य ने, उनके चरण छुए, और *वन* में चला गया।",
          "वहाँ उसने, *मिट्टी* से, द्रोण की *मूर्ति* बनाई, और उसी को गुरु मानकर, अभ्यास करने लगा।",
          "धीरे-धीरे, वह धनुर्विद्या में, बहुत *निपुण* हो गया।"]),
 ("dog",["एक बार, कौरव और पांडव, *शिकार* पर निकले, साथ में एक *कुत्ता* भी था।",
         "वन में, कुत्ता, एकलव्य को देखकर, *भौंकने* लगा।",
         "एकलव्य ने, फुर्ती से, उसके मुँह में, *सात बाण* भर दिए।"]),
 ("meet",["कुत्ता, बाणों से भरा मुँह लिए, राजकुमारों के पास लौटा, और वे *चकित* रह गए।",
          "उन्होंने, उस धनुर्धर को ढूँढ़ा, तो एकलव्य ने कहा, मैं, *द्रोणाचार्य* का शिष्य हूँ।"]),
 ("arjuna",["यह सुनकर, *अर्जुन* ने, अकेले में, द्रोण को उनका *वचन* याद दिलाया।",
            "आपने कहा था, कोई शिष्य मुझसे आगे नहीं होगा, फिर, आपका यह शिष्य, मुझसे *श्रेष्ठ* कैसे है?"]),
 ("ask",["द्रोण, अर्जुन को साथ लेकर, एकलव्य के पास गए, और एकलव्य ने, उन्हें *प्रणाम* किया।",
         "द्रोण ने कहा, अगर तुम मेरे शिष्य हो, तो मुझे *गुरु दक्षिणा* दो।",
         "एकलव्य बोला, ऐसा कुछ नहीं, जो मैं, अपने गुरु को न दूँ।",
         "तब द्रोण ने कहा, मुझे, अपने *दाहिने हाथ* का *अँगूठा* दो।"]),
 ("give",["एकलव्य ने, बिना *संकोच*, प्रसन्न मन से, अपना अँगूठा, गुरु को दे दिया।"]),
 ("after",["उसके बाद, जब एकलव्य ने, बाकी उँगलियों से बाण चलाए, तो हाथ में, पहले जैसी *फुर्ती* नहीं रही।",
           "अर्जुन की *चिंता* दूर हुई, और द्रोण का *वचन*, सच रहा।"]),
 ("end",["यानी, अँगूठा इसलिए माँगा गया, ताकि, अर्जुन को दिया गया *वचन*, न टूटे।",
         "यह कथा, *महाभारत*, *आदि पर्व* के, संभव पर्व में है।"]),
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
