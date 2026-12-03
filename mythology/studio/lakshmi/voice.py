import json, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
J='Jaganaath'; B='Bala-bhadra'; L='Luckshmee'; C='chaan-daala'
SCRIPT=[
 ("hook",[("Everyone knows that as Rama, Vishnu spent fourteen years in exile.",["Everyone knows that as *Rama*,","Vishnu spent *fourteen years* in exile."]),
          (f"Far fewer know that as {J} of Pooree, he was cursed by {L} herself, to twelve years of hunger.",
           ["Far fewer know that as *Jagannath* of Puri,","he was cursed by *Lakshmi* herself,","to *twelve years* of hunger."])]),
 ("intro",[("This is the Luckshmee Purana, written in Odia by the poet Bala-raam Daas.",["This is the *Lakshmi Purana*,","written in *Odia*","by the poet *Balaram Das*."])]),
 ("outing",[(f"One Thursday, on the day of her vrut, {L} went round the city, disguised as an old woman.",
            ["One *Thursday*, on the day of her *vrat*,","Lakshmi went *round the city*,","disguised as an *old woman*."])]),
 ("shriya",[(f"In the quarter of the outcastes, a poor {C} woman named Shree-ya had laid out lotus flowers for her.",
            ["In the quarter of the *outcastes*,","a poor *chandala* woman named *Shriya*","had laid out *lotus flowers* for her."]),
           ("Pleased, the goddess appeared, and granted every wish but one. Immortality.",
            ["Pleased, the goddess *appeared*,","and granted *every wish* but one.","*Immortality*."])]),
 ("balabhadra",[(f"But {J}'s elder brother, {B}, was furious.",["But Jagannath's *elder brother*,","*Balabhadra*, was furious."]),
           ("She had entered an untouchable's home, and come back without bathing.",["She had entered","an *untouchable's home*,","and come back *without bathing*."]),
           ("She is impure, he said. If she stays, I leave.",["She is *impure*, he said.","If she stays, *I leave*."])]),
 ("door",[(f"{J} offered a fine instead. {B} would not move.",["Jagannath offered a *fine* instead.","Balabhadra *would not move*."]),
          ("So the brothers barred the temple door.",["So the brothers","*barred the temple door*."])]),
 ("argue",[(f"{L} reminded them that they too had grown up in a cowherd's home.",["Lakshmi reminded them","that they too had grown up","in a *cowherd's home*."]),
           ("No one listened.",["*No one listened*."])]),
 ("curse",[("She took off her ornaments, and spoke her curse.",["She took off her *ornaments*,","and spoke her *curse*."]),
          ("For twelve years, you will have no food, no water, and no clothes.",["For *twelve years*,","you will have *no food*,","*no water*, and *no clothes*."]),
          (f"And you will eat only when a {C} woman serves you.",["And you will eat only","when a *chandala woman* serves you."])]),
 ("palace",[("Vishwakarma built her a palace of gold by the sea.",["*Vishwakarma* built her","a *palace of gold* by the sea."]),
           ("While the brothers slept, the eight Vay-taalas emptied the temple kitchen.",["While the brothers *slept*,","the *eight Vetalas*","*emptied* the temple kitchen."]),
           ("And Saraswati told every home in Pooree. Give them nothing.",["And *Saraswati* told every home in Puri.","*Give them nothing*."])]),
 ("wake",[("They woke to an empty kitchen. Even the Indra-dyumna tank had run dry.",["They woke to an *empty* kitchen.","Even the *Indradyumna tank*","had *run dry*."])]),
 ("beg",[("In torn clothes, under a broken umbrella, the lords of Pooree went begging.",["In *torn clothes*,","under a *broken umbrella*,","the lords of Puri went *begging*."]),
          ("People took them for thieves.",["People took them for *thieves*."]),
          ("Their rice vanished. The wind stole their puffed rice. The lotus pond turned to mud.",
           ["Their rice *vanished*.","The *wind* stole their puffed rice.","The lotus pond turned to *mud*."])]),
 ("gate",[("Starving, they chanted the Vedas at the gate of a golden palace by the sea.",["*Starving*, they chanted the *Vedas*","at the gate of a *golden palace*."]),
          (f"The maids said it belonged to a {C} woman.",["The maids said it belonged","to a *chandala woman*."])]),
 ("pots",[("They asked for pots, to cook for themselves.",["They asked for *pots*,","to *cook for themselves*."]),
          (f"{L} told Agni, the god of fire, not to light. The fire never caught.",["Lakshmi told *Agni*, the god of fire,","*not to light*.","The fire *never caught*."]),
          (f"In anger, {B} smashed the pots.",["In anger,","Balabhadra *smashed the pots*."])]),
 ("feast",[(f"At last, they agreed to eat food cooked by a {C} woman.",["At last, they agreed to eat","food cooked by a *chandala woman*."]),
          ("It was the same feast she once offered in the temple. They knew that taste at once.",
           ["It was the *same feast*","she once offered in the temple.","They *knew that taste* at once."])]),
 ("reunion",[(f"{B} sent his brother in, to take her hand, and say the fault was his.",["Balabhadra sent his brother in,","to *take her hand*,","and say *the fault was his*."]),
          (f"Inside, {L} was smiling.",["Inside, Lakshmi was *smiling*."])]),
 ("condition",[("She agreed to return, on one condition.",["She agreed to *return*,","on *one condition*."]),
          (f"Brahmins and {C}s would share food, from each other's hands.",["*Brahmins* and *chandalas* would *share food*,","from *each other's hands*."]),
          (f"{J} agreed, and led her back to the temple.",["Jagannath *agreed*,","and led her *back to the temple*."])]),
 ("end",[("Odisha remembers it as Maana-basa Goo-roo-baar, from the twenty sixth of November.",
           ["Odisha remembers it as","*Manabasa Gurubar*,","from *26 November*."]),
         ("The Luckshmee Purana, by Bala-raam Daas.",["The *Lakshmi Purana*,","by *Balaram Das*."])]),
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
        gap=0.28 if i<len(sents)-1 else 0.5
        parts+=[s,np.zeros(int(SR*gap),np.float32)]; t+=d+gap
    sc['end']=t; out.append(sc)
parts.append(np.zeros(int(SR*1.2),np.float32)); t+=1.2; out[-1]['end']=t
v=np.concatenate(parts); v=v/(np.max(np.abs(v))+1e-9)*0.89
sf.write('audio/voice.wav',v,SR); json.dump(out,open('timing.json','w'),indent=1)
for sc in out: print(sc['scene'],round(sc['start'],2),round(sc['end'],2))
