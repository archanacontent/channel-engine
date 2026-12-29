import json, re, numpy as np, soundfile as sf, sys
sys.path.insert(0,'/home/claude/archanacontent/channel-engine')
from render.audio import kokoro, trim, SR
# Shakuntala's ring, 30 Dec 2026 PM. Two versions, labelled in the voiceover.
# Scripture: Mahabharata, Adi Parva, Sambhava Parva (Ganguli sections LXIX to LXXIV). Checked against
# sacred-texts.com Ganguli LXXIII and LXXIV, wisdomlib.org Ganguli LXXIV, Wikipedia "Shakuntala".
#  Menaka and Vishvamitra's daughter, guarded by birds (shakunta), named by Kanva; Dushyanta reaches Kanva's
#  hermitage while hunting, Kanva is away; Gandharva marriage on her condition that her son be heir-apparent;
#  he promises to send for her (LXXIII); the son binds lions and elephants to trees at six, named Sarvadamana;
#  Kanva's disciples take them to Hastinapura; the king says "I do not remember anything"; she says truth is
#  greater than a hundred horse-sacrifices; a voice from the sky says the boy is his son, named Bharata;
#  the king says he knew, but feared his people would doubt the union (LXXIV).
# Play: Kalidasa, Abhijnanashakuntalam. Checked against Wikipedia "Shakuntala (play)", Wikipedia "Shakuntala",
#  hindu-blog.com summary. The king gives a ring; Durvasa curses Shakuntala, lost in thought, that he will
#  forget her; on pleading it is softened, he will remember on seeing a token; the ring slips into a river on
#  the way; she is not recognised at court; a fisherman finds it in a fish; the king remembers; later he meets
#  the boy playing with lions at Maricha's hermitage and is reunited with Shakuntala.
# Left out: who pleaded with Durvasa (sources differ), how Shakuntala left the court.
SCRIPT=[
 ("hook",["राजा *दुष्यंत*, अपनी ही *पत्नी* को, क्यों *भूल* गए? और क्या, वे सच में भूले थे?"]),
 ("intro",["इस कथा के, *दो रूप* हैं।",
           "एक, *महाभारत* के *आदि पर्व* में, और दूसरा, *कालिदास* के नाटक, *अभिज्ञान शाकुंतलम्* में।"]),
 ("birth",["*शकुंतला*, ऋषि *विश्वामित्र* और अप्सरा *मेनका* की पुत्री थीं।",
           "वन में, *पक्षियों* ने उनकी रक्षा की, इसलिए *कण्व ऋषि* ने, उनका नाम रखा, शकुंतला।"]),
 ("meet",["एक दिन, राजा दुष्यंत, *शिकार* खेलते हुए, कण्व ऋषि के *आश्रम* पहुँचे।",
          "ऋषि बाहर गए थे, और वहाँ, शकुंतला से उनकी *भेंट* हुई।"]),
 ("marry",["दोनों ने, *गंधर्व विवाह* किया।",
           "शकुंतला ने *वचन* लिया, कि उनका पुत्र, राजा का *उत्तराधिकारी* बनेगा।",
           "राजा, उन्हें *राजधानी* बुलाने का वचन देकर, लौट गए।"]),
 ("son",["शकुंतला के *पुत्र* हुआ। छह साल का होते ही, वह *शेरों* और *हाथियों* को, पेड़ों से बाँध देता था।",
         "आश्रम वालों ने, उसका नाम रखा, *सर्वदमन*।"]),
 ("court",["फिर, कण्व ऋषि के *शिष्य*, माँ और बेटे को, *हस्तिनापुर* ले गए।",
           "पर राजा बोले, मुझे *कुछ याद नहीं*।"]),
 ("voice",["शकुंतला ने कहा, *सत्य*, सौ *अश्वमेध यज्ञों* से भी बड़ा है।",
           "तभी *आकाशवाणी* हुई, यह बालक, *तुम्हारा ही पुत्र* है, इसे अपनाओ।",
           "बालक का नाम पड़ा, *भरत*।"]),
 ("reason",["तब राजा ने माना, कि वे *भूले नहीं* थे।",
            "उन्हें डर था, कि *प्रजा*, इस विवाह पर *संदेह* करेगी।"]),
 ("ring",["*कालिदास* के नाटक में, कथा अलग है।",
          "वहाँ राजा, जाते समय, शकुंतला को अपनी *अंगूठी* देते हैं।"]),
 ("curse",["एक दिन, *दुर्वासा ऋषि* आश्रम आए। शकुंतला, राजा के *ध्यान* में खोई थीं, और ऋषि का *स्वागत* नहीं कर पाईं।",
           "दुर्वासा ने *श्राप* दिया, जिसकी याद में तुम खोई हो, वह तुम्हें *भूल जाएगा*।",
           "विनती करने पर बोले, कोई *निशानी* देखकर, उसे याद आ जाएगा।"]),
 ("lost",["राजधानी जाते हुए, *नदी* में, वह अंगूठी *गिर* गई।",
          "इसलिए दरबार में, राजा ने, शकुंतला को *नहीं पहचाना*।"]),
 ("fish",["बाद में, एक *मछुआरे* को, *मछली* के पेट से, वही अंगूठी मिली।",
          "अंगूठी देखते ही, राजा को, *सब याद* आ गया।"]),
 ("end",["अंत में, ऋषि *मारीच* के आश्रम में, राजा ने, *शेरों* से खेलते एक बालक को देखा। वह था, *भरत*।",
         "और वहीं, शकुंतला से, उनका फिर *मिलन* हुआ।",
         "*महाभारत* में राजा भूले नहीं थे, और *कालिदास* के नाटक में, उन्हें *श्राप* ने भुलाया।"]),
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
