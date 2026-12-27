import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ganga's descent, Part 1, 28 Dec 2026 PM.
# Valmiki Ramayana, Bala Kanda 38 to 42 (valmikiramayan.net prose and translation; sanskritdocuments.org sarga 42;
# wisdomlib Shastri translation; Wikipedia Bhagiratha). Vishvamitra tells Rama.
# 38: Sagara of Ayodhya, queens Keshini and Sumati; Bhrigu's boon: one son (Asamanja) and 60,000 sons.
# 39: Sagara's ritual; Indra in a rakshasa form steals the horse; Sagara: search the earth, dig until the horse is found.
# 40: sons dig to the underworld, worship the four elephants of the quarters (Virupaksha, Mahapadma, Saumanasa, Bhadra);
#     in the northeast they see Kapila, think him the thief, rush at him; his "हुं" burns them to ash. Brahma had told
#     the gods Vishnu as Kapila would do this.
# 41: Anshuman finds the ashes and the horse, finds no water for the oblation; Garuda says give the oblation with Ganga's
#     water and they will go to heaven; Anshuman brings back the horse, the ritual is completed; Sagara can't bring Ganga.
# 42: Anshuman does tapas 32,000 years on a Himalayan peak; Dilipa can't find a way; Bhagiratha gives the kingdom to
#     ministers, tapas at Gokarna, arms raised, five fires, food once a month; Brahma grants two boons (Ganga water for
#     the sons of Sagara, and the Ikshvaku line continues); "गंगायाः पतनम् राजन् पृथिवी न सहिष्यते", only Shiva can bear it.
SCRIPT=[
 ("hook",["*गंगा* को धरती पर लाने में, *तीन पीढ़ियाँ* क्यों लगीं? और *साठ हज़ार* राजकुमार, *राख* कैसे बने?"]),
 ("intro",["*वाल्मीकि रामायण* के बालकांड में, *विश्वामित्र जी*, बालक राम को, यह कथा सुनाते हैं।"]),
 ("sagar",["अयोध्या के राजा *सगर* की, दो रानियाँ थीं, *केशिनी* और *सुमति*।",
           "*भृगु ऋषि* के वरदान से, केशिनी को एक पुत्र हुआ, *असमंज*,",
           "और सुमति को, *साठ हज़ार* पुत्र।"]),
 ("horse",["सगर ने *अश्वमेध यज्ञ* शुरू किया।",
           "पर *इंद्र* ने, राक्षस का रूप धरकर, यज्ञ का *घोड़ा* चुरा लिया।"]),
 ("dig",["सगर बोले, घोड़ा ढूँढो, और न मिले, तो *धरती खोद* डालो।",
         "साठ हज़ार राजकुमार, खोदते-खोदते, *पाताल* तक पहुँच गए,",
         "जहाँ चारों दिशाओं के, धरती थामे *दिग्गज* हाथी खड़े थे।"]),
 ("kapila",["*उत्तर-पूर्व* दिशा में, उन्हें *कपिल मुनि* दिखे, और पास ही, यज्ञ का *घोड़ा*।",
            "राजकुमारों ने, मुनि को ही *चोर* समझा, और हथियार लेकर, उन पर दौड़ पड़े।"]),
 ("ash",["कपिल मुनि ने, बस एक *हुंकार* की,",
         "और साठ हज़ार राजकुमार, *राख के ढेर* बन गए।",
         "*ब्रह्मा जी* पहले ही कह चुके थे, कि कपिल रूप में, *भगवान विष्णु* ही यह करेंगे।"]),
 ("anshu",["तब सगर ने, पोते *अंशुमान* को भेजा।",
           "अंशुमान को, *चाचाओं की राख* मिली, पर तर्पण के लिए, कहीं *पानी* नहीं मिला।"]),
 ("garuda",["तभी *गरुड़ जी* आए, और बोले,",
            "इनका तर्पण, *गंगा जल* से करो। तभी ये, *स्वर्ग* जाएँगे।"]),
 ("gen1",["अंशुमान घोड़ा लेकर लौटे, और *यज्ञ पूरा* हुआ।",
          "पर राजा सगर, गंगा को लाने का *उपाय*, नहीं खोज पाए।"]),
 ("gen2",["फिर *अंशुमान* ने, हिमालय पर, *बत्तीस हज़ार वर्ष* तप किया।",
          "उनके पुत्र *दिलीप* भी, उपाय सोचते रहे।",
          "पर दोनों में से कोई, गंगा को नहीं ला पाया।"]),
 ("bhagi",["दिलीप के पुत्र *भगीरथ* ने, राज्य मंत्रियों को सौंपा, और *गोकर्ण* में, कठोर तप किया।",
           "हाथ ऊपर उठाए, *पाँच अग्नियों* के बीच, और महीने में, *एक बार* भोजन।"]),
 ("boon",["*ब्रह्मा जी* प्रसन्न हुए। भगीरथ ने दो वर माँगे,",
          "गंगा जल से, *पुरखों की मुक्ति*, और *इक्ष्वाकु वंश* आगे चले।"]),
 ("force",["ब्रह्मा जी बोले, गंगा का *गिरना*, धरती नहीं सह पाएगी।",
           "उसे केवल, *भगवान शिव* ही संभाल सकते हैं।"]),
 ("end",["सगर, अंशुमान, दिलीप, *तीन पीढ़ियाँ* बीत गईं, और चौथी पीढ़ी में, भगीरथ को *वरदान* मिला।",
         "*भाग 2: कल*।"]),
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
