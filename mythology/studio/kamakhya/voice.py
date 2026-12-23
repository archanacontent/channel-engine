import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Kamakhya, 24 Dec 2026 PM. Temple story row, no festival date to confirm.
# en.wikipedia.org/wiki/Kamakhya_Temple: Nilachal Hill, Guwahati, Assam; the garbhagriha is below ground and has no
#  image; worship is of a yoni-shaped rock fissure kept wet by an underground perennial spring (Shin 2010); one of the
#  oldest four of the 51 Shakta pithas (Urban 2019); the Kalika Purana says Sati's yoni fell here; rebuilt under
#  Koch king Nara Narayan, completed 1565, supervised by Chilarai.
# maakamakhya.org/temple (temple site): Daksha's insult, Sati gives up her body, Shiva's tandava, Vishnu's Sudarshana
#  divides the body into 51 pieces that become the Shakti pithas, the yoni falls at Kamakhya; Kamadeva, burned by
#  Shiva's third eye, regains his form (rupa) here, so the land is called Kamarupa (told as मान्यता).
# en.wikipedia.org/wiki/Ambubachi_Mela: mid-June, the goddess's yearly menstruation is celebrated; temple shut three
#  days, opens on the fourth; prasad is angodak (spring water) and angabastra (red cloth).
SAYFIX={'1565':'पंद्रह सौ पैंसठ'}
SCRIPT=[
 ("hook",["असम के इस *मंदिर* में *मूर्ति* क्यों नहीं है?", "और यहाँ देवी की पूजा *किस रूप* में होती है?"]),
 ("place",["*गुवाहाटी* में, *नीलाचल* पहाड़ी पर, *कामाख्या* देवी का मंदिर है।",
           "इसे इक्यावन *शक्तिपीठों* में, सबसे *प्राचीन* पीठों में गिना जाता है।"]),
 ("daksha",["कथा है कि राजा *दक्ष* के *यज्ञ* में, *शिव* का अपमान हुआ।",
            "यह सह न पाकर, *सती* ने अपनी *देह* त्याग दी।"]),
 ("tandav",["दुखी *शिव*, सती की देह उठाकर, *तांडव* करने लगे।",
            "तब *विष्णु* ने *सुदर्शन चक्र* से, उस देह के *अंश* कर दिए।",
            "जहाँ जहाँ अंश गिरे, वहाँ *शक्तिपीठ* बने।"]),
 ("fell",["*कालिका पुराण* के अनुसार, यहाँ *नीलाचल* पर, सती का *योनि* भाग गिरा।",
          "इसीलिए यहाँ देवी की कोई *मूर्ति* नहीं है।"]),
 ("sanctum",["मंदिर का *गर्भगृह*, ज़मीन के नीचे, एक *गुफा* जैसा है।",
             "वहाँ योनि के आकार की एक *शिला* है।",
             "एक *भूमिगत* झरने का *जल*, इस शिला को हमेशा भिगोए रखता है।"]),
 ("kama",["एक *मान्यता* यह भी है, कि शिव के *तीसरे नेत्र* से भस्म हुए *कामदेव*, यहीं फिर से *रूप* पा सके।",
          "इसीलिए यह क्षेत्र *कामरूप* कहलाया।"]),
 ("ambubachi",["हर साल *जून* में, यहाँ *अंबुबाची* मेला लगता है।",
               "मान्यता है कि इन दिनों देवी *रजस्वला* होती हैं।",
               "तीन दिन मंदिर के *द्वार बंद* रहते हैं, और *चौथे दिन* खुलते हैं।",
               "प्रसाद में *लाल वस्त्र* और झरने का *जल* मिलता है।"]),
 ("history",["आज का मंदिर, *कोच* राजा *नरनारायण* के समय, *1565* में फिर से बनकर पूरा हुआ।"]),
 ("answer",["इसलिए कामाख्या में, देवी की पूजा मूर्ति में नहीं, *शिला* और *जल* के रूप में होती है।"]),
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
