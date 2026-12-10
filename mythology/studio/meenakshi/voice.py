import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Meenakshi Kalyanam, 11 Dec 2026 PM. Popular text: Tiruvilaiyadal Puranam (Tamil, 16th c.), Madurai tradition.
# Checked against Wikipedia (Meenakshi; Malayadhvaja Pandya; Meenakshi Tirukalyanam) and Dinamalar temple news
# "Thadathagai marriage chapter".
# Pandya king Malayadhvaja and queen Kanchanamalai, childless, perform a yajna for a son. A three-year-old girl with
# three breasts comes out of the fire and sits on the queen's lap. A heavenly voice: raise her like a son; the third
# breast will vanish when she meets her husband. Named Tadatakai, trained in archery and riding, crowned after her father.
# With minister Sumati and an army she conquers the kingdoms around and defeats Indra, then marches to Kailash.
# On meeting Shiva the third breast vanishes, she becomes shy and looks down, and knows him as her groom (she is a form
# of Parvati). Shiva says he will marry her; she returns to Madurai. Shiva comes to Madurai with gods and sages as
# Sundareswarar; Brahma chants the mantras, Vishnu offers her hand / pours the water. Shiva takes the title Sundara Pandya
# and they rule Madurai. The wedding is celebrated every year in Chithirai (April) as Meenakshi Tirukalyanam.
# Meenakshi: "fish-eyed" (mina + akshi).
# Left out (single source or conflicting): 99 ashvamedhas, Agastya naming her, Nandi's fight, Alagar's late arrival.
SCRIPT=[
 ("hook",["मदुरै की देवी *मीनाक्षी* के विवाह में, *शिव* कैसे आए?"]),
 ("yajna",["तमिल ग्रंथ, *तिरुविलैयाडल पुराणम* के अनुसार, मदुरै के *पांड्य* राजा *मलयध्वज*, और रानी *कांचनमाला* की, कोई संतान नहीं थी।",
           "पुत्र की कामना से, उन्होंने *यज्ञ* किया।"]),
 ("birth",["यज्ञ की *अग्नि* से, *तीन साल* की एक बालिका निकली, और रानी की *गोद* में आ बैठी।",
           "उसके, *तीन स्तन* थे।",
           "तभी *आकाशवाणी* हुई, इसे *पुत्र* की तरह पालो।",
           "जिस दिन, यह अपने *पति* से मिलेगी, तीसरा स्तन, *गायब* हो जाएगा।"]),
 ("queen",["बालिका का नाम, *तडातकै* रखा गया।",
           "उसने, *धनुष* चलाना, और *घुड़सवारी* सीखी, और पिता के बाद, मदुरै की *रानी* बनी।",
           "उसे, *मीनाक्षी* भी कहते हैं, यानी, *मछली जैसी आँखों* वाली।"]),
 ("conquest",["मंत्री *सुमति* के साथ, सेना लेकर, वह *दिग्विजय* पर निकली।",
              "आसपास के राज्य जीते, और देवराज *इंद्र* को भी, हरा दिया।"]),
 ("kailash",["फिर, वह सेना लेकर, शिव के धाम, *कैलाश* जा पहुँची।",
             "शिव, उसके *सामने* आए, और उन्हें देखते ही, उसका तीसरा स्तन, *गायब* हो गया।",
             "वह *लजा* गई, और उसने, *नज़रें झुका* लीं।",
             "वह समझ गई, यही उसके *वर* हैं, और वह स्वयं, देवी *पार्वती* का रूप है।"]),
 ("promise",["शिव ने, उससे *विवाह* का वचन दिया, और वह, *मदुरै* लौट आई।"]),
 ("wedding",["फिर शिव, देवताओं और ऋषियों के साथ, *सुंदरेश्वर* बनकर, मदुरै आए।",
             "*ब्रह्मा* ने मंत्र पढ़े, और भगवान *विष्णु* ने, बहन मीनाक्षी का *हाथ*, शिव के हाथ में दिया।"]),
 ("rule",["शिव ने, *सुंदर पांड्य* नाम लिया, और दोनों ने, साथ मिलकर, मदुरै पर *राज* किया।"]),
 ("end",["यह कथा, *तिरुविलैयाडल पुराणम*, और मदुरै की परंपरा में है।",
         "आज भी, हर साल, *चित्तिरई* महीने में, मदुरै में, *मीनाक्षी तिरुकल्याणम* मनाया जाता है।"]),
]

def chunks(line):
    parts=re.split(r'(?<=[,।])\s+',line)
    return [p.strip() for p in parts if p.strip()]

if __name__=='__main__':
    k=kokoro(); parts=[np.zeros(int(SR*0.4),np.float32)]; t=0.4; out=[]
    for scene,sents in SCRIPT:
        sc={'scene':scene,'start':t,'caps':[]}
        for i,line in enumerate(sents):
            say=line.replace('*','').replace('ॐ','ओम')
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
