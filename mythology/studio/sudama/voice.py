import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Sudama, 12 Dec 2026 PM. Scripture: Bhagavata Purana, Skandha 10, Adhyaya 80 and 81.
# 10.80.6-8 a learned, peaceful, detached brahmana friend of Krishna lives in poverty; his wife suffers from hunger.
# The name Sudama comes from tradition (the verses call him a brahmana and friend).
# 10.80.9-11 wife asks him to go to Krishna, lord of Dvaraka. 10.80.12-13 he goes for the sake of seeing Krishna,
# asks for a gift. 10.80.14 she begs four handfuls of flat rice from neighbouring brahmanas, ties them in a torn cloth.
# 10.80.18-19 Krishna rises from the bed, embraces him, tears of love. 10.80.20-22 seats him on the bed, washes his feet.
# 10.80.23 the goddess of fortune (Rukmini) fans him with a chamara. 10.80.35-42 sent by the guru's wife for firewood,
# storm and darkness in the forest, Sandipani finds them at sunrise and blesses them.
# 10.81.4 a leaf, a flower, a fruit or water offered with love pleases Him. 10.81.5 the brahmana, ashamed, hangs his head.
# 10.81.8 Krishna snatches the bundle. 10.81.9-11 eats one handful, takes a second; Rukmini holds His hand: one is enough.
# 10.81.14 leaves without asking. 10.81.15-20 thinks Krishna withheld wealth so he would not grow proud and forget Him.
# 10.81.21-31 home is a palace, wife adorned. 10.81.38 enjoys it without attachment.
SCRIPT=[
 ("hook",["एक मुट्ठी *चिवड़े* के बदले, श्रीकृष्ण ने, अपने *मित्र* को, क्या दे दिया?"]),
 ("intro",["*भागवत पुराण* के, दसवें स्कंध में, श्रीकृष्ण के, एक *ब्राह्मण मित्र* की कथा है, जिन्हें परंपरा, *सुदामा* के नाम से जानती है।",
           "वे ज्ञानी और शांत थे, पर बहुत *गरीब* थे।"]),
 ("wife",["भूख से दुखी, उनकी *पत्नी* ने कहा, आपके मित्र श्रीकृष्ण, *द्वारका* के स्वामी हैं, आप उनके पास जाइए।",
          "सुदामा ने सोचा, कुछ मिले या न मिले, कृष्ण के *दर्शन* तो होंगे।"]),
 ("gift",["उन्होंने पूछा, मित्र के लिए, कोई *भेंट* है?",
          "पत्नी ने, पड़ोसियों से, *चार मुट्ठी* चिवड़ा माँगा, और एक *फटे कपड़े* में बाँधकर, दे दिया।"]),
 ("dwarka",["सुदामा, *द्वारका* पहुँचे, और श्रीकृष्ण के *महल* में गए।",
            "उन्हें देखते ही, कृष्ण, *पलंग* से उठे, दौड़कर *गले* लगाया, और उनकी आँखें *भर* आईं।"]),
 ("honor",["कृष्ण ने, उन्हें अपने पलंग पर बिठाया, और स्वयं उनके *पैर धोए*।",
           "देवी *रुक्मिणी*, स्वयं *चँवर* से, उन्हें हवा करती रहीं।"]),
 ("memory",["दोनों ने, गुरु *सांदीपनि* के आश्रम के दिन याद किए।",
            "एक बार, गुरु-पत्नी ने उन्हें, वन से *लकड़ी* लाने भेजा, और रात में, भयंकर *आँधी-बारिश* में, वे रास्ता भटक गए।",
            "सुबह, गुरु ने उन्हें ढूँढ़ा, और प्रसन्न होकर, *आशीर्वाद* दिया।"]),
 ("bundle",["फिर कृष्ण ने कहा, *प्रेम* से दिया गया, एक पत्ता, फूल, फल, या जल भी, मुझे प्रिय है।",
            "सुदामा *संकोच* में, सिर झुकाए रहे, तो कृष्ण ने, खुद ही, *पोटली* खींच ली।"]),
 ("eat",["कृष्ण ने, एक *मुट्ठी* चिवड़ा खाया, और दूसरी मुट्ठी उठाई।",
         "तभी, रुक्मिणी ने, उनका *हाथ* थाम लिया, कि यह एक मुट्ठी ही, सब *संपदा* देने के लिए, काफ़ी है।"]),
 ("return",["अगली सुबह, सुदामा, बिना कुछ *माँगे*, घर लौट चले।",
            "रास्ते में सोचा, शायद, कृष्ण ने धन इसलिए नहीं दिया, कि मैं, *घमंड* में, उन्हें भूल न जाऊँ।"]),
 ("home",["पर घर पहुँचे, तो झोपड़ी की जगह, एक सुंदर *महल* खड़ा था।",
          "और उनकी पत्नी, *गहनों* से सजी, उनका स्वागत करने आईं।"]),
 ("end",["सुदामा ने, यह धन, *आसक्ति* के बिना भोगा, और कृष्ण की *भक्ति* में लगे रहे।",
         "यह कथा, *भागवत पुराण*, स्कंध दस, अध्याय *अस्सी और इक्यासी* में है।"]),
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
