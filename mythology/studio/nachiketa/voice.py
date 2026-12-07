import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Nachiketa and Yama, 8 Dec 2026 PM. Scripture: Katha Upanishad (Krishna Yajurveda).
# 1.1.1-4 gift and old cows, 1.1.9 three nights, 1.1.10-11 first boon, 1.1.13-16 second boon (fire named after him),
# 1.1.20-27 third boon and Yama's offers, 1.2.2 shreya and preya, 1.2.18 na jayate mriyate, 1.3.14 uttishthata jagrata.
SCRIPT=[
 ("hook",["एक बालक ने, *मृत्यु के देवता* से, कौन से *तीन वर* माँगे?"]),
 ("gift",["*कठ उपनिषद* में, *वाजश्रवस* नाम के, एक ऋषि की कथा है।",
          "उन्होंने, एक यज्ञ में, अपना *सब कुछ*, दान कर दिया।",
          "पर दान में दी गई *गायें*, बूढ़ी थीं।",
          "वे, न *दूध* दे सकती थीं, न *बछड़े*।"]),
 ("ask",["उनके पुत्र, *नचिकेता* ने, यह देखा।",
         "उसने पिता से पूछा, आप *मुझे किसे* दान करेंगे?",
         "*दो बार*, फिर *तीन बार*।",
         "पिता ने *क्रोध* में कहा, *मैं तुम्हें मृत्यु को देता हूँ*।"]),
 ("wait",["नचिकेता, *यमराज* के घर पहुँचा।",
          "वह, *तीन रात*, बिना भोजन के, वहाँ प्रतीक्षा करता रहा।",
          "यमराज ने लौटकर कहा, तुमने, तीन रातें, *भूखे* बिताईं।",
          "इसलिए, *तीन वर* माँगो।"]),
 ("boon1",["*पहला वर*।",
           "मेरे *पिता का क्रोध*, शांत हो जाए।",
           "और जब मैं लौटूँ, तो वे मुझे *पहचानकर*, प्रेम से बात करें।",
           "यमराज ने कहा, *ऐसा ही होगा*।"]),
 ("boon2",["*दूसरा वर*।",
           "*स्वर्ग* तक ले जाने वाली, *अग्नि विद्या*।",
           "यमराज ने, उसे यह विद्या सिखाई।",
           "और प्रसन्न होकर, उस अग्नि को, *नचिकेता* का ही नाम दे दिया।"]),
 ("boon3",["*तीसरा वर*।",
           "मनुष्य के *मरने के बाद*, कुछ कहते हैं, वह रहता है, कुछ कहते हैं, नहीं रहता।",
           "मुझे, इसका *सत्य* बताइए।"]),
 ("tempt",["यमराज ने कहा, इस विषय में, *देवताओं* को भी, संदेह रहा है।",
           "कोई और वर माँग लो।",
           "उन्होंने, सौ वर्ष जीने वाले, *पुत्र और पौत्र*, *पशु*, *हाथी*, *सोना* और *घोड़े*,",
           "और *पृथ्वी* पर, बड़ा राज्य देने की बात कही।"]),
 ("refuse",["नचिकेता ने कहा, ये सब, *कल तक* ही रहते हैं।",
            "*धन* से, मनुष्य कभी, *तृप्त* नहीं होता।",
            "मुझे, *वही वर* चाहिए।"]),
 ("teach",["तब यमराज ने, उसे, *आत्मा* का ज्ञान दिया।",
           "एक है *श्रेय*, जो कल्याण करे।",
           "दूसरा है *प्रेय*, जो अच्छा लगे।",
           "बुद्धिमान, *श्रेय* को चुनता है।",
           "और आत्मा, *न जन्म लेती है*, *न मरती है*।"]),
 ("end",["यह कथा, *कृष्ण यजुर्वेद* के, *कठ उपनिषद* में है।",
         "इसी उपनिषद का, एक वाक्य, आज भी प्रसिद्ध है।",
         "*उत्तिष्ठत जाग्रत*, *प्राप्य वरान्निबोधत*।",
         "यानी, *उठो*, *जागो*, और श्रेष्ठ जनों के पास जाकर, *ज्ञान* प्राप्त करो।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।])\s+',line)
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
