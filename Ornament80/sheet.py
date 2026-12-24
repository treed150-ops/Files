from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
img=Image.new('RGB',(1920,1490),'#F6F5EE')
draw=ImageDraw.Draw(img)
ink='#143D39'
def label(x,y,t,size=32,c=ink,b=False):
 draw.text((x,y),t,font=ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),size),fill=c)
label(60,40,'Ornament80   /   Modular latch',58,b=True)
label(1400,67,'V5    •    APPROVAL REVIEW',30,'#A94C26',True)
draw.line((60,141,1850,141),fill=ink,width=3)
items=[('Open','01   Release','Lift the tab through 65°.'),('Closed','02   Lock','Press down past the cam crest.'),('Retrofit','03   Retrofit','Center the jig between the ribs.'),('Exploded','04   V4 conversion','Keep the printed body and dividers.'),('Assembly','05   Medium with lid','Closed height 98 mm.'),('Stacked','06   Independent joints','Turn 90° above an intermediate lid.')]
for i,(name,title,cap) in enumerate(items):
 x=60+610*(i%3)
 y=182+650*(i//3)
 pic=Image.open(name+'.png').convert('RGBA')
 pic=pic.crop(pic.getbbox())
 pic.thumbnail((560,458),Image.Resampling.LANCZOS)
 img.paste(pic,(x+(560-pic.width)//2,y+(458-pic.height)//2),pic)
 label(x,y+485,title,34,b=True)
 label(x,y+540,cap,26)
img.save('Review.png')
img.resize((768,596)).save('/tmp/look5.png')
