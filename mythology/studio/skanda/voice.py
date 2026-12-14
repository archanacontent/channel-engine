import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Skanda Shashti: Kartikeya and Tarakasura, 15 Dec 2026 AM.
# Date: Margashirsha Shukla Shashthi 14 Dec 7:15 PM to 15 Dec 9:19 PM IST, so 15 Dec in India (Drik Panchang
# Subrahmanya Sashti page, times converted to IST; hindutone.com Champa Shashti 2026).
# Boon: Shiva Purana, Rudra Samhita, Parvati Khanda ch. 15, v. 40-41 (no one equal in strength; death only when a son
# born of Shiva, as army commander, discharges weapons at him). Shiva in penance after Sati: Parvati Khanda.
# Kama burnt by the third eye: Parvati Khanda ch. 19. Birth via Agni and Ganga, Krittikas nurse him, six faces,
# named Kartikeya, made commander: Valmiki Ramayana, Bala Kanda 37 (v. 28, 30). Slaying with his spear (shakti):
# Shiva Purana, Rudra Samhita, Kumara Khanda ch. 7 to 12; also Skanda Purana, Kaumarika Khanda 30.
SAYFIX={}
SCRIPT=[
 ("hook",["एक राक्षस को, सिर्फ *शिव का पुत्र* ही, क्यों मार सकता था?"]),
 ("today",["आज *मार्गशीर्ष शुक्ल षष्ठी* है, यानी *स्कंद षष्ठी*।",
           "यह दिन, शिव और पार्वती के पुत्र, *भगवान कार्तिकेय* को समर्पित है, जिन्हें *स्कंद*, *मुरुगन* और *सुब्रह्मण्य* भी कहते हैं।"]),
 ("tapas",["*शिव पुराण* के अनुसार, *तारकासुर* नाम के असुर ने, ब्रह्मा जी की *कठोर तपस्या* की।"]),
 ("boon",["उसने दो वर माँगे।",
          "पहला, बल में, कोई उसके *बराबर* न हो।",
          "दूसरा, उसकी मृत्यु तभी हो, जब *शिव से जन्मा पुत्र*, सेनापति बनकर, उस पर अस्त्र चलाए।"]),
 ("why",["उस समय, *सती* के देह त्याग के बाद, शिव जी, गहरी *तपस्या* में लीन थे, और उनका कोई *पुत्र* नहीं था।"]),
 ("terror",["वर पाकर, तारकासुर ने, तीनों लोक जीत लिए, और देवताओं को *स्वर्ग* से निकाल दिया।"]),
 ("kama",["शिव जी का ध्यान तोड़ने, *कामदेव* आए, पर शिव जी के *तीसरे नेत्र* की अग्नि से, वे भस्म हो गए।"]),
 ("parvati",["फिर *पार्वती जी* की कठोर तपस्या से, शिव और पार्वती का *विवाह* हुआ।"]),
 ("birth",["*वाल्मीकि रामायण* के बालकांड में कथा है, कि शिव जी का तेज, *अग्नि* और *गंगा* से होता हुआ, *सरकंडों के वन* में पहुँचा, और वहाँ एक बालक जन्मा।",
           "छह *कृत्तिकाओं* ने उसे दूध पिलाया, बालक ने *छह मुख* धारण किए, और नाम पड़ा, *कार्तिकेय*।"]),
 ("general",["देवताओं ने, कार्तिकेय को, अपनी सेना का *सेनापति* बनाया।"]),
 ("fight",["शिव पुराण के *कुमार खंड* में, घोर युद्ध के बाद, कार्तिकेय ने, अपनी *शक्ति*, यानी भाले से, तारकासुर का *वध* किया।"]),
 ("meaning",["इस तरह, तारकासुर के, अपने ही *वर* की शर्त, पूरी हुई।"]),
 ("end",["*स्कंद षष्ठी की शुभकामनाएँ*।"]),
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
