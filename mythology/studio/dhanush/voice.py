import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Vivah Panchami: Shiva's bow, 14 Dec 2026 AM. Valmiki Ramayana, Bala Kanda 66 to 67.
# 66.8-12: Shiva's bow, used at Daksha's yajna, given to the gods, deposited with Devarata of Janaka's line.
# 66.13-14: Sita found in the furrow while ploughing; her bride-price is valour (viirya shulka).
# 66.15-25: kings fail to lift it; they besiege Mithila for a year; gods grant Janaka a fourfold army.
# 67.3-4: the bow comes in an eight-wheeled coffer pulled by five thousand tall men.
# 67.12-19: Vishvamitra tells Rama to see it; Rama grasps it at the middle playfully, strings it, breaks it in the
# middle; thunder-like sound, earth quakes, all swoon but Vishvamitra, Janaka, Rama, Lakshmana.
# 67.22: Sita, wedded to Rama, will bring glory to the Janaka line. 67.24-27: ministers sent to Ayodhya.
# Vivah Panchami (Margashirsha Shukla Panchami) as the wedding date is tradition, not Valmiki.
SCRIPT=[
 ("hook",["जिस धनुष को बड़े बड़े राजा *हिला* तक न सके, श्रीराम ने उसे *कैसे तोड़* दिया?"]),
 ("intro",["*वाल्मीकि रामायण* के बालकांड में, यह कथा मिलती है।",
           "महर्षि *विश्वामित्र*, राम और लक्ष्मण को लेकर, *मिथिला* पहुँचे, राजा *जनक* के पास।"]),
 ("origin",["जनक जी ने बताया, यह धनुष, *भगवान शिव* का है।",
            "दक्ष के यज्ञ के बाद, शिव जी ने इसे *देवताओं* को दे दिया, और यह जनक जी के पूर्वज, *देवरात* के पास रखा गया।"]),
 ("sita",["एक दिन, यज्ञ के लिए खेत *जोतते* समय, हल की रेखा से, जनक जी को *एक कन्या* मिली।",
          "उन्होंने उसे बेटी की तरह पाला, और वह *सीता* कहलाई।"]),
 ("vow",["जनक जी ने तय किया, सीता का विवाह, उसी से होगा, जो *पराक्रम* दिखाए।"]),
 ("kings",["बहुत से *राजा* आए, पर कोई इस धनुष को *उठा* तक न सका।",
           "गुस्से में उन्होंने, *एक साल* तक मिथिला को घेरे रखा, फिर देवताओं की दी *सेना* से हारकर लौट गए।"]),
 ("cart",["अब धनुष लाया गया, *आठ पहियों* वाली, लोहे की पेटी में।",
          "उसे *पाँच हज़ार* लंबे चौड़े लोग, बड़ी मुश्किल से *खींचकर* लाए।"]),
 ("lift",["विश्वामित्र जी ने कहा, *वत्स राम*, यह धनुष देखो।",
          "राम ने पेटी खोली, धनुष को *बीच से* पकड़ा, और *खेल खेल में* उठा लिया।"]),
 ("break",["हज़ारों लोगों के सामने, उन्होंने *प्रत्यंचा* चढ़ाई, और जैसे ही उसे *खींचा*, धनुष *बीच से टूट* गया।"]),
 ("thunder",["*बिजली कड़कने* जैसी आवाज़ हुई, और *धरती काँप* उठी।",
             "विश्वामित्र, जनक, राम और लक्ष्मण को छोड़कर, *सब मूर्छित* हो गए।"]),
 ("janaka",["जनक जी बोले, राम की पत्नी बनकर, मेरी बेटी सीता, *जनक कुल* का यश बढ़ाएगी।",
            "और राजा *दशरथ* को बुलाने, दूत *अयोध्या* भेजे गए।"]),
 ("end",["मान्यता है, कि राम और सीता का विवाह, *मार्गशीर्ष शुक्ल पंचमी* को हुआ।",
         "इसी दिन, *विवाह पंचमी* मनाई जाती है।",
         "*विवाह पंचमी की शुभकामनाएँ*।"]),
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
