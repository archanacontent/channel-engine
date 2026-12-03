import json, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
J='Jaganaath'; B='Bala-bhadra'; L='Luckshmee'; C='chaan-daala'
J='Jalandhara'; S='Shaali-graam'
SCRIPT=[
 ("hook",[("Today, on Dev Uthani Ekadashi, Lord Vishnu wakes from his four month sleep.",["Today, on *Dev Uthani Ekadashi*,","Lord Vishnu *wakes*","from his *four month sleep*."]),
          ("And in homes across India, he is married to Tulsi, the holy basil, in the form of a black stone. This is why.",
           ["And in homes across India,","he is *married to Tulsi*,","the holy basil,","in the form of a *black stone*.","This is *why*."])]),
 ("birth",[("Long ago, a fire born of Lord Shiva's anger fell into the ocean, and became a child.",["Long ago, a *fire*","born of Lord Shiva's *anger*","fell into the *ocean*,","and became a child."]),
          (f"He grew into {J}, the ah-soora king who drove the gods out of heaven.",["He grew into *Jalandhara*,","the asura king who drove the gods","*out of heaven*."])]),
 ("vrinda",[(f"His wife, Vrinda, was one of Lord Vishnu's greatest devotees.",["His wife, *Vrinda*,","was one of Lord Vishnu's","*greatest devotees*."]),
           ("Her devotion to her husband was so complete, it made him unbeatable.",["Her devotion to her husband","was so complete,","it made him *unbeatable*."])]),
 ("war",[(f"When {J} set his eyes on Goddess Paar-vati, Lord Shiva went to war.",["When Jalandhara set his eyes","on *Goddess Parvati*,","Lord Shiva *went to war*."]),
         ("But as long as Vrinda's vow held, even Shiva could not kill him.",["But as long as *Vrinda's vow* held,","even Shiva","*could not kill him*."])]),
 ("trick",[("So Lord Vishnu went to Vrinda in disguise.",["So Lord Vishnu went to Vrinda","*in disguise*."]),
          (f"He showed her a vision of her husband's death. Then he appeared before her, in {J}'s own form.",
           ["He showed her a *vision*","of her husband's death.","Then he appeared before her,","in *Jalandhara's own form*."])]),
 ("vow",[("Believing her husband had come home, Vrinda embraced him.",["Believing her husband had *come home*,","Vrinda *embraced* him."]),
         (f"In that moment her vow broke. And on the battlefield, Lord Shiva struck {J} down.",
          ["In that moment *her vow broke*.","And on the battlefield,","Lord Shiva *struck Jalandhara down*."])]),
 ("curse",[("When Vrinda saw who stood before her, she cursed her own Lord.",["When Vrinda saw who stood before her,","she *cursed her own Lord*."]),
          ("You have a heart of stone. Become a stone.",["You have a *heart of stone*.","*Become a stone*."])]),
 ("stone",[(f"Lord Vishnu accepted it, and became the {S}, the black stone of the Gandaki river.",
           ["Lord Vishnu *accepted it*,","and became the *Shaligram*,","the black stone","of the *Gandaki river*."])]),
 ("lakshmi",[("Goddess Lakshmi begged Vrinda to take the curse back.",["Goddess *Lakshmi* begged Vrinda","to *take the curse back*."]),
           ("Vrinda relented, and gave up her life in the fire.",["Vrinda *relented*,","and gave up her life","*in the fire*."])]),
 ("tulsi",[("From her ashes grew the Tulsi plant.",["From her ashes","grew the *Tulsi plant*."]),
          (f"Lord Vishnu blessed her. No offering to me is complete without your leaves. And every year, my {S} form will marry you.",
           ["Lord Vishnu *blessed* her.","No offering to me is complete","without *your leaves*.","And every year,","my Shaligram form","will *marry you*."])]),
 ("rama",[("The Shiva Purana remembers a second curse.",["The *Shiva Purana*","remembers a *second curse*."]),
          ("You too will lose your wife, and need monkeys to find her. Ages later, as Lord Rama, he did.",
           ["You too will *lose your wife*,","and need *monkeys* to find her.","Ages later,","as *Lord Rama*, he did."])]),
 ("end",[("So the day Lord Vishnu wakes, the wedding season begins with his own. Happy Dev Uthani Ekadashi.",
          ["So the day Lord Vishnu *wakes*,","the wedding season begins","with *his own*.","Happy *Dev Uthani Ekadashi*."])]),
]
V=dict(voice='bm_george',speed=0.98,lang='en-gb')
k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
for scene,sents in SCRIPT:
    sc={'scene':scene,'start':t,'caps':[]}
    for i,(say,chunks) in enumerate(sents):
        s,sr=k.create(say,voice=V['voice'],speed=V['speed'],lang=V['lang']); s=trim(np.asarray(s,np.float32))
        d=len(s)/SR; L_=[len(c.replace('*',''))+4 for c in chunks]; tot=sum(L_); c0=t
        for c,l in zip(chunks,L_):
            dd=d*l/tot; sc['caps'].append({'text':c,'start':round(c0,3),'end':round(c0+dd,3)}); c0+=dd
        gap=0.3 if i<len(sents)-1 else 0.55
        parts+=[s,np.zeros(int(SR*gap),np.float32)]; t+=d+gap
    sc['end']=t; out.append(sc)
parts.append(np.zeros(int(SR*1.2),np.float32)); t+=1.2; out[-1]['end']=t
v=np.concatenate(parts); v=v/(np.max(np.abs(v))+1e-9)*0.89
sf.write('audio/voice.wav',v,SR); json.dump(out,open('timing.json','w'),indent=1)
for sc in out: print(sc['scene'],round(sc['start'],2),round(sc['end'],2))
