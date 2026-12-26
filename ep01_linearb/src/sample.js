// 見本 約36秒（B1）。時刻は work/lines.json の行に合わせる
import {T,S,ln,cl,sm,mix,rng,tablet,pot,person,board,glyph,env} from './kit.js';
const H=+(new URLSearchParams(location.search).get('h')||1080),W=Math.round(H*16/9),K=H/1080;
await Promise.all(['40px ZB','40px ZM','40px SE'].map(f=>document.fonts.load(f,'線文字あ')));await document.fonts.load('40px LB','𐀒𐀜𐀰');
const J=await(await fetch('/work/lines.json')).json(),L=J.lines,at=i=>L[i][0],en=i=>L[i][1];
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;
const EN=env(R),cam=new T.PerspectiveCamera(32,16/9,.05,200),v=(...a)=>new T.Vector3(...a);
const look=(a,b,c,d,k,f=32)=>{cam.position.lerpVectors(v(...a),v(...b),k);const l=v(...c).lerp(v(...d),k);cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(l)};
function sc(bg,ei=.2,fog){const s=new T.Scene();s.background=new T.Color(bg);s.environment=EN;s.environmentIntensity=ei;if(fog)s.fog=new T.Fog(bg,...fog);return s}
function spot(s,c,i,p,t,a=.5,pen=.7,sh=1){const l=new T.SpotLight(c,i,0,a,pen,1.6);l.position.set(...p);l.target.position.set(...t);l.castShadow=!!sh;l.shadow.mapSize.set(2048,2048);l.shadow.bias=-.0004;l.shadow.normalBias=.02;s.add(l,l.target);return l}
function floor(s,c,y=0,r=.75){const m=new T.Mesh(new T.PlaneGeometry(80,80),new T.MeshStandardMaterial({color:c,roughness:r}));m.rotation.x=-1.5708;m.position.y=y;m.receiveShadow=true;s.add(m);return m}
const ROW=[ln('KO NO SO')+' '+ln('TO SO')+' '+ln('A MI NI SI JO'),ln('A MI NI SO')+' '+ln('RU KI TO')+' '+ln('KI RI TI')+' |||',ln('KO NO SI JA')+' '+ln('NA PO')+' '+ln('RU KI TI JO')+' ||'];
// A: 粘土板（接写→全体）
const A=sc(0x07060a,.1);{floor(A,0x18131a,-.42,.6)}const tb=tablet(ROW,{seed:4,W:3072,h:2.9});tb.rotation.x=-1.5708;A.add(tb);const aL=spot(A,0xffc58a,90,[-6,1.7,-1.5],[0,0,0],.7);spot(A,0x6f8fd0,14,[5,4,4],[0,0,0],.7,.9,0);
// B: 奥へ続く粘土板の列
const B=sc(0x06070b,.12,[7,30]);floor(B,0x101218,0,.55);{const r=rng(5),ks=Object.values(S),P=[0,1,2,3].map(i=>tablet([0,1,2].map(()=>Array.from({length:3},()=>Array.from({length:2+(r()*3|0)},()=>ks[r()*16|0]).join('')).join(' ')),{w:1.9,h:1.15,d:.26,seed:20+i,W:768}));for(let z=0;z<13;z++)for(let x=-4;x<=4;x++){const o=P[(x*3+z*5+40)%4],m=new T.Mesh(o.geometry,o.material);m.castShadow=m.receiveShadow=true;m.position.set(x*2.25+(z%2)*.5,.66,-z*2.1);m.rotation.set(-.3,(r()-.5)*.24,(r()-.5)*.05);B.add(m)}}const bL=spot(B,0xffbf80,150,[0,7,5],[0,0,-3],.5,.9);spot(B,0x5b7fc8,120,[-9,6,-22],[0,0,-8],.8,.9,0);
// C: 製図台
const Cc=sc(0x0a0c12,.22);{const d=new T.Mesh(new T.BoxGeometry(14,.3,9),new T.MeshStandardMaterial({color:0x4a2f1f,roughness:.5}));d.position.y=-.17;d.receiveShadow=true;Cc.add(d)}
const plan=board(()=>{},7.2,4.5,{W:1800});plan.material.dispose();const pm=new T.MeshStandardMaterial({map:plan.material.map,roughness:.92});plan.material=pm;plan.rotation.x=-1.5708;plan.receiveShadow=true;Cc.add(plan);
{const w=new T.MeshStandardMaterial({color:0xd8a13a,roughness:.4}),b=new T.MeshStandardMaterial({color:0x20242c,metalness:.7,roughness:.3}),u=(g,m,p,r)=>{const o=new T.Mesh(g,m);o.position.set(...p);o.rotation.set(...r);o.castShadow=true;Cc.add(o)};{const g=new T.Group(),c=new T.Mesh(new T.CylinderGeometry(.08,.08,2.4,6),w),e=new T.Mesh(new T.ConeGeometry(.08,.3,6),new T.MeshStandardMaterial({color:0xe6c79a}));e.position.y=1.35;c.castShadow=e.castShadow=true;g.add(c,e);g.rotation.set(1.5708,0,1.0);g.position.set(3.4,.09,1.7);Cc.add(g)}u(new T.BoxGeometry(4.2,.05,.34),new T.MeshStandardMaterial({color:0xe9e2cf,roughness:.5}),[-1.6,.04,2.0],[0,.06,0]);u(new T.CylinderGeometry(.36,.4,.5,40),b,[-3.1,.25,-1.7],[0,0,0])}
spot(Cc,0xffd9a8,95,[-4,5.5,-3.5],[0,0,0],.6);spot(Cc,0x7fa0e0,25,[6,4,5],[0,0,0],.7,.9,0);
const PW=[[0,0,10,0],[10,0,10,6],[10,6,0,6],[0,6,0,0],[3,0,3,4],[3,4,0,4],[6,0,6,2.4],[6,3.4,6,6],[6,3.4,8,3.4],[8.8,3.4,10,3.4],[3,5,3,6],[4.2,0,4.2,1]];
function drawPlan(x,w,h,k,g){x.fillStyle='#17396b';x.fillRect(0,0,w,h);x.strokeStyle='rgba(180,210,255,.13)';x.lineWidth=2;for(let i=0;i<w;i+=45){x.beginPath();x.moveTo(i,0);x.lineTo(i,h);x.stroke()}for(let i=0;i<h;i+=45){x.beginPath();x.moveTo(0,i);x.lineTo(w,i);x.stroke()}
  const ox=w*.08,oy=h*.15,u=h*.115;x.strokeStyle=`rgba(232,242,255,${.95*(1-g*.86)})`;x.lineWidth=9;x.lineCap='square';PW.forEach((a,i)=>{const q=cl(k*PW.length*1.05-i);if(q>0){x.beginPath();x.moveTo(ox+a[0]*u,oy+a[1]*u);x.lineTo(ox+mix(a[0],a[2],q)*u,oy+mix(a[1],a[3],q)*u);x.stroke()}});
  if(g>0){const ks=Object.values(S),cw=w*.135,ch=h*.19;x.font=`${ch*.74}px LB`;x.textAlign='center';x.textBaseline='middle';for(let r=0;r<4;r++)for(let c=0;c<6;c++){const q=cl(g*3.2-(r+c)*.26);if(q<=0)continue;x.globalAlpha=q;x.strokeStyle='#ffc266';x.lineWidth=4;x.strokeRect(w*.095+c*cw,h*.12+r*ch,cw,ch);x.fillStyle='#ffe6b8';if((r*7+c*3)%4)x.fillText(ks[(r*6+c*5)%16],w*.095+(c+.5)*cw,h*.12+(r+.54)*ch)}x.globalAlpha=1}}
