import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Ayyappa, Part 1/14: the 41-day Mandala vrat. 1 Jan 2027 AM. Sabarimala tradition, not scripture.
#  Kerala Tourism, Sabarimala rituals (keralatourism.org/sabarimala/rituals): Mandala Vratham stretches across 41 days
#   before the pilgrimage; celibacy and vegetarian diet; restrain from worldly pleasures; haircutting, shaving and nail
#   trimming forbidden; begins with the Malayidal ritual, the bead chain given by a temple priest or Guruswami and
#   taken off only after the pilgrimage; purpose: lead a simple life, develop discipline, healthy practices, prayers
#   all through the day. (Black dress is covered in Part 2.)
#  Onmanorama, 11 Nov 2018, "Austerities that Ayyappa devotees need to practice": 41 days of penance before going to
#   Sabarimala; starts on the first day of Malayalam month Vrishchikam; bath before sunrise; give up luxuries;
#   celibacy; pure vegetarian food; avoid shaving; penance needed as pilgrims seek to see Lord Ayyappan.
SAYFIX={'41':'इकतालीस','14':'चौदह','2':'दो'}
SCRIPT=[
 ("hook",["अय्यप्पा के भक्त, *41 दिन* का *कठोर व्रत* क्यों रखते हैं?"]),
 ("series",["आज से शुरू है, *अय्यप्पा कथा*, *14 भागों* में, जो *मकरविलक्कु* के दिन पूरी होगी।",
            "पहले पाँच भाग *व्रत* के, फिर अय्यप्पा की *कथा*, और आखिर में उनकी *महिमा*।",
            "इसमें ज़्यादातर बातें, *केरल* की मंदिर परंपरा से हैं, यानी *मान्यता*।"]),
 ("place",["अय्यप्पा का प्रसिद्ध मंदिर, *सबरीमला*, केरल के घने *जंगलों* और *पहाड़ों* के बीच है।",
           "वहाँ की यात्रा से पहले, भक्त *41 दिन* का व्रत रखते हैं, जिसे *मंडल व्रतम* कहते हैं।"]),
 ("start",["परंपरा है कि यह तप, मलयालम महीने *वृश्चिकम* के *पहले दिन* से शुरू होता है।",
           "व्रत की शुरुआत होती है, *मालायिडल* से, यानी गले में *माला* पहनने से।",
           "यह माला, मंदिर के *पुजारी* या *गुरुस्वामी* पहनाते हैं, और यात्रा पूरी होने पर ही *उतरती* है।"]),
 ("rules",["इन *41 दिनों* में, भक्त *ब्रह्मचर्य* का पालन करते हैं, और केवल *शाकाहारी* भोजन करते हैं।",
           "वे *सूर्योदय से पहले* स्नान करते हैं।",
           "*बाल कटवाना*, *दाढ़ी बनाना*, और *नाखून काटना*, सब मना है।",
           "और भक्त, दुनिया के *सुख* और *विलासिता* से, दूर रहते हैं।"]),
 ("why",["तो यह कठोर व्रत, क्यों?",
         "केरल पर्यटन विभाग के अनुसार, इसका उद्देश्य है, *सादा जीवन*, *अनुशासन*, अच्छी आदतें, और दिन भर *प्रार्थना*।",
         "और मान्यता है, कि इसी तप के बाद, भक्त *अय्यप्पा* के *दर्शन* के लिए तैयार होते हैं।"]),
 ("end",["अगले भाग में: भक्त *काले कपड़े* क्यों पहनते हैं, और एक-दूसरे को *स्वामी* क्यों कहते हैं।",
         "*भाग 2*, कल सुबह। ज़रूर लौटिए।"]),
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
            for a_,b_ in SAYFIX.items(): say=say.replace(a_,b_)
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
