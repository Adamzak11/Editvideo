import numpy as np, wave, json
w=wave.open('a.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
h=160;n=len(x)//h;FR=100
e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
REP=[(40.36,43.94,'Okey, pergi kepada ChatGPT (ulang)'),(52.46,62.90,'Nah macam gambar kita tu. Supaya senang nanti Cik GPT nak… (mula semula)'),
(74.68,117.66,'Taip prompt kali pertama + "sorry, kena masukkan duration" (ambil yang kedua)'),
(130.88,132.26,'nak animikkan okay (gagap)'),(177.30,181.40,'Ok, untuk style, style apa ni, untuk style prompt ni'),
(196.38,204.82,'so now kita copy prompt ni, oi tak siap lagi… Okey dah (tunggu ChatGPT)'),
(229.04,231.02,'kita paste prompt ok (ulang)'),(235.94,237.30,'jangan lupa pilih frame (ulang)'),
(270.84,272.06,'maksudnya korang dah ada gambar (ulang)'),(326.22,327.78,'Kalau korang nak animatekan.. (ulang)'),
(333.20,334.08,'ok nak extend (ulang)'),(340.06,341.38,'kena upgrade (ulang)'),(380.40,382.14,'Okay, masukkan gambar (ulang)'),
(435.72,449.42,'ok, karakter sebelah kiri… karakter sebelah kiri (taip, ulang)'),
(547.48,553.96,'Okay so kalau kita tak tulis pun… bergerak dan bercakap je (ulang maksud ayat sebelum)'),
(644.04,646.38,'pakai gambar yang sama semula (ulang)'),(654.90,655.56,'Yang akhir, (ulang)'),
(691.76,693.62,'Okey, boleh follow cara ni (ulang)'),(699.96,701.36,'hasil gambar dia (salah sebut)'),
(751.70,753.92,'Siapa yang dekat sini tak follow lagi Atok (video main semula)'),
(762.92,764.48,'Okey dialog tertukar kan (ulang)'),(791.18,793.48,'Kedudukan tangan, dengar? (ulang)'),
(798.00,799.00,'kalau korang nak buat, (ulang)')]
def snap(t):
    i=int(t*FR); lo,hi=max(0,i-15),min(n,i+6)
    return (lo+int(np.argmin(e[lo:hi])))/FR
S=[[a,b] for a,b,_ in json.load(open('seg2.json'))]
for a,b,_ in REP:
    a2,b2=snap(a-0.03),snap(b-0.04); NS=[]
    for s0,s1 in S:
        if s1<=a2 or s0>=b2: NS.append([s0,s1]); continue
        if s0<a2: NS.append([s0,a2])
        if s1>b2: NS.append([b2,s1])
    S=NS
S=[s for s in S if s[1]-s[0]>=0.15]
out=0;SEG=[]
for a,b in S: SEG.append([round(a,2),round(b,2),round(out,3)]); out+=b-a
json.dump(SEG,open('seg3.json','w')); json.dump(REP,open('rep.json','w'))
print(len(SEG),'segments, output',round(out,1),'s =',int(out//60),':',round(out%60))
