from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
paper='#F8F6EF'
ink='#153C39'
img=Image.new('RGB',(1840,1200),paper)
d=ImageDraw.Draw(img)
def label(x,y,text,size,b=False,c=ink):
 f=ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),size)
 d.text((x,y),text,font=f,fill=c)
def put(name,x,y,w,h):
 m=Image.open(name+'.png').convert('RGBA')
 m=m.crop(m.getbbox())
 m.thumbnail((w,h),Image.Resampling.LANCZOS)
 img.paste(m,(x+(w-m.width)//2,y+(h-m.height)//2),m)
label(64,38,'Ornament80   /   Screw-free latch',54,True)
label(1330,62,'V6     STAGE 1     •     FIT TEST',27,True,'#A44727')
d.line((64,134,1776,134),fill=ink,width=3)
put('Exploded',32,183,980,695)
put('Closed',1070,165,700,360)
put('Open',1070,637,700,360)
label(64,910,'Assembly order',36,True)
label(64,972,'1   Place the orange lever on the lower socket.',29)
label(64,1020,'2   Insert the dark pins with the grooves horizontal.',29)
label(64,1068,'3   Slide each gold key in from the left until it catches.',29)
label(1090,545,'Closed   /   Tab down',32,True)
label(1090,1018,'Open   /   Tab lifted 65°',32,True)
label(1090,1094,'PLA body and lever   •   PETG pins and keys',28)
img.save('Review.png')
img.resize((736,480)).save('/tmp/final6.png')
