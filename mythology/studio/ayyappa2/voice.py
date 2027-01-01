import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ayyappa, Part 2/14: black clothes, the mala, "Swami". 2 Jan 2027 AM. Sabarimala tradition, not scripture.
#  Kerala Tourism, Sabarimala rituals (keralatourism.org/sabarimala/rituals): devotees dress in black, "denoting
#   detachment from material things"; the mala is "a symbol of the willingness to undertake austerity"; it often has a
#   locket with Lord Ayyappa's picture; taken off only after the pilgrimage.
#  Onmanorama, Sabarimala special (2018): chain of Tulsi or Rudraksha with Ayyappa's image on the pendant; first
#   sanctified at a temple or by a senior pilgrim; every man who comes after the penance is called "Ayyappa", women
#   "Malikappurathamma"; belief that by the penance and journey one becomes Ayyappa himself.
#  Hinduism Today, May 1996: black or blue veshti; mala of rudraksha or tulsi; address all other pilgrims as
#   "Ayyappa" or "swami".
#  Dinamalar temple guide, Mandala vratham: dhoti in blue, black, green or saffron; say "swami saranam" before and
#   after conversations; first-time pilgrims are "Kanni swamy"; treat every devotee as Ayyappa or Malikapurathamman.
SAYFIX={'41':'इकतालीस','14':'चौदह','भाग 2':'भाग दो','भाग 3':'भाग तीन'}
SCRIPT=[
 ("hook",["अय्यप्पा भक्त, *काले कपड़े* क्यों पहनते हैं, और एक-दूसरे को *स्वामी* क्यों कहते हैं?"]),
 ("series",["यह है, *अय्यप्पा कथा*, *भाग 2*।",
            "कल हमने, *41 दिन* के मंडल व्रत की बात की थी।",
            "आज उसी व्रत की पहचान: *कपड़े*, *माला*, और *स्वामी* नाम।",
            "यह सब, *केरल* की मंदिर परंपरा है, यानी *मान्यता*।"]),
 ("clothes",["व्रत के दिनों में, भक्त *काली* या *नीली* धोती पहनते हैं।",
             "कई भक्त, *हरे* या *भगवा* वस्त्र भी पहनते हैं।",
             "केरल पर्यटन विभाग के अनुसार, काला रंग, *सांसारिक चीज़ों* से दूरी का संकेत है।"]),
 ("mala",["गले की *माला*, *तुलसी* या *रुद्राक्ष* के मनकों की होती है।",
          "उसके *लॉकेट* में, भगवान *अय्यप्पा* की छवि होती है।",
          "पहनने से पहले, माला को किसी *मंदिर* में, या किसी वरिष्ठ भक्त से, *पवित्र* कराया जाता है।",
          "यह माला, *तप* के संकल्प का प्रतीक है, और यात्रा पूरी होने पर ही *उतरती* है।"]),
 ("swami",["व्रत रखने वाले पुरुष भक्त को, *अय्यप्पा* या *स्वामी* कहकर बुलाया जाता है।",
           "महिला भक्तों को, *मालिकप्पुरत्तम्मा* कहा जाता है।",
           "पहली बार जाने वाला भक्त, *कन्नी स्वामी* कहलाता है।",
           "और बात शुरू करने से पहले, और बाद में, भक्त कहते हैं, *स्वामी शरणम्*।"]),
 ("why",["पर ऐसा क्यों?",
         "मान्यता है, कि कठोर व्रत और यात्रा से, भक्त स्वयं *अय्यप्पा* का रूप बन जाता है।",
         "इसीलिए, व्रत के दिनों में, हर भक्त को *अय्यप्पा* मानकर ही, उससे व्यवहार किया जाता है।"]),
 ("end",["अगले भाग में: सिर पर रखी *इरुमुडी* में क्या होता है, और नारियल में *घी* क्यों भरते हैं।",
         "*भाग 3*, कल सुबह। ज़रूर लौटिए।"]),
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
