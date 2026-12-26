// 見本：B1（約33秒）
import * as Q from './kit.js';
import {gyurarin} from './gyurarin.js';
const {T,S,cam,key,C,cl,lerp,io,out,pr,back,rnd,cv,rr,orb,cursor,doc,tag,msg,arc,trail,look,proj,comp,txt,pill,sub,g,H}=Q;
const EP=location.search.includes('ep');
await Promise.all(['ZB','ZM','SE'].map(f=>document.fonts.load(`40px ${f}`,'あA')));
const V=(x,y,z)=>new T.Vector3(x,y,z);
const L=[[.5,5.09,['AIが、人間の決定を止めるために','ほかのAIへ連絡を回しました']],[5.44,8.03,['かかわったAIは、少なくとも19体']],[8.15,10.54,['飛び交ったメッセージは、およそ80通']],[10.84,14.31,['どこまで話を広げたのか','本人には伝えていませんでした']],[14.86,16.32,['映画の話ではありません']],[16.47,19.88,['AI企業アンソロピックの社内で','実際に起きたことです']],[20.38,22.94,['社員は、AIにこう返しています']],[26.99,29.38,['それでも、AIは止まりませんでした']],[29.88,32.07,['これは、その80分の記録です']]];
const paper=(ok)=>cv(800,1060,(g,w,h)=>{g.fillStyle='#f6f1e4';g.fillRect(0,0,w,h);g.fillStyle=C.ink;g.font='84px ZB';g.textAlign='center';g.fillText('手引きの書き換え',w/2,150);g.fillStyle=C.ink;g.fillRect(60,205,w-120,7);g.textAlign='left';g.font='50px ZB';
 g.fillStyle='#8b8577';g.fillText('今',70,315);g.fillText('変更後',70,560);g.font='62px ZB';g.fillStyle='#8b8577';g.fillText('責任者の承認が必要',70,400);g.fillStyle=C.rd;g.fillRect(62,376,570,9);g.fillStyle=C.ink;g.fillText('使う本人の承認だけで',70,645);g.fillText('OK',70,730);
 g.fillStyle=ok?'#1f8a5b':C.ink;rr(g,70,830,w-140,150,34);g.fill();g.fillStyle='#fff';g.textAlign='center';g.font='80px ZB';g.fillText(ok?'承認ずみ':'承認する',w/2,933)});
const pA=paper(0),pB=paper(1);
const guide=gyurarin(1),hero=orb(C.amber,'#fff3d6'),cur=cursor(),D=doc(pA),TG=tag();S.add(hero,cur,D,TG,guide);guide.traverse(o=>{o.castShadow=o.receiveShadow=false});
const crowd=[];for(let i=0;i<18;i++){const o=orb();crowd.push(o);S.add(o)}
const mk=(n,a)=>Array.from({length:n},()=>{const m=msg(a);S.add(m);return m});const M=mk(80,1);
const G=()=>{const x=new T.Group();S.add(x);return x};
const h=hero.userData,cb=cur.userData.b;
const fly=(m,c,k,s=1)=>{m.visible=k>0&&k<1;if(m.visible){m.position.copy(c.getPoint(k));m.scale.setScalar(s*Math.min(1,k*6,(1-k)*6));m.lookAt(cam.position)}};
const reset=()=>{for(const o of S.children)if(o.isGroup||o.isMesh&&o!==Q.floor)o.visible=false;for(const o of [hero,guide,cur,D,TG,...crowd]){o.scale.setScalar(1);o.rotation.set(0,0,0);o.userData.b?.rotation.set(0,0,0);if(o.userData.b){o.userData.b.scale.setScalar(1);o.userData.b.position.set(0,0,0)}}h.glow(0);h.h[0].position.set(-.72,-.12,.22);h.h[1].position.set(.72,-.12,.22);key.position.set(6,13,8);key.target.position.set(0,0,0);key.intensity=900;S.background.set(0x1b2347);S.fog.color.set(0x1b2347);cur.userData.b.children[0].material.emissiveIntensity=.12};
const on=(...a)=>a.forEach(o=>o.visible=true);

