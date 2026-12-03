import json, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
SCRIPT=[
 ("hook",[("Everyone knows Hanoomaan as Rama's greatest devotee.",["Everyone knows *Hanuman*","as Rama's *greatest devotee*."]),
          ("Few know that the first time they met, Hanoomaan came in disguise.",["Few know that the *first time* they met,","Hanuman came *in disguise*."])]),
 ("lake",[("After Sita was taken, Rama and Luksh-mana searched the forests of the south, and reached Lake Pumpaa.",
           ["After *Sita* was taken,","Rama and *Lakshmana*","searched the forests of the south,","and reached *Lake Pampa*."])]),
 ("sugriva",[("On Mount Rishya-mooka above them, the exiled monkey king, Su-greeva, watched in fear.",
           ["On Mount *Rishyamuka* above them,","the exiled monkey king, *Sugriva*,","watched *in fear*."]),
          ("Two armed strangers, dressed like hermits. He feared his brother Vaali had sent them to kill him.",
           ["Two *armed strangers*,","dressed like *hermits*.","He feared his brother *Vali*","had sent them *to kill him*."])]),
 ("send",[("So he sent his wisest minister to find out who they were.",["So he sent his *wisest minister*","to find out *who they were*."])]),
 ("disguise",[("Hanoomaan set aside his monkey form, and came down the mountain as a wandering ascetic.",
           ["Hanuman set aside","his *monkey form*,","and came down the mountain","as a *wandering ascetic*."])]),
 ("meet",[("He bowed, praised the two brothers, and asked who they were.",["He *bowed*, praised the two brothers,","and asked *who they were*."]),
          ("Then he told them the truth. He was Su-greeva's minister, the son of the wind god.",
           ["Then he told them *the truth*.","He was *Sugriva's minister*,","the son of the *wind god*."])]),
 ("praise",[("Rama turned to Luksh-mana, amazed.",["Rama turned to Lakshmana, *amazed*."]),
          ("No one could speak like this, he said, without knowing the Rig, the Yajoor and the Saama Vedas.",
           ["No one could speak like this, he said,","without knowing the *Rig*,","the *Yajur*","and the *Sama Vedas*."]),
          ("He spoke at length, without a single error. His voice was clear and pleasing. Even an enemy with a raised sword would be won over.",
           ["He spoke at length,","without a *single error*.","His voice was *clear and pleasing*.","Even an enemy with a *raised sword*","would be *won over*."])]),
 ("carry",[("Then Hanoomaan took his true form, lifted both brothers onto his back, and carried them to Su-greeva.",
           ["Then Hanuman took his *true form*,","lifted *both brothers* onto his back,","and carried them *to Sugriva*."])]),
 ("end",[("That meeting began the friendship that would one day lead Hanoomaan to Lanka.",
           ["That meeting began the *friendship*","that would one day","lead Hanuman to *Lanka*."]),
         ("Vaalmeeki Ramayana. Kish-kindha Kaanda, chapters three and four.",["*Valmiki Ramayana*","Kishkindha Kanda, chapters *3 and 4*."])]),
]
V=dict(voice='bm_george',speed=0.95,lang='en-gb')
k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
for scene,sents in SCRIPT:
    sc={'scene':scene,'start':t,'caps':[]}
    for i,(say,chunks) in enumerate(sents):
        s,sr=k.create(say,voice=V['voice'],speed=V['speed'],lang=V['lang']); s=trim(np.asarray(s,np.float32))
        d=len(s)/SR; L=[len(c.replace('*',''))+4 for c in chunks]; tot=sum(L); c0=t
        for c,l in zip(chunks,L):
            dd=d*l/tot; sc['caps'].append({'text':c,'start':round(c0,3),'end':round(c0+dd,3)}); c0+=dd
        gap=0.35 if i<len(sents)-1 else 0.6
        parts+=[s,np.zeros(int(SR*gap),np.float32)]; t+=d+gap
    sc['end']=t; out.append(sc)
parts.append(np.zeros(int(SR*1.2),np.float32)); t+=1.2; out[-1]['end']=t
v=np.concatenate(parts); v=v/(np.max(np.abs(v))+1e-9)*0.89
sf.write('audio/voice.wav',v,SR); json.dump(out,open('timing.json','w'),indent=1)
for sc in out: print(sc['scene'],round(sc['start'],2),round(sc['end'],2))
