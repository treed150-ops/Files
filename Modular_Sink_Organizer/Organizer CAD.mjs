import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {crc32, deflateRawSync} from 'node:zlib';

// Node 22.15+ and manifold-3d 3.3.2. Change the values below and rerun.
const D = {
  width:386, depth:130, seam:142, trayHeight:18, corner:10, wall:3, floor:3,
  slopeDeg:2, feet:4, clearance:.30, grate:4, slot:5, web:5, slotLength:34,
  grateRib:1.8, grateRibWidth:4, ledge:2.5, clipY:[15,113],
  clothX:5, clothY:33.5, clothSpan:110, clothHeight:160, rodDiameter:14,
  postWidth:11, postDepth:21, postCrown:14,
  bottleX:182.5, bottleY:64, capWidth:65, capDepth:65, cradleHeight:22,
  cradleOpening:35, cradleRib:2, cradleShapePower:2,
  spongeX:222, spongeY:19, spongeWidth:45, spongeDepth:75, spongeHeight:65,
  brushX:276, brushY:39, brushWidth:75, brushDepth:65, brushHeight:110,
  strawWidth:20, strawDepth:25, strawHeight:110, cupCorner:6, cupFloor:3,
  cupRib:2, vent:5, drain:5, pinSize:6, pinHeight:1.55,
  portY:65, portWidth:12, portHeight:6.4, spoutLength:43,
};
const local = path.dirname(fileURLToPath(import.meta.url));
const dest = path.resolve(process.argv[2] ?? local);
const presetPath = process.argv[3];
const {default: init} = await import(process.env.ORGANIZER_MANIFOLD || 'manifold-3d');
const engine = await init();
engine.setup();
const {Manifold:M, CrossSection:C} = engine;
const {PI, sin, cos, tan, min, max, abs, sign} = Math;
const range = (n,fn) => Array.from({length:n},(_,i)=>fn(i));
const box = (x,y,z,w,d,h) => M.cube([w,d,h]).translate([x,y,z]);
const add = (...parts) => M.union(parts.flat());
const cut = (part,...tools) => tools.flat().length ? M.difference([part,...tools.flat()]) : part;
const hull = (...parts) => M.hull(parts);
const intersect = (a,b) => M.intersection([a,b]);
const cyl = (x,y,z,r,h,facets=36) => M.cylinder(h,r,r,facets).translate([x,y,z]);
const solid = (outline,z,h) => new C([outline]).extrude(h).translate([0,0,z]);
const rounded = (x,y,w,d,r) => {
  r = min(r,w/2-.001,d/2-.001);
  return [[x+w-r,y+r,-90],[x+w-r,y+d-r,0],[x+r,y+d-r,90],[x+r,y+r,180]]
    .flatMap(([a,b,t])=>range(9,i=>[a+r*cos((t+i*11.25)*PI/180),b+r*sin((t+i*11.25)*PI/180)]));
};
const rr = (x,y,z,w,d,h,r) => solid(rounded(x,y,w,d,r),z,h);
const ellipse = (rx,ry) => range(96,i=>{
  const a=i*2*PI/96, p=2/D.cradleShapePower;
  return [D.bottleX+rx*sign(cos(a))*abs(cos(a))**p,D.bottleY+ry*sign(sin(a))*abs(sin(a))**p];
});
const swapYZ = s => s.rotate([90,0,0]); // local y becomes world z and local z points forward
const crossX = (outline,x,length) => solid(outline,0,length)
  .transform([0,1,0,0, 0,0,1,0, 1,0,0,0, x,0,0,1]);
