// ギュラリン：もちっとした体＋ブラックホールの光の輪＋急上昇カーブのツノ
import {T,cv,rnd} from './kit.js';
const Hh=1.02,RR=.78,prof=y=>{const v=(y/Hh-.36)/(y/Hh<.36?.36:.64);return RR*Math.pow(Math.max(0,1-Math.pow(Math.abs(v),y/Hh<.36?3.2:2.15)),1/(y/Hh<.36?3.2:2.15))};
const pts=[];for(let i=0;i<=60;i++){const y=Hh*(1-Math.cos(Math.PI*i/60))/2;pts.push(new T.Vector2(Math.max(.0001,prof(y)),y))}
const body=new T.LatheGeometry(pts,72);
{const p=body.attributes.position,c=[];const a=new T.Color(),lo=new T.Color(0xe8126e),hi=new T.Color(0x6b2cf5);for(let i=0;i<p.count;i++){a.copy(lo).lerp(hi,Math.pow(p.getY(i)/Hh,.8));c.push(a.r,a.g,a.b)}body.setAttribute('color',new T.Float32BufferAttribute(c,3))}
// 体に沿う顔の面
const patch=(()=>{const g=new T.PlaneGeometry(1,1,36,24),p=g.attributes.position;for(let i=0;i<p.count;i++){const a=p.getX(i)*1.75,y=.47+p.getY(i)*.62,r=prof(y)+.008;p.setXYZ(i,Math.sin(a)*r,y,Math.cos(a)*r)}g.computeVertexNormals();return g})();
const EY={open:[0,0,1,1],blink:[0,0,.1,1],left:[-22,0,1,1],right:[22,0,1,1],up:[0,-18,1,1],down:[0,18,.9,3],sharp:[0,0,.72,2],sly:[22,4,.55,2],wide:[0,0,1.18,3]};
export const mouth={v:0};
const face=(k,tk)=>{let[dx,dy,sy,m]=EY[k];if(tk)m=4;const d=e=>(g,w,h)=>{if(e){g.fillStyle='#000';g.fillRect(0,0,w,h)}for(const s of[-1,1]){g.save();g.translate(w/2+s*118,h*.42);g.scale(1,sy);if(!e){g.fillStyle='#1a0b2e';g.beginPath();g.ellipse(0,0,64,76,0,0,7);g.fill()}
 if(sy>.2){g.strokeStyle='#ffb52e';g.lineWidth=11;g.beginPath();g.ellipse(dx*.5,dy*.5,43,52,0,0,7);g.stroke();g.fillStyle='#fff';g.beginPath();g.arc(dx-15,dy-22,17,0,7);g.fill()}g.restore()}
 if(!e){g.strokeStyle=g.fillStyle='#2a0828';g.lineWidth=15;g.lineCap='round';g.beginPath();const y=h*.68;if(m==1)g.arc(w/2,y-16,38,.35,Math.PI-.35);else if(m==2){g.moveTo(w/2-24,y+8);g.lineTo(w/2+24,y)}else g.ellipse(w/2,y+8,24,28,0,0,7);if(m==4){g.beginPath();g.moveTo(w/2-40,y-6);g.quadraticCurveTo(w/2,y-14,w/2+40,y-6);g.quadraticCurveTo(w/2+34,y+46,w/2,y+46);g.quadraticCurveTo(w/2-34,y+46,w/2-40,y-6);g.fill();g.fillStyle='#ff7d9c';g.beginPath();g.ellipse(w/2,y+32,19,10,0,0,7);g.fill()}else m==3?g.fill():g.stroke()}};
 return new T.MeshPhysicalMaterial({map:cv(640,440,d(0)),emissiveMap:cv(640,440,d(1)),emissive:0xffffff,emissiveIntensity:1.3,transparent:true,roughness:.2,clearcoat:1})};
export function gyurarin(sc=1.22){const o=new T.Group(),b=new T.Group(),q=new T.Group();o.add(b);b.add(q);q.scale.setScalar(sc);const F={};for(const k in EY){F[k]=face(k);F[k+'T']=face(k,1)}
 const m=new T.MeshPhysicalMaterial({vertexColors:true,roughness:.2,clearcoat:1,clearcoatRoughness:.12,emissive:0x7a1fff,emissiveIntensity:.16});const B=new T.Mesh(body,m);B.castShadow=B.receiveShadow=true;const f=new T.Mesh(patch,F.open);q.add(B,f);
 // ツノ＝急上昇カーブ
 const cu=[];for(let i=0;i<=30;i++){const x=i/30;cu.push([-.3+.62*x,.8+.15*x+.62*Math.pow(x,4.2)])}
 const hg=new T.TubeGeometry(new T.CatmullRomCurve3(cu.map(([x,y])=>new T.Vector3(x,y,0))),48,.085,14);{const p=hg.attributes.position,C2=new T.CatmullRomCurve3(cu.map(([x,y])=>new T.Vector3(x,y,0)));for(let i=0;i<=48;i++){const c=C2.getPointAt(i/48),s=1.15-.75*i/48;for(let j=0;j<=14;j++){const n=i*15+j;p.setXYZ(n,c.x+(p.getX(n)-c.x)*s,c.y+(p.getY(n)-c.y)*s,p.getZ(n)*s)}}hg.computeVertexNormals()}
 const H=new T.Mesh(hg,new T.MeshPhysicalMaterial({color:0x6b2cf5,roughness:.2,clearcoat:1,emissive:0x7a1fff,emissiveIntensity:.2}));H.castShadow=true;const lm=new T.MeshStandardMaterial({color:0xffb52e,emissive:0xffa31a,emissiveIntensity:1});const st=new T.Mesh(new T.OctahedronGeometry(.12),lm);st.position.set(.32,1.62,0);q.add(H,st);
 // 光の輪
 const R=new T.Group();R.position.y=.42;R.rotation.set(.2,0,-.2);const rm=new T.MeshBasicMaterial({color:0xffa31a});const t1=new T.Mesh(new T.TorusGeometry(1.06,.032,10,120),rm),t2=new T.Mesh(new T.TorusGeometry(1.19,.012,8,120),new T.MeshBasicMaterial({color:0xffe2a0}));t1.rotation.x=t2.rotation.x=Math.PI/2;R.add(t1,t2);const sp=[];for(let i=0;i<9;i++){const s=new T.Mesh(new T.SphereGeometry(.022+.03*rnd(i),10,8),rm);R.add(s);sp.push(s)}q.add(R);
 const nil=()=>new T.Object3D();Object.assign(o.userData,{b,m,h:[nil(),nil()],lm,set(k){f.material=F[k+(mouth.v>.42?'T':'')]},glow(x){lm.emissiveIntensity=1+x*4}});
 o.userData.idle=(t,i=0,k='open')=>{b.position.y=.04;const w=Math.sin(t*3.4+i)*.03;q.scale.set(sc*(1-w),sc*(1+w),sc*(1-w));H.rotation.z=Math.sin(t*3.4+i-.6)*.03;st.rotation.y=t*2.2;sp.forEach((s,j)=>{const a=t*(1.5+rnd(j+9))+j*.7,r=1.06+.13*rnd(j+3);s.position.set(Math.cos(a)*r,0,Math.sin(a)*r)});o.userData.set((t*.31+rnd(i)*3)%1.3<.035?'blink':k)};return o}
