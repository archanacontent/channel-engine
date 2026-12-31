import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Prahlad and Narasimha, 1 Jan 2027 PM. Scripture: Bhagavata Purana, Skandha 7 (vedabase.io translations).
#  7.2: Hiranyaksha killed by Vishnu; Hiranyakashipu vows revenge against Vishnu.
#  7.3.36: boon from Brahma: not within or outside any residence, not day or night, not on ground or in sky, not by
#   any weapon, not by any human or animal.
#  7.5.23-24: at school Prahlad names hearing, chanting and remembering Vishnu as the best learning.
#  7.5.43-44: trained elephants, poisonous snakes, spells, falls from a hilltop, imprisonment, poison, starvation,
#   cold, wind, fire, water, crushing stones; he could not kill his son.
#  7.8.12-14: "is He in this pillar?"; strikes the column with his fist. 7.8.15-17: a fearful sound; the Lord
#   appears, neither fully man nor lion. 7.8.20-22: eyes like molten gold, mane, teeth, nails as weapons.
#  7.8.29: places him on His thigh at the doorway of the assembly hall, tears him with His nails.
#   The evening (border of day and night) is from the commentary, so it is said as मान्यता.
#  7.9.1-3: demigods afraid; Lakshmi did not approach; Brahma sent Prahlad. Prahlad's prayers calm the Lord.
#  7.10.7: no material desire in his heart; 7.10.15-17: forgiveness for his father; 7.10.18: father purified with
#   twenty-one forefathers.
#  Holika's fire is later tradition and is left out.
SAYFIX={}
SCRIPT=[
 ("hook",["जिसे *आग* भी न जला सकी, उस *बालक* को किसने बचाया?"]),
 ("brother",["दैत्यराज *हिरण्यकशिपु* के भाई *हिरण्याक्ष* को, भगवान *विष्णु* ने मारा था।",
             "बदले की आग में, हिरण्यकशिपु ने विष्णु को, अपना सबसे बड़ा *शत्रु* मान लिया।"]),
 ("boon",["उसने कठोर *तप* करके, *ब्रह्मा जी* से वर माँगा।",
          "न घर के *भीतर* मरूँ, न *बाहर*। न *दिन* में, न *रात* में। न *धरती* पर, न *आकाश* में।",
          "न किसी *शस्त्र* से, न किसी *मनुष्य* से, न किसी *पशु* से।"]),
 ("son",["पर उसका अपना पुत्र, *प्रह्लाद*, विष्णु का *भक्त* निकला।",
         "गुरुकुल में पूछा गया, सबसे अच्छी *विद्या* क्या है?",
         "प्रह्लाद बोले, भगवान विष्णु की कथा *सुनना*, उनका *कीर्तन*, और उनका *स्मरण*।"]),
 ("attempts",["क्रोध में, हिरण्यकशिपु ने, अपने ही पुत्र को *मारने* का आदेश दिया।",
              "*हाथियों* से कुचलवाया, *विषैले साँपों* से डसवाया, *ज़हर* दिया, और *पहाड़* से गिराया।",
              "*आग* में डाला, *पानी* में डुबोया।",
              "पर प्रह्लाद को, *कुछ भी नहीं* हुआ।"]),
 ("pillar",["आखिर हिरण्यकशिपु ने पूछा, तेरा भगवान कहाँ है? क्या इस *खंभे* में भी है?",
            "और उसने खंभे पर, *मुक्का* मारा।"]),
 ("narasimha",["खंभे से एक भयानक *गर्जना* हुई, और प्रकट हुए, भगवान *नरसिंह*।",
               "न पूरे *मनुष्य*, न पूरे *सिंह*। आँखें पिघले *सोने* जैसी, और *नाखून* ही उनके शस्त्र।"]),
 ("kill",["भगवान ने उसे पकड़ा, सभा के *द्वार* पर, अपनी *जाँघों* पर रखा, और *नाखूनों* से उसका अंत कर दिया।",
          "न भीतर, न बाहर। न धरती, न आकाश। न शस्त्र, न मनुष्य, न पशु।",
          "और मान्यता है, कि वह *संध्या* का समय था। न दिन, न रात।"]),
 ("calm",["भगवान का *क्रोध* देखकर, देवता भी डर गए। देवी *लक्ष्मी* भी, पास नहीं गईं।",
          "तब ब्रह्मा जी ने, *प्रह्लाद* को भेजा, और प्रह्लाद की *स्तुति* से, भगवान *शांत* हुए।"]),
 ("end",["वर माँगने को कहा, तो प्रह्लाद ने माँगा, कि मन में कोई *कामना* न रहे।",
         "और फिर, अपने *पिता* के लिए *क्षमा* माँगी।",
         "भगवान बोले, तुम्हारे पिता, *इक्कीस पीढ़ियों* के साथ, *पवित्र* हो गए।"]),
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
            for a_,b_ in SAYFIX.items(): say=say.replace(a_,b_)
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
