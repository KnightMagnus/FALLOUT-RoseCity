"""Number decals for the base-game vault gear doors (same 256 layout as VaultNumber111_d, at 512)."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=512; rng=np.random.default_rng(7)
def noise(n): return np.array(Image.fromarray((rng.random((n,n))*255).astype('u1')).resize((S*2,S*2),Image.BICUBIC)).astype(float)/255
for num in ('503','971','205','1845','1859','1980'):
    f=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',560); f.set_variation_by_axes([600,100 if len(num)==3 else 75])
    b=f.getbbox(num); im=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(im).text((-b[0],-b[1]),num,font=f,fill=255)
    W=2*S; h=int(W*(.520-.027)); w=min(int(im.width*h/im.height),int(W*.84)); im=im.resize((w,h),Image.LANCZOS); A=Image.new('L',(W,W),0); A.paste(im,((W-w)//2,int(W*.027)))
    k=noise(12)*.45+noise(90)*.35+noise(260)*.2; wear=np.clip((k-.31)*14,0,1); a=np.array(A)/255*wear; a=Image.fromarray((a*255).astype('u1')).resize((S,S),Image.LANCZOS)
    o=np.full((S,S,4),90,'u1'); o[...,3]=np.array(a); Image.fromarray(o).save('export_pipe/cache/vnum_%s.png'%num)
ims=[Image.open('export_pipe/cache/vnum_%s.png'%n) for n in ('503','971','205','1845','1859','1980')]
P=Image.new('RGBA',(S*3,S),(40,60,90,255))
for i,m in enumerate(ims): P.alpha_composite(m.crop((0,0,S,S//2+20)).resize((S,S//2)),(S*(i%3),S//2*(i//3)))
P.convert('RGB').save('export_pipe/qa/vnum2.png')
