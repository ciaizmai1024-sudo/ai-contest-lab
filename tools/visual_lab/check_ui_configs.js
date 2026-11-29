#!/usr/bin/env node
/* Exercise all 40 front-end calculators with a tiny DOM shim. This catches default-render and
 * input-recompute errors. It is not a real browser layout/interaction or screenshot test. */
const fs=require('fs'),vm=require('vm'),path=require('path');
const base=path.join(__dirname,'../../portal/app');
const router=fs.readFileSync(path.join(base,'routers/visual_lab.py'),'utf8');
const numpyUI=fs.readFileSync(path.join(base,'static/visual-lab/numpy-ui.js'),'utf8');
const advancedUI=fs.readFileSync(path.join(base,'static/visual-lab/advanced-ui.js'),'utf8');
const numpy=require(path.join(base,'static/visual-lab/numpy-core.js'));
const advanced=require(path.join(base,'static/visual-lab/advanced-core.js'));
const ids=[...router.matchAll(/^\s*\("([a-z0-9-]+)",/gm)].map(m=>m[1]);
class Node {constructor(tag='node'){this.tag=tag;this.children=[];this.dataset={};this.value='';this.textContent='';this.className='';this.attrs={};this.type='';this.listeners={};this.name='';}
 append(x){this.children.push(x);} replaceChildren(...x){this.children=[...x];} addEventListener(k,fn){this.listeners[k]=fn;} setAttribute(k,v){this.attrs[k]=v;}}
function renderOne(id){
 const slots={},created=[],root=new Node();root.dataset.experiment=id;
 root.querySelector=s=>slots[s]||(slots[s]=new Node());
 const document={querySelector:s=>s.startsWith('.visual-experiment')?root:null,
   createElement:t=>{const n=new Node(t);created.push(n);return n;},createTextNode:t=>({textContent:t})};
 const context={document,window:{AIContestNumpy:numpy,AIContestAdvanced:advanced},globalThis:{},console};
 vm.runInNewContext(id.startsWith('numpy-')?numpyUI:advancedUI,context,{timeout:1000});
 const out=slots['[data-result]'];
 const snap=n=>JSON.stringify({text:n.textContent,cls:n.className,children:n.children.map(x=>x instanceof Node?snap(x):x.textContent)});
 const before=snap(out),input=created.find(n=>n.name&&n.listeners.input);
 if(!input||out.children.some(x=>x.className==='err')||!slots['[data-code]']?.textContent)throw Error('default render failed or no control: '+(out.children.find(x=>x.className==='err')?.textContent||'no input/code'));
 if(input.tag==='select'){const opts=input.children.filter(x=>x.tag==='option');if(opts.length>1)input.value=opts[opts.length-1].value;}
 else if(input.tag==='textarea'){
   if(id==='numpy-csv')input.value+='\n新增,1';
   else {try{const v=JSON.parse(input.value);if(Array.isArray(v)&&v.length&&Array.isArray(v[0]))v.push(v[0]);else v.push('changed');input.value=JSON.stringify(v);}catch{input.value+=' ';}}
 } else if(input.type==='number')input.value=String(id==='cv-threshold'?170:id==='cv-sobel-components'?1000:Number(input.value)+1);
 else input.value+=' ,1';
 input.listeners.input();
 if(before===snap(out))throw Error('control change did not recompute output');
 if(!out.children.some(x=>x.className==='err')&&!slots['[data-code]']?.textContent)throw Error('code sample missing after valid interaction');
}
let failed=0;
for(const id of ids){try{renderOne(id);console.log('PASS',id);}catch(e){failed++;console.error('FAIL',id,e.message);}}
console.log(`${failed?'FAIL':'PASS'} interactive calculator shim: ${ids.length-failed}/${ids.length}`);
process.exitCode=failed?1:0;
