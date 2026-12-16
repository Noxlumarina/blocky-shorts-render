import { chromium } from 'playwright';
import fs from 'node:fs';
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader']});
const page=await browser.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1});
page.on('pageerror',e=>console.error('PAGEERROR',e));
await page.goto('file://'+process.cwd()+'/test/street.html');
await page.waitForFunction('window.ready===true',{timeout:30000});
fs.mkdirSync('test-output',{recursive:true});
for(let i=0;i<150;i++){const url=await page.evaluate(n=>window.renderFrame(n),i);fs.writeFileSync(`test-output/frame_${String(i).padStart(4,'0')}.png`,Buffer.from(url.split(',')[1],'base64'));}
await browser.close();console.log('Rendered 150 actual 3D frames');