import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Mahishasura, 17 Dec 2026 PM (Masik Durgashtami).
# Boon: Devi Bhagavata Purana, Skandha 5, ch. 2 (sacred-texts.com bk05ch02, Vijnanananda translation): tapas on Sumeru,
# asked immortality; Brahma: birth is followed by death; asked that no male deva, danava or human can kill him, "how can
# women slay me"; Brahma: death will come through a woman. Drik Panchang Masik Durgashtami vrat katha agrees.
# Battle: Devi Mahatmya ch. 2 v2-3 (100-year war, Mahisha takes Indra's seat), ch. 3 (Markandeya Purana ch. 83), verse
# numbers from devimahatmyam.aurobharati.in: Chikshura's spear shattered by her shakti (v9-10); Chamara on an elephant, lion
# leaps and severs his head with a paw (v11-16); buffalo form: hooves, tail lashing the ocean, horns hurling mountains
# (v21-27); bound by her noose he leaves the buffalo form (v29), becomes lion, man with sword, elephant, buffalo again (v30-33);
# she leaps on him, foot on his neck, strikes with trident (v40); he half emerges from his own mouth (v41); beheaded with her
# great sword (v42). Ch. 4 (MP 84): devas praise the goddess (Shakradi stuti). Cross-check: Wikipedia Devi Mahatmya.
SAYFIX={}
SCRIPT=[
 ("hook",["एक *भैंसे* के रूप वाले राक्षस को, कोई *देवता* क्यों नहीं मार सका?"]),
 ("tapas",["*देवी भागवत पुराण* के पाँचवें स्कंध में, महिषासुर *तप* करके, *ब्रह्मा जी* से *अमरता* माँगता है।",
           "ब्रह्मा जी कहते हैं, जिसका जन्म हुआ है, उसकी *मृत्यु* निश्चित है।"]),
 ("boon",["तब वह माँगता है, कि कोई *देवता*, दानव या *मनुष्य*, यानी कोई भी *पुरुष*, उसे न मार सके।",
          "उसे लगा, एक *स्त्री* भला उसे कैसे मारेगी?",
          "ब्रह्मा जी ने कहा, तुम्हारी मृत्यु, एक *स्त्री* के हाथों ही होगी।"]),
 ("heaven",["*दुर्गा सप्तशती* में, *सौ साल* के युद्ध में देवता हार जाते हैं, और महिषासुर *इंद्र* के आसन पर बैठ जाता है।",
            "तब देवताओं के तेज से, *देवी* प्रकट होती हैं, और *सिंह* पर सवार होकर युद्ध में उतरती हैं।"]),
 ("generals",["पहले उसका सेनापति *चिक्षुर* लड़ता है, और देवी की *शक्ति* उसके भाले के *सौ टुकड़े* कर देती है।",
              "फिर *चामर* हाथी पर आता है, तो देवी का *सिंह* उछलकर, *पंजे* से उसका सिर अलग कर देता है।"]),
 ("buffalo",["तब महिषासुर खुद *भैंसे* के रूप में आता है।",
             "उसके *खुरों* से धरती टूटने लगती है, *पूँछ* की मार से समुद्र उफन पड़ता है, और *सींगों* से वह पहाड़ उछालता है।"]),
 ("forms",["देवी उसे *पाश* में बाँधती हैं, तो वह भैंसे का रूप छोड़ देता है।",
           "वह *सिंह* बनता है, फिर तलवार वाला *पुरुष*, फिर विशाल *हाथी*, और फिर से *भैंसा*।"]),
 ("slay",["देवी उछलकर, अपना *पैर* उसकी *गर्दन* पर रखती हैं, और *त्रिशूल* से प्रहार करती हैं।",
          "वह अपने ही मुँह से, *आधा* ही बाहर निकल पाता है।",
          "तब देवी अपनी बड़ी *तलवार* से, उसका *सिर* काट देती हैं।"]),
 ("name",["इसीलिए देवी को कहते हैं, *महिषासुरमर्दिनी*।",
          "सप्तशती के *चौथे अध्याय* में, देवता मिलकर, देवी की *स्तुति* करते हैं।"]),
 ("end",["*मासिक दुर्गाष्टमी की शुभकामनाएँ*।"]),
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
