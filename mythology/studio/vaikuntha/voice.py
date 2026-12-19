import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Vaikuntha Ekadashi: the northern gate, 20 Dec 2026 PM.
# Date: Vaikuntha Ekadashi 20 Dec 2026, Ekadashi tithi 19 Dec 22:09 to 20 Dec 20:15 IST (Prokerala). Tirumala Vaikuntha
# Dwara Darshan 20 to 29 Dec 2026, 10 days (Deccan Chronicle, 27 Nov 2026).
# Festival: Shukla Ekadashi of Dhanu masa; called Mukkoti Ekadasi in Telugu-speaking regions; Srirangam festival of 20
# days, pagal pathu and ira pathu; Namperumal brought out through the northern Paramapada Vasal, which opens once a
# year; belief that passing through it leads to Vaikuntha; Tirumala's Vaikuntha Dvaram encircles the sanctum
# (Wikipedia, Vaikuntha Ekadashi; Asianet News on Srirangam).
# Legend (कथा): Madhu and Kaitabha seize the Vedas from Brahma, Vishnu defeats them and brings the Vedas back, the
# northern gate of Vaikuntha opens for them, and seeing the Lord through the northern gate on this Ekadashi is held to
# lead to Vaikuntha (Sriprasna Agama 47 as told by Chinna Jeeyar Swami, chinnajeeyar.org; hindupad.com; Wikipedia).
# Temples without a northern entrance set up one for the day (hindupad.com).
SAYFIX={'20 से 29':'बीस से उनतीस'}
SCRIPT=[
 ("hook",["आज मंदिरों में, *वैकुंठ द्वार* क्यों खुलता है?"]),
 ("day",["आज *धनु मास* के *शुक्ल पक्ष* की एकादशी है, जिसे *वैकुंठ एकादशी* कहते हैं।",
         "आंध्र और तेलंगाना में, इसे *मुक्कोटि एकादशी* भी कहा जाता है।"]),
 ("theft",["*कथा है*, कि *ब्रह्मा जी* से, *मधु* और *कैटभ* नाम के दो असुर, *वेद* छीनकर ले गए।"]),
 ("battle",["भगवान *विष्णु* ने उनसे *युद्ध* किया, उन्हें *हराया*, और वेद *वापस* लाए।"]),
 ("gate",["कथा के अनुसार, भगवान ने उन दोनों के लिए, *वैकुंठ* का *उत्तरी द्वार* खोल दिया।",
          "*मान्यता* है, कि इस एकादशी पर, जो *उत्तर द्वार* से भगवान के दर्शन करे, उसके लिए भी *वैकुंठ* का द्वार खुलता है।"]),
 ("srirangam",["तमिलनाडु के *श्रीरंगम* मंदिर में, *परमपद वासल* नाम का उत्तरी द्वार, *साल में एक बार*, इसी दिन खुलता है।",
               "भगवान *नम्पेरुमाल* की उत्सव मूर्ति, इसी द्वार से बाहर लाई जाती है, और *लाखों भक्त*, इससे होकर निकलते हैं।",
               "यहाँ यह उत्सव *बीस दिन* चलता है, दस दिन *पगल पत्तु*, और दस दिन *इरा पत्तु*।"]),
 ("tirumala",["*तिरुमला* में, गर्भगृह के चारों ओर का *वैकुंठ द्वारम*, इस साल *20 से 29 दिसंबर* तक, *दस दिन* खुला है।"]),
 ("end",["जिन मंदिरों में उत्तर दिशा में द्वार नहीं है, वहाँ आज के दिन, *उत्तर द्वार* बनाया जाता है।",
         "ताकि हर भक्त, *उत्तर द्वार* से भगवान के दर्शन कर सके।"]),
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
