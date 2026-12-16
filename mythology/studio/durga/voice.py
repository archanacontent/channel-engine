import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Masik Durgashtami: Durga's birth, 17 Dec 2026 AM.
# Date: Drik Panchang Masik Durgashtami 2026 list, 17 Dec (Margashirsha Shukla Ashtami); hindutone.com and haindavam.org agree.
# Story: Devi Mahatmya ch. 2 (Markandeya Purana ch. 82), verse numbers from devimahatmyam.aurobharati.in:
# 100-year war, Mahisha lord of asuras, Indra of devas (v2); devas lose, Mahisha becomes Indra (v3); Brahma leads devas to
# Shiva and Vishnu (v4); Mahisha took the powers of Surya, Indra, Agni, Vayu, Chandra, Yama, Varuna (v6); devas wander earth
# like mortals (v7); Vishnu and Shiva angry (v9); tejas from faces of Vishnu, Brahma, Shiva (v10) and Indra and other devas (v11),
# one mass like a blazing mountain (v12), became a woman filling the three worlds (v13); Shiva's tejas face, Yama's hair,
# Vishnu's arms (v14); Brahma feet (v16); Agni three eyes (v17). Gifts v20-30: Shiva trident, Vishnu discus, Varuna conch,
# Agni shakti, Vayu bow and quivers, Indra vajra and Airavata's bell, Kala sword and shield, Himavan lion. Roar of laughter
# again and again (v32), worlds shake, oceans rage (v34), devas cry victory (v35), Mahisha rushes toward the sound (v37).
# Cross-check: Wikipedia Devi Mahatmya (Markandeya Purana ch. 81-93, 700 verses, Durga Saptashati; combined energies,
# discus from Vishnu, bow from Vayu, lion from Himalaya).
SAYFIX={}
SCRIPT=[
 ("hook",["देवी *दुर्गा* का जन्म, देवताओं के *तेज* से कैसे हुआ?"]),
 ("today",["आज *मासिक दुर्गाष्टमी* है, यानी शुक्ल पक्ष की *अष्टमी*, देवी दुर्गा की पूजा का दिन।",
           "यह कथा *दुर्गा सप्तशती* में है, जो *मार्कंडेय पुराण* का हिस्सा है।"]),
 ("war",["देवताओं और असुरों में, पूरे *सौ साल* तक युद्ध चला।",
         "असुरों का राजा था *महिषासुर*, और देवताओं के राजा थे *इंद्र*।"]),
 ("defeat",["देवता हार गए, और महिषासुर खुद *इंद्र* बन बैठा।",
            "उसने *सूर्य*, अग्नि, वायु, चंद्रमा, यम और वरुण के अधिकार भी छीन लिए।",
            "स्वर्ग से निकाले गए देवता, *मनुष्यों* की तरह धरती पर भटकने लगे।"]),
 ("refuge",["तब *ब्रह्मा जी* के साथ, देवता *शिव* और *विष्णु* के पास गए।",
            "सब सुनकर, दोनों को बहुत *क्रोध* आया।"]),
 ("tejas",["विष्णु, ब्रह्मा और शिव के मुख से, एक महान *तेज* निकला।",
           "*इंद्र* और बाकी देवताओं के शरीर से भी तेज निकला, और सब मिलकर, जलते हुए *पर्वत* जैसा हो गया।",
           "वह तेज, एक *नारी* के रूप में बदल गया, जिसका प्रकाश *तीनों लोकों* में फैल गया।"]),
 ("body",["शिव के तेज से उनका *मुख* बना, यम के तेज से *केश*, और विष्णु के तेज से *भुजाएँ*।",
          "ब्रह्मा के तेज से *चरण* बने, और अग्नि के तेज से, उनके *तीन नेत्र*।"]),
 ("weapons",["फिर देवताओं ने, अपने *अस्त्र* दिए।",
             "शिव ने *त्रिशूल*, विष्णु ने *चक्र*, वरुण ने *शंख*, और अग्नि ने *शक्ति*।",
             "वायु ने *धनुष-बाण*, इंद्र ने *वज्र* और ऐरावत का *घंटा*, और काल ने *तलवार* और ढाल।"]),
 ("lion",["*हिमालय* ने, उनकी सवारी के लिए, *सिंह* दिया।"]),
 ("roar",["देवी ने बार-बार, ज़ोर से *अट्टहास* किया।",
          "तीनों लोक *काँप* उठे, समुद्र उछलने लगे, और देवताओं ने कहा, *जय हो*!",
          "यह आवाज़ सुनकर, *महिषासुर* अपनी पूरी सेना के साथ, उसी ओर दौड़ पड़ा।"]),
 ("end",["*मासिक दुर्गाष्टमी की शुभकामनाएँ*।"]),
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
