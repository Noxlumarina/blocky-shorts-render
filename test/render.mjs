import { chromium } from 'playwright';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
const root=process.cwd();
const server=http.createServer((req,res)=>{let p=decodeURIComponent(new URL(req.url,'http://localhost').pathname);if(p==='/')p='/test/street.html';const f=path.join(root,p);if(!f.startsWith(root)){res.writeHead(403).end();return;}fs.readFile(f,(e,b)=>{if(e){res.writeHead(404).end(String(e));return;}const ext=path.extname(f);res.setHeader('Content-Type',ext==='.js'? 'text/javascript':ext==='.html'?'text/html':'application/octet-stream');res.end(b);});});
await new Promise(resolve=>server.listen(4173,'127.0.0.1',resolve));
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader']});
const page=await browser.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1});
page.on('pageerror',e=>console.error('PAGEERROR',e));
await page.goto('http://127.0.0.1:4173/test/street.html');
await page.waitForFunction('window.ready===true',{timeout:30000});
fs.mkdirSync('test-output',{recursive:true});
for(let i=0;i<150;i++){const url=await page.evaluate(n=>window.renderFrame(n),i);fs.writeFileSync(`test-output/frame_${String(i).padStart(4,'0')}.png`,Buffer.from(url.split(',')[1],'base64'));}
await browser.close();server.close();console.log('Rendered 150 actual 3D frames');