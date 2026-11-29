#!/usr/bin/env node
/* Real Chromium smoke/screenshot run against an explicitly isolated localhost dev Portal.
 * Never points at production by default. Credentials are supplied by mode-0600 temp files. */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const base=process.env.PORTAL_URL||'';
const host=new URL(base||'http://invalid').hostname,port=new URL(base||'http://invalid').port;
if(new URL(base||'http://invalid').protocol!=='http:'||!['127.0.0.1','localhost'].includes(host)||!['18080','18085'].includes(port))
  throw new Error('REFUSED: browser test is restricted to isolated localhost dev Portal ports 18080/18085');
const out=path.resolve(process.env.SCREENSHOT_DIR||'reports/v05/screenshots');fs.mkdirSync(out,{recursive:true});
function secret(env){const p=process.env[env];if(!p)throw new Error(`missing ${env}`);return fs.readFileSync(p,'utf8').trim();}
async function login(page,user,password){
 await page.goto(base+'/',{waitUntil:'domcontentloaded'});
 await page.locator('form[action="/login"] input[name="username"]').fill(user);
 await page.locator('form[action="/login"] input[name="password"]').fill(password);
 await Promise.all([page.waitForLoadState('domcontentloaded').catch(()=>{}),page.locator('form[action="/login"] button').click()]);
 await page.waitForTimeout(250);
 if((await page.locator('form[action="/login"]').count())>0)throw new Error(`login failed for test account ${user}`);
}
async function shot(page,name){await page.screenshot({path:path.join(out,name),fullPage:true,animations:'disabled'});console.log('SCREENSHOT',name);}
(async()=>{
 const browser=await chromium.launch({headless:true});let failed=0;const errors=[];
 try{
  const student=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
  const p=await student.newPage();p.on('pageerror',e=>errors.push(String(e)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  await login(p,process.env.STUDENT_USER,secret('STUDENT_PASSWORD_FILE'));
  await p.goto(base+'/student/',{waitUntil:'networkidle'});await shot(p,'student-home-desktop.png');
  await p.goto(base+'/materials/',{waitUntil:'networkidle'});await shot(p,'materials-desktop.png');
  await p.goto(base+'/materials/reader/quickstart-60?page=6',{waitUntil:'networkidle'});
  if(!(await p.locator('iframe[title*="速训手册"]').count()))throw new Error('native PDF iframe missing');
  await shot(p,'material-reader-desktop.png');
  await p.goto(base+'/visual-lab/',{waitUntil:'networkidle'});if(await p.locator('main .course-grid a').count()!==40)throw new Error('expected exactly 40 lab cards');await shot(p,'visual-lab-40-desktop.png');
  await p.goto(base+'/visual-lab/torch-conv',{waitUntil:'networkidle'});
  const result=p.locator('[data-result]');const before=await result.innerText();await p.locator('input[name="stride"]').fill('2');
  await p.waitForTimeout(80);const after=await result.innerText();if(before===after)throw new Error('Conv2d control did not recompute result');
  await shot(p,'visual-lab-conv-desktop.png');
  await p.goto(base+'/student/mastery/',{waitUntil:'networkidle'});await shot(p,'student-mastery-desktop.png');
  const mobile=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:1});const mp=await mobile.newPage();mp.on('pageerror',e=>errors.push(String(e)));
  await login(mp,process.env.STUDENT_USER,secret('STUDENT_PASSWORD_FILE'));
  await mp.goto(base+'/materials/',{waitUntil:'networkidle'});await shot(mp,'materials-mobile-390.png');
  await mp.goto(base+'/visual-lab/torch-conv',{waitUntil:'networkidle'});await shot(mp,'visual-lab-conv-mobile-390.png');
  const widths=await mp.evaluate(()=>({inner:innerWidth,scroll:document.documentElement.scrollWidth}));
  if(widths.scroll>widths.inner+2)throw new Error(`mobile horizontal overflow ${JSON.stringify(widths)}`);
  const teacher=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});const tp=await teacher.newPage();tp.on('pageerror',e=>errors.push(String(e)));
  await login(tp,process.env.TEACHER_USER,secret('TEACHER_PASSWORD_FILE'));
  await tp.goto(base+'/teacher/mastery/',{waitUntil:'networkidle'});await shot(tp,'teacher-mastery-desktop.png');
  if(errors.length){failed++;console.error('browser console/page errors:',errors.slice(0,20));}
  await Promise.all([student.close(),mobile.close(),teacher.close()]);
 }catch(e){failed++;console.error(e.stack||e);}finally{await browser.close();}
 console.log(`browser smoke ${failed?'FAIL':'PASS'}`);process.exitCode=failed?1:0;
})();
