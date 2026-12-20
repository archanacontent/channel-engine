import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Gita Jayanti, Part 2: the Vishwaroop, 21 Dec 2026 AM. Bhagavad Gita ch. 11 (Swarupananda 1909 at sacred-texts.com,
# vedabase.io 11.8, holy-bhagavad-gita.org 11.12 and 11.32 to 11.33).
# 11.3 to 11.4 Arjuna asks to see the divine form if Krishna thinks him able. 11.8 not with these eyes; divine sight given.
# 11.9 Sanjaya: Hari showed the supreme form. 11.12 a thousand suns rising at once might resemble that splendour.
# 11.13 whole universe in one place in the body. 11.16 many arms, bellies, mouths, eyes; no end, middle or beginning.
# 11.26 to 11.27 sons of Dhritarashtra, Bhishma, Drona, Karna rush into the fearful mouths. 11.32 I am Time, destroyer of
# worlds; even without you these warriors will not survive. 11.33 be only the instrument. 11.45 to 11.46 Arjuna, afraid,
# asks for the four-armed form. 11.50 gentle form again. 11.53 to 11.54 not by Vedas, tapas, gifts or sacrifice; only by
# single-minded devotion.
SAYFIX={}
SCRIPT=[
 ("hook",["अर्जुन ने, श्रीकृष्ण के *विराट रूप* में क्या देखा?"]),
 ("ask",["*भगवद गीता* के *ग्यारहवें अध्याय* में, अर्जुन एक इच्छा रखते हैं।",
         "अगर आप मुझे योग्य समझें, तो मुझे अपना *ईश्वरीय रूप* दिखाइए।"]),
 ("eyes",["श्रीकृष्ण कहते हैं, तुम मुझे इन आँखों से नहीं देख सकते।",
          "मैं तुम्हें *दिव्य दृष्टि* देता हूँ।"]),
 ("suns",["संजय बताते हैं, आकाश में अगर *हज़ार सूर्य* एक साथ उगें,",
          "तो शायद उनका प्रकाश, उस रूप के *तेज* जैसा हो।"]),
 ("cosmos",["अर्जुन ने उस एक शरीर में, *पूरा ब्रह्मांड* एक जगह देखा।",
            "अनगिनत *भुजाएँ*, *मुख* और *आँखें*, और उस रूप का न *आदि* था, न *मध्य*, न *अंत*।"]),
 ("mouths",["फिर अर्जुन ने देखा, कि *भीष्म*, *द्रोण* और *कर्ण* समेत, कई योद्धा, उस रूप के *भयानक मुखों* में समा रहे हैं।"]),
 ("kaal",["श्रीकृष्ण कहते हैं, मैं *काल* हूँ, लोकों का नाश करने वाला।",
          "तुम्हारे बिना भी, ये योद्धा नहीं बचेंगे।",
          "तुम सिर्फ़ *निमित्त* बनो।"]),
 ("fear",["अर्जुन *डर* जाते हैं।",
          "वे कहते हैं, मुझे फिर से आपका *चार भुजाओं* वाला रूप दिखाइए।"]),
 ("end",["श्रीकृष्ण फिर से अपना *सौम्य रूप* लेते हैं।",
         "और कहते हैं, यह रूप न *वेदों* से, न *तप* से, न *दान* से देखा जा सकता है।",
         "सिर्फ़ *अनन्य भक्ति* से।"]),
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
