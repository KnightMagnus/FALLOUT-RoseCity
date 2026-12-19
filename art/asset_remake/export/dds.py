import sys; from PIL import Image
T=r'<project>\art\asset_remake\export\Textures\RoseCity\\'
fs=sys.argv[2:]; im=Image.new('RGB',(320*len(fs),320))
for i,f in enumerate(fs): im.paste(Image.open(T+f).convert('RGB').resize((320,320)),(320*i,0))
im.save(sys.argv[1])
