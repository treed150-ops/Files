from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
img=Image.new('RGB',(1940,2240),'#F8F6EF')
d=ImageDraw.Draw(img)
def text(x,y,s,h=29,b=False,color='#153E38'):
 f=ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),h)
 d.text((x,y),s,font=f,fill=color)
text(68,46,'Ornament80   /   Latch fit test',62,True)
text(1384,75,'V7     •     38 mm paddle',35,True,'#99501B')
d.line((68,151,1870,151),'#22524D',3)
steps=[
('Identify','Sort the PETG paddles','Look inside for L (loose), S (standard) and T (tight).','Start with L. Keep the ribbed tab pointing down.'),
('Seat','Snap onto BOX','With BASE set aside, face both clip openings toward','the axle ends. Press over both clips evenly.'),
('Align','Open and seat','Swing the paddle clear. Lay the flat backs on a bench.','Slide BOX into BASE and line up the cut ends.'),
('ClosedTest','Close and check','Press the paddle down until the lip seats. Gently pull','the two walls apart without lifting the tab.'),
('Release','Lift the thumb tab','Lift outward and swing up. Check for smooth release,','hinge retention and any white stress marks.'),
('Swap','Repeat with LID','Release the clips evenly, then fit the same paddle to','LID. Reuse BASE. Repeat both tests with S and T.')]
for i,(fn,title,a,b) in enumerate(steps):
 x=65+930*(i%2);y=176+(i//2)*657
 m=Image.open('art/'+fn+'.png').convert('RGBA')
 m=m.crop(m.getbbox());m.thumbnail((830,423),Image.Resampling.LANCZOS)
 img.paste(m,(x+(880-m.width)//2,y+(440-m.height)//2),m)
 text(x+8,y+447,'0'+str(i+1)+'    '+title,38,True)
 text(x+8,y+515,a,29)
 text(x+8,y+558,b,29)
 d.line((x+8,y+624,x+886,y+624),'#C3CEC6',2)
text(72,2157,'Stop if a clip needs force, the wall bows or the lip stays bent. Never pry against the PLA axle.',31,True,'#944921')
img.save('Test_Guide.png')
img.resize((776,896)).save('/tmp/test7.jpg',quality=90)
