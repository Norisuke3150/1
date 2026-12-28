// node brand/dark/shoot.mjs [1-1,2-1 …]　→ work/brand/dark/*.png（1920x1080）
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const {chromium}=createRequire('/')('playwright'),D=path.resolve(import.meta.dirname,'../..'),O=D+'/work/brand/dark';fs.mkdirSync(O,{recursive:true});
const srv=http.createServer((q,s)=>{const f=path.join(D,decodeURIComponent(q.url.split('?')[0]));try{s.setHeader('content-type',{'.js':'text/javascript','.html':'text/html','.json':'application/json'}[path.extname(f)]||'application/octet-stream');s.end(fs.readFileSync(f))}catch{s.statusCode=404;s.end()}});await new Promise(r=>srv.listen(0,r));
const ids=(process.argv[2]||Object.keys(JSON.parse(fs.readFileSync(import.meta.dirname+'/plan.json'))).join()).split(',');
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>!m.text().includes('GL Driver')&&console.log(m.text()));
await p.goto(`http://localhost:${srv.address().port}/brand/dark/page.html`);await p.waitForFunction('window.ok',null,{timeout:60000});
for(const id of ids)try{fs.writeFileSync(`${O}/${id}.png`,Buffer.from(await p.evaluate(i=>one(i),id),'base64'))}catch(e){console.log('ERR',id,e.message.split('\n')[0])}
await b.close();process.exit(0);
