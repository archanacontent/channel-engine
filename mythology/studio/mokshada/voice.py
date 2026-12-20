import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Mokshada Ekadashi vrat katha, 21 Dec 2026 PM. Swapped in from 19 Dec AM because Mokshada Ekadashi fell on 20 Dec 2026
# (tithi 19 Dec 22:09 to 20 Dec 20:14 IST; Daily Jagran citing Drik Panchang). The story is vrat katha, voiced as कथा.
# King Vaikhanasa of Champaka (Wikipedia; ISKCON Bangalore: Champakanagar). Dream of his father suffering in naraka,
# asking to be freed (Drik Panchang, ISKCON). Brahmins / ministers send him to Parvata Muni, who sees past, present and future
# (Drik, ISKCON, Wikipedia). Cause: the father's wrong to his wife in a past life (all three; details differ, so left
# general). Remedy: keep the Margashirsha Shukla Ekadashi fast and give its merit to the father (Drik, ISKCON). King fasts
# with family; father freed and goes to heaven (all three). Brahmanda Purana per ISKCON and Wikipedia (Wikipedia also
# names Padma Purana): voiced as परंपरा. The narrator to Yudhishthira or Arjuna differs, so it is left out.
SAYFIX={'20 दिसंबर':'बीस दिसंबर'}
SCRIPT=[
 ("hook",["एक राजा ने, *नरक* में फँसे अपने *पिता* को कैसे मुक्त कराया?"]),
 ("intro",["यह *मोक्षदा एकादशी* की *व्रत कथा* है।",
           "परंपरा इसे, *ब्रह्मांड पुराण* से जोड़ती है।"]),
 ("king",["*कथा है*, कि *चंपक नगर* में, *वैखानस* नाम के एक राजा राज करते थे।"]),
 ("dream",["एक रात *सपने* में, उन्होंने अपने पिता को *नरक* में कष्ट भोगते देखा।",
           "पिता कह रहे थे, बेटा, मुझे यहाँ से *मुक्त* कराओ।"]),
 ("brahmins",["सुबह राजा ने, *ब्राह्मणों* को अपना सपना बताया।",
              "उन्होंने राजा को, *पर्वत मुनि* के आश्रम जाने को कहा।"]),
 ("muni",["पर्वत मुनि ने *ध्यान* लगाकर, राजा के पिता का *पिछला जन्म* देखा।",
          "उन्होंने बताया, कि पिता ने अपनी *पत्नी* के साथ *अन्याय* किया था, और उसी *पाप* का फल वे भोग रहे हैं।"]),
 ("remedy",["मुनि ने कहा, *मार्गशीर्ष शुक्ल एकादशी* का *व्रत* रखो,",
            "और उसका *पुण्य*, अपने पिता को दो।"]),
 ("fast",["राजा ने अपने *परिवार* के साथ व्रत रखा,",
          "और उसका पुण्य, पिता को *अर्पित* किया।"]),
 ("free",["*कथा है*, कि पिता नरक से *मुक्त* होकर, *स्वर्ग* चले गए।"]),
 ("end",["इसीलिए इस एकादशी को *मोक्षदा*, यानी *मोक्ष देने वाली* एकादशी कहते हैं।",
         "इस साल यह एकादशी, *20 दिसंबर* को थी।"]),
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
