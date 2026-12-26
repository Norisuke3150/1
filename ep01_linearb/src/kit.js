// 3Dの部品。粘土板・壺・人影・文字板
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export {T};
export const S={KO:'𐀒',NO:'𐀜',SO:'𐀰',SI:'𐀯',JO:'𐀍',JA:'𐀊',A:'𐀀',MI:'𐀖',NI:'𐀛',RU:'𐀬',KI:'𐀑',TO:'𐀵',TI:'𐀴',RI:'𐀪',PO:'𐀡',NA:'𐀙'};
export const ln=s=>s.split(' ').map(k=>S[k]??k).join('');
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
export function rng(s){return()=>{s=s*1664525+1013904223>>>0;return s/4294967296}}
export const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
function noise(w,h,seed,oct){ // 拡大した乱数を重ねた、なめらかなむら
  const c=cv(w,h),x=c.getContext('2d');x.fillStyle='#808080';x.fillRect(0,0,w,h);const r=rng(seed);
  for(const[n,a]of oct){const s=cv(n,Math.max(2,Math.round(n*h/w))),y=s.getContext('2d'),d=y.createImageData(s.width,s.height);for(let i=0;i<d.data.length;i+=4){const v=r()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}y.putImageData(d,0,0);x.globalAlpha=a;x.imageSmoothingQuality='high';x.filter=`blur(${Math.min(40,w/n*.45)}px)`;x.drawImage(s,0,0,w,h);x.filter='none'}
  x.globalAlpha=1;return c}
export function tablet(rows,{w=6,h=2.6,d=.7,seed=1,W=2048,size=.8}={}){
  const Hh=Math.round(W*h/w),g=cv(W,Hh),x=g.getContext('2d'),rh=Hh*.84/rows.length;
  x.strokeStyle=x.fillStyle='#fff';x.lineCap='round';x.lineWidth=W*.0022;const r=rng(seed+7);
  rows.forEach((s,i)=>{const y=Hh*.08+rh*(i+1);if(i<rows.length-1){x.beginPath();x.moveTo(W*.05,y);for(let k=1;k<=20;k++)x.lineTo(W*(.05+.9*k/20),y+(r()-.5)*5);x.stroke()}
    let px=W*.075,fs=size;const wd=f=>{x.font=`${rh*f}px LB`;let q=0;for(const c of s)q+=c==' '?rh*.38:c=='|'?rh*.14:x.measureText(c).width+rh*.07;return q};while(wd(fs)>W*.85)fs*=.96;x.textBaseline='alphabetic';
    for(const ch of s){if(ch==' '){px+=rh*.18;x.fillRect(px,y-rh*.38,W*.0028,rh*.16);px+=rh*.2;continue}if(ch=='|'){x.fillRect(px,y-rh*.7,W*.004,rh*.42);px+=rh*.14;continue}
      const m=x.measureText(ch).width;x.save();x.translate(px+m/2,y-rh*.24);x.rotate((r()-.5)*.09);x.fillText(ch,-m/2,0);x.restore();px+=m+rh*.07}});
  // 高さ → 法線
  const hc=cv(W,Hh),y=hc.getContext('2d');y.drawImage(noise(W,Hh,seed,[[6,.5],[24,.35],[110,.22],[500,.1]]),0,0);
  y.globalCompositeOperation='multiply';y.filter='blur(3px)';const inv=cv(W,Hh),z=inv.getContext('2d');z.fillStyle='#fff';z.fillRect(0,0,W,Hh);z.globalCompositeOperation='difference';z.drawImage(g,0,0);y.drawImage(inv,0,0);y.filter='none';y.globalCompositeOperation='source-over';
  const a=y.getImageData(0,0,W,Hh).data,nc=cv(W,Hh),q=nc.getContext('2d'),nd=q.createImageData(W,Hh),D=nd.data,at=(i,j)=>a[(cl(j,0,Hh-1)*W+cl(i,0,W-1))*4];
  for(let j=0;j<Hh;j++)for(let i=0;i<W;i++){const dx=(at(i-1,j)-at(i+1,j))/52,dy=(at(i,j+1)-at(i,j-1))/52,l=1/Math.hypot(dx,dy,1),o=(j*W+i)*4;D[o]=(dx*l*.5+.5)*255;D[o+1]=(dy*l*.5+.5)*255;D[o+2]=(l*.5+.5)*255;D[o+3]=255}q.putImageData(nd,0,0);
  const cc=cv(W,Hh),u=cc.getContext('2d');u.fillStyle='#a8754e';u.fillRect(0,0,W,Hh);u.globalCompositeOperation='overlay';u.drawImage(noise(W,Hh,seed+3,[[5,.6],[17,.4],[80,.3],[600,.16]]),0,0);u.globalCompositeOperation='multiply';u.globalAlpha=.62;u.drawImage(inv,0,0);u.globalAlpha=1;
  const tx=(c,s)=>{const t=new T.CanvasTexture(c);t.anisotropy=8;if(s)t.colorSpace=T.SRGBColorSpace;return t};
  const geo=new T.SphereGeometry(1,120,80),p=geo.attributes.position,uv=geo.attributes.uv,pw=(v,e)=>Math.sign(v)*Math.abs(v)**e;
  for(let i=0;i<p.count;i++){let X=p.getX(i),Y=p.getY(i),Z=p.getZ(i);const m=(Math.abs(X)**5+Math.abs(Y)**5+Math.abs(Z)**2.6)**(-1/4.4);X*=m;Y*=m;Z*=m;X=cl(X,-1,1);Y=cl(Y,-1,1);p.setXYZ(i,X*w/2*(1+.008*Math.sin(Y*4+seed)),Y*h/2*(1+.012*Math.sin(X*2.2+seed)),Z*d/2);uv.setXY(i,X/2+.5,Y/2+.5)}geo.computeVertexNormals();
  const M=new T.MeshStandardMaterial({map:tx(cc,1),normalMap:tx(nc),roughness:.88,emissive:0xff9a2e,emissiveMap:tx(g),emissiveIntensity:1.5});
  const U=M.userData.u={sweep:{value:-1},edge:{value:.12}};M.onBeforeCompile=s=>{s.uniforms.uSweep=U.sweep;s.fragmentShader='uniform float uSweep;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n float sw=vEmissiveMapUv.x*.8+(1.-vEmissiveMapUv.y)*.35;totalEmissiveRadiance*=(1.-smoothstep(uSweep-.12,uSweep,sw))*step(0.,uSweep);if(vNormal.z<-.99)totalEmissiveRadiance*=1.;')};
  const o=new T.Mesh(geo,M);o.castShadow=o.receiveShadow=true;o.sweep=v=>U.sweep.value=v;return o}
