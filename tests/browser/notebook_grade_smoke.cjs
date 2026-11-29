#!/usr/bin/env node
/* Playwright smoke for Notebook grader/daily monitor on the isolated grader dev stack only. */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const base=process.env.PORTAL_URL||'',u=new URL(base||'http://invalid');
const isolated=(['127.0.0.1','localhost'].includes(u.hostname)&&u.port==='18085')||(u.hostname==='172.34.20.3'&&u.port==='8000');
if(u.protocol!=='http:'||!isolated)
  throw new Error('REFUSED: restricted to the isolated grader dev stack at localhost:18085 or bridge IP 172.34.20.3:8000');
const screenshotDir=path.resolve(process.env.SCREENSHOT_DIR||'reports/v05/screenshots');fs.mkdirSync(screenshotDir,{recursive:true});
const secret=name=>fs.readFileSync(process.env[name],'utf8').trim();
async function login(page,user,passwordFile){await page.goto(base+'/');await page.locator('form[action="/login"] input[name="username"]').fill(user);await page.locator('form[action="/login"] input[name="password"]').fill(secret(passwordFile));await page.locator('form[action="/login"] button').click();await page.waitForLoadState('domcontentloaded');await page.waitForTimeout(200);if(await page.locator('form[action="/login"]').count())throw new Error(`login failed for isolated test account ${user}`);}
async function shot(page,file,full=true){await page.screenshot({path:path.join(screenshotDir,file),fullPage:full,animations:'disabled'});console.log('SCREENSHOT',file);}
(async()=>{const browser=await chromium.launch({headless:true});let bad=0;const errors=[];try{
 const s=await browser.newContext({viewport:{width:1440,height:1000}}),sp=await s.newPage();sp.on('pageerror',e=>errors.push(String(e)));sp.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
 await login(sp,process.env.STUDENT_USER,'STUDENT_PASSWORD_FILE');await sp.goto(base+'/student/notebooks/',{waitUntil:'networkidle'});
 if(!(await sp.getByText('03_代码填空',{exact:false}).count()))throw Error('registered Day01 Notebook not listed');
 if(await sp.locator('main > section.card').count()!==133)throw Error('expected all 132 manifest notebooks plus summary card');
 await shot(sp,'student-notebook-grading-desktop.png',false);
 await sp.goto(base+'/student/notebooks/day01-fill-code',{waitUntil:'networkidle'});
 if(!(await sp.getByText(/9\.0\/9\.0/).count()))throw Error('expected verified Day01 AST score not rendered');
 await shot(sp,'student-notebook-grade-detail-desktop.png');
 const t=await browser.newContext({viewport:{width:1440,height:1000}}),tp=await t.newPage();tp.on('pageerror',e=>errors.push(String(e)));
 await login(tp,process.env.TEACHER_USER,'TEACHER_PASSWORD_FILE');await tp.goto(base+'/teacher/daily-progress/',{waitUntil:'networkidle'});
 if(!(await tp.getByText('Day01临时验收',{exact:false}).count()))throw Error('student absent from teacher daily view');
 await shot(tp,'teacher-daily-progress-desktop.png');
 const link=tp.locator('a[href^="/teacher/daily-progress/"][href*="?day="]').first();await link.click();await tp.waitForLoadState('networkidle');
 if(!(await tp.getByText('day01-fill-code',{exact:false}).count()))throw Error('notebook status missing in student daily detail');
 await shot(tp,'teacher-daily-student-desktop.png');
 if(errors.length){bad++;console.error('browser errors',errors.slice(0,10));}
 await Promise.all([s.close(),t.close()]);
 }catch(e){bad++;console.error(e.stack||e);}finally{await browser.close();}
 console.log(`Notebook grading browser smoke ${bad?'FAIL':'PASS'}`);process.exitCode=bad?1:0;
})();
