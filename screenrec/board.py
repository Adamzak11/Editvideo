import sys,glob
from PIL import Image,ImageDraw,ImageFont
src,out,title,sub,bg,fg,acc=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6],sys.argv[7]
L=sys.argv[8].split('|')
hx=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
fs=sorted(glob.glob(src+'/frame-*.png'))
A='hf/assets/fonts/'
F=ImageFont.truetype(A+'InterDisplay-Bold.otf',25); M=ImageFont.truetype(A+'DejaVuSansMono.ttf',22)
W,H=600,338; C=4; R=(len(fs)+C-1)//C; pad=22; th=54; top=130
b=Image.new('RGB',(C*W+(C+1)*pad,top+R*(H+th+pad)+pad),hx(bg)); d=ImageDraw.Draw(b)
d.text((pad,26),title,font=ImageFont.truetype(A+'InterDisplay-Black.otf',46),fill=hx(fg))
d.text((pad,84),sub,font=ImageFont.truetype(A+'InterDisplay-SemiBold.otf',26),fill=hx(acc))
for i,f in enumerate(fs):
  t=float(f.split('-at-')[1][:-5]); x=pad+(i%C)*(W+pad); y=top+(i//C)*(H+th+pad)
  b.paste(Image.open(f).convert('RGB').resize((W,H)),(x,y))
  d.text((x,y+H+13),f"{int(t//60)}:{int(t%60):02d}",font=M,fill=hx(acc)); d.text((x+76,y+H+11),L[i],font=F,fill=hx(fg))
b.save(out,quality=86); print(out,b.size)
