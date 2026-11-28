/* Optional development dependency; not required to run the application. */
const fs=require('fs');
const puppeteer=require(process.env.PUPPETEER_MODULE||'puppeteer');
const candidates=process.platform==='win32'?['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Google/Chrome/Application/chrome.exe']:[];
const executablePath=process.env.BROWSER_EXECUTABLE||candidates.find(p=>fs.existsSync(p));
module.exports={launch:()=>puppeteer.launch({headless:true,...(executablePath?{executablePath}:{}),args:['--no-sandbox','--disable-gpu','--no-first-run']})};