const clipSpan = 8;
const flangeTop = D.feet+D.trayHeight;
const grateBottom = D.trayHeight-D.grate;
const fall = tan(D.slopeDeg*PI/180);
const portBottom = D.floor+fall*D.wall;
const inset = D.wall+D.clearance;
const sections = [D.seam,D.width-D.seam];
const footXY = w => [[20,11],[w-20,11],[20,D.depth-11],[w-20,D.depth-11]];
const clothPosts = [D.clothX,D.clothX+D.postWidth+D.clothSpan];
const brushOuter = D.brushWidth+2*D.wall;
const brushDepth = D.brushDepth+2*D.wall;
const spongeOuter = D.spongeWidth+2*D.wall;
const spongeDepth = D.spongeDepth+2*D.wall;
const bottlePins = [[D.bottleX-17,D.bottleY+5],[D.bottleX+17,D.bottleY+5]];
const spongePins = [[D.spongeX+12,D.spongeY+16],[D.spongeX+spongeOuter-12,D.spongeY+spongeDepth-16]];
const brushPins = [[D.brushX+13,D.brushY+16],[D.brushX+brushOuter-12,D.brushY+brushDepth-15]];
const bottleDrains=[-14,0,14].flatMap(y=>[-10,10].map(x=>[D.bottleX+x,D.bottleY+y+6,D.drain,D.drain]));
const spongeDrains=range(3,i=>[D.spongeX+13+i*(spongeOuter-16)/3,
  D.spongeY+16+(spongeDepth-32)/2,D.drain,spongeDepth-32]);
const brushDrains=range(4,i=>range(3,j=>[D.brushX+15+i*(brushOuter-16)/4,
  D.brushY+18+j*(brushDepth-33)/2,D.drain,D.drain])).flat();
const strawDrains=range(2,i=>[D.brushX+brushOuter+D.strawWidth/2,
  D.brushY+10+i*(D.strawDepth+2*D.wall-20),D.drain,D.drain]);
const wetDrains=[...bottleDrains,...spongeDrains,...brushDrains,...strawDrains];
const hole=([x,y,w,d],z,h)=>w===d?cyl(x,y,z,w/2,h):
  rr(x-w/2,y-d/2,z,w,d,h,min(w,d)/2);

