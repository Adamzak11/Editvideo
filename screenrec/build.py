import json, re, html
S=json.load(open('seg2.json')); tr=json.load(open('tr2.json'))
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
PAIR={('cik','lgbt'):'ChatGPT',('cek','gpt'):'ChatGPT',('check','gpt'):'ChatGPT',('perlu','cuma'):'percuma',('om','ni'):'Omni',('tolong','puan'):'tuan-puan'}
rep={'vio':'Veo','view':'Veo','gmat':'jimat','jemput':'jimat','akun':'akaun','satus':'100','darangkan':'terangkan','q':'Dah','mode':'model','daya':'dia','right':'buat','prom':'prompt','kredits':'kredit','credit':'kredit','bagian':'bahagian','second':'saat','charge':'caj','cas':'caj','flow':'Flow','google':'Google','nano':'Nano','banana':'Banana','omni':'Omni','agent':'agent','okey':'okey'}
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
KEY=re.compile(r'^(kredit|50|100|omni|veo|nano|banana|360|720|agent|upscale|percuma|subscribe|8|10|30|15|5|chatgpt|layout|model|resolution|720p|360p)$',re.I)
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
CH=[(3.4,'Apa yang baru'),(30,'Project baru'),(43.9,'Flow Agent'),(102,'Model AI'),(147,'Resolusi & kredit'),(219,'Imej · Nano Banana 3'),(253,'Video · Veo 3.1 Lite'),(279.9,'Omni vs Veo'),(332,'Penutup')]
CHo=[[T(t),n] for t,n in CH]
# zooms: src start, src end, focus box, highlights [(src t, box, label)]
Z=[(19.6,26.5,(890,160,1260,300),[(20.2,(905,172,1250,232),'50 kredit sehari')]),
   (37.0,43.6,(20,330,640,620),[(37.6,(25,390,435,605),'New project')]),
   (46.5,57.5,(280,560,1020,700),[(47.2,(905,636,970,676),'Flow Agent'),(53.0,(288,622,1013,690),'Macam ChatGPT, tapi dalam Flow')]),
   (77.5,88.0,(880,100,1318,700),[(78.2,(905,120,1300,690),'Use side panel')]),
   (109.5,120.5,(470,180,990,560),[(110.2,(495,275,960,405),'Sekarang tinggal 2 model')]),
   (150.0,175.5,(470,330,960,650),[(156.3,(495,382,710,438),'360p · 10 kredit'),(163.8,(708,382,930,438),'720p · 30 kredit')]),
   (226.0,247.5,(520,110,960,650),[(229.2,(538,246,945,299),'Disyorkan: Nano Banana 3'),(243.0,(610,600,870,636),'Imej · 0 kredit')]),
   (263.3,278.5,(540,250,960,600),[(263.6,(555,440,948,489),'8 saat · 720p'),(269.0,(600,552,900,584),'10 kredit sahaja')]),
   (372.0,392.0,(280,520,1020,700),[(372.6,(289,569,1011,687),'Flow Agent — tak perlu ChatGPT lagi')])]
Zo=[[T(a),T(b),list(box),[[T(t),list(bx),l] for t,bx,l in hl]] for a,b,box,hl in Z]
CARDS={'hook':[0,3.6],'credit':[T(20.4),T(26.3)],'res':[T(183.3),T(218.6)],'ovv':[T(279.9)+1.5,T(317.8)],'end':[T(400.3),DUR]}
import sys
TPL=sys.argv[1] if len(sys.argv)>1 else 'tpl.html'; OUT=sys.argv[2] if len(sys.argv)>2 else 'hf/index.html'
tpl=open(TPL).read()
tpl=tpl.replace('%DUR%',str(DUR)).replace('%CAPS%','\n'.join(cap)).replace('%WORDS%','['+','.join(js)+']')
tpl=tpl.replace('%CH%',json.dumps(CHo)).replace('%Z%',json.dumps(Zo)).replace('%CARDS%',json.dumps(CARDS))
for k,(a,b) in CARDS.items(): tpl=tpl.replace(f'%{k}S%',str(round(a,3))).replace(f'%{k}D%',str(round(b-a,3)))
open(OUT,'w').write(tpl)
print('DUR',DUR,'phrases',len(P),'words',len(W)); print(CARDS); print([z[:2] for z in Zo])
