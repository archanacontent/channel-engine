import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Daksha's yagna and Sati. 3 Jan 2027 PM. Scripture.
#  Bhagavata Purana 4.3: Daksha made chief of Prajapatis by Brahma, grows proud (2-3); begins Brihaspati-sava (3);
#   Sati sees the wives of the gods going in vimanas (5-7); asks Shiva: mother and sisters will be there (8-14);
#   Shiva: don't visit proud relatives uninvited (16-18); harsh words of relatives hurt more than enemy arrows (19).
#  Bhagavata Purana 4.4: she leaves; Shiva's ganas seat her on a bull (4-5); out of fear of Daksha no one welcomes her
#   but her mother and sisters (7); father does not welcome her (8); no share for Shiva (9); "only my father envies
#   him who has no enemy" (11); will not keep the body from Daksha (18, 23); sits facing north, touches water, closes
#   eyes, yoga (24); raises life air navel, heart, throat, between the brows (25); sees only Shiva's feet; body bursts
#   into flame (27).
#  Bhagavata Purana 4.5: Narada tells Shiva (1); Shiva pulls a hair and dashes it down (2); Virabhadra (3-4);
#   destroys the yagna, severs Daksha's head (17-26).
#  Bhagavata Purana 4.6 to 4.7: Brahma and the gods appease Shiva; goat's head (4.7.3, 8); sacrifice completed;
#   Sati born to Mena in the Himalaya (4.7.58), Ambika again accepts Shiva (4.7.59).
#  Shiva Purana, Rudra Samhita, Sati Khanda 30 (Shastri tr.): Sati sits in yoga, raises her vital air, burns her body
#   with yogic fire thinking of Shiva's feet.
SAYFIX={}
SCRIPT=[
 ("hook",["*सती* ने, पिता के *यज्ञ* में, अपनी *देह* क्यों त्याग दी?"]),
 ("intro",["यह कथा, *भागवत पुराण* के चौथे स्कंध में है, और *शिव पुराण* में भी।",
           "सती, प्रजापति *दक्ष* की बेटी थीं, और भगवान *शिव* की पत्नी।"]),
 ("pride",["भागवत कहता है, कि दक्ष और शिव के बीच, *पुराना बैर* था।",
           "ब्रह्मा जी ने दक्ष को, प्रजापतियों का *प्रमुख* बनाया, तो उनका *अहंकार* और बढ़ गया।",
           "फिर उन्होंने *बृहस्पतिसव* नाम का बड़ा यज्ञ शुरू किया, पर शिव को *नहीं बुलाया*।"]),
 ("ask",["सती ने देखा, देवताओं की पत्नियाँ, सज-धजकर, *विमानों* में यज्ञ की ओर जा रही हैं।",
         "उन्होंने शिव से कहा, वहाँ मेरी *माँ* और *बहनें* होंगी, मुझे जाने दीजिए।"]),
 ("warn",["शिव ने समझाया, जो अहंकार में अपमान करे, उसके घर *बिना बुलाए* नहीं जाना चाहिए।",
          "अपनों के *कड़वे वचन*, शत्रु के *बाणों* से भी ज़्यादा चुभते हैं।",
          "पर सती नहीं रुकीं, और शिव के *गण*, उन्हें एक सजे हुए *बैल* पर बिठाकर, साथ चल पड़े।"]),
 ("arrive",["यज्ञ में, दक्ष के *डर* से, किसी ने उनका स्वागत नहीं किया।",
            "केवल *माँ* और *बहनों* ने, उन्हें गले लगाया।",
            "पिता ने, उनका *स्वागत नहीं* किया।",
            "और सती ने देखा, यज्ञ में शिव के लिए, *कोई भाग* नहीं रखा गया था।"]),
 ("speech",["क्रोध से भरी सती, पूरी सभा के सामने बोलीं।",
            "शिव का कोई शत्रु नहीं, फिर भी मेरे पिता, उनसे *द्वेष* करते हैं।",
            "जिसने शिव की *निंदा* की, उससे मिली यह *देह*, मैं नहीं रखूँगी।"]),
 ("yoga",["सती, *उत्तर* की ओर मुँह करके, धरती पर बैठ गईं।",
          "उन्होंने *जल* छुआ, आँखें बंद कीं, और *योग* में लीन हो गईं।",
          "वे *प्राण* को नाभि से, हृदय, कंठ, और फिर *भौंहों के बीच* तक ले गईं।",
          "ध्यान में, उन्हें केवल *शिव के चरण* दिखे।",
          "और *योग की अग्नि* से, उनकी देह जल उठी।"]),
 ("veera",["*नारद* जी से यह सुनकर, शिव ने अपनी एक *जटा* उखाड़ी, और धरती पर पटक दी।",
           "उससे *वीरभद्र* प्रकट हुए।",
           "उन्होंने दक्ष का यज्ञ *नष्ट* किया, और दक्ष का *सिर* काट दिया।"]),
 ("peace",["बाद में, *ब्रह्मा* जी और देवताओं की प्रार्थना पर, शिव *शांत* हुए।",
           "दक्ष को *बकरे का सिर* लगाकर, फिर जीवन मिला, और यज्ञ *पूरा* हुआ।"]),
 ("reborn",["भागवत के अनुसार, सती ने फिर *हिमालय* में, *मेना* की बेटी बनकर जन्म लिया।",
            "और *अंबिका* के रूप में, फिर से *शिव* को ही पति चुना।"]),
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
