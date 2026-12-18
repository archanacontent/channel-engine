import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Barbarik / Khatu Shyam, 19 Dec 2026 PM.
# Skanda Purana, Maheshvara Khanda, Kaumarika Khanda (Tagare tr., wisdomlib):
#  ch. 60: Barbarika is the son of Ghatotkacha (son of Bhima) and Kamakantakata, daughter of Muru; "In a moment he became a young man".
#  ch. 66: he boasts he will slay the whole Kaurava army within one muhurta; Krishna beheads him with his discus, fulfilling
#  Brahma's old curse; Chandika sprinkles the head with nectar; the head asks to see the battle and goes up a mountain peak;
#  after the war Krishna tells him to move about the worlds and be worshipped.
# Folk / Khatu tradition (Wikipedia "Khatu Shyam Temple"; Udaipur Times; Exotic India): three invincible arrows; vow to support the
#  weaker side; Krishna, as a Brahmin, asks for his head as charity because the vow would destroy both armies; he gives it;
#  boon to be worshipped as Shyam in Kali Yuga; "Haare ka Sahara"; per legend the head was unearthed at Shyam Kund, Khatu.
SAYFIX={}
SCRIPT=[
 ("hook",["जो योद्धा *महाभारत युद्ध*, *एक पल* में खत्म कर सकता था, उसने अपना *सिर* क्यों दे दिया?"]),
 ("who",["यह योद्धा था, *बर्बरीक*।",
         "*स्कंद पुराण* के *कौमारिका खंड* में, बर्बरीक, *भीम* का पोता, और *घटोत्कच* का पुत्र है।",
         "कथा है कि जन्म लेते ही, वह पल भर में *युवा* हो गया।"]),
 ("arrows",["*खाटू* की *लोक परंपरा* में कथा है, कि उसके पास *तीन अचूक बाण* थे।",
            "और उसका *वचन* था, कि युद्ध में वह, *हारने वाले* पक्ष का साथ देगा।"]),
 ("ask",["कथा है कि श्रीकृष्ण समझ गए, इस वचन से वह, *दोनों सेनाओं* का नाश कर देगा।",
         "तब श्रीकृष्ण ने, *ब्राह्मण* के वेश में, उससे *सिर का दान* माँगा।",
         "और बर्बरीक ने, *बिना झिझके*, अपना *सिर* दे दिया।"]),
 ("skanda",["*स्कंद पुराण* की कथा, कुछ *अलग* है।",
            "वहाँ बर्बरीक कहता है, कि वह पूरी *कौरव सेना* को, *एक मुहूर्त* में मार देगा।",
            "तब श्रीकृष्ण, *सुदर्शन चक्र* से उसका सिर काट देते हैं। पुराण के अनुसार, यह *ब्रह्मा जी* के एक पुराने *श्राप* से हुआ।"]),
 ("watch",["*देवी चंडिका* ने, उस सिर पर *अमृत* छिड़का।",
           "बर्बरीक ने युद्ध *देखने* की इच्छा जताई, और उसका सिर, *पर्वत* की चोटी से, पूरा युद्ध देखता रहा।",
           "युद्ध के बाद श्रीकृष्ण ने कहा, कि वह लोकों में *पूजा* जाएगा।"]),
 ("shyam",["*लोक मान्यता* है, कि श्रीकृष्ण ने उसे वरदान दिया, कि *कलियुग* में वह, उनके ही नाम *श्याम* से पूजा जाएगा।",
           "*राजस्थान* के *खाटू* में, उनका *मंदिर* है, और मान्यता है कि उनका *शीश*, वहीं *श्याम कुंड* में मिला था।",
           "भक्त उन्हें, *हारे का सहारा* कहते हैं।"]),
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
