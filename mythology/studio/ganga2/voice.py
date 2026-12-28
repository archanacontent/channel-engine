import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ganga's descent, Part 2 (last part), 29 Dec 2026 AM.
# Valmiki Ramayana, Bala Kanda 43 and 44 (valmikiramayan.net / sanskritdocuments.org prose of sarga 43 and 44;
# wisdomlib Shastri translation, Book 1 ch. 43). Vishvamitra tells Rama.
# 43: Bhagiratha worships Shiva a year standing on one toe; Shiva agrees to bear Ganga on his head.
#     Ganga, proud, plans to sweep Shankara down to Patala with her current; Shiva sees her pride, is angered,
#     holds her in his matted locks; she wanders there for many years with no way out. Bhagiratha does tapas again;
#     Shiva releases her toward Bindusaras; seven streams: Hladini, Pavani, Nalini east; Suchakshu, Sita, Sindhu west;
#     the seventh follows Bhagiratha's chariot. Fish, tortoises, porpoises (shishumara) fall with her; gods, sages,
#     gandharvas watch. She floods Jahnu's sacrificial ground; he drinks all her water; gods and sages praise him and
#     he releases her through his ears; she is called Jahnavi, his daughter. She reaches the ocean, enters Rasatala,
#     washes the ashes, and the sons of Sagara go to heaven.
# 44: Brahma: the 60,000 sons are in heaven; Ganga will be Bhagiratha's eldest daughter, Bhagirathi; called Tripathaga
#     as she flows through the three worlds; Bhagiratha did what Sagara, Anshuman and Dilipa could not.
SCRIPT=[
 ("hook",["*शिव जी* ने, *गंगा* को, अपनी *जटाओं* में क्यों बाँध लिया? और गंगा का नाम, *जाह्नवी*, कैसे पड़ा?"]),
 ("intro",["*गंगा अवतरण*, *भाग 2*। *वाल्मीकि रामायण*, बालकांड, सर्ग *तैंतालीस और चवालीस*।",
           "पिछले भाग में, ब्रह्मा जी ने कहा था, गंगा का *वेग*, केवल *शिव* संभाल सकते हैं।"]),
 ("toe",["तब *भगीरथ* ने, *एक वर्ष* तक, पैर के *अंगूठे* पर खड़े होकर, भगवान शिव की आराधना की।",
         "*शिव जी* प्रसन्न हुए, और बोले, मैं गंगा को, अपने *सिर* पर धारण करूँगा।"]),
 ("pride",["पर गंगा को, अपने वेग पर, *अभिमान* था।",
           "उन्होंने सोचा, मैं शिव को भी, अपनी धारा के साथ, *पाताल* तक बहा ले जाऊँगी।"]),
 ("locks",["शिव जी ने, यह अभिमान जान लिया, और *क्रोध* में, गंगा को, अपनी *जटाओं* में ही रोक लिया।",
           "गंगा, *कई वर्षों* तक, जटाओं में ही घूमती रहीं। बाहर निकलने का, कोई *रास्ता* नहीं मिला।"]),
 ("release",["भगीरथ ने, *फिर से तप* किया।",
             "तब शिव जी ने, गंगा को, *बिंदु सरोवर* की ओर छोड़ा।"]),
 ("seven",["वहाँ से गंगा, *सात धाराओं* में बहीं।",
           "*ह्लादिनी*, *पावनी* और *नलिनी*, पूर्व की ओर।",
           "*सुचक्षु*, *सीता* और *सिंधु*, पश्चिम की ओर।",
           "और *सातवीं धारा*, भगीरथ के *रथ* के पीछे चली।"]),
 ("fall",["गिरती गंगा के साथ, *मछलियाँ*, *कछुए* और *सूँस* भी गिरे।",
          "*देवता*, *ऋषि* और *गंधर्व*, आकाश से, यह दृश्य देखते रहे।"]),
 ("jahnu",["रास्ते में, गंगा ने, *जह्नु ऋषि* का *यज्ञ स्थल* डुबो दिया।",
           "क्रोधित ऋषि ने, गंगा का *सारा जल*, *पी* लिया।"]),
 ("jahnavi",["तब देवताओं और ऋषियों ने, जह्नु ऋषि की *स्तुति* की।",
             "ऋषि ने, गंगा को, अपने *कानों* से बाहर निकाला।",
             "इसीलिए गंगा, *जाह्नवी* कहलाईं, यानी, जह्नु की *पुत्री*।"]),
 ("ocean",["फिर गंगा, भगीरथ के पीछे, *सागर* तक पहुँचीं, और वहाँ से, *पाताल* में।",
           "गंगा जल ने, *साठ हज़ार* राजकुमारों की *राख* को छुआ, और वे *स्वर्ग* चले गए।"]),
 ("names",["*ब्रह्मा जी* बोले, अब गंगा, तुम्हारी *पुत्री* कहलाएँगी, *भागीरथी*।",
           "और तीनों लोकों में बहने के कारण, *त्रिपथगा*।"]),
 ("end",["जो काम, *सगर*, *अंशुमान* और *दिलीप* नहीं कर पाए, वह *भगीरथ* ने कर दिखाया।",
         "*गंगा अवतरण कथा*, यहीं *पूर्ण* होती है।"]),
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
