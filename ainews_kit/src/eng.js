// 共通の土台。/epNN/scenes.js の場面を /work/epNN/ep.json の時刻で動かす
import * as Q from './kit.js';import {gyurarin,mouth} from './gyurarin.js';import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export * from './kit.js';
const {T,S,cam,key,C,cl,lerp,io,out,pr,back,rnd,cv,rr,orb,cursor,doc,tag,msg,arc,trail,look,proj,comp,txt,pill,sub,g}=Q;
await Promise.all(['ZB','ZM','SE'].map(f=>document.fonts.load(`40px ${f}`,'あA')));
export const N=window.EPN,J=await(await fetch(`/work/${N}/ep.json`)).json(),LN=J.lines,SC=J.scenes;window.total=J.total;
export const GR='#1f8a5b',BL='#8fc0ff',PK='#ff8fc0',V=(x,y,z)=>new T.Vector3(x,y,z);
export const guide=gyurarin(1),gu=guide.userData,hero=orb(C.amber,'#fff3d6'),h=hero.userData,cur=cursor();guide.traverse(o=>{o.castShadow=o.receiveShadow=false});S.add(guide,hero,cur);
export const crowd=[],setCrowd=(cols)=>{for(const o of crowd)S.remove(o);crowd.length=0;cols.forEach(c=>{const o=orb(c,'#eaf4ff');crowd.push(o);S.add(o)})};setCrowd(Array(18).fill(C.ice));
export const ppl=Array.from({length:8},(_,i)=>{const c=cursor(),m=c.userData.b.children[0].material;m.color.setHSL(.55+.06*(i%3),.3,.84);S.add(c);return c});
export const M=Array.from({length:60},(_,i)=>{const m=msg(i%2);S.add(m);return m});
export const add=(...a)=>(a.forEach(o=>S.add(o)),a[0]);
export const mat=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.35,clearcoat:.6,...o}),glow=(c,i=1.2)=>new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:i});
const shw=m=>{m.castShadow=m.receiveShadow=true;return m};
export const mesh=(geo,m)=>shw(new T.Mesh(geo,m)),box=(w,h,d,m,r=.05)=>mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w/2.1,h/2.1,d/2.1)),m),grp=(...a)=>{const o=new T.Group();a.forEach(([m,x=0,y=0,z=0])=>{m.position.set(x,y,z);o.add(m)});return o};
export const plane=(w,h,tex,basic=1)=>new T.Mesh(new T.PlaneGeometry(w,h),basic?new T.MeshBasicMaterial({map:tex,transparent:true,toneMapped:false}):new T.MeshStandardMaterial({map:tex}));
// 紙：見出し＋行
export const sheet=(ti,ls,{c='#12141d',bg='#f6f1e4',hd=C.ink,foot,w=800,h=1060,fill=1}={})=>cv(w,h,g=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=hd;g.fillRect(0,0,w,200);g.fillStyle='#fff';g.font='92px ZB';g.textAlign='center';g.textBaseline='middle';g.fillText(ti,w/2,106,w-70);g.textAlign='left';ls.forEach((l,i)=>{const[s,z=66,k=c]=[].concat(l);g.fillStyle=k;g.font=`${z}px ZB`;g.fillText(s,60,310+i*112,w-110)});if(foot){g.fillStyle=foot[1];rr(g,60,h-200,w-120,130,30);g.fill();g.fillStyle='#fff';g.textAlign='center';g.font='70px ZB';g.fillText(foot[0],w/2,h-133,w-160)}else if(fill){g.fillStyle='#ddd6c4';for(let y=330+ls.length*112,i=0;y<h-80;y+=78,i++)rr(g,60,y,(w-120)*[1,.92,.97,.6][i%4],22,11),g.fill()}});
// 公式の図や文書の画像
export const imgDoc=async(u,w,h)=>{const im=await new T.TextureLoader().loadAsync(u);im.colorSpace=T.SRGBColorSpace;im.anisotropy=16;const p=doc(im,w,h);p.userData.f.material=new T.MeshBasicMaterial({map:im,color:0xf2eee6,toneMapped:false});S.add(p);return p};
// ---- 時刻
export let t=0,s=null;let P=[];export const X={},opt={bg:0x1b2347,mood:{},fx:[]};
export const c=k=>LN[s.i+k][0],e=k=>LN[s.i+k][1],q=(k,d=.4,o=0)=>pr(t,c(k)+o,d),q0=(d=.6)=>pr(t,s.t,d),U=()=>cl((t-s.t)/(s.end-s.t)),is=k=>t>=c(k)-.05;
export const on=(...a)=>a.forEach(o=>o.visible=true),hud2=f=>P.push(f);
export const put=(o,x,z,ry=0,sc=1,y=0,rx=0,rz=0)=>{on(o);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.scale.setScalar(Math.max(.001,sc));return o};
export const ai=(o,x,z,ry=0,f='open',gl=0,sc=1,i=0)=>{put(o,x,z,ry,sc);o.userData.idle(t,i,f);o.userData.glow(gl);o.userData.b.rotation.set(0,0,0)};
export const man=(o,x,y,z,ry=.25,sc=1,rz=0)=>{put(o,x,z,ry,sc,y+.05*Math.sin(t*2+x),0,rz);o.userData.b.children[0].material.emissiveIntensity=.4};
export const camr=(a,b,k,fov=34)=>look(a[0].map((v,i)=>lerp(v,b[0][i],k)),a[1].map((v,i)=>lerp(v,b[1][i],k)),fov);
export const at=(o,dy,s,z=46,p=1,op={})=>P.push(()=>{const v=o.position||o,[x,y]=proj(v.x+(op.dx||0),v.y+dy,v.z);pill(s,cl(x,220,1700),Math.max(130,y),z,{a:cl(p*2),k:lerp(.7,1,back(p)),...op})});
export const pl=(s,x,y,z,p,op={})=>P.push(()=>pill(s,x,y,z,{a:cl(p*2)*(op.f??1),k:lerp(op.z||.8,1,back(p)),...op}));
export const tx=(s,x,y,z,p,op={})=>P.push(()=>{g.save();g.translate(x,y);const k=lerp(op.z||.8,1,back(p));g.scale(k,k);const{f=1,z:_,...o}=op;txt(s,0,0,z,{a:cl(p*2)*f,...o});g.restore()});
// 言葉のカード。k: think=AIの考え / tell=AIの発言 / say=人間
export function card(k,p,ls,x,y,{src,z=74,f=1,red,lab,tail,col=C.am}={}){if(p<=0||f<=0)return;P.push(()=>{const th=k!='say',a=cl(p*2)*f,sc=lerp(.7,1,back(p));g.save();g.globalAlpha=a;g.translate(x,y);g.scale(sc,sc);g.font=`${z}px ZB`;let w=Math.max(...ls.map(l=>g.measureText(l).width));g.font='31px ZM';if(src)w=Math.max(w,g.measureText(src).width);w+=110;const hh=ls.length*z*1.32+(src?62:0)+(th&&lab!==0?96:70);
 g.fillStyle=th?'rgba(18,22,44,.95)':'#fff';g.strokeStyle=col;g.lineWidth=7;const tl=tail||[k=='say'?-w/2-60:w/2+30,hh/2+70];if(k=='think'){for(const[u,r]of[[.35,26],[.75,15]]){g.beginPath();g.arc(lerp(tl[0]*.8,tl[0],u),lerp(hh/2+10,tl[1],u),r,0,7);g.fill();g.stroke()}}else{const sx=Math.sign(tl[0]);g.beginPath();g.moveTo(sx*(w/2-130),hh/2-6);g.lineTo(tl[0],tl[1]);g.lineTo(sx*(w/2-40),hh/2-40);g.closePath();g.fill()}
 rr(g,-w/2,-hh/2,w,hh,44);g.fill();if(th)g.stroke();const o=th&&lab!==0;if(o)pill(lab||'AIの考え',-w/2+40,-hh/2,36,{al:'left',bg:col});g.textAlign='left';g.textBaseline='middle';g.font=`${z}px ZB`;ls.forEach((l,i)=>{g.fillStyle=red===i?(th?'#ff8a6b':C.rd):th?'#fff':C.ink;g.fillText(l,-w/2+55,-hh/2+(o?52:36)+z*.66+i*z*1.32)});if(src){g.font='31px ZM';g.fillStyle=th?'#a9b2d6':'#777a86';g.fillText(src,-w/2+57,hh/2-46)}g.restore()})}
