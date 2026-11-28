const browserTools=require('./browser.cjs');
const path=require('path');
const {pathToFileURL}=require('url');
(async()=>{
 const b=await browserTools.launch();
 const page=await b.newPage();await page.setViewport({width:1280,height:720});
 await page.goto(pathToFileURL(path.resolve('submission/pitch.html')).href,{waitUntil:'load'});
 await page.pdf({path:'submission/SamajhCheck_Pitch.pdf',printBackground:true,preferCSSPageSize:true});
 console.log('Rendered submission/SamajhCheck_Pitch.pdf');await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
