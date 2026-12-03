import json, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# scene -> sentences (say text, caption chunks with *highlight*)
SCRIPT=[
 ("ghats",[("Every year, on the full moon of Kartik, the ghats of Varanasi glow with countless lamps.",
            ["Every year, on the *full moon* of *Kartik*,","the ghats of *Varanasi* glow","with *countless lamps*."]),
           ("People call it the Diwali of the gods. And it began with three brothers.",
            ["People call it the *Diwali of the gods*.","And it began with *three brothers*."])]),
 ("brothers",[("Long ago, the three sons of the ah-soora Taaraka-soora won a boon from Lord Brahma.",
            ["Long ago, the *three sons*","of the asura *Tarakasura*","won a *boon* from Lord *Brahma*."])]),
 ("cities",[("The great architect Maaya built them three flying cities.",
            ["The great architect *Maya*","built them *three flying cities*."]),
          ("One of gold in the heavens. One of silver in the sky. And one of iron on the earth.",
            ["One of *gold* in the heavens.","One of *silver* in the sky.","And one of *iron* on the earth."])]),
 ("align",[("But the boon had one condition.",["But the boon had *one condition*."]),
          ("The cities could fall only to a single arrow, at the moment all three stood in a line.",
            ["The cities could fall only","to a *single arrow*,","at the moment all three","stood *in a line*."]),
          ("A moment that came once in a thousand years.",["A moment that came","once in a *thousand years*."])]),
 ("cruel",[("Safe inside their cities, the brothers grew cruel.",["Safe inside their cities,","the brothers grew *cruel*."])]),
 ("shiva",[("So the gods turned to Shiva.",["So the gods turned to *Shiva*."])]),
 ("weapon",[("The whole universe became his weapon.",["The whole *universe*","became his *weapon*."]),
           ("The earth became his chariot. The sun and the moon, its wheels. Mount Mayroo, his bow. And Vishnu himself, the arrow.",
            ["The *earth* became his chariot.","The *sun* and the *moon*, its wheels.","Mount *Meru*, his bow.","And *Vishnu* himself, the arrow."])]),
 ("strike",[("When the three cities finally aligned, Shiva let go.",["When the three cities","finally *aligned*,","Shiva *let go*."]),
           ("One arrow. Three cities. Gone.",["One arrow. *Three cities.* Gone."])]),
 ("lamps",[("It was the full moon of Kartik. The gods lit lamps across the heavens,",
            ["It was the *full moon* of Kartik.","The gods *lit lamps*","across the *heavens*,"]),
          ("and Shiva became Trip-oorari, the destroyer of the three cities.",
            ["and Shiva became *Tripurari*,","the *destroyer*","of the three cities."])]),
 ("end",[("That is Dev Deepawali. Happy Kartik Poornima.",["That is *Dev Deepawali*.","Happy *Kartik Purnima*."])]),
]
V=dict(voice='bm_george',speed=0.95,lang='en-gb')
k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
for scene,sents in SCRIPT:
    sc={'scene':scene,'start':t,'caps':[]}
    for i,(say,chunks) in enumerate(sents):
        s,sr=k.create(say,voice=V['voice'],speed=V['speed'],lang=V['lang']); s=trim(np.asarray(s,np.float32))
        d=len(s)/SR; L=[len(c.replace('*','')) for c in chunks]; tot=sum(L); c0=t
        for c,l in zip(chunks,L):
            out_d=d*l/tot; sc['caps'].append({'text':c,'start':round(c0,3),'end':round(c0+out_d,3)}); c0+=out_d
        gap=0.35 if i<len(sents)-1 else 0.6
        parts+=[s,np.zeros(int(SR*gap),np.float32)]; t+=d+gap
    sc['end']=t; out.append(sc)
parts.append(np.zeros(int(SR*1.2),np.float32)); t+=1.2; out[-1]['end']=t
v=np.concatenate(parts); v=v/(np.max(np.abs(v))+1e-9)*0.89
sf.write('audio/voice.wav',v,SR); json.dump(out,open('timing.json','w'),indent=1)
for sc in out: print(sc['scene'],round(sc['start'],2),round(sc['end'],2))
print('total',round(t,2))