// D: 展覧会
const Dd=sc(0x0c0b10,.3,[9,26]);floor(Dd,0x2a1d18,0,.42);{const w=new T.Mesh(new T.PlaneGeometry(40,14),new T.MeshStandardMaterial({color:0x6b3a38,roughness:.95}));w.position.set(0,5,-4.2);w.receiveShadow=true;Dd.add(w);
  const c=new T.Mesh(new T.BoxGeometry(2.7,.95,1.15),new T.MeshStandardMaterial({color:0x2c1a12,roughness:.45}));c.position.set(0,.475,-1);c.castShadow=c.receiveShadow=true;Dd.add(c);const g=new T.Mesh(new T.BoxGeometry(2.6,.75,1.05),new T.MeshPhysicalMaterial({color:0xbfd8ff,transparent:true,opacity:.09,roughness:.05}));g.position.set(0,1.33,-1);Dd.add(g);
  const e=new T.LineSegments(new T.EdgesGeometry(g.geometry),new T.LineBasicMaterial({color:0xb89a62}));e.position.copy(g.position);Dd.add(e);
  const t=tablet(ROW,{w:1.75,h:.62*1.2,d:.16,seed:9,W:1024});t.position.set(0,1.32,-1);t.rotation.x=-.42;Dd.add(t);Dd.t=t;const b=person(1.42,{shorts:1,hand:1});b.position.set(-.62,0,.55);b.rotation.y=3.0;Dd.add(b);Dd.arm=b.arm;const ev=person(1.6,{cane:1});ev.position.set(1.95,0,-.6);ev.rotation.y=-.75;Dd.add(ev);
  for(const[x,h]of[[-2.5,1.45],[-3.15,1.5],[-1.9,1.38]]){const p=person(h,{shorts:1});p.position.set(x,0,.1+x*.12);p.rotation.y=2.5;Dd.add(p)}}