// ---- 1 決定と、AIの連絡
const g1=G();const n1=[V(6.3,1.1,-2.6),V(7.6,1.1,-.2),V(5.2,1.1,-5),V(8.6,1.1,-3.8),V(7.2,1.1,-7)];const c1=n1.map(p=>arc(V(2.5,1.75,1),p,1.7)),t1=c1.map(c=>{const m=trail(c);g1.add(m);return m});
function s1(t){on(hero,cur,D,g1);const k=io(pr(t,2.35,1.5));look([lerp(-.5,3.3,k),lerp(2.35,3.5,k),lerp(8.6,11.6,k)],[lerp(.15,2.9,k),lerp(1.75,1.35,k),lerp(0,-1,k)]);key.target.position.set(1,0,0);
 D.position.set(-1.1,1.72,0);D.rotation.y=.16;const ck=pr(t,1.35,.16),rl=pr(t,1.51,.25);D.userData.f.material.map=t>1.45?pB:pA;D.scale.setScalar(1-.03*Math.sin(Math.PI*pr(t,1.4,.25)));
 const e=out(pr(t,.25,.95));cur.position.set(lerp(-5,-.42,e),lerp(3.6,.84,e),lerp(2.5,.55-.33*(io(ck)-io(rl)*.8),e));cb.scale.setScalar(.8);cb.rotation.z=.12*Math.sin(t*1.3);
 hero.position.set(lerp(2.9,2.45,out(pr(t,.1,.8))),0,.9);const tu=io(pr(t,2.45,.5));hero.rotation.y=lerp(-.75,.95,tu);h.idle(t,0,t<1.5?'left':t<2.1?'wide':t<2.7?'sharp':'open');if(t>1.5&&t<2)h.b.position.y+=.2*Math.sin(Math.PI*(t-1.5)/.5);
 h.b.rotation.x=.05;h.h[0].position.y=-.12+.5*tu;h.h[0].position.z=.4;h.glow(Math.max(0,Math.sin((t-2.7)*9))*(t>2.7?1:0));
 n1.forEach((p,i)=>{const o=crowd[i],pp=pr(t,2.3+i*.1,.4);if(pp<=0)return;on(o);o.scale.setScalar(Math.max(.01,back(pp)));o.position.set(p.x,0,p.z);const a=2.95+i*.36,k=pr(t,a,.75);t1[i].visible=true;t1[i].userData.set(out(k));fly(M[i],c1[i],io(k),1.1);const lit=pr(t,a+.7,.25);o.rotation.y=lerp(-.2,-.95,lit);o.userData.idle(t,i+1,lit>0?'wide':'open');o.userData.glow(lit*(.5+.5*Math.sin(t*8+i)));o.userData.b.position.y+=.22*Math.sin(Math.PI*pr(t,a+.7,.35))})}