export function pot(){ // 三脚の壺
  const g=new T.Group(),m=new T.MeshStandardMaterial({color:0xb5743a,metalness:.85,roughness:.36,side:2}),P=[[0,0],[.35,.02],[.72,.18],[.95,.5],[.98,.8],[.84,1.08],[.7,1.2],[.72,1.28],[.84,1.36]].map(a=>new T.Vector2(...a));
  const add=(geo,f)=>{const o=new T.Mesh(geo,m);o.castShadow=o.receiveShadow=true;f?.(o);g.add(o);return o};add(new T.LatheGeometry(new T.SplineCurve(P).getPoints(40),64),o=>o.position.y=.75);
  for(let i=0;i<3;i++){const a=i*2.0944+.5;add(new T.CylinderGeometry(.1,.055,1.15,16),o=>{o.position.set(Math.cos(a)*.62,.55,Math.sin(a)*.62);o.rotation.set(Math.sin(a)*.16,0,-Math.cos(a)*-.16)})}
  for(const s of[-1,1])add(new T.TorusGeometry(.24,.05,14,40),o=>o.position.set(s*.74,2.28,0));return g}
export function person(h,{hat,cane,shorts,hand}={}){ // 人影
  const g=new T.Group(),mk=c=>new T.MeshStandardMaterial({color:c,roughness:.8}),dk=mk(0x39404f),sk=mk(0x8c6a50),hr=mk(0x1a1512),add=(geo,m,x,y,z=0,rz=0)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.rotation.z=rz;o.castShadow=true;g.add(o);return o},C=(r,l)=>new T.CapsuleGeometry(r,l,8,20);
  for(const s of[-1,1]){add(C(.085,.62),shorts?sk:dk,s*.12,.42);if(shorts)add(new T.CylinderGeometry(.12,.135,.36,20),dk,s*.12,.76);if(hand&&s==1){const a=new T.Group();a.position.set(.25,1.44,0);const q=new T.Mesh(C(.066,.5),dk);q.position.y=-.27;const u=new T.Mesh(new T.SphereGeometry(.066,16,12),sk);u.position.y=-.62;q.castShadow=u.castShadow=true;a.add(q,u);g.add(a);g.arm=a}else{add(C(.066,.5),dk,s*.285,1.18,0,s*.13);add(new T.SphereGeometry(.062,16,12),sk,s*.33,.84)}add(C(.075,.1),hr,s*.12,.07,.05).rotation.x=1.57}
  add(new T.LatheGeometry([[0,0],[.23,.02],[.245,.3],[.27,.62],[.2,.76],[.07,.82],[0,.82]].map(a=>new T.Vector2(...a)),32),dk,0,.8).scale.z=.7;add(new T.CylinderGeometry(.065,.075,.14,16),sk,0,1.66);
  add(new T.SphereGeometry(.17,32,24),sk,0,1.87).scale.y=1.15;const k=add(new T.SphereGeometry(.183,32,24,0,6.3,0,1.75),hr,0,1.9,-.02);k.rotation.x=-.35;
  if(hat){add(new T.CylinderGeometry(.32,.32,.025,32),dk,0,2.0);add(new T.CylinderGeometry(.18,.2,.2,32),dk,0,2.1)}if(cane)add(new T.CylinderGeometry(.018,.018,.95,10),hr,.42,.47,.1);
  g.scale.setScalar(h/2.07);return g}
export function board(draw,w,h,{W=1024,...o}={}){const c=cv(W,Math.round(W*h/w));draw(c.getContext('2d'),c.width,c.height);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,...o}));m.redraw=f=>{const x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);f(x,c.width,c.height);t.needsUpdate=true};return m}
export function glyph(ch,s=1,col='#ffb347'){return board((x,w)=>{x.font=`${w*.72}px LB`;x.textAlign='center';x.textBaseline='middle';x.shadowColor=col;x.shadowBlur=w*.07;x.fillStyle=col;x.fillText(ch,w/2,w*.54);x.shadowBlur=0;x.fillStyle='#fff4dc';x.fillText(ch,w/2,w*.54)},s,s,{W:512,depthWrite:false})}
export const env=r=>new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
