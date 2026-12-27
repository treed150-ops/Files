"""Format the CAD renderings for screen and print."""
from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
from production import *
paper='#FAF8F1'; ink='#143C39'; amber='#994A22'; line='#BFCFC8'
def start(title,sub,height):
 global img,d
 img=Image.new('RGB',(1960,height),paper)
 d=ImageDraw.Draw(img)
 txt(66,38,title,53,True)
 txt(69,124,sub,28)
 txt(1638,58,'O80   /   V7 S',32,True,amber)
 d.line((68,192,1892,192),fill=ink,width=3)
def txt(x,y,t,s=29,b=False,c=ink):
 font=ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),s)
 assert font.getlength(t)<img.width-x-20,t
 d.text((x,y),t,font=font,fill=c)
def place(fn,x,y,w,h):
 pic=Image.open('images/'+fn+'.png').convert('RGBA')
 if fn not in ['Locate','DryFit','Bond','Remove','Shallow']:assert all(v>0 for v in pic.getbbox()[:2]) and pic.getbbox()[2]<pic.width and pic.getbbox()[3]<pic.height,fn
 pic=pic.crop(pic.getbbox())
 pic.thumbnail((w,h),Image.Resampling.LANCZOS)
 img.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2),pic)
def save(n):
 img.save(n+'.png')
 img.resize((735,round(img.height*.375))).save('/tmp/'+n+'.png')
start('Retrofit the printed V4 box','Use the same jig on the left and right. Keep the label facing forward and the box upright on a flat bench.',2260)
for i,(fn,title,first,second) in enumerate([
 ('Locate','Locate the jig','Place the straight bottom edge on the bench. Fit both','crossbars between the two innermost ribs. Tape in place.'),
 ('DryFit','Check the parts dry','The hooked catch goes at the top, sloping face up.','The round axle goes at the bottom. Keep both level.'),
 ('Bond','Bond the flat backs','Mask the jig. Apply a thin, even film of PLA-compatible','adhesive to the pads only. Center them in the openings.'),
 ('Remove','Lift the jig straight off','Secure pads against movement. Pull the jig outward.','Repeat on the other side. Let the adhesive cure fully.'),
 ('Snap','Clip S onto the lid','Match the two C openings to the lid axle as shown','on the test rail. Press evenly over both clips, tab down.'),
 ('Finish','Seat and close','Open both paddles. Seat the empty lid before locking.','Check both sides for rocking, flex or lifting pads.')]):
 x=63+935*(i%2);y=219+657*(i//2)
 place(fn,x+15,y,855,430)
 txt(x+12,y+451,f'0{i+1}    '+title,37,True)
 txt(x+12,y+520,first,29);txt(x+12,y+563,second,29)
 d.line((x+12,y+624,x+885,y+624),fill=line,width=2)
txt(69,2175,'The lid locks to the upper catches. Leave the bottom rails bare until this box sits on another module.',29,True,amber)
save('Retrofit')
start('Three heights, one locking lid','The same 38 mm S paddle clips onto each module. Each joint uses two opposite latches.',1750)
for i,(name,t,c) in enumerate([
 ('Body30','Shallow   /   30 mm','Raised label channel    •    19.8 mm dividers'),
 ('Body80','Medium   /   80 mm','V4 interior    •    69.6 mm dividers'),
 ('Body120','Deep   /   120 mm','Same mounting stations    •    109.8 mm dividers'),
 ('Lid','Universal lid   /   12 mm','Open S paddles shown    •    9 mm added when seated')]):
 x=64+938*(i%2);y=205+741*(i//2)
 place(name,x+7,y+30,861,505)
 txt(x+17,y+572,t,39,True);txt(x+17,y+641,c,28)
 d.line((x+17,y+703,x+886,y+703),fill=line,width=2)
save('Range')
start('Shallow box   /   Finger access','A 27 mm stack pitch leaves room for both paddles to swing. Finger access depends on the lower paddle position.',1190)
place('Shallow',53,226,838,622)
def sec(m,col):
 for poly in m.transform(((0,-1,0,0),(0,0,1,0),(-1,0,0,0))).slice(0).to_polygons():
  d.polygon([(1070+u*11.2,380-v*11.2) for u,v in poly],col,ink,width=2)
for z in [0,-27]:
 d.rectangle((1037,380-(z+11)*11.2,1070,380-(z-16)*11.2),'#B2C8BC')
 sec((hinge()+keeper()).translate((0,0,z)),'#327466')
 sec(latch().translate((0,0,z)),'#F1AC4A')
x=1070+16.9*11.2;y=380+17.95*11.2;r=8*11.2
d.ellipse((x-r,y-r,x+r,y+r),'#DFE7EE','#476784',3)
for yy,title in [(475,'Upper tab'),(580,'16 mm fingertip model'),(695,'Lower hinge rail')]:
 d.line((1365 if yy==580 else 1210,yy,1435,yy),ink,width=2)
 txt(1457,yy-19,title,28,True)
txt(100,902,'Release the upper seam first',38,True)
txt(100,979,'Keep the lower latch closed while lifting the upper tab.',29)
txt(100,1026,'An open lower paddle can block the approach.',29)
txt(1030,902,'Center section',38,True)
txt(1030,979,'A thin edge can reach farther under the tab.',29)
txt(1030,1026,'Confirm comfort on the printed stack.',29)
txt(100,1112,'The fingertip is a geometric proxy. The CAD check does not establish a pull force or a load rating.',27,True,amber)
save('Access')
