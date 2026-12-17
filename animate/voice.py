import numpy as np, json, subprocess
SR=48000
raw=subprocess.run(['ffmpeg','-v','error','-i','dl/src.webm','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32)
S=json.load(open('seg3.json')); out=[]; f=int(0.005*SR); r=np.linspace(0,1,f)
for a,b,_ in S:
    c=x[int(a*SR):int(b*SR)].copy(); c[:f]*=r; c[-f:]*=r[::-1]; out.append(c)
y=np.concatenate(out); y.astype(np.float32).tofile('vcut.raw'); print(len(y)/SR)
