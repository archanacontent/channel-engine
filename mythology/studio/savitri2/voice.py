import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Savitri and Satyavan, Part 2, 9 Dec 2026 PM. Scripture: Mahabharata, Aranyaka (Vana) Parva, Pativrata Mahatmya,
# Critical Edition 3.281-283 (Ganguli 3.297-299). 281: Savitri's words (seven steps make friendship, company of the good),
# boons: 281.25 "any boon other than this man's life" -> father-in-law's sight; 281.30 -> kingdom; 281.36 -> 100 sons for Ashvapati;
# 281.43 "a fourth boon, other than his life" -> 100 sons from Satyavan; 281.50 "choose an incomparable boon" (no exception)
# -> "you gave me 100 sons yet take my husband", Satyavan's life; Yama frees him, 400 years. 282-283: he wakes as from sleep,
# night return, Dyumatsena sees, next morning Shalva people report the enemy killed, kingdom restored.
# Vat Savitri vrat and the banyan: tradition, said as मान्यता.
SCRIPT=[
 ("hook",["सावित्री ने, *यमराज* को, अपने ही *वचन* में, कैसे बाँधा?"]),
 ("recap",["*महाभारत* के *वन पर्व* में, यमराज, *सत्यवान* के प्राण लेकर, *दक्षिण* की ओर चले।",
           "नारद ने, एक वर्ष पहले ही, बता दिया था, कि आज, सत्यवान की *मृत्यु* होगी।",
           "उनकी पत्नी, *सावित्री*, यमराज के, *पीछे-पीछे* चलती रही।"]),
 ("words",["चलते-चलते, सावित्री ने, यमराज से, *धर्म* की बातें कहीं।",
           "उसने कहा, *सात कदम* साथ चलने से, *मित्रता* हो जाती है।",
           "और *सज्जनों* का साथ, कभी *व्यर्थ* नहीं जाता।"]),
 ("boon1",["यमराज *प्रसन्न* हुए, और बोले, सत्यवान के *प्राणों के सिवा*, कोई भी वर माँगो।",
           "सावित्री ने माँगा, मेरे *ससुर* की, *आँखें* लौट आएँ।",
           "यमराज ने कहा, *ऐसा ही होगा*।"]),
 ("boon2",["सावित्री, फिर भी, *साथ* चलती रही।",
           "*दूसरा वर*, ससुर को, उनका *राज्य* वापस मिले।",
           "यह वर भी, मिल गया।"]),
 ("boon3",["*तीसरा वर*, मेरे पिता, *अश्वपति* के, *सौ पुत्र* हों।",
           "यमराज ने, यह भी, दे दिया।"]),
 ("boon4",["यमराज ने फिर कहा, सत्यवान के *प्राणों के सिवा*, *चौथा वर* माँगो।",
           "सावित्री ने माँगा, *सत्यवान* से, मेरे *सौ पुत्र* हों।",
           "यमराज ने कहा, *ऐसा ही होगा*।"]),
 ("boon5",["सावित्री, अब भी, पीछे चलती रही।",
           "यमराज ने कहा, अब कोई *अनुपम वर* माँगो।",
           "इस बार, उन्होंने, *प्राणों के सिवा*, नहीं कहा।",
           "सावित्री ने कहा, आपने, मुझे *सौ पुत्रों* का वर दिया है।",
           "फिर भी, आप मेरे *पति* को, ले जा रहे हैं।",
           "मैं, *सत्यवान का जीवन* माँगती हूँ।"]),
 ("release",["यमराज ने, *पाश खोल दिया*।",
             "बोले, सत्यवान, *चार सौ वर्ष* जिएँगे।"]),
 ("wake",["सावित्री, उसी वन में लौटी।",
          "सत्यवान, जैसे *नींद से जागे* हों, वैसे उठ बैठे।",
          "*रात* में, दोनों, *आश्रम* पहुँचे।",
          "वहाँ, *द्युमत्सेन* की, *आँखें* लौट आई थीं।",
          "अगली सुबह, *शाल्व देश* के लोग आए, और बताया, कि *शत्रु* मारा गया।",
          "द्युमत्सेन को, उनका *राज्य* वापस मिल गया।"]),
 ("end",["यह कथा, महाभारत के, *पतिव्रता माहात्म्य* में है।",
         "*मान्यता* है, कि इसी कथा की याद में, *ज्येष्ठ* मास में, *वट सावित्री व्रत* रखा जाता है।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।])\s+',line)
    return [p.strip() for p in parts if p.strip()]

if __name__=='__main__':
    k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
    for scene,sents in SCRIPT:
        sc={'scene':scene,'start':t,'caps':[]}
        for i,line in enumerate(sents):
            say=line.replace('*','')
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
