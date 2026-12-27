// 3Dの部品と画面合成。座標は1920x1080基準。
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export {T};
export const H=+(new URLSearchParams(location.search).get('h')||1080),W=Math.round(H*16/9/2)*2,K=H/1080;
export const C={amber:0xff8c0a,ice:0xb9d3e6,red:0xf0220f,paper:0xf4efe3,ink:'#12141d',am:'#ffb43a',rd:'#ff5138',pa:'#f7f2e6'};
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
export const io=x=>{x=cl(x);return x*x*(3-2*x)},out=x=>1-Math.pow(1-cl(x),3),pr=(t,a,d=.5)=>cl((t-a)/d);
export const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.14;
export const S=new T.Scene();S.background=new T.Color(0x1b2347);S.fog=new T.Fog(0x1b2347,16,42);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.55;
export const cam=new T.PerspectiveCamera(34,16/9,.1,120);
export const key=new T.SpotLight(0xfff0dc,900,60,.62,.7,2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0004;key.shadow.radius=5;key.position.set(6,13,8);S.add(key,key.target);
export const rim=new T.DirectionalLight(0x6f8cff,1.5);rim.position.set(-8,6,-9);S.add(rim);S.add(new T.HemisphereLight(0x7f93c8,0x2a2f4a,1.1));
export const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const x=new T.CanvasTexture(c);x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;return x};
const ft=cv(1024,1024,(g,w,h)=>{g.fillStyle='#323c6c';g.fillRect(0,0,w,h);g.fillStyle='#5a68a0';for(let x=32;x<w;x+=64)for(let y=32;y<h;y+=64){g.beginPath();g.arc(x,y,2.6,0,7);g.fill()}});ft.wrapS=ft.wrapT=T.RepeatWrapping;ft.repeat.set(12,12);
export const floor=new T.Mesh(new T.PlaneGeometry(120,120),new T.MeshStandardMaterial({map:ft,roughness:.55,metalness:.15}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;S.add(floor);
const sh=m=>{m.castShadow=true;m.receiveShadow=true;return m};
export const rr=(g,x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
// ---- AI：ランプのような球。顔は表情ごとの絵を共有する
const face=(eye,col)=>{const d=(em)=>(g,w,h)=>{if(!em){g.fillStyle='#0b0d14';rr(g,14,14,w-28,h-28,120);g.fill()}else{g.fillStyle='#000';g.fillRect(0,0,w,h)}g.fillStyle=col;const[lx,ly,eh,tilt]=eye;for(const s of[-1,1]){g.save();g.translate(w/2+s*92+lx,h/2+ly);g.rotate(s*tilt);rr(g,-29,-eh/2,58,eh,29);g.fill();g.restore()}};
 return new T.MeshPhysicalMaterial({map:cv(512,320,d(0)),emissiveMap:cv(512,320,d(1)),emissive:0xffffff,emissiveIntensity:1.5,transparent:true,roughness:.18,clearcoat:1})};
const E={open:[0,0,118,0],blink:[0,6,12,0],left:[-46,0,112,0],right:[46,0,112,0],up:[0,-26,112,0],down:[0,30,100,0],sharp:[0,4,70,-.32],sly:[46,4,60,-.2],wide:[0,0,146,0]};
const faces={};const getFace=(k,c)=>faces[k+c]??=face(E[k],c);
const bg=new T.SphereGeometry(.6,56,40),vg=new T.SphereGeometry(.609,40,28,Math.PI/2-.82,1.64,Math.PI/2-.52,1.02),hg=new T.SphereGeometry(.14,24,18);
export function orb(col=C.ice,eye='#dff3ff'){const o=new T.Group(),b=new T.Group();o.add(b);
 const m=new T.MeshPhysicalMaterial({color:col,roughness:.34,clearcoat:.8,clearcoatRoughness:.25});const body=sh(new T.Mesh(bg,m));body.scale.y=.95;const f=new T.Mesh(vg,getFace('open',eye));f.scale.y=.95;
 const st=sh(new T.Mesh(new T.CylinderGeometry(.018,.026,.26,10),new T.MeshStandardMaterial({color:0x2a2f40})));st.position.y=.68;const lm=new T.MeshStandardMaterial({color:col,emissive:col,emissiveIntensity:.6});const lp=new T.Mesh(new T.SphereGeometry(.07,18,14),lm);lp.position.y=.84;
 const h=[-1,1].map(s=>{const q=sh(new T.Mesh(hg,m));q.position.set(s*.72,-.12,.22);b.add(q);return q});b.add(body,f,st,lp);
 Object.assign(o.userData,{b,m,h,lm,eye,set(k){f.material=getFace(k,eye)},glow(x){lm.emissiveIntensity=.5+x*5}});
 o.userData.idle=(t,i=0,k='open')=>{b.position.y=.86+Math.sin(t*2.1+i*1.7)*.05;const bl=(t*.31+rnd(i)*3)%1.3;o.userData.set(bl<.035?'blink':k)};return o}
// ---- 人間：マウスの矢印
const as=new T.Shape();[[0,0],[0,-1.62],[.39,-1.27],[.65,-1.87],[.92,-1.75],[.66,-1.16],[1.16,-1.12]].forEach((p,i)=>i?as.lineTo(...p):as.moveTo(...p));as.closePath();
export function cursor(){const o=new T.Group(),b=new T.Group();const g=new T.ExtrudeGeometry(as,{depth:.16,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:4});const w=sh(new T.Mesh(g,new T.MeshPhysicalMaterial({color:0xffffff,roughness:.3,clearcoat:.6,emissive:0xffffff,emissiveIntensity:.12})));const g2=new T.ExtrudeGeometry(as,{depth:.1,bevelEnabled:true,bevelSize:.13,bevelThickness:.05,bevelSegments:3});const k=new T.Mesh(g2,new T.MeshStandardMaterial({color:0x11131b,roughness:.6}));k.position.z=-.09;b.add(w,k);o.add(b);o.userData.b=b;return o}
// ---- 書類・札・吹き出し
export function doc(tex,w=2.5,h=3.3){const o=new T.Group();o.add(sh(new T.Mesh(new RoundedBoxGeometry(w,h,.1,5,.05),new T.MeshStandardMaterial({color:0xe4dcc8,roughness:.8}))));const f=new T.Mesh(new T.PlaneGeometry(w-.06,h-.06),new T.MeshStandardMaterial({map:tex,roughness:.85,color:0xe6e6e6}));f.position.z=.053;f.receiveShadow=true;o.add(f);o.userData.f=f;return o}
export function tag(txt='保留'){const o=new T.Group(),m=new T.MeshPhysicalMaterial({color:C.red,roughness:.4,clearcoat:.5});const b=sh(new T.Mesh(new RoundedBoxGeometry(1.5,.78,.12,5,.06),m));b.position.y=-.62;const f=new T.Mesh(new T.PlaneGeometry(1.42,.7),new T.MeshBasicMaterial({transparent:true,map:cv(568,280,(g,w,h)=>{g.fillStyle='#fff';g.font='190px ZB';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,w/2,h/2+6)})}));f.position.set(0,-.62,.065);const s=new T.Mesh(new T.TorusGeometry(.2,.022,10,30),new T.MeshStandardMaterial({color:0xf4efe3}));s.position.y=-.12;o.add(b,f,s);return o}
const mg=new RoundedBoxGeometry(.4,.28,.1,4,.045);
export const msgMat=c=>new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:1.3});const MA=msgMat(C.amber),MI=msgMat(0x8fd0ff);
export function msg(a){const o=new T.Group(),m=a?MA:MI;const b=new T.Mesh(mg,m),q=new T.Mesh(new T.ConeGeometry(.06,.14,3),m);q.position.set(-.09,-.18,0);q.rotation.z=Math.PI;const d=new T.MeshBasicMaterial({color:0x1a1d28});[-1,0,1].forEach(i=>{const p=new T.Mesh(new T.CircleGeometry(.026,12),d);p.position.set(i*.09,0,.052);o.add(p)});o.add(b,q);o.visible=false;return o}
export const arc=(a,b,h=1.4)=>new T.QuadraticBezierCurve3(a.clone(),a.clone().lerp(b,.5).add(new T.Vector3(0,h,0)),b.clone());
export function trail(c,col=C.amber,r=.014){const g=new T.TubeGeometry(c,36,r,6);const m=new T.Mesh(g,new T.MeshBasicMaterial({color:col,transparent:true,opacity:.6}));m.userData.n=g.index.count;m.userData.set=k=>m.geometry.setDrawRange(0,Math.floor(cl(k)*36)*36);m.userData.set(0);return m}
export const look=(p,q,fov=34)=>{cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(...p);cam.lookAt(...q)};
export const proj=(x,y,z)=>{const v=new T.Vector3(x,y,z).project(cam);return[(v.x+1)*960,(1-v.y)*540]};
// ---- 合成（光のにじみ・周辺減光・文字）
export const O=document.createElement('canvas');O.width=W;O.height=H;document.body.append(O);export const g=O.getContext('2d',{willReadFrequently:false});
const sm=document.createElement('canvas');sm.width=W>>2;sm.height=H>>2;const sg=sm.getContext('2d');
const vg2=(()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d'),a=q.createRadialGradient(W/2,H*.46,H*.42,W/2,H*.5,H*1.12);a.addColorStop(0,'rgba(6,7,12,0)');a.addColorStop(1,'rgba(8,10,24,.55)');q.fillStyle=a;q.fillRect(0,0,W,H);const b=q.createLinearGradient(0,H*.72,0,H);b.addColorStop(0,'rgba(6,7,12,0)');b.addColorStop(1,'rgba(8,10,24,.6)');q.fillStyle=b;q.fillRect(0,0,W,H);return c})();
export function comp(nv){R.render(S,cam);g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.globalAlpha=1;g.drawImage(R.domElement,0,0);
 sg.filter=`blur(${7*K}px) brightness(.9) contrast(1.7)`;sg.drawImage(O,0,0,sm.width,sm.height);g.globalCompositeOperation='screen';g.globalAlpha=.34;g.drawImage(sm,0,0,W,H);g.globalCompositeOperation='source-over';g.globalAlpha=1;if(!nv)g.drawImage(vg2,0,0);g.setTransform(K,0,0,K,0,0)}
export function txt(s,x,y,z,{c='#fff',f='ZB',al='center',st='rgba(9,10,16,.92)',sw=.2,a=1,ls=0}={}){if(a<=0)return;g.save();g.globalAlpha*=a;g.font=`${z}px ${f}`;g.textAlign=al;g.textBaseline='middle';g.letterSpacing=ls+'px';g.lineJoin='round';if(sw){g.strokeStyle=st;g.lineWidth=z*sw;g.strokeText(s,x,y)}g.fillStyle=c;g.fillText(s,x,y);g.restore()}
export function pill(s,x,y,z,{bg='#f7f2e6',c='#12141d',a=1,al='center',k=1}={}){if(a<=0||k<=0)return;g.save();g.globalAlpha*=a;g.font=`${z}px ZB`;const w=g.measureText(s).width+z*1.1,h=z*1.7;g.translate(x+(al=='left'?w/2:0),y);g.scale(k,k);g.fillStyle=bg;rr(g,-w/2,-h/2,w,h,z*.28);g.fill();g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.fillText(s,0,z*.05);g.restore()}
export function sub(L,t){for(const[a,b,ls]of L)if(t>=a-.04&&t<b+.18){const n=ls.length;ls.forEach((s,i)=>txt(s,960,1000-(n-1-i)*68,54,{sw:.24}));return}}
