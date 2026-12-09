import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Jagannath's unfinished idols, 10 Dec 2026 PM.
# Scripture: Skanda Purana, Vaishnava Khanda, Purushottama Kshetra Mahatmya, ch. 18 and 19 (Tagare tr., wisdomlib).
# 18: Indradyumna's horse sacrifice; a fragrant celestial tree seen on the sea shore; Narada: it came from Vishnu's hair (roma),
# install it on the altar. Old carpenter arrives; ethereal voice: let him in, close the doors, cover it for fifteen days,
# play music so the chiselling is not heard, no one may look in. 18.43b-46: the carpenter was Narayana himself.
# 19: on the fifteenth day the Lord appears in four forms (Jagannatha, Bala, Subhadra, Sudarshana); 19.20-24 voice on colours:
# Vishnu dark like a blue cloud, Bala white like a conch, Subhadra saffron, Sudarshana red. The Purana does not call them unfinished.
# Tradition (Odisha; Odisha Review June 2014, Zee News 2021): sound stops, Queen Gundicha fears for the old man, door opened early,
# carpenter gone, idols unfinished (hands not complete), voice says worship them in this form; carpenter also called Vishwakarma.
# Nabakalebara: new idols from daru (neem) in the same form (Odisha Annual Reference, Wikipedia).
SCRIPT=[
 ("hook",["पुरी में, भगवान *जगन्नाथ* की मूर्ति, *अधूरी* क्यों है?"]),
 ("king",["*स्कंद पुराण* के, *पुरुषोत्तम क्षेत्र माहात्म्य* में, राजा *इंद्रद्युम्न* की कथा है।",
          "राजा, समुद्र के पास, *अश्वमेध यज्ञ* कर रहे थे।"]),
 ("tree",["तभी, *समुद्र तट* पर, एक *दिव्य वृक्ष* दिखा, जिसकी *सुगंध*, चारों ओर फैल गई।",
          "*नारद मुनि* ने कहा, यह वृक्ष, भगवान विष्णु के *रोम* से प्रकट हुआ है।",
          "इसे, यज्ञ की *वेदी* पर, स्थापित करो।"]),
 ("carpenter",["फिर, एक *बूढ़ा बढ़ई* आया।",
               "*आकाशवाणी* हुई, इस बढ़ई को, भीतर जाने दो, और *पंद्रह दिन* तक, द्वार *बंद* रखो।",
               "बाहर *बाजे* बजते रहें, ताकि, *छेनी* की आवाज़, कोई न सुने, और कोई भीतर *झाँके* नहीं।",
               "स्कंद पुराण के अनुसार, यह बढ़ई, स्वयं भगवान *विष्णु* थे।"]),
 ("forms",["पंद्रहवें दिन, भगवान, *चार रूपों* में प्रकट हुए।",
           "*जगन्नाथ*, *बलभद्र*, *सुभद्रा*, और *सुदर्शन*।",
           "आकाशवाणी ने कहा, जगन्नाथ को, *मेघ* जैसा *श्याम* रंग दो, और बलभद्र को, *शंख* जैसा *सफेद*।",
           "सुभद्रा को, *केसर* जैसा रंग, और सुदर्शन को, *लाल*।"]),
 ("door",["पर, मूर्तियाँ *अधूरी* क्यों हैं? इसका उत्तर, *ओडिशा* की *लोक परंपरा* में है।",
          "*कथा है*, कि एक दिन, भीतर से, *छेनी* की आवाज़ आनी, *बंद* हो गई।",
          "रानी *गुंडिचा*, चिंता में पड़ गईं, कि कहीं, बूढ़े बढ़ई को, कुछ हो तो नहीं गया।",
          "राजा ने, समय से *पहले*, द्वार *खोल* दिया।"]),
 ("unfinished",["भीतर, बढ़ई *नहीं* था।",
                "मूर्तियाँ, *अधूरी* थीं, उनके *हाथ*, पूरे नहीं बने थे।",
                "राजा को, बहुत *पछतावा* हुआ।",
                "तब, *आकाशवाणी* हुई, भगवान, *इसी रूप* में पूजे जाएँगे।",
                "लोक परंपरा में, इस बढ़ई को, *विश्वकर्मा* भी कहा जाता है।"]),
 ("end",["आज भी, पुरी में, जगन्नाथ, बलभद्र और सुभद्रा, *इसी रूप* में दर्शन देते हैं।",
         "और *नवकलेवर* में, जब, *नीम की लकड़ी* से, नई मूर्तियाँ बनती हैं, तो वे भी, इसी रूप में बनती हैं।"]),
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