function portProfile(w,h,bottom) {
  const y=D.portY;
  return [[y-w/2,bottom],[y+w/2,bottom],[y+w/2,bottom+h-w/4],
    [y+w/2-2,bottom+h],[y-w/2+2,bottom+h],[y-w/2,bottom+h-w/4]];
}
function tray(w,left) {
  const inside = rounded(D.wall,D.wall,w-2*D.wall,D.depth-2*D.wall,D.corner-D.wall);
  const cavity = solid(inside,0,D.trayHeight+2)
    .transform([1,0,fall,0, 0,1,0,0, 0,0,1,0, 0,0,D.floor,1]);
  let base = cut(rr(0,0,0,w,D.depth,D.trayHeight,D.corner),cavity);
  const steppedRim = delta => rounded(D.wall-delta,D.wall-delta,w-2*(D.wall-delta),
    D.depth-2*(D.wall-delta),D.corner-D.wall+delta);
  const ledgeOuter = steppedRim(.35);
  const ledge = cut(solid(ledgeOuter,grateBottom-D.ledge, D.ledge),
    hull(solid(steppedRim(0),grateBottom-D.ledge-.03,.04),
         solid(rounded(D.wall+D.ledge,D.wall+D.ledge,w-2*(D.wall+D.ledge),
         D.depth-2*(D.wall+D.ledge),max(1,D.corner-D.wall-D.ledge)),grateBottom-.01,.04)));
  base=add(base,ledge);
  base=cut(base,footXY(w).map(([x,y])=>cyl(x,y,-.1,3.23,1.7)));
  if(left) base=cut(base,crossX(portProfile(D.portWidth,D.portHeight,portBottom),-1,D.wall+2));
  return base;
}
function squareSocket(x,y,z,edge,depth){
  return rr(x-edge/2,y-edge/2,z,edge,edge,depth,.65);
}
function grate(w,left){
  const shift=left?0:D.seam;
  let g=rr(inset,inset,0,w-2*inset,D.depth-2*inset,D.grate,D.corner-inset);
  const cuts=[], ribs=[];
  const postLegs=clothPosts.map(x=>[x+D.postWidth/2,D.clothY]);
  const protectedPoints=left?postLegs:[...bottlePins,...spongePins,...brushPins].map(([x,y])=>[x-shift,y]);
  const aligned=left?[]:wetDrains.map(([x,y,w,d])=>[x-shift,y,w,d]);
  for(let y=10;y<D.depth-9;y+=D.slot+D.web){
    const last=w-8;
    for(let x=8;x<last-12;x+=D.slotLength+D.web){
      const len=min(D.slotLength,last-x);
      if(protectedPoints.some(([a,b])=>a>x-8 && a<x+len+8 && abs(b-y-D.slot/2)<8)) continue;
      if(aligned.some(([a,b,w,d])=>a+w/2>x-D.web && a-w/2<x+len+D.web &&
        b+d/2>y-D.web && b-d/2<y+D.slot+D.web)) continue;
      cuts.push(rr(x,y,-D.grateRib-1,len,D.slot,D.grate+D.grateRib+2,D.slot/2));
    }
  }
  for(let y=8;y<D.depth-8;y+=D.slot+D.web){
    ribs.push(rr(inset+3,y-D.grateRibWidth/2,-D.grateRib,w-2*inset-6,D.grateRibWidth,D.grateRib+.25,1.5));
  }
  const clipX=left?w-9:0;
  cuts.push(...D.clipY.map(y=>box(clipX,y-clipSpan/2-D.clearance,-D.grateRib-.1,9,clipSpan+2*D.clearance,D.grate+D.grateRib+.2)));
  cuts.push(cyl(w*.48,D.depth-inset,-D.grateRib-.1,8,D.grate+D.grateRib+.2));
  if(left) for(const [x,y] of postLegs){
    ribs.push(rr(x-6.5,y-10,-D.grateRib,13,20,D.grateRib+.25,2));
    cuts.push(rr(x-(8+2*D.clearance)/2,y-(12+2*D.clearance)/2,-D.grateRib-1,
      8+2*D.clearance,12+2*D.clearance,D.grate+D.grateRib+2,1.5));
  }
  if(!left) for(const [x,y] of protectedPoints) cuts.push(squareSocket(x,y,-D.grateRib-1,
    D.pinSize+2*D.clearance,D.grate+D.grateRib+2));
  cuts.push(...aligned.map(p=>hole(p,-D.grateRib-1,D.grate+D.grateRib+2)));
  const ribInset=D.wall+D.ledge+D.clearance;
  const ribEnvelope=rr(ribInset,ribInset,-D.grateRib-.05,w-2*ribInset,D.depth-2*ribInset,
    D.grateRib+.4,max(1,D.corner-ribInset));
  return cut(add(g,intersect(add(ribs),ribEnvelope)),cuts);
}
function foot(){
  return add(cyl(0,0,0,7.7,D.feet+.05),M.cylinder(1.55,3.28,3.12,36).translate([0,0,D.feet-.05]));
}
function seamClip(){
  const width=2*D.wall+2*D.clearance, leg=2;
  return cut(rr(-width/2-leg,-clipSpan/2,-4,width+2*leg,clipSpan,6,1.1),
    box(-width/2,-clipSpan/2-1,-5,width,clipSpan+2,5.06));
}
function moduleKey(){
  return add(rr(-3.8,-3.8,0,7.6,7.6,.55,1),
    rr(-D.pinSize/2,-D.pinSize/2,-D.pinHeight,D.pinSize,D.pinSize,2*D.pinHeight+.3,.65));
}
function post(x,side) {
  const y=D.clothY, w=D.postWidth, r=D.postDepth/2;
  const top=D.clothHeight+D.postCrown-r;
  const profile=[[y-r,1],[y+r,1],[y+r,top],
    ...range(15,i=>[y+r*cos((i+1)*PI/15),top+r*sin((i+1)*PI/15)])];
  const center=x+w/2;
  const leg=rr(center-4,y-6,-(D.grate+D.grateRib-.4),8,12,D.grate+D.grateRib-.2,1.5);
  const fillet=hull(rr(x,y-r-2,0,w,D.postDepth+4,1,3),rr(x,y-r,8,w,D.postDepth,1,2));
  const bore=crossX([[y-4.6,D.clothHeight-4.4],[y+4.6,D.clothHeight-4.4],
    [y+4.6,D.clothHeight+3.1],[y+3.3,D.clothHeight+4.6],[y-3.3,D.clothHeight+4.6],[y-4.6,D.clothHeight+3.1]],
    side==='left'?x+w-5.9:x-.1,6);
  return cut(add(crossX(profile,x,w),fillet,leg),bore);
}
function rod(){
  const r=D.rodDiameter/2, x=D.clothX+D.postWidth;
  const z=D.clothHeight, y=D.clothY;
  const round=crossX(range(48,i=>[y+r*cos(i*PI/24),z+r*sin(i*PI/24)]),x,D.clothSpan);
  const flat=cut(round,box(x-1,y-r-1,z-r-1,D.clothSpan+2,D.rodDiameter+2,2.5));
  const tenon=[[y-4.25,z-4.05],[y+4.25,z-4.05],[y+4.25,z+2.85],
    [y+3.1,z+4.2],[y-3.1,z+4.2],[y-4.25,z+2.85]];
  return add(flat,crossX(tenon,x-5.35,5.55),crossX(tenon,x+D.clothSpan-.2,5.55));
}
function rib(x,y,z,w,d,h){
  return hull(rr(x,y,z-.1,w,d,.35,min(w,d)/3),
    rr(x+.45,y+.4,z+h-.2,w-.9,d-.8,.2,min(w,d)/4));
}
function seating(pins){
  return pins.flatMap(([x,y])=>[squareSocket(x,y,-.1,D.pinSize+2*D.clearance,D.pinHeight+.9),
    squareSocket(x,y,-.1,8.2,.75)]);
}
function bottle(){
  const rx=D.capWidth/2, ry=D.capDepth/2, t=D.wall, z=D.cradleHeight;
  const outer=ellipse(rx+t,ry+t);
  const lip=hull(solid(outer,0,z-.65),solid(ellipse(rx+t-.62,ry+t-.62),z-.67,.67));
  const hollow=hull(solid(ellipse(rx,ry),D.cupFloor,z-D.cupFloor+.05),
    solid(ellipse(rx+.55,ry+.55),z-.15,.22));
  const opening=box(D.bottleX-D.cradleOpening/2,D.bottleY-ry-t-2,D.cupFloor,
    D.cradleOpening,ry+t-2,z+1);
  let cradle=cut(lip,hollow,opening);
  cradle=add(cradle,[-14,0,14].map(s=>rib(D.bottleX-23,D.bottleY+s,D.cupFloor,46,3.3,D.cradleRib)));
  return cut(cradle,bottleDrains.map(p=>hole(p,-.1,D.cupFloor+.3)),
    seating(bottlePins));
}
function shell(x,y,w,d,h,corner=D.cupCorner){
  const wall=D.wall;
  return hull(rr(x,y,0,w,d,h-.6,corner),
    rr(x+.55,y+.55,h-.62,w-1.1,d-1.1,.62,corner-.55));
}
function cavity(x,y,w,d,h,corner=D.cupCorner){
  const t=D.wall;
  return hull(rr(x+t,y+t,D.cupFloor,w-2*t,d-2*t,h-D.cupFloor-.55,corner-t),
    rr(x+t-.5,y+t-.5,h-.55,w-2*t+1,d-2*t+1,.65,corner-t+.5));
}
function vent(x,y,z,w,h){
  // Rounded heel and a pointed, self-bridging crown.
  const r=w/2; const p=[[x-r,z+r],[x-r,z+h-r],[x,z+h],[x+r,z+h-r],[x+r,z+r],
    ...range(11,i=>[x+r*cos(-i*PI/10),z+r+r*sin(-i*PI/10)])];
  return swapYZ(solid(p.reverse(),0,D.wall+2)).translate([0,y+D.wall+1,0]);
}
function sponge(){
  const x=D.spongeX,y=D.spongeY,w=spongeOuter,d=spongeDepth,h=D.spongeHeight;
  const ribs=range(3,i=>rib(x+7+i*(w-16)/3,y+10,D.cupFloor,3.2,d-20,D.cupRib));
  const slots=spongeDrains.map(p=>hole(p,-.1,D.cupFloor+.3));
  return cut(add(cut(shell(x,y,w,d,h),cavity(x,y,w,d,h)),ribs),slots,seating(spongePins),
    range(4,i=>vent(x+w*(i+1)/5,y,9,D.vent,h-19)));
}
function brush(){
  const x=D.brushX,y=D.brushY,w=brushOuter,d=brushDepth,h=D.brushHeight;
  const sx=x+w-D.wall, sw=D.strawWidth+2*D.wall, sd=D.strawDepth+2*D.wall;
  const exterior=add(shell(x,y,w,d,h),shell(sx-.65,y,sw+.65,sd,D.strawHeight));
  const cups=cut(exterior,cavity(x,y,w,d,h),cavity(sx,y,sw,sd,D.strawHeight,5));
  const ribs=range(4,i=>rib(x+9+i*(w-16)/4,y+9,D.cupFloor,3.1,d-20,D.cupRib));
  const drains=[...brushDrains,...strawDrains].map(p=>hole(p,-.1,D.cupFloor+.3));
  return cut(add(cups,ribs),drains,seating(brushPins),
    range(5,i=>vent(x+w*(i+1)/6,y+d-D.wall,h-37,D.vent,19)));
}
function plug(){
  const y=D.portY,z=portBottom,w=D.portWidth,h=D.portHeight;
  const cap=rr(-3,y-w/2-3,z-1.8,3.3,w+6,h+2.7,1.3);
  const face=crossX(portProfile(w+3,h+2,z-1),-2.9,2.9);
  const pin=hull(crossX(portProfile(w-.15,h-.2,z+.07),-.15,.5),
    crossX(portProfile(w-.75,h-.75,z+.33),2.75,.2));
  return add(intersect(cap,face),pin);
}
function spout(){
  const y=D.portY,L=D.spoutLength,z=portBottom;
  const body=rr(-L,y-9,z-2, L,18,8,3);
  const channel=rr(-L-3,y-6,z-.05,L+4,12,9,2)
    .transform([1,0,fall,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]);
  const shell=cut(body,channel);
  const tongue=cut(crossX(portProfile(D.portWidth-.4,D.portHeight-.4,z+.2),-.8,3.6),
    box(-2,y-4.4,z+1.25,6,8.8,10));
  return add(shell,tongue,box(-2,y-5.7,z-.3,2,11.4,.65));
}
function coupon(){
  const base=box(0,0,0,54,16,4);
  const clearances=[.20,D.clearance,.40];
  return cut(base,clearances.map((c,i)=>squareSocket(10+17*i,8,-1,D.pinSize+2*c,6)));
}