spot(Dd,0xffd6a0,48,[0,5,.3],[0,1,-1],.46,.8);spot(Dd,0xffc890,60,[-1,5.5,-1.5],[-.5,4,-4.2],.9,1,0);spot(Dd,0x86a4e6,150,[-6,4,-3],[0,1,0],.6,.9,0);spot(Dd,0xffc890,75,[4.5,4,5],[0,1,0],.6,.9,0);
// E: 壺
const Ee=sc(0x08070a,.42,[10,34]);floor(Ee,0x1c1512,0,.5);const pots=Array.from({length:15},(_,i)=>{const p=pot();Ee.add(p);p.position.set((i%5-2)*2.7,0,-(i/5|0)*2.9);p.rotation.y=i*.7;return p});spot(Ee,0xffc78c,190,[-5,8,6],[0,.6,-2],.6);
// F: 3文字
const F=sc(0x050509,.1);const GL=['KO','NO','SO'].map((k,i)=>{const g=glyph(S[k],2.5);g.position.set((i-1)*2.7,.35,0);F.add(g);return g});const dust=(()=>{const r=rng(8),g=new T.BufferGeometry(),n=500,p=new Float32Array(n*3);for(let i=0;i<n*3;i+=3){p[i]=(r()-.5)*18;p[i+1]=(r()-.5)*10;p[i+2]=(r()-.5)*10-1}g.setAttribute('position',new T.BufferAttribute(p,3));const o=new T.Points(g,new T.PointsMaterial({color:0xffb56a,size:.028,transparent:true,opacity:.55}));F.add(o);return o})();
// 画面合成
const O=document.createElement('canvas');O.width=W;O.height=H;const x=O.getContext('2d');
const tx=(s,X,Y,z,{f='ZB',c='#fff',a=1,al='center',st=0,sh=1}={})=>{if(a<=0)return;x.save();x.globalAlpha=a;x.font=`${z}px ${f}`;x.textAlign=al;x.textBaseline='middle';if(sh){x.shadowColor='rgba(0,0,0,.85)';x.shadowBlur=18*K}if(st){x.lineJoin='round';x.lineWidth=st;x.strokeStyle='rgba(8,8,12,.92)';x.strokeText(s,X,Y)}x.fillStyle=c;x.fillText(s,X,Y);x.restore()};
const cut=[0,at(1)-.2,at(2)-.25,at(3)-.15,at(5)-.25,at(6)-.3,at(8)-.12,at(9)-.3,J.total+9];let last=-1;
function draw(t){
  const i=cut.findIndex((c,k)=>t>=c&&t<cut[k+1]),u=t-cut[i],d=cut[i+1]-cut[i],k=cl(u/d);let s;
  if(i==0){s=A;tb.sweep(-1);aL.position.set(mix(-6,-4.5,k),mix(1.0,1.5,k),-1.5);look([-1.75,.95,1.3],[-.45,1.05,1.35],[-1.5,.3,-.1],[-.2,.3,-.1],k,34)}
  if(i==1){s=A;tb.sweep(sm(.1,1.7,u)*1.5);aL.position.set(-4.6,2.3,-2);look([.2,4.6,2.7],[0,6.4,2.9],[0,0,.1],[0,0,.45],sm(0,1,k),34)}
  if(i==2){s=B;look([0,2.3,5.6],[0,3.0,2.6],[0,1.5,-3],[0,1.9,-6],k,40)}
  if(i==3){s=Cc;plan.redraw((c,w,h)=>drawPlan(c,w,h,sm(0,1.9,u),sm(at(4)-cut[3]-.1,d-.1,u)));look([-2.6,3.6,4.6],[.2,5.9,3.5],[-.6,0,.1],[0,0,.15],sm(0,1,k),40)}
  if(i==4){s=Dd;Dd.t.sweep(-1);Dd.arm.rotation.z=sm(at(5)-cut[4]+2.2,at(5)-cut[4]+3,u)*2.85;look([-2.6,1.75,6.2],[-.95,1.62,3.1],[-.2,1.1,-1],[-.1,1.22,-1],sm(0,1,k),34)}
  if(i==5){s=A;tb.sweep(1.5);aL.position.set(-4.6,2.0,-2);look([1.9,1.5,2.5],[-1.2,1.7,2.5],[1.1,0,.05],[-.6,0,.05],k,36)}
  if(i==6){s=Ee;const a=.05;pots.forEach((p,j)=>{const q=cl((u-a-j*.05)/.32),e=q<=0?0:1-Math.pow(1-q,3)*(1-q*1.4);p.visible=q>0;p.scale.setScalar(Math.max(.001,e));p.rotation.y=j*.7+u*.12});look([0,3.0,10.6],[0,3.5,9],[0,1.7,-1.8],[0,1.6,-1.8],k,38)}
  if(i==7){s=F;GL.forEach((g,j)=>{const q=sm(.05+j*.3,.75+j*.3,u);g.material.opacity=q*(1-sm(en(9)-cut[7]+.15,en(9)-cut[7]+.6,u)*.86);g.position.z=mix(-2.5,0,q)});dust.rotation.y=t*.03;look([0,.2,11],[0,.2,9.2],[0,.1,0],[0,.1,0],k,34)}
  R.toneMappingExposure=1.25;R.render(s,cam);x.globalAlpha=1;x.drawImage(R.domElement,0,0);
  const g=x.createRadialGradient(W/2,H*.47,H*.45,W/2,H/2,H*1.05);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.6)');x.fillStyle=g;x.fillRect(0,0,W,H);
  const lg=x.createLinearGradient(0,H*.76,0,H);lg.addColorStop(0,'rgba(0,0,0,0)');lg.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=lg;x.fillRect(0,H*.76,W,H*.24);
  // 画面の文字
  if(i==2){const y=Math.round(mix(1900,1950,sm(.2,at(2)-cut[2]+3.0,u)));tx(String(y),W/2,H*.2,190*K,{f:'SE',c:'#ffdca6',a:sm(0,.3,u)});if(u>at(2)-cut[2]+3.2)tx('解読できず',W/2,H*.35,62*K,{c:'#ff6a4d',st:12*K,a:sm(at(2)-cut[2]+3.2,at(2)-cut[2]+3.45,u)})}
  if(i==4)tx('1936年 ロンドン',W*.05,H*.1,50*K,{f:'SE',c:'#ffdca6',al:'left',a:sm(.1,.5,u)});
  if(i==5){x.fillStyle=`rgba(0,0,0,${.6*sm(at(7)-cut[5]-.2,at(7)-cut[5]+.1,u)})`;x.fillRect(0,0,W,H);const a=at(7)-cut[5],b=9;[['神話',.32,0],['王の伝説',.66,.72]].forEach(([w,X,o])=>{const q=sm(a+o,a+o+.2,u)*(1-sm(b-.12,b+.02,u));tx(w,W*X,H*.4,120*K,{f:'SE',c:'#e8dcc8',a:q*(1-.55*sm(a+o+.55,a+o+.7,u))});const l=sm(a+o+.45,a+o+.65,u),z=w.length*66*K;if(l>0&&q>0){x.globalAlpha=q;x.fillStyle='#ff5a3c';x.fillRect(W*X-z,H*.395,z*2*l,9*K);x.globalAlpha=1}})}
  if(i==6){const n=Math.min(15,1+Math.floor(Math.max(0,u-.1)/.05));tx(String(n),W/2-40*K,H*.17,210*K,{f:'SE',c:'#ffdca6'});tx('個',W/2+(n>9?150:90)*K,H*.2,80*K,{f:'SE',c:'#ffdca6'})}
  if(i==7){const e=en(9)-cut[7],q=1-sm(e+.15,e+.5,u);['？','？','？'].forEach((c,j)=>tx(c,(GL[j].position.clone().project(cam).x*.5+.5)*W,H*.71,84*K,{f:'SE',c:'#ffcf8a',a:sm(.5+j*.3,.9+j*.3,u)*q}));
    const z=sm(e+.4,e+.95,u);tx('線文字B',W/2,H*.4,200*K,{f:'SE',c:'#fff1d6',a:z});tx('半世紀の謎を解いた、ひとりの建築家',W/2,H*.58,62*K,{c:'#ffc266',a:sm(e+.75,e+1.25,u)})}
  // 字幕
  const n=L.findIndex((l,j)=>t>=l[0]-.05&&t<Math.min(l[1]+.3,(L[j+1]?.[0]??99)-.05));if(n>=0){const r=L[n][2].split('/'),z=60*K;r.forEach((c,j)=>tx(c,W/2,H*.915-(r.length-1-j)*76*K,z,{st:11*K,sh:0}))}
  if(i<2||i==4||i==5)tx('再現イメージ',W*.975,H*.045,24*K,{f:'ZM',c:'rgba(255,255,255,.55)',al:'right'});
  const f=Math.max(1-sm(0,.5,t),sm(J.total-.45,J.total-.05,t));if(f>0){x.fillStyle=`rgba(0,0,0,${f})`;x.fillRect(0,0,W,H)}
}
window.shot=t=>{draw(t);return O.toDataURL('image/jpeg',.93).split(',')[1]};window.total=J.total;window.ok=1;
