import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Shabari's berries, 25 Dec 2026 AM. Valmiki Ramayana, Aranya Kanda 74 (with 73 for Kabandha's directions).
# 74.1-6: Rama and Lakshmana reach Shabari's ashram by the western shore of Pampa; she falls at their feet,
# offers water for feet and mouth. Rama asks if her austerities have borne fruit.
# 74.11-16: she says her tapas is fulfilled by seeing Rama; her gurus, the sages she served (disciples of Matanga),
# went to heaven when Rama came to Chitrakuta and told her Rama would come and she should receive him.
# 74.17: she gathered many forest foods from the banks of Pampa for Rama.
# 74.20-27: she shows Matanga vana, the altar at Pratyaksthali still glowing, the cloths and flowers the sages left
# still unwithered. 74.31-35: with Rama's leave she enters the fire and goes in a divine form to her gurus' world.
# Tasting each berry first (जूठे बेर) is not in Valmiki: later tradition, labelled कथा है.
# Ramcharitmanas, Aranya Kand: "प्रेम सहित प्रभु खाए बारंबार बखानि" (the Lord ate the fruits with love, praising them).
SCRIPT=[
 ("hook",["श्रीराम ने शबरी के *जूठे बेर* क्यों खाए? और *वाल्मीकि रामायण* में, शबरी की कथा *क्या कहती* है?"]),
 ("intro",["*वाल्मीकि रामायण* के अरण्यकांड में, सीता को *खोजते* हुए, राम और लक्ष्मण,",
           "*कबंध* के बताए रास्ते से, *पंपा सरोवर* के पश्चिमी तट पर पहुँचे।"]),
 ("ashram",["वहाँ, *शबरी* का आश्रम था।",
            "शबरी एक *तपस्विनी* थीं, जिन्होंने *मतंग ऋषि* के शिष्यों की, *सेवा* की थी।"]),
 ("gurus",["जिस समय राम *चित्रकूट* आए थे, उसी समय उनके गुरु, *स्वर्ग* को चले गए।",
           "जाते समय कह गए, *राम* तुम्हारे आश्रम आएँगे, उनका *सत्कार* करना।",
           "तब से शबरी, *राम की राह* देखती रहीं।"]),
 ("arrive",["राम को देखते ही, शबरी ने उठकर, उनके *चरण छुए*, और *जल* देकर सत्कार किया।"]),
 ("tapas",["राम ने पूछा, क्या आपका *तप* सफल हुआ?",
           "शबरी बोलीं, आज *आपके दर्शन* से, मेरा तप *सफल* हो गया।"]),
 ("fruits",["फिर उन्होंने कहा, *पंपा के किनारे* से, मैंने आपके लिए, *तरह तरह के* वन के फल इकट्ठे किए हैं।"]),
 ("taste",["*कथा है*, कि शबरी हर बेर *चखकर* देखती थीं,",
           "ताकि राम को, सिर्फ *मीठे बेर* ही मिलें।"]),
 ("eat",["*रामचरितमानस* में लिखा है, प्रभु ने वे फल, *प्रेम सहित* खाए, और बार बार *सराहे*।",
         "*मान्यता है*, राम ने जूठे बेर इसलिए खाए, क्योंकि उनमें शबरी का *प्रेम* था।"]),
 ("vana",["फिर शबरी ने, राम को *मतंग वन* दिखाया।",
          "वहाँ ऋषियों की *वेदी*, अब भी चमक रही थी, और उनके रखे *फूल*, अब तक *मुरझाए* नहीं थे।"]),
 ("end",["फिर राम की *आज्ञा* लेकर, शबरी ने खुद को *अग्नि* को सौंप दिया,",
         "और *दिव्य रूप* में, अपने गुरुओं के *लोक* चली गईं।",
         "*रामायण कथा*।"]),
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
