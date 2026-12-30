import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Vidura's wisdom, 31 Dec 2026 PM. All scripture: Mahabharata (Ganguli translation, sacred-texts.com).
#  Adi Parva: Vidura is the son of Vyasa and a maid, brother of Dhritarashtra and Pandu.
#  Adi Parva CXV (m01116): at Duryodhana's birth he brayed like an ass, asses, vultures, jackals and crows cried in
#   answer; Vidura and the Brahmanas say cast him off, "an individual should be cast off for the sake of the
#   family"; Dhritarashtra, out of affection, had not the heart to follow it.
#  Sabha Parva LVI (m02056): Vidura fears the dice match will bring dissension and destroy the race; Dhritarashtra
#   says if Fate be not hostile this quarrel will not grieve him, and orders Vidura to bring Yudhishthira.
#  Udyoga Parva, Prajagara Parva XXXIII (m05033): Sanjaya returns and will give Yudhishthira's message in court
#   tomorrow; the king cannot sleep and summons Vidura; sleeplessness overtakes a thief, a lustful man, one who has
#   lost his wealth, one who failed, one weak and attacked by the strong; "I hope thou dost not grieve, coveting
#   the wealth of others"; six faults: sleep, drowsiness, fear, anger, indolence, procrastination; lust, anger and
#   covetousness are the gates of hell; "giving them back their just share of the kingdom ... be thou happy with
#   thy sons".
#  Udyoga Parva XXXIX (m05039): let a few villages be assigned to them; Dhritarashtra: "I dare not abandon my son.
#   It is well-known that where there is righteousness there is victory."
SAYFIX={}
SCRIPT=[
 ("hook",["*धृतराष्ट्र* ने, *विदुर* की कौन सी *सलाह* ठुकराई, जिसकी कीमत, पूरे *कुल* ने चुकाई?"]),
 ("who",["विदुर, महर्षि *व्यास* और एक *दासी* के पुत्र थे, और धृतराष्ट्र और पांडु के *भाई*।",
         "*महाभारत* में, विदुर ने धृतराष्ट्र को, *तीन बार* बड़ी सलाह दी।"]),
 ("birth",["पहली बार, *दुर्योधन* के जन्म पर।",
           "जन्म लेते ही, बालक *गधे* की तरह रोया, और *गीदड़*, *गिद्ध* और *कौवे*, जवाब में बोलने लगे।",
           "विदुर बोले, इस पुत्र को *त्याग* दो। *कुल* के लिए, एक व्यक्ति को छोड़ा जा सकता है।",
           "पर पुत्र के *मोह* में, धृतराष्ट्र का मन नहीं माना।"]),
 ("dice",["दूसरी बार, *द्यूत क्रीड़ा* से पहले।",
          "विदुर ने कहा, इस खेल से, भाइयों में *फूट* पड़ेगी, और कुल का *नाश* होगा।",
          "धृतराष्ट्र बोले, अगर *भाग्य* उल्टा न हो, तो यह झगड़ा मुझे दुख नहीं देगा। और विदुर को ही, *युधिष्ठिर* को बुलाने भेज दिया।"]),
 ("night",["तीसरी बार, *युद्ध* से पहले की एक *रात*।",
           "*संजय*, पांडवों के पास से लौटे थे, और युधिष्ठिर का *संदेश*, अगले दिन सभा में सुनाने वाले थे।",
           "चिंता में, धृतराष्ट्र को *नींद* नहीं आई, और उन्होंने विदुर को *बुलवाया*।"]),
 ("sleep",["विदुर बोले, नींद उसे नहीं आती, जो *चोर* हो, *कामी* हो, जिसका *धन* छिन गया हो, जो *असफल* हो, या जिस पर किसी *बलवान* ने हमला किया हो।",
           "और पूछा, कहीं आप, *दूसरों के धन* का लोभ तो नहीं कर रहे?"]),
 ("niti",["उस रात की बातें, *विदुर नीति* कहलाती हैं।",
          "विदुर ने कहा, समृद्धि चाहने वाला, *छह दोष* छोड़े। *नींद*, *तंद्रा*, *भय*, *क्रोध*, *आलस्य*, और काम *टालने* की आदत।",
          "और *काम*, *क्रोध* और *लोभ*, ये तीनों, *नरक के द्वार* हैं।"]),
 ("share",["पर उस रात की सबसे बड़ी सलाह यह थी।",
           "पांडवों को, उनका *न्यायपूर्ण हिस्सा* लौटा दो, और अपने पुत्रों के साथ, *सुखी* रहो।",
           "विदुर ने यहाँ तक कहा, उनके गुज़ारे के लिए, *कुछ गाँव* ही दे दो।"]),
 ("refuse",["धृतराष्ट्र बोले, मैं अपने *पुत्र* को नहीं छोड़ सकता।",
            "और यह भी कहा, जहाँ *धर्म* है, वहीं *विजय* है।"]),
 ("end",["तीनों बार, धृतराष्ट्र ने विदुर की बात *सुनी*, पर *मानी नहीं*।",
         "पांडवों को उनका हिस्सा नहीं मिला, और फिर, *कुरुक्षेत्र* का युद्ध हुआ।"]),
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
