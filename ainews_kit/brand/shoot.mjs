// サムネ・アイコン・バナー: node brand/shoot.mjs ep02 thumb2 高さ [出力.png]
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const {chromium}=createRequire('/')('playwright'),D=path.resolve(import.meta.dirname,'..'),[ep,ids,h]=process.argv.slice(2);
const srv=http.createServer((q,s)=>{const f=path.join(D,decodeURIComponent(q.url.split('?')[0]));try{s.setHeader('content-type',{'.js':'text/javascript','.html':'text/html'}[path.extname(f)]||'application/octet-stream');s.end(fs.readFileSync(f))}catch{s.statusCode=404;s.end()}});await new Promise(r=>srv.listen(0,r));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${srv.address().port}/page.html?h=${h}&ep=${ep}`);await p.waitForFunction('window.ok',null,{timeout:90000});
for(const id of ids.split(','))try{fs.writeFileSync(`${D}/work/brand/${ep}_${id}.png`,Buffer.from(await p.evaluate(i=>one(i),id),'base64'))}catch(e){console.log('ERR',id,e.message.split('\n')[0])}
await b.close();process.exit(0);