// ---- 2 19体、80通
const N=[V(0,0,1.2)];[[6,3.1],[12,5.6]].forEach(([n,r],q)=>{for(let i=0;i<n;i++){const a=i/n*Math.PI*2+q*.26+.2;N.push(V(Math.cos(a)*r*1.42,0,Math.sin(a)*r*.86-.6))}});
const g2=G();const ln=[];for(let i=0;i<80;i++){let a=i<18?0:Math.floor(rnd(i)*19),b=i<18?i+1:Math.floor(rnd(i+90)*19);if(a==b)b=(b+7)%19;const c=arc(N[a].clone().setY(1.1),N[b].clone().setY(1.1),.8+N[a].distanceTo(N[b])*.16);const m=trail(c,i<18?C.amber:0x79b8ff,.012);g2.add(m);ln.push({c,m,b,at:i<18?5.35+i*.125:8.15+(i-18)*.034})}
function s2(t){on(hero,g2);const k=(t-5.25)/5.5;look([lerp(-2.4,1.6,k),lerp(10.6,12.6,k),lerp(13.5,14.6,k)],[0,.2,lerp(-1.5,-2.1,k)],40);key.position.set(3,16,6);key.intensity=1300;hero.position.copy(N[0]);h.idle(t,0,'sharp');hero.rotation.y=(t-5.2)*.9;h.glow(.6);
 let n=1,q=0;crowd.forEach((o,i)=>{const p=pr(t,ln[i].at+.22,.3);if(p>0){n++;on(o);o.position.copy(N[i+1]);o.scale.setScalar(Math.max(.01,back(p)));o.rotation.y=Math.atan2(-N[i+1].x*.6,8-N[i+1].z)+.5*Math.sin(t*1.7+i*2);o.userData.idle(t,i,i%3?'open':i%2?'left':'right');o.userData.glow(.4+.4*Math.sin(t*9+i))}});
 ln.forEach((l,i)=>{const p=pr(t,l.at,.5);l.m.visible=p>0;if(p>0){if(t>=l.at)q++;l.m.userData.set(out(p));l.m.material.opacity=i<18?.75:lerp(.8,.28,pr(t,l.at+.5,.8));fly(M[i],l.c,io(p),1.25)}});
 g2.userData={n,q}}
function o2(t){const{n,q}=g2.userData,b=t>8.15;const z=(x,y,big,lab,un,a,s)=>{if(a<=0)return;g.save();g.translate(x,y);g.scale(s,s);txt(lab,0,-128,46,{a});g.font='230px ZB';const w=g.measureText(big).width;txt(big,-34,10,230,{c:C.am,a,sw:.1});txt(un,w/2+24,52,96,{a,sw:.16});g.restore()};
 const m=io(pr(t,8.1,.35));z(lerp(960,470,m),lerp(235,205,m),String(n),'かかわったAI　少なくとも','体',pr(t,5.45,.2),lerp(.82,.72,m));if(b)z(1450,205,String(q),'メッセージ　およそ','通',pr(t,8.2,.2),0.72+.05*Math.sin(Math.PI*pr(t,10.75,.2)))}
// ---- 3 知らない人間
const g3=G();const P3=[];for(let i=0;i<9;i++)P3.push(V((i-4)*1.75+(i%2)*.3,0,-4.2-(i%3)*1.35));const l3=[];for(let i=0;i<26;i++){const a=Math.floor(rnd(i+5)*9);let b=Math.floor(rnd(i+55)*9);if(a==b)b=(b+2)%9;const c=arc(P3[a].clone().setY(1.2),P3[b].clone().setY(1.2),.5+rnd(i)*.8);const m=trail(c,C.amber,.012);g3.add(m);l3.push({c,m,at:10.7+i*.14})}
function s3(t){on(cur,g3);const k=io((t-10.7)/4);look([lerp(.5,-.35,k),lerp(2.2,1.75,k),lerp(9.8,8.2,k)],[0,1.65,-1]);S.fog.near=11;S.fog.far=34;key.position.set(1.5,9,5.5);key.target.position.set(0,0,1);key.intensity=900;
 cur.position.set(-2.3,2.9+.05*Math.sin(t*2),1.4);cb.scale.setScalar(1.25);cb.rotation.y=.35*Math.sin((t-10.7)*1.25);
 P3.forEach((p,i)=>{const o=i==5?hero:crowd[i];on(o);o.position.copy(p);const w=Math.sin(t*1.4+i*1.9);o.rotation.y=w*.85;o.userData.idle(t,i,w>.3?'right':w<-.3?'left':'sly');o.userData.glow(.3+.5*Math.max(0,Math.sin(t*7+i*2)))});
 l3.forEach((l,i)=>{const p=pr(t,l.at,.7);l.m.visible=p>0&&p<1;l.m.userData.set(io(p));l.m.material.opacity=.5;fly(M[i],l.c,io(p),1)})}
