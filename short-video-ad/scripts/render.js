// node render.js page.html outDir still|video width scale t1,t2,... (still) | from to fps (video)
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
function load(){const tries=['playwright','playwright-core','puppeteer','puppeteer-core'];let g='';try{g=execSync('npm root -g',{stdio:['ignore','pipe','ignore']}).toString().trim()}catch(e){}
 for(const n of tries)for(const p of [n,path.join(process.cwd(),'node_modules',n),g&&path.join(g,n)].filter(Boolean))try{const m=require(p);return[n,m.chromium||m]}catch(e){}
 console.error('NO_BROWSER_LIB');process.exit(3)}
(async()=>{const[,,page,out,mode,scale,...a]=process.argv,[name,lib]=load();
 const exe=[process.env.CHROME_PATH,'/opt/pw-browsers/chromium','/usr/bin/chromium','/usr/bin/chromium-browser','/usr/bin/google-chrome','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe'].find(p=>p&&fs.existsSync(p)&&fs.statSync(p).isFile()),opt={args:['--no-sandbox','--allow-file-access-from-files']};
 let b;try{b=await lib.launch(opt)}catch(e){if(!exe){console.error('NO_BROWSER '+e.message.split('\n')[0]);process.exit(3)}b=await lib.launch({...opt,executablePath:exe})}
 const pup=name.startsWith('pup'),p=pup?await b.newPage():await b.newPage({viewport:{width:720,height:1280},deviceScaleFactor:+scale});if(pup)await p.setViewport({width:720,height:1280,deviceScaleFactor:+scale});
 p.on('pageerror',e=>{console.log('PROBLEM page error: '+e.message)});
 await p.goto(require('url').pathToFileURL(path.resolve(page)).href,{waitUntil:'load'});await p.evaluate(async()=>{await Promise.all([...document.fonts].map(f=>f.load().catch(()=>0)));await document.fonts.ready});
 const prob=await p.evaluate(()=>init());if(mode=='still')prob.forEach(x=>console.log('PROBLEM '+x));
 const shot=(t,f)=>p.evaluate(t=>render(t),t).then(()=>p.screenshot({path:path.join(out,f),type:'jpeg',quality:94}));
 if(mode=='still'){const ts=a[0].split(',');for(let i=0;i<ts.length;i++)await shot(+ts[i],`s${i}.jpg`)}
 else for(let i=+a[0];i<+a[1];i++)await shot(i/+a[2],String(i).padStart(5,'0')+'.jpg');
 await b.close()})().catch(e=>{console.error(e);process.exit(1)});
