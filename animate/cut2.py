import numpy as np, wave, json, re, sys
w=wave.open('a.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
h=160; n=len(x)//h; FR=100
e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
act=e>-55
# close small holes (<0.30s) inside speech
def runs(m):
    r=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            r.append([i,j]); i=j
        else: i+=1
    return r
R=runs(act)
R=[r for r in R if r[1]-r[0]>=8]          # drop clicks <80ms
M=[]
for a,b in R:
    if M and a-M[-1][1]<30: M[-1][1]=b
    else: M.append([a,b])
# fillers from transcript
tr=json.load(open('tr2.json'))
FILL=re.compile(r'^(a+h*|e+h*|e+m+|m+|h+m+|er+m*|uh+m*|u+m+|aa+|ee+|em|erm|hmm+|emm+)$',re.I)
fill=[]
for s in tr:
    for wd in s['words']:
        a,b,t=wd[0],wd[1],wd[2].strip().strip('.,?!…').lower()
        if FILL.match(t) and t not in ('eh',): fill.append([a,b,t])
import re as _re
EXTRA=[]
for c0,d,t in json.load(open('cand.json')):
    toks=[z for z in _re.split(r'[\s.?!,]+',t.lower()) if z]
    if toks and all(_re.match(r'^(a+h?|e+|ee+|o+|he+|ah)$',z) for z in toks): fill.append([c0-0.03,c0+d+0.03,t])
    elif toks: EXTRA.append([c0,c0+d,' '+t,1.0])
tr=tr+[{'words':EXTRA}]
print('fillers',len(fill)); print(fill)
mask=np.zeros(n,bool)
for a,b in M: mask[max(0,a-12):min(n,b+20)]=True    # pad 0.12 before, 0.20 after
for a,b,t in fill:                                    # cut filler only (tight, keep surrounding words)
    mask[int(a*FR)+3:int(b*FR)-3]=False
for s_ in tr:
    for wd in s_['words']:
        if not FILL.match(wd[2].strip().strip('.,?!…').lower()):
            a,b=int(wd[0]*FR),int(wd[1]*FR); mask[a:b]|=act[a:b]
K=runs(mask)
# merge kept regions separated by < 0.40s gaps (don't make choppy micro-cuts)
S=[]
for a,b in K:
    if S and a-S[-1][1]<25: S[-1][1]=b
    else: S.append([a,b])
S=[[a/FR,b/FR] for a,b in S if b-a>=15]
_W=[wd for s_ in tr for wd in s_['words'] if not FILL.match(wd[2].strip().strip('.,?!…').lower())]
S=[[a,b] for a,b in S if any(a<=(w[0]+w[1])/2<=b for w in _W)]
out=0;SEG=[]
for a,b in S: SEG.append([round(a,2),round(b,2),round(out,3)]); out+=b-a
json.dump(SEG,open('seg2.json','w'))
print(len(SEG),'segments, output',round(out,1),'s (was 348.5)')
# coverage check: transcript words lost
lost=[wd for s in tr for wd in s['words'] if not any(a-0.02<=wd[0] and wd[1]<=b+0.02 for a,b,_ in SEG) and not FILL.match(wd[2].strip().strip('.,?!…').lower())]
print('non-filler words not fully kept:',len(lost),lost[:30])
keep=np.zeros(n,bool)
for a,b,_ in SEG: keep[int(a*FR):int(b*FR)]=True
fm=np.zeros(n,bool)
for a,b,t in fill: fm[int(a*FR):int(b*FR)]=True
rem=act&~keep&~fm
print('voiced frames removed (non-filler):',round(rem.sum()/FR,2),'s')
lw=[]
for s in tr:
  for wd in s['words']:
    a,b=int(wd[0]*FR),int(wd[1]*FR)
    if b>a and (act[a:b]&~keep[a:b]).sum()>=5 and not FILL.match(wd[2].strip().strip('.,?!…').lower()): lw.append(wd[:3])
print('words with voiced audio cut:',lw)