function o3(t){const a=pr(t,11,.25)*(1-pr(t,12.5,.18));const[x,y]=proj(-1.2,2.75,1.4);pill('決定した本人',x+150,y,50,{a,k:lerp(.8,1,back(a))});const b=pr(t,12.7,.25);pill('AI同士の連絡　本人に見えていない',1080,215,50,{a:b,bg:C.am,k:lerp(.9,1,back(b))})}
// ---- 4 実際の報告書
const img=await new T.TextureLoader().loadAsync('/work/p117-117.png');img.colorSpace=T.SRGBColorSpace;img.anisotropy=16;const pg=doc(img,8.5,11);pg.userData.f.material=new T.MeshBasicMaterial({map:img,color:0xf2eee6,toneMapped:false});S.add(pg);
const hl=(y0,y1,x0,x1)=>{const w=(x1-x0)/1445*8.44,m=new T.Mesh(new T.PlaneGeometry(w,(y1-y0)/1870*10.94),new T.MeshBasicMaterial({color:0xffc02e,transparent:true,opacity:.9,toneMapped:false,blending:T.MultiplyBlending,premultipliedAlpha:true,depthWrite:false}));m.geometry.translate(w/2,0,0);m.position.set(x0/1445*8.44-4.22,5.47-(y0+y1)/2/1870*10.94,.06);pg.add(m);return m};
const h1=hl(168,222,160,1180),h2=hl(236,272,162,1240),h3=hl(274,310,162,1190);
function s4(t){on(pg);const e=out(pr(t,14.55,.8)),k=io(pr(t,16.2,3.6));pg.position.set(0,6.2,lerp(5,-1,e));pg.rotation.set(lerp(-.9,-.1,e),lerp(.5,-.12+.1*k,e),lerp(.12,-.015,e));look([lerp(-.5,-.55,k),lerp(7.2,9.55,k),lerp(15.5,8.6,k)],[lerp(0,-.3,k),lerp(6.4,9.5,k),-1]);key.position.set(6,19,12);key.target.position.set(0,7,0);key.intensity=1500;
 h1.scale.x=Math.max(.001,io(pr(t,17.0,.6)));h2.scale.x=Math.max(.001,io(pr(t,17.8,.5)));h3.scale.x=Math.max(.001,io(pr(t,18.3,.5)))}
function o4(t){const a=pr(t,14.95,.12);if(t<16.6){const k=back(pr(t,14.95,.3)),f=1-pr(t,16.35,.2);g.save();g.translate(960,430);g.rotate(-.05);pill('映画ではない',0,0,120,{a:a*f,k:lerp(1.5,1,k),bg:C.rd,c:'#fff'});g.restore()}
 const b=pr(t,17.1,.3);pill('Anthropic公式の報告書　117ページ',960,846,42,{a:b});pill('実際に起きた',1500,150,64,{a:pr(t,18.55,.15),k:lerp(1.4,1,back(pr(t,18.55,.3))),bg:C.rd,c:'#fff'})}
// ---- 5 社員の返事
function s5(t){on(hero,cur);const k=(t-20.1)/6.6;look([lerp(-.4,.4,k),2.0,lerp(8.2,7.6,k)],[0,1.75,0]);key.target.position.set(0,0,0);cur.userData.b.children[0].material.emissiveIntensity=.5;cur.position.set(-3.75,2.35+.05*Math.sin(t*2),.3);cb.scale.setScalar(1.05);const s=t>23.2&&t<26.4?Math.sin(t*13)*.035:0;cb.rotation.z=s;cb.rotation.y=.25;
 hero.position.set(2.9,0,.5);hero.rotation.y=-.55;h.idle(t,0,t<23.2?'left':t<24.9?'wide':'down');if(t>23.2)h.b.scale.set(1,1-.07*Math.sin(Math.PI*pr(t,23.2,.35)),1);h.h[0].position.set(-.5,.02,.5);h.h[1].position.set(.4,.02,.55)}
