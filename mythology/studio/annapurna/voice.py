import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Annapurna Jayanti, 23 Dec 2026 PM. Date: Drik Panchang (Annapurna Jayanti, Wed 23 Dec 2026, Margashirsha Purnima).
# Folk tradition, no single Purana: every story beat is told as कथा / मान्यता.
# Checked against en.wikipedia.org/wiki/Annapurna_(goddess) (Shiva says everything material, food too, is illusion;
# Parvati disappears; famine, even gods find no food; the only food is in her kitchen at Kashi as Annapurna; Shiva begs and
# she feeds him; iconography: pot of porridge and golden ladle) and hindu-blog.com 2009/05 story-of-goddess-annapoorna
# (Parvati: if food is illusion so am I; she vanishes; drought; gods, humans and demons pray; she returns in Kashi and
# feeds everyone; Shiva comes with his begging bowl; he concedes food sustains the body that houses the soul). The dice
# game prelude in hindu-blog.com is left out. Stotra: en.wikipedia.org/wiki/Annapurna_Stotra (Adi Shankara,
# "bhikṣāṃ dēhi kṛpāvalambanakarī mātānnapūrṇēśvarī"). Temple: en.wikipedia.org/wiki/Annapurna_Devi_Mandir (Varanasi).
SAYFIX={}
SCRIPT=[
 ("hook",["*शिव जी* को *काशी* में *भिक्षा* क्यों माँगनी पड़ी?", "और क्या है *अन्नपूर्णा जयंती* का महत्व?"]),
 ("folk",["यह कथा किसी एक पुराण से नहीं, *लोक परंपरा* से आती है, और इसके कई रूप मिलते हैं।"]),
 ("maya",["कथा है कि एक बार *कैलाश* पर, *शिव जी* ने *पार्वती* से कहा, यह संसार *माया* है।",
          "और *भोजन* भी माया ही है।"]),
 ("vanish",["पार्वती ने कहा, अगर भोजन माया है, तो मैं भी *माया* हूँ।", "और वे *अदृश्य* हो गईं।"]),
 ("famine",["उनके जाते ही, धरती *बंजर* हो गई, और *अकाल* पड़ गया।",
            "देवता, मनुष्य, और असुर, सब *भूख* से व्याकुल हो गए।"]),
 ("kitchen",["तब पार्वती, *काशी* में *अन्नपूर्णा* बनकर प्रकट हुईं।",
             "उन्होंने एक *रसोई* खोली, और सबको भोजन कराने लगीं।",
             "अब पूरे संसार में भोजन, सिर्फ इसी रसोई में था।"]),
 ("beg",["तब *शिव जी* भी, अपना *भिक्षापात्र* लेकर, देवी के द्वार पहुँचे।",
         "देवी ने अपनी *करछी* से, उनके पात्र में *भोजन* डाला।"]),
 ("lesson",["कथा है कि तब शिव जी ने माना, भोजन केवल माया नहीं है।",
            "यही उस *शरीर* को चलाता है, जिसमें *आत्मा* रहती है।"]),
 ("stotra",["*आदि शंकराचार्य* के *अन्नपूर्णा स्तोत्र* में भी, देवी से यही माँगा गया है।",
            "*भिक्षां देहि*, माँ अन्नपूर्णेश्वरी।"]),
 ("answer",["*मार्गशीर्ष पूर्णिमा* को, *अन्नपूर्णा जयंती* मनाई जाती है।",
            "मान्यता है कि इस दिन, देवी अन्नपूर्णा का *अवतरण* हुआ था।"]),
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