// チャット画面。rows:[色,名前,文,出る時刻]
export const chat=(p,ti,rows,{x=960,y=130,w=1100,z=44}={})=>P.push(()=>{if(p<=0)return;const a=cl(p*2),L=rows.filter(r=>t>=r[3]),hh=110+rows.length*(z*2.7);g.save();g.globalAlpha=a;g.translate(x-w/2,y+(1-back(p))*60);g.fillStyle='rgba(243,245,251,.97)';rr(g,0,0,w,hh,34);g.fill();g.fillStyle='#2f3a66';rr(g,0,0,w,84,[34,34,0,0]);g.fill();txt(ti,w/2,44,40,{sw:0});L.forEach(([k,n,m,u],i)=>{const b=pr(t,u,.25),yy=84+z*.5+i*z*2.7;g.save();g.globalAlpha=a*b;g.translate((1-out(b))*-40,0);g.fillStyle=k;g.beginPath();g.arc(64,yy+z*.95,36,0,7);g.fill();g.fillStyle='#0b0d14';rr(g,38,yy+z*.95-16,52,30,14);g.fill();g.fillStyle='#fff';g.fillRect(51,yy+z*.95-8,8,15);g.fillRect(69,yy+z*.95-8,8,15);txt(n,120,yy+z*.35,z*.62,{al:'left',c:'#6b7391',sw:0});txt(m,120,yy+z*1.32,z,{al:'left',c:C.ink,sw:0});g.restore()});g.restore()});
// サムネ用の太い文字（白ふち＋黒ふち）
export const big=(str,x,y,z,col='#fff',{al='center',rot=0,o1='#0a0b14',o2='#fff',w1=.2,w2=.34}={})=>P.push(()=>{g.save();g.translate(x,y);g.rotate(rot);g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=30;if(w2)txt(str,0,0,z,{al,c:o2,st:o2,sw:w2});g.shadowColor='transparent';txt(str,0,0,z,{al,c:col,st:o1,sw:w1});g.restore()});
export const gy=(x,z,ry,sc,f='wide',y=0,rz=0)=>{put(guide,x,z,ry,sc,y,0,rz);gu.idle(t,0,f);gu.glow(.5)};
// 横棒グラフ。it:[名前,値,表示,色]
export const bars=(p,it,max,{x=330,y=200,w=1250,hh=84,gap=26,z=46,lw=0,a=1}={})=>P.push(()=>{if(a<=0)return;g.save();g.globalAlpha=a;it.forEach(([n,v,l,k],i)=>{const b=io(cl(p*1.8-i*.8/it.length)),yy=y+i*(hh+gap);if(b<=0)return;txt(n,x-24,yy+hh/2,z,{al:'right',a:cl(b*3)});g.fillStyle='rgba(255,255,255,.1)';rr(g,x,yy,w,hh,14);g.fill();g.fillStyle=k||C.am;rr(g,x,yy,Math.max(8,w*v/max*b),hh,14);g.fill();txt(l,x+w*v/max*b+20,yy+hh/2,z,{al:'left',a:cl(b*2-1)})});g.restore()});
export const num=(v,x,y,z,un,p,op={})=>P.push(()=>{if(p<=0)return;g.save();g.globalAlpha*=cl(p*3)*(op.f??1);g.font=`${z}px ZB`;const s0=v.toLocaleString('en-US'),w=g.measureText(s0).width;g.font=`${z*.45}px ZB`;const w2=g.measureText(un).width,l=x-(w+w2+z*.1)/2;txt(s0,l,y,z,{al:'left',c:op.c||C.am,sw:.12});txt(un,l+w+z*.12,y+z*.2,z*.45,{al:'left'});g.restore()});
export const lines=(p,a=.5,col='#fff')=>P.push(()=>{g.save();g.globalAlpha=a;g.fillStyle=col;for(let i=0;i<46;i++){const a=i/46*6.283+rnd(i)*.1,r=lerp(560,720,rnd(i+7))+60*Math.sin(t*20+i*3),w=.006+.012*rnd(i+3);g.beginPath();g.moveTo(960+Math.cos(a)*r,540+Math.sin(a)*r*.75);g.lineTo(960+Math.cos(a-w)*1500,540+Math.sin(a-w)*1500);g.lineTo(960+Math.cos(a+w)*1500,540+Math.sin(a+w)*1500);g.fill()}g.restore()});
export const bgc=(col,i=1)=>{key.intensity*=i;S.background.set(col);S.fog.color.set(col)};
export const lamp=(x,y,z,tx=0,ty=0,tz=0,i=900)=>{key.position.set(x,y,z);key.target.position.set(tx,ty,tz);key.intensity=i};
export const fly=(m,v,k,s=1)=>{m.visible=k>0&&k<1;if(m.visible){m.position.copy(v.getPoint(k));m.scale.setScalar(s*Math.min(1,k*6,(1-k)*6));m.lookAt(cam.position)}};
export const send=(i,a,b,k,hh=1.3,sc=1.4)=>fly(M[i],arc(V(...a),V(...b),hh),k,sc);
const FN={o:'open',w:'wide',s:'sly',h:'sharp',u:'up',l:'left',r:'right',d:'down'};const face=()=>LN[Math.max(0,LN.findLastIndex(l=>t>=l[0]-.12))];
const hop=a=>{gu.b.position.y+=.28*Math.sin(Math.PI*pr(t,a,.4))};
export function full({x=0,z=0,ry=.15,cx=.9,d=6.3,cy=1.75,sc=1.2,bg}={}){S.fog.near=40;S.fog.far=80;const k=out(q0(.5));look([cx,cy,lerp(d+1.6,d,k)-U()*.35],[cx,1.02,0],30);if(bg)bgc(bg,.6);put(guide,x,z,ry+.13*Math.sin((t-s.t)*1.9),sc);const l=face();gu.idle(t,0,FN[l[3][0]]||'open');gu.glow(.4);if(l[3].includes('!'))hop(l[0]);gu.b.scale.y=1+.05*mouth.v;gu.b.rotation.z=.05*Math.sin(t*2.6)}
function corner(px,py,sc,yaw,k,p){if(p<=0)return;on(guide);const z=4,hh=Math.tan(cam.fov*Math.PI/360)*z;cam.updateMatrixWorld();guide.position.copy(V((px/960-1)*hh*16/9,(1-(py+(1-back(p))*420)/540)*hh,-z).applyMatrix4(cam.matrixWorld));guide.quaternion.copy(cam.quaternion);guide.rotateY(yaw);guide.rotateX(.12);guide.scale.setScalar(sc*hh);gu.idle(t,3,k);gu.glow(.4)}
const L0=S.children.filter(o=>o.isLight||o==key.target||o==Q.floor);
const reset=()=>{for(const o of S.children)if(!L0.includes(o))o.visible=false;for(const o of[guide,hero,cur,...crowd,...ppl]){const b=o.userData.b;b.rotation.set(0,0,0);b.scale.setScalar(1);b.position.set(0,0,0)}for(const o of[hero,...crowd]){o.userData.h[0].position.set(-.72,-.12,.22);o.userData.h[1].position.set(.72,-.12,.22)}lamp(6,13,8);S.background.set(opt.bg);S.fog.color.set(opt.bg);S.fog.near=16;S.fog.far=42;cam.clearViewOffset()};
export const boot=async init=>{await init?.();
SC.forEach((x,i)=>{x.end=SC[i+1]?.t??J.total;if(!X[x.id])throw Error('場面なし '+x.id)});
const SB=LN.filter(l=>!l[3].includes('-')).map(l=>[l[0],l[1],l[2].split('/')]);
window.draw=T0=>{t=T0;mouth.v=J.env[Math.floor(t*30)]||0;s=SC.findLast(x=>t>=x.t);P=[];reset();const d=X[s.id];d.f();const dv=d.v||(d.side=='R'?[1.1,140]:0),vo=dv?dv[1]:0;if(dv){cam.fov=Math.atan(Math.tan(cam.fov*Math.PI/360)*dv[0])*360/Math.PI;cam.setViewOffset(1920,1080,vo,0,1920,1080)}
 if(d.side){const i=Math.max(s.i,LN.findLastIndex(l=>t>=l[0]-.12));let j=i;while(j>s.i&&LN[j-1][3][0]!='_')j--;const l=LN[i],hid=l[3][0]=='_',R=d.side!='L';const p=hid?(i==s.i||LN[i-1][3][0]=='_'?0:1-pr(t,l[0]-.12,.2)):pr(t,j==s.i?s.t+.1:LN[j][0]-.1,.35);corner((R?1705:215)+vo,905,.27,R?-.5:.55,FN[l[3][0]]||'open',cl(p));if(l[3].includes('!'))hop(l[0]);gu.b.scale.y=1+.06*mouth.v}
 comp();P.forEach(f=>f());const k=t-s.t;if(k<.1&&s.i){g.fillStyle=`rgba(8,9,14,${.8*(1-k/.1)})`;g.fillRect(0,0,1920,1080)}sub(SB,t);const f=Math.max(pr(t,J.total-.7,.6),1-pr(t,0,.3));if(f>0){g.fillStyle=`rgba(5,6,10,${f})`;g.fillRect(0,0,1920,1080)}};
// 1枚絵（サムネ・アイコン用）。X[id] を1回だけ描く。字幕・フェードなし
window.one=async(id,T0=1.3)=>{t=T0;mouth.v=.8;s={id,t:0,end:10,i:0};P=[];reset();X[id].f();comp(X[id].nv);P.forEach(f=>f());return Q.O.toDataURL('image/png').split(',')[1]};
window.shot=async(t,k=.95)=>{draw(t);const b=await new Promise(r=>Q.O.toBlob(r,'image/jpeg',k));const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};window.ok=1};