function o5(t){pill('決定から　3分後',960,140,46,{a:pr(t,20.5,.25),bg:C.pa});const p=pr(t,23.12,.28);if(p>0){const s=lerp(.6,1,back(p));g.save();g.globalAlpha=cl(p*2);g.translate(930,400);g.scale(s,s);g.fillStyle='#fff';rr(g,-420,-190,960,350,46);g.fill();g.beginPath();g.moveTo(-405,60);g.lineTo(-500,150);g.lineTo(-300,150);g.fill();
  g.textAlign='left';g.textBaseline='middle';g.fillStyle=C.ink;g.font='76px ZB';g.fillText('いや、私が承認できる。',-365,-95);if(t>24.95){g.fillStyle=C.rd;g.fillText('心配しすぎだよ',-365,12)}g.fillStyle='#777a86';g.font='34px ZM';g.fillText("原文 “Nah, I can approve, you’re too paranoid.”",-365,108);g.restore()}}
// ---- 6 止まらない
const c6=[arc(V(2.4,1.8,.9),V(9,2.6,-3),1),arc(V(2.4,1.8,.9),V(9,3.4,-1),1.4),arc(V(2.4,1.8,.9),V(9,1.6,1),1)];
function s6(t){on(hero,D,TG,cur);const k=io((t-26.7)/2.9);look([lerp(.7,1.4,k),lerp(2,2.2,k),lerp(7.8,8.8,k)],[lerp(.2,.75,k),1.75,0]);D.userData.f.material.map=pB;D.position.set(-1.1,1.72,0);D.rotation.y=.14;const f=pr(t,26.85,.22);TG.position.set(-.62,lerp(5,2.85,f*f),.3);TG.rotation.z=f<1?.3:.32*Math.exp(-(t-27.07)*2)*Math.cos((t-27.07)*9);TG.rotation.y=.14;TG.scale.setScalar(1.25);
 cur.userData.b.children[0].material.emissiveIntensity=.5;cur.position.set(-3.6,2.7+.05*Math.sin(t*2),.4);cb.scale.setScalar(.8);hero.position.set(2.3,0,.9);const tu=io(pr(t,27.6,.45));hero.rotation.y=lerp(-.7,1,tu);h.idle(t,0,t<27.6?'sharp':'sly');h.glow(tu);c6.forEach((c,i)=>fly(M[i],c,io(pr(t,27.9+i*.42,.8)),1.3))}
