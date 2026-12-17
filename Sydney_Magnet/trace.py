import cv2 as cv,numpy as np,manifold3d as m
C=m.CrossSection
r,g,b=cv.medianBlur(cv.imread('Approval/front.png'),3).astype(float).transpose(2,0,1)[::-1]
y,x=np.indices(r.shape)
X=(x-625)/9.8;Y=(627-y)/10.12
rad=np.hypot(X,Y)
white=(b>130)&(r>145)&(g>140)
blue=(b>75)&(b>r*1.6)&(b>g*1.35)
red=(r>125)&(g<65)&(b<70)
gold=(r>145)&(g>110)&(b<100)
dark=(r<90)&(g<88)&(b<90)
def region(pts):
 return cv.fillPoly(np.zeros(r.shape,np.uint8),[np.array(pts)],1)>0
def clean(a,n):
 return cv.morphologyEx(a.astype('uint8'),cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(n,n)))>0
def trace(a,w=.13,area=7,external=False):
 ps=[]
 for c in cv.findContours(a.astype('uint8'),cv.RETR_EXTERNAL if external else cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)[0]:
  if cv.contourArea(c)<area:continue
  p=cv.approxPolyDP(c,.75,True).reshape(-1,2)
  if len(p)>2:ps.append((p-[625,627])/[9.8,-10.12])
 s=C(ps,m.FillRule.EvenOdd)
 return s.offset(.06).offset(-w-.06).offset(w).simplify(.034)
def big(s):return max(s.decompose(),key=lambda a:a.area())
def disk(n):return C.circle(n,512)
colors='141417 FFFAF4 0649CF FFCE09 E31926 F6AB70 FFC460 985320 494953'.split()
svg=open('art.svg','w')
print('<svg xmlns="http://www.w3.org/2000/svg" width="120mm" height="120mm" viewBox="-60 -60 120 120">',file=svg)
def add(name,i,s):
 d=' '.join('M'+' '.join('%.4f,%.4f'%(u,-v) for u,v in p)+'Z' for p in s.to_polygons())
 print(f'<path id="{name}" fill="#{colors[i]}" fill-rule="evenodd" d="{d}"/>',file=svg)
add('rim',0,disk(60));add('ring',2,disk(57.3));add('edge',0,disk(55.7));add('field',3,disk(55.15))
add('seams',4,trace(red&(rad<55.2)&(abs(X)>26),.21,60)^disk(55.16))
top=region([(360,275),(360,154),(516,63),(725,57),(914,148),(914,271),(940,350),(931,447),(875,488),(387,492),(332,467),(335,270)])
top&=((y>142)|((x-625)**2/164**2+(y-184)**2/127**2<1))&(rad<55.7)
T=big(trace(clean(top&(dark|blue|white),10),.2,50,True).offset(.25))
# restore visible gold counters and arcs
add('crest',0,T)
add('swoosh',3,trace(gold&(y<303)&((x-625)**2/157**2+(y-183)**2/121**2<1),.11,12)^T.offset(-.51))
add('athletic',2,trace(blue&top&(y>146),.13,15)^T)
add('type',1,trace(white&top,.11,7)^T)
ball=np.hypot(x-692,y-534)
trail=(x>502)&(x<673)&(y>498)&(y<627)&(ball>39)
add('flight',1,big(trace(clean(trail&(blue|white),9),.16,20,True)).offset(.13))
add('speed',2,trace(trail&blue,.17,18))
def ballcircle(t):return C.circle(t,100).translate((6.84,9.19))
add('ball',0,ballcircle(4.18));add('leather',3,ballcircle(3.48))
add('thread',4,trace(clean((ball<34)&(r>90)&(g<100),4),.09,5).offset(.09)^ballcircle(3.48))
for k,pts in [('Sydney',[(136,580),(222,461),(329,463),(395,480),(391,529),(502,525),(501,695),(409,744),(350,742),(382,815),(190,850),(163,776),(212,725),(138,716)]),('Dad',[(733,530),(856,523),(858,484),(921,448),(995,449),(1140,620),(1130,765),(1081,853),(843,810),(816,685),(845,675),(730,634)])]:
 zone=region(pts)&(rad<54.9)&~red
 zone&=y<795+.00026*(x-625)**2+15
 mask=zone&(~((r>155)&(g>139)&(b<42)))
 S=big(trace(clean(mask,8),.22,80,True).offset(.16).offset(-.43).offset(.35))
 add(k,0,S)
 def part(id,i,a,w=.115):add(k+id,i,trace(zone&a,w,11)^S.offset(-.15))
 if k=='Sydney':
  hair=(x<324)&(y<722)&((x<266)|(y<587))
  glove=(x>395)&(y<640)&(x>390+(y-600)*.27)
  part('hair',6,hair&(r>146)&(g>77)&(b<159))
  part('mitt',7,glove&(r>104)&(g>43)&(b<115))
  part('skin',5,~hair&~glove&(r>167)&(b<211)&(g>102))
  part('shirt',2,blue)
  part('trim',1,white&((x<396)|(y<671))&~((x<334)&(x>228)&(y>633)&(y<719)))
  part('number',1,white&(x<334)&(x>228)&(y>633)&(y<719))
 else:
  glove=(x<858)&(y<655)
  part('shorts',8,((y>686)&(x>915)&(r>49)&(r<150)&(b>r*.83))|((r>145)&(b>140))|((r>46)&(b>47)&(b>r*.92)&(y<687)))
  part('mitt',7,glove&(r>98)&(g>42)&(b<126))
  part('skin',5,~glove&(r>151)&(g>80)&(b<176))
grass=(y>737)&(y<921)&(rad<55)&(y>736+.00035*(x-625)**2)
rng=np.random.default_rng(21)
p=[(-52,-24),(52,-24)]
for u in np.arange(51,-52,-1.28):
 v=-14.4-.001*u*u;p.extend([(u,v),(u+rng.uniform(-.9,.6),v+rng.uniform(1,3.5)),(u-1,v-.2)])
add('grass',0,C([np.array(p)]).offset(.21).simplify(.04)^disk(55.3))
banner=(y>787+.00024*(x-625)**2)&(y<985+.00024*(x-625)**2)&(abs(X)<50.1)
B=big(trace(clean(blue&banner&(rad<56.4),9),.24,100,True))
add('ribbon',2,B);add('panel',0,B.offset(-1.44))
add('message',1,trace(white&banner,.115,8)^B.offset(-1.48))
ins=(y>985+.00024*(x-625)**2)&(y<1082)&(abs(X)<29)
add('Love_Sydney_21',0,trace(ins&(r<87),.14,18))
add('flashes',2,trace(blue&(y>1086)&(rad<54.8)&(abs(X)<22.4)&(y<1136)&(rad<53.5),.19,45))
plate=(abs(X)<6.2)&(y>1081)&(y<1190)
add('plate',0,big(trace(plate&(dark|white),.22,50,True)))
add('home',1,trace(plate&white,.19,50))
print('</svg>',file=svg)