const parts=[], buildAssembly=[];
function piece(name,solid,plate,rotation=[0,0,0],assembly=[],multiple=1){
  const print=solid.rotate(rotation);
  const bounds=print.boundingBox();
  const normalized=print.translate(bounds.min.map(n=>-n));
  const item={name,solid:normalized,plate,multiple};
  parts.push(item);
  for(const offset of assembly) buildAssembly.push({name,solid,offset});
}
const zero=[0,0,0], atDeck=[0,0,flangeTop];
for(const [i,w] of sections.entries()){
  const side=i?'right':'left', x=i?D.seam:0;
  piece(`Base tray - ${side}`,tray(w,!i),1+i,zero,[[x,0,D.feet]]);
  piece(`Drainage grate - ${side}`,grate(w,!i),3+i,[180,0,0],[[x,0,D.feet+grateBottom]]);
}
piece('Dishcloth bar',rod(),5,zero,[atDeck]);
piece('Support post - left',post(clothPosts[0],'left'),5,[0,-90,0],[atDeck]);
piece('Support post - right',post(clothPosts[1],'right'),5,[0,90,0],[atDeck]);
piece('Dawn bottle holder',bottle(),6,zero,[atDeck]);
piece('Sponge basket',sponge(),6,zero,[atDeck]);
piece('Scrubber and straw brush holder',brush(),6,zero,[atDeck]);
piece('Drainage plug',plug(),7,[0,-90,0],[[0,0,D.feet]]);
piece('Optional drainage spout',spout(),7);
piece('Connection tolerance test',coupon(),7);
piece('Tray foot',foot(),7,zero,sections.flatMap((w,i)=>footXY(w)
  .map(([x,y])=>[x+(i?D.seam:0),y,0])),8);
