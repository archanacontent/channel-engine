import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Dattatreya's 24 gurus, 24 Dec 2026 AM. Story row, no festival date to confirm.
# Scripture: Bhagavata Purana 11.7 to 11.9 (vedabase.io, Prabhupada translation).
#  11.7.24 Krishna tells Uddhava the old account of King Yadu and a young avadhuta brahmana.
#  11.7.29-30 Yadu: everyone burns in the forest fire of lust and greed, yet you are untouched.
#  11.7.33-35 the 24 gurus: earth, air, sky, water, fire, moon, sun, pigeon, python, sea, moth, honeybee,
#   elephant, honey thief, deer, fish, Pingala, kurara, child, young girl, arrow maker, serpent, spider, wasp.
#  11.7.37 earth: harassed, do not leave your path. 11.7.48 moon: phases belong to the body, not the self.
#  11.7.52-74 the pigeon family and the hunter's net. 11.8.1-4 python: accept what comes unasked.
#  11.8.9-12 bee: take the essence of all scriptures, do not hoard; 11.8.15-16 honey thief.
#  11.8.22-44 Pingala of Videha waits past midnight, turns detached; 11.8.44 hope is the greatest misery.
#  11.9.5-10 young girl breaks her bangles to one on each wrist: live alone. 11.9.13 arrow maker misses the king.
#  11.9.20 spider and web: the Lord projects and withdraws the universe. 11.9.24 his own body as teacher.
#  11.9.32 Yadu becomes free from attachment.
# Tradition: the avadhuta is identified with Dattatreya (en.wikipedia.org/wiki/Dattatreya, 24 gurus legend;
#  the Bhagavata text itself does not name him), so the voiceover says परंपरा में ... माना जाता है.
SAYFIX={}
SCRIPT=[
 ("hook",["एक *ऋषि* ने *कबूतर* और *मधुमक्खी* को *गुरु* क्यों माना?", "और कौन थे उनके *चौबीस गुरु*?"]),
 ("yadu",["*भागवत पुराण* के ग्यारहवें स्कंध में, *श्रीकृष्ण* उद्धव को, राजा *यदु* की एक कथा सुनाते हैं।",
          "यदु ने एक युवा *अवधूत* ब्राह्मण को देखा, और पूछा।",
          "जब सब लोग *लोभ* और *काम* की आग में जलते हैं, तब आप इतने *शांत* कैसे हैं?"]),
 ("reply",["अवधूत ने कहा, मैंने *चौबीस गुरुओं* से सीखा है।",
           "*परंपरा* में इन अवधूत को, *दत्तात्रेय* माना जाता है।"]),
 ("earth",["पहली गुरु है *पृथ्वी*।",
           "लोग उसे कितना भी सताएँ, वह अपना *धैर्य* नहीं छोड़ती।"]),
 ("moon",["*चंद्रमा* घटता बढ़ता दिखता है, पर चंद्रमा *वही* रहता है।",
          "वैसे ही, *जन्म* से *मृत्यु* तक के बदलाव, शरीर के हैं, *आत्मा* के नहीं।"]),
 ("pigeon",["*कबूतर* का एक जोड़ा, अपने बच्चों से बहुत *मोह* करता था।",
            "एक दिन बच्चे *शिकारी* के *जाल* में फँस गए।",
            "माँ उनके पास कूद पड़ी, और दुख में डूबा पिता भी जाल में जा गिरा।",
            "सीख यह, कि अधिक *मोह* दुख देता है।"]),
 ("python",["*अजगर* भोजन के पीछे नहीं भागता।",
            "जो अपने आप मिल जाए, उसी में *संतोष*, यह अजगर की सीख है।"]),
 ("bee",["*मधुमक्खी* हर फूल से थोड़ा थोड़ा *रस* लेती है।",
         "वैसे ही, हर *शास्त्र* से उसका *सार* लेना चाहिए।",
         "पर मधुमक्खी का जमा किया *शहद*, कोई और ही ले जाता है।",
         "इसलिए अवधूत कहते हैं, *संग्रह* मत करो।"]),
 ("pingala",["*विदेह* नगर की *पिंगला*, आधी रात तक, किसी धनी पुरुष के आने की *आशा* में जागती रही।",
             "कोई नहीं आया, और उसके मन में *वैराग्य* जागा।",
             "उसने आशा छोड़ दी, और *चैन* से सो गई।",
             "भागवत कहता है, *आशा* ही सबसे बड़ा *दुख* है।"]),
 ("bangles",["एक *कन्या* धान कूट रही थी, और उसकी *चूड़ियाँ* खनक रही थीं।",
             "उसने चूड़ियाँ तोड़ दीं, जब तक हर हाथ में *एक* ही न बची।",
             "सीख यह, कि *अकेले* रहने से मन शांत रहता है।"]),
 ("arrow",["एक *बाण बनाने वाला*, अपने काम में इतना *एकाग्र* था,",
           "कि पास से *राजा की सवारी* निकल गई, और उसे पता तक न चला।"]),
 ("spider",["*मकड़ी* अपने मुँह से *जाल* बनाती है, और फिर उसे वापस *समेट* लेती है।",
            "वैसे ही *भगवान*, सृष्टि रचते हैं, और उसे अपने में समेट लेते हैं।"]),
 ("answer",["अवधूत ने कहा, मेरा अपना *शरीर* भी गुरु है, जो बताता है कि यह *नश्वर* है।",
            "यह सुनकर, राजा यदु *आसक्ति* से मुक्त हो गए।"]),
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
