import sys; from PIL import Image
ims=[Image.open('qa/%s.png'%a).convert('RGB') for a in sys.argv[2:]]; W=1500; ims=[i.resize((W,int(i.height*W/i.width))) for i in ims]
o=Image.new('RGB',(W,sum(i.height for i in ims))); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height
o.save('qa/%s.png'%sys.argv[1])
