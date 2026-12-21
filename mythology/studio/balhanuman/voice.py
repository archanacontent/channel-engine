import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Hanuman and the sun, 22 Dec 2026 AM.
# Valmiki Ramayana, Kishkindha Kanda 66 (sanskritdocuments.org valmikiramayan kish/sarga66): Jambavan tells Hanuman his birth.
# Anjana, an apsara in vanara form, wife of Kesari; Vayu is the father (66.8 to 66.20). As a boy he saw the rising sun,
# took it for a fruit and leapt 300 yojanas (66.21 to 66.22). Indra hurled the vajra; he fell on a mountaintop and his
# left hanu broke, hence the name Hanuman (66.23 to 66.24). Vayu in anger stopped blowing (66.25); Brahma's boon: no weapon
# can kill him (66.27); Indra's boon: death only by his own will (66.28). Jambavan then reminds him of his strength.
# Uttara Kanda 35 (Shastri, wisdomlib; Dutt section XL): Anjana went to the forest for fruit, the hungry child saw the
# rising sun and leapt; Vayu followed to cool him; Surya did not burn him, seeing a child; Rahu, come to seize the sun,
# fled and complained to Indra; Indra came on Airavata; the child went for Airavata too; vajra; left jaw broke;
# Vayu withdrew into a cave and creatures lost breath.
# Uttara Kanda 36 (Shastri): Brahma revived the child with his touch; boons (Indra: name, vajra cannot harm; Surya: a
# hundredth of his radiance; Brahma: his weapons cannot harm). Sages of the Bhrigu and Angiras lines cursed him for
# troubling hermitages: he would not know his strength until reminded.
SAYFIX={}
SCRIPT=[
 ("hook",["बाल हनुमान ने *सूर्य* को *फल* क्यों समझ लिया?", "और उनका नाम *हनुमान* कैसे पड़ा?"]),
 ("birth",["*वाल्मीकि रामायण* के *किष्किंधा कांड* में, *जाम्बवान* यह कथा सुनाते हैं।",
           "हनुमान की माता *अंजना* थीं, वानर राज *केसरी* की पत्नी।", "और उनके पिता थे, *वायु देव*।"]),
 ("hunger",["*उत्तर कांड* में *अगस्त्य मुनि* बताते हैं, एक दिन माता अंजना, *फल* लेने वन में गईं।",
            "पीछे बालक को, ज़ोर की *भूख* लगी।"]),
 ("leap",["तभी उसने *उगता हुआ लाल सूर्य* देखा, और उसे *पका फल* समझ लिया।",
          "बालक *आकाश* में उछल पड़ा।", "किष्किंधा कांड के अनुसार, *तीन सौ योजन* तक।"]),
 ("surya",["*वायु देव* ठंडी हवा बनकर साथ चले, ताकि सूर्य की *गर्मी* उसे न जलाए।",
           "सूर्य देव ने भी सोचा, यह तो *बालक* है, इसे अपनी *भूल* का पता नहीं।", "और उसे *नहीं जलाया*।"]),
 ("rahu",["उसी दिन *राहु*, सूर्य को *ग्रसने* आया था।",
          "बालक उसकी ओर लपका, और राहु *डरकर भागा*।", "राहु ने जाकर *इंद्र* से शिकायत की।"]),
 ("vajra",["इंद्र *ऐरावत* हाथी पर आए।", "बालक ने ऐरावत को भी *फल* समझा, और उसकी ओर लपका।",
           "तब इंद्र ने *वज्र* चला दिया।"]),
 ("jaw",["बालक एक *पर्वत* पर गिरा, और उसकी बाईं *हनु*, यानी *जबड़ा* टूट गया।",
         "इसी से उनका नाम पड़ा, *हनुमान*।"]),
 ("vayu",["बेटे को घायल देख, *वायु देव* क्रोध में, उसे लेकर एक *गुफा* में चले गए, और *बहना रोक दिया*।",
          "तीनों लोकों में, प्राणियों की *साँस* रुकने लगी।"]),
 ("boons",["तब *ब्रह्मा* ने बालक को *छूकर*, फिर से जीवित किया।",
           "देवताओं ने *वर* दिए।", "*सूर्य* ने अपने *तेज* का *सौवाँ भाग* दिया।",
           "ब्रह्मा ने वर दिया, कोई *अस्त्र* उन्हें नहीं मार सकेगा।",
           "और किष्किंधा कांड में, इंद्र का वर है, उनकी *मृत्यु* उनकी *इच्छा* से ही होगी।"]),
 ("curse",["बड़े होकर बालक, ऋषियों के *आश्रमों* में *उत्पात* करने लगा।",
           "तब *भृगु* और *अंगिरा* कुल के ऋषियों ने *श्राप* दिया।",
           "वह अपना *बल भूल* जाएगा, जब तक कोई उसे *याद* न दिलाए।"]),
 ("end",["इसीलिए *समुद्र* के किनारे, *जाम्बवान* ने हनुमान को उनका *बल* याद दिलाया।",
         "और हनुमान, *लंका* जाने को तैयार हो गए।"]),
]
def chunks(line):
    parts=re.split(r'(?<=[,।?!])\s+',line)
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