piece('Tray seam clip',seamClip(),7,[90,0,0],D.clipY.map(y=>[D.seam,y,flangeTop]),2);
piece('Compartment locating key',moduleKey(),7,zero,[...bottlePins,...spongePins,...brushPins]
  .map(([x,y])=>[x,y,flangeTop]),6);

function checkAssembly(){
  const pairs=buildAssembly.map(({name,solid,offset})=>({name,solid:solid.translate(offset)}));
  for(let i=0;i<pairs.length;i++) for(let j=i+1;j<pairs.length;j++){
    const a=pairs[i],b=pairs[j], am=a.solid.boundingBox(),bm=b.solid.boundingBox();
    if(am.max.some((v,k)=>v<=bm.min[k]+.0001 || bm.max[k]<=am.min[k]+.0001)) continue;
    const overlap=intersect(a.solid,b.solid).volume();
    if(overlap>.02 && (a.name!=='Tray foot' && b.name!=='Tray foot'))
      throw Error(`Assembly interference: ${a.name} / ${b.name} (${overlap.toFixed(2)} mm³)`);
  }
  const routes=[['Dawn bottle holder',bottleDrains],['Sponge basket',spongeDrains],
    ['Scrubber and straw brush holder',[...brushDrains,...strawDrains]]];
  const deck=pairs.find(p=>p.name==='Drainage grate - right').solid;
  for(const [name,drains] of routes){
    const module=pairs.find(p=>p.name===name).solid;
    for(const [x,y] of drains){
      const probe=cyl(x,y,flangeTop-D.grate-D.grateRib-.1,1,
        D.grate+D.grateRib+D.cupFloor+D.cupRib+.3);
      if(intersect(deck,probe).volume()>.01 || intersect(module,probe).volume()>.01)
        throw Error(`Blocked drain in ${name} at ${x},${y}`);
    }
  }
}