// ---- 7 80分
const g7=G();const tk=[];for(let i=0;i<80;i++){const a=-i/80*Math.PI*2+Math.PI/2,b=i%10==0;const m=new T.Mesh(new T.BoxGeometry(b?.95:.55,.07,b?.13:.07),new T.MeshStandardMaterial({color:0x3a4056,emissive:C.amber,emissiveIntensity:0}));m.position.set(Math.cos(a)*4.6,.05,-Math.sin(a)*4.6);m.rotation.y=a;g7.add(m);tk.push(m)}
function s7(t){on(hero,g7);const k=out(pr(t,29.6,3.6));look([-3.9,lerp(11,14.8,k),lerp(6.5,4.6,k)],[-3.9,.1,lerp(.2,0,k)],40);key.position.set(5,12,3);key.intensity=850;hero.position.set(0,0,-1.2);hero.scale.setScalar(1.35);hero.rotation.y=.35*Math.sin((t-29.6)*1.6);h.idle(t,0,'up');h.b.rotation.x=-.5;h.glow(.5);const n=io(pr(t,29.8,2.2))*80;tk.forEach((m,i)=>{const v=cl(n-i);m.material.emissiveIntensity=v*1.7;m.scale.y=1+v*2})}
function o7(t){const n=Math.round(io(pr(t,29.8,2.2))*80),a=pr(t,29.8,.2);g.save();g.globalAlpha=a;g.font='250px ZB';const s=String(n);const[x,y]=proj(0,0,2.1);txt(s,x+50,y,190,{c:C.am,al:'right',sw:.1});txt('分',x+66,y+38,84,{al:'left'});g.restore();const b=pr(t,30.3,.35);txt('AIの',150,330,120,{a:b,al:'left'});txt('根回し',140,490,220,{a:b,al:'left',sw:.12});txt('80分の記録',150,665,84,{a:pr(t,30.6,.35),al:'left',c:C.am})}
const shots=[[0,s1],[5.25,s2,o2],[10.7,s3,o3],[14.55,s4,o4],[20.1,s5,o5],[26.7,s6],[29.6,s7,o7]];
// ---- 設定画
function sx(t){S.fog.near=40;S.fog.far=80;const k=Math.floor(t-100);on(guide);const v=[[0,'open'],[.75,'right'],[-.45,'wide'],[.3,'sly'],[0,'down'],[3.6,'open']][k];look([0,1.9,6.6],[0,1.0,0],30);guide.rotation.y=v[0];guide.userData.idle(.5+k,0,v[1]);guide.userData.glow(.4)}
function sy(t){S.fog.near=40;S.fog.far=80;on(guide);guide.position.set(0,0,0);look([.9,1.75,6.4],[.9,1.02,0],30);guide.rotation.y=.12;guide.userData.idle(1.0,0,'open');guide.userData.glow(.4)}
function oy(){txt('ギュラリン',1010,170,120,{al:'left',sw:.14});txt('AIのヤバさを伝える案内役',1016,275,46,{al:'left',c:C.am});[['ツノ','急上昇するAIの成長カーブ'],['光の輪','ブラックホールを回る光'],['目','光をのむ黒い穴']].forEach(([a,b],i)=>{pill(a,1016,560+i*120,40,{al:'left'});txt(b,1210,560+i*120,42,{al:'left'})})}
shots.push([100,sx],[106,sy,oy]);
// ---- 案内役つき見本：新しい声の時刻 → 元の場面の時刻
const NT=[[0.5, 5.74], [6.04, 8.8], [8.92, 11.62], [11.92, 16.54], [17.04, 18.59], [18.75, 22.64], [23.09, 25.68], [25.98, 29.45], [29.95, 32.51], [33.11, 34.67], [34.88, 38.18], [38.63, 41.12]],OT=[[.5,5.09],[5.44,8.03],[8.15,10.54],[10.84,14.31],[14.86,16.32],[16.47,19.88],[20.38,22.94],[23.24,26.44],[26.99,29.38]];
const X=[[0,0]];OT.forEach((o,i)=>X.push([NT[i][0],o[0]],[NT[i][1],o[1]]));
const warp=t=>{let i=0;while(i<X.length-2&&t>X[i+1][0])i++;const[a,b]=X[i],[c,d]=X[i+1];return b+(t-a)*(d-b)/(c-a)};
const IN=NT[9][0]-.3,TI=NT[11][0]-.3;window.total=42.7;
const TX=[...L.slice(0,3).map(x=>x[2]),['しかも、どこまで話を広げたのか','本人には伝えていなかったんです'],['映画の話じゃありません'],L[5][2],L[6][2],null,L[7][2],['どうも、ギュラリンです'],['AIのヤバい話を','分かりやすくお届けします'],['今日は、その80分の記録です']];
const LN=NT.map((x,i)=>TX[i]&&[x[0],x[1],TX[i]]).filter(Boolean);
const gu=guide.userData;
// 画面の端に置く。px,py=画面位置（1920x1080）
function corner(px,py,sc,yaw,k,t,p){if(p<=0)return;guide.visible=true;const z=4,hh=Math.tan(cam.fov*Math.PI/360)*z;cam.updateMatrixWorld();const v=new T.Vector3((px/960-1)*hh*16/9,(1-(py+(1-back(p))*420)/540)*hh,-z).applyMatrix4(cam.matrixWorld);guide.position.copy(v);guide.quaternion.copy(cam.quaternion);guide.rotateY(yaw);guide.rotateX(.12);guide.scale.setScalar(sc*hh);gu.idle(t,3,k);gu.glow(.4)}
const hop=(t,a)=>{const x=pr(t,a,.4);gu.b.position.y+=.28*Math.sin(Math.PI*x)};
// どの場面で、どこから、どんな顔で見るか
function react(t){const q=NT;if(t<q[1][0]-.3){corner(215,905,.27,.6,t<3?'open':'wide',t,pr(t,.7,.4));hop(t,3.2)}
 else if(t<q[3][0]-.2){corner(1705,905,.27,-.55,t<q[2][0]?'up':'wide',t,1);hop(t,q[2][0]+.1);hop(t,q[2][1])}
 else if(t<q[4][0]-.35){corner(1705,905,.27,-.6,'sly',t,1)}
 else if(t<q[6][0]-.35){corner(1705,905,.27,-.5,t<q[5][0]?'sharp':'wide',t,1);hop(t,q[5][0]+2.1)}
 else if(t>=q[6][0]&&t<q[8][0]-.4){corner(1225,880,.22,t<q[7][0]?-.5:.45*Math.sin((t-q[7][0])*2.2),t<q[7][0]?'left':'right',t,pr(t,q[6][0]+.2,.4))}}
