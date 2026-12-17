import json, re, html
S=json.load(open('seg3.json')); tr=json.load(open('tr2.json'))
DUR=round(S[-1][2]+S[-1][1]-S[-1][0],2)
def T(t):
    for a,b,o in S:
        if t<a: return round(o,3)
        if t<=b: return round(o+t-a,3)
    return DUR
def kept(a,b):
    m=(a+b)/2
    return any(x<=m<=y for x,y,_ in S)
FILL=re.compile(r'^(a+h*|e+h*|e+m+|m+|h+m+|er+m*|uh+m*|u+m+|aa+|ee+|em|erm|hmm+|emm+)$',re.I)
W=[[wd[0],wd[1],wd[2].strip()] for s in tr for wd in s['words']]
W=[w for w in W if not FILL.match(w[2].lower().strip('.,?!…')) and kept(w[0],w[1])]
PAIR={('chat','gpt'):'ChatGPT',('chat','gpt.'):'ChatGPT',('cik','gpt'):'ChatGPT',('ad','clip'):'Add clip',('cik','lgbt'):'ChatGPT',('cek','gpt'):'ChatGPT',('check','gpt'):'ChatGPT',('perlu','cuma'):'percuma',('om','ni'):'Omni',('tolong','puan'):'tuan-puan'}
rep={'vio':'Veo','view':'Veo','gmat':'jimat','jemput':'jimat','akun':'akaun','satus':'100','darangkan':'terangkan','q':'Dah','mode':'model','daya':'dia','right':'buat','prom':'prompt','kredits':'kredit','credit':'kredit','bagian':'bahagian','second':'saat','charge':'caj','cas':'caj','flow':'Flow','google':'Google','nano':'Nano','banana':'Banana','omni':'Omni','agent':'agent','okey':'okey','animikkan':'animatekan','animenkan':'animatekan','animikan':'animatekan','animate':'animate','s10':'extend','x10':'extend','atuk':'Atok','teman-teman':'tuan-tuan','leluk':'loop','sabar':'sama','terlukalah':'tertukarlah','check':'chat','prompt':'prompt','duration':'durasi','seconds':'saat','jahat':'ayat','dengannya':'dengan dia','animatekan..':'animatekan…'}
out=[]; i=0
while i<len(W):
    a,b,w=W[i]; lw=w.lower().strip('.,?!…')
    nx=W[i+1][2].lower().strip('.,?!…') if i+1<len(W) else ''
    p=w[len(w.rstrip('.,?!…')):]
    if (lw,nx) in PAIR:
        w2=W[i+1][2]; out.append([a,W[i+1][1],PAIR[(lw,nx)]+w2[len(w2.rstrip('.,?!…')):]]); i+=2; continue
    if lw in rep: w=rep[lw]+p
    if i==0 or (out and out[-1][2][-1:] in '.?!'): w=w[:1].upper()+w[1:]
    out.append([a,b,w]); i+=1
W=out
KEY=re.compile(r'^(chatgpt|prompt|animate|animatekan|flow|omni|frame|start|end|dialog|durasi|10|6|extend|upgrade|atok|cucu|kiri|kanan|loop|mic|send)$',re.I)
# phrases
P=[];cur=[]
for a,b,w in W:
    if cur and (T(a)-cur[-1][1]>0.35 or len(cur)>=7 or cur[-1][2][-1:] in '.?!'):
        P.append(cur);cur=[]
    cur.append([T(a),T(b),w])
P.append(cur)
cap=[];js=[]
for k,ph in enumerate(P):
    st=ph[0][0]; en=P[k+1][0][0] if k+1<len(P) else DUR
    en=min(en,ph[-1][1]+0.6); d=round(max(0.3,en-st),3)
    spans=''.join(f'<span class="w{" k" if KEY.match(w.strip(".,?!")) else ""}" id="w{k}_{j}">{html.escape(w)}</span> ' for j,(a,b,w) in enumerate(ph))
    cap.append(f'<div id="cap{k}" class="cap clip" data-start="{st}" data-duration="{d}">{spans}</div>')
    for j,(a,b,w) in enumerate(ph): js.append(f'["w{k}_{j}",{a}]')
# chapters (source time)
CH=[(2.7,'Intro'),(29,'1 karakter · ChatGPT'),(205,'Animate dalam Flow'),(264,'Gambar sedia ada'),(309,'Hasil & Extend'),(367,'2 karakter'),(574.5,'Start & End frame'),(681,'Gambar real?'),(731,'Hasil 2 karakter')]
CHo=[[T(t),n] for t,n in CH]
Z=[(61.7,72.3,(400,240,1220,600),[(63.2,(418,266,582,432),'Upload gambar dulu')]),
   (117.7,127.6,(400,240,1220,600),[(118.0,(420,452,1140,528),'Animate + durasi + bercakap')]),
   (142.0,172.6,(400,240,1220,600),[(143.0,(420,452,1140,528),'Masukkan dialog dalam "…"')]),
   (209.5,219.5,(740,150,1260,560),[(210.0,(1176,234,1278,278),'Butang Animate')]),
   (237.4,256.5,(470,280,1000,700),[(237.6,(584,380,918,437),'Saiz ikut gambar'),(243.6,(584,443,918,486),'Model: Omni 1.2 Flash'),(246.6,(584,488,918,531),'360p · jimat kredit'),(251.7,(584,532,918,594),'Panjang: 6 saat')]),
   (337.4,363.3,(520,300,1010,600),[(337.8,(696,486,742,540),'Butang +'),(357.5,(712,383,942,490),'Extend · akaun berbayar')]),
   (449.4,536.2,(400,190,1220,650),[(450.0,(420,440,1160,525),'Kiri = Atok · Kanan = Cucu'),(486.0,(420,532,1180,580),'Dialog dalam Bahasa Melayu')]),
   (565.6,578.9,(280,290,1020,740),[(566.4,(296,512,1002,628),'Prompt kenal pasti kiri & kanan')]),
   (583.0,613.9,(270,480,1000,730),[(590.2,(296,545,488,635),'Start + End frame')])]
Zo=[[T(a),T(b),list(box),[[T(t),list(bx),l] for t,bx,l in hl]] for a,b,box,hl in Z]
CARDS={'hook':[0,3.6],'steps':[T(32.1),T(45.9)],'formula':[T(128.2),T(141.9)],'loop':[T(618.3),T(643.2)],'tip':[T(758.6),T(789.3)],'end':[T(813.0),DUR]}
import sys
TPL=sys.argv[1] if len(sys.argv)>1 else 'tpl.html'; OUT=sys.argv[2] if len(sys.argv)>2 else 'hf/index.html'
tpl=open(TPL).read()
tpl=tpl.replace('%DUR%',str(DUR)).replace('%CAPS%','\n'.join(cap)).replace('%WORDS%','['+','.join(js)+']')
tpl=tpl.replace('%CH%',json.dumps(CHo)).replace('%Z%',json.dumps(Zo)).replace('%CARDS%',json.dumps(CARDS))
for k,(a,b) in CARDS.items(): tpl=tpl.replace(f'%{k}S%',str(round(a,3))).replace(f'%{k}D%',str(round(b-a,3)))
open(OUT,'w').write(tpl)
print('DUR',DUR,'phrases',len(P),'words',len(W)); print(CARDS); print([z[:2] for z in Zo])