function mesh(solid){
  solid=solid.simplify(.00015);
  if(solid.status()!=='NoError' || solid.volume()<=0) throw Error(`Invalid solid: ${solid.status()}`);
  const {vertProperties,numProp,triVerts}=solid.getMesh();
  const vertices=range(vertProperties.length/numProp,i=>Array.from(vertProperties.slice(i*numProp,i*numProp+3)));
  const triangles=range(triVerts.length/3,i=>Array.from(triVerts.slice(i*3,i*3+3)));
  const edges=new Map();
  for(const [a,b,c] of triangles) for(const [p,q] of [[a,b],[b,c],[c,a]]){
    const key=p<q?`${p},${q}`:`${q},${p}`;
    const [count,direction]=edges.get(key)??[0,0];
    edges.set(key,[count+1,direction+Math.sign(q-p)]);
  }
  if([...edges.values()].some(([n,d])=>n!==2 || d!==0)) throw Error('Mesh has an open or inconsistently wound edge');
  return {vertices,triangles};
}
function stl(name,{vertices,triangles}){
  const file=Buffer.alloc(84+triangles.length*50);
  file.write(name,0,80); file.writeUInt32LE(triangles.length,80);
  triangles.forEach(([a,b,c],i)=>{
    const [p,q,r]=[vertices[a],vertices[b],vertices[c]];
    const u=q.map((v,j)=>v-p[j]),v=r.map((a,j)=>a-p[j]);
    const n=range(3,j=>u[(j+1)%3]*v[(j+2)%3]-u[(j+2)%3]*v[(j+1)%3]);
    const length=Math.hypot(...n);
    if(!length) throw Error(`Degenerate face in ${name}`);
    [...n.map(k=>k/length),...p,...q,...r].forEach((v,j)=>file.writeFloatLE(v,84+i*50+j*4));
  });
  return file;
}
function zip(files){
  const blocks=[],directory=[];
  let offset=0,dirLength=0;
  for(const [name,value] of Object.entries(files)){
    const n=Buffer.from(name), bytes=Buffer.from(value), data=deflateRawSync(bytes);
    const header=Buffer.alloc(30), central=Buffer.alloc(46);
    header.writeUInt32LE(0x04034b50); header.writeUInt16LE(20,4);
    header.writeUInt16LE(8,8); header.writeUInt16LE(0x5d89,12);
    header.writeUInt32LE(crc32(bytes),14); header.writeUInt32LE(data.length,18);
    header.writeUInt32LE(bytes.length,22); header.writeUInt16LE(n.length,26);
    central.writeUInt32LE(0x02014b50); central.writeUInt16LE(20,4);
    header.copy(central,6,4,28); central.writeUInt32LE(offset,42);
    blocks.push(header,n,data); directory.push(central,n);
    offset+=header.length+n.length+data.length;
    dirLength+=central.length+n.length;
  }
  const end=Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50);end.writeUInt16LE(directory.length/2,8);end.writeUInt16LE(directory.length/2,10);
  end.writeUInt32LE(dirLength,12);end.writeUInt32LE(offset,16);
  return Buffer.concat([...blocks,...directory,end]);
}
const transform=([x,y,z])=>`1 0 0 0 1 0 0 0 1 ${x} ${y} ${z}`;
const xml=(s)=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const xmlStart='<?xml version="1.0" encoding="UTF-8"?>';
const meta=(key,value)=>`<metadata key="${key}" value="${xml(value)}"/>`;
function archive(objects,settings){
  const resources=[],items=[],descriptions=[],plates=new Map();
  objects.forEach(({name,solid,offset,plate},i)=>{
    const id=i+1,{vertices,triangles}=mesh(solid);
    resources.push(`<object id="${id}" type="model" name="${xml(name)}"><mesh><vertices>${vertices.map(([x,y,z])=>
      `<vertex x="${x}" y="${y}" z="${z}"/>`).join('')}</vertices><triangles>${triangles.map(([a,b,c])=>
      `<triangle v1="${a}" v2="${b}" v3="${c}"/>`).join('')}</triangles></mesh></object>`);
    items.push(`<item objectid="${id}" transform="${transform(offset)}" printable="1"/>`);
    if(settings){
      descriptions.push(`<object id="${id}">${meta('name',name)}${meta('extruder',1)}</object>`);
      if(!plates.has(plate)) plates.set(plate,[]);
      plates.get(plate).push(`<model_instance>${meta('object_id',id)}${meta('instance_id',0)}${meta('identify_id',id)}</model_instance>`);
    }
  });
  const files={
    '[Content_Types].xml':xmlStart+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/></Types>',
    '_rels/.rels':xmlStart+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
    '3D/3dmodel.model':xmlStart+`<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">${settings?'<metadata name="Application">BambuStudio-02.05.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata>':''}<resources>${resources.join('')}</resources><build>${items.join('')}</build></model>`,
  };
  if(settings){
    const labels=['Left basin','Right basin','Left grate','Right grate','Dishcloth bar and posts','Wet compartments','Hardware and tolerance test'];
    files['Metadata/model_settings.config']=xmlStart+'<config>'+descriptions.join('')+
      [...plates].sort(([a],[b])=>a-b).map(([id,instances])=>
      `<plate>${meta('plater_id',id)}${meta('plater_name',labels[id-1])}${meta('locked','false')}${instances.join('')}</plate>`).join('')+
      '<assemble>'+objects.map(({offset},i)=>`<assemble_item object_id="${i+1}" instance_id="0" transform="${transform(offset)}" offset="0 0 0"/>`).join('')+'</assemble></config>';
    files['Metadata/project_settings.config']=JSON.stringify(settings,null,2);
  }
  return zip(files);
}
function arrange(){
  const output=[], sizes=[];
  const columns=3, stride=307.2;
  for(let plate=1;plate<=7;plate++){
    const items=parts.filter(p=>p.plate===plate);
    let x=3,y=8,row=0;
    const z=0, px=((plate-1)%columns)*stride,py=-Math.floor((plate-1)/columns)*stride;
    for(const {name,solid,multiple} of items){
      const [w,d,h]=solid.boundingBox().max;
      if(w>250 || d>250 || h>250) throw Error(`Build envelope exceeded by ${name}`);
      sizes.push({part:name,qty:multiple,plate,width_mm:+w.toFixed(2),depth_mm:+d.toFixed(2),height_mm:+h.toFixed(2)});
      for(let i=0;i<multiple;i++){
        if(x+w>253){x=3;y+=row+7;row=0;}
        if(y+d>253) throw Error(`Plate ${plate} is out of space`);
        output.push({name:multiple>1?`${name} ${i+1}`:name,solid,plate,offset:[px+x,py+y,z]});
        x+=w+7; row=max(row,d);
      }
    }
  }
  return {output,sizes};
}
function presets(root){
  function inherited(kind,name){
    const p=JSON.parse(fs.readFileSync(path.join(root,kind,name+'.json'),'utf8').replace(/^\uFEFF/,''));
    return p.inherits?{...inherited(kind,p.inherits),...p}:p;
  }
  const machine='Bambu Lab P2S 0.4 nozzle', process='0.20mm Standard @BBL P2S', filament='Generic PETG @BBL P2S';
  const result={...inherited('machine',machine),...inherited('process',process),...inherited('filament',filament)};
  for(const key of ['name','type','from','inherits','setting_id','instantiation','description','compatible_printers','compatible_prints']) delete result[key];
  return {...result,printer_settings_id:machine,print_settings_id:process,filament_settings_id:[filament],
    filament_colour:['#7D8790'],enable_support:'0',wall_loops:'4',top_shell_layers:'5',
    bottom_shell_layers:'5',curr_bed_type:'Textured PEI Plate',seam_position:'aligned',brim_type:'no_brim'};
}
fs.mkdirSync(path.join(dest,'STL'),{recursive:true});
checkAssembly();
for(const {name,solid} of parts){
  const bodies=solid.decompose();
  if(bodies.length!==1) throw Error(`${name} has ${bodies.length} disconnected components: ${JSON.stringify(bodies.map(b=>[b.volume(),b.boundingBox()]))}`);
  fs.writeFileSync(path.join(dest,'STL',name+'.stl'),stl(name,mesh(solid)));
}
const {output,sizes}=arrange();
fs.writeFileSync(path.join(dest,'Assembled organizer.3mf'),archive(buildAssembly));
if(presetPath) fs.writeFileSync(path.join(dest,'P2S PETG - seven plates.3mf'),archive(output,presets(presetPath)));
fs.writeFileSync(path.join(dest,'Part dimensions.csv'),[['part','qty','plate','width_mm','depth_mm','height_mm'].join(','),
  ...sizes.map(r=>Object.values(r).join(','))].join('\n')+'\n');
fs.writeFileSync(path.join(dest,'Adjustable dimensions.csv'),'parameter,value\n'+Object.entries(D)
  .map(([k,v])=>k+','+(Array.isArray(v)?'"'+v.join(',')+'"':v)).join('\n')+'\n');
console.log(`Validated ${parts.length} closed solids and placed ${output.length} parts on seven plates.`);