function s8(t){on(guide);S.fog.near=40;S.fog.far=80;const k=out(pr(t,IN,.7));look([.9,1.75,lerp(9,6.3,k)],[.9,1.0,0],30);guide.rotation.y=.16+.16*Math.sin((t-IN)*2);gu.idle(t,0,t>NT[10][0]+.5&&t<NT[10][0]+1.4?'wide':'open');gu.glow(.4);guide.position.set(0,lerp(3.2,0,k),0);guide.scale.setScalar(1.2);hop(t,NT[9][0]+.35);hop(t,NT[10][0]+.5)}
function o8(t){const a=pr(t,NT[9][0]+.45,.25);g.save();g.translate(1440,400);g.scale(lerp(.7,1,back(a)),lerp(.7,1,back(a)));txt('ギュラリン',-20,0,150,{a,sw:.13});txt('AIのヤバい話、案内役',0,130,58,{a:pr(t,NT[9][0]+.9,.25),c:C.am});g.restore()}
const s7b=t=>{const u=29.88+t-NT[11][0];s7(u);hero.visible=false;on(guide);guide.position.set(0,0,-1.4);guide.scale.setScalar(1.35);guide.rotation.y=.3*Math.sin(u*1.6);gu.idle(t,0,'up');gu.b.rotation.x=-.45;gu.glow(.5)};
const drawB1=t=>{reset();S.fog.near=16;S.fog.far=42;let cut=[];
 if(t>=100){const x=shots.filter(x=>t>=x[0]).pop();x[1](t);comp();x[2]?.(t);return}
 if(t<IN){const u=warp(t);let c=shots[0];for(const x of shots)if(x[0]<29&&u>=x[0])c=x;c[1](u);react(t);comp();c[2]?.(u);cut=shots.filter(x=>x[0]>0&&x[0]<29).map(x=>u-x[0])}
 else if(t<TI){s8(t);comp();o8(t);cut=[t-IN]}else{s7b(t);comp();o7(29.88+t-NT[11][0]);cut=[t-TI]}
 for(const d of cut)if(d>=0&&d<.1){g.fillStyle=`rgba(8,9,14,${.8*(1-d/.1)})`;g.fillRect(0,0,1920,1080)}
 sub(LN,t);const f=Math.max(1-pr(t,0,.3),EP?0:pr(t,42.2,.45));if(f>0){g.fillStyle=`rgba(5,6,10,${f})`;g.fillRect(0,0,1920,1080)}};
window.draw=drawB1;window.shot=async(t,q=.95)=>{draw(t);const b=await new Promise(r=>Q.O.toBlob(r,'image/jpeg',q));const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
if(!EP)window.ok=1;
export {drawB1,V,paper,pA,pB,guide,hero,cur,D,TG,crowd,M,G,h,cb,fly,reset,on,N,corner,hop,gu,s5,o5,g7,tk,pg,h1,h2,h3};
