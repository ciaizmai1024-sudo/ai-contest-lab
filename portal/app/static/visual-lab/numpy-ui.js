(function () {
  "use strict";
  const root = document.querySelector(".visual-experiment[data-experiment]"); if (!root) return;
  const id = root.dataset.experiment, controls = root.querySelector("[data-controls]"), result = root.querySelector("[data-result]"), code = root.querySelector("[data-code]"), memory = root.querySelector("[data-memory]"), tip = root.querySelector("[data-tip]");
  const api = window.AIContestNumpy;
  const configs = {
    "numpy-array-shape": { fields: [["rows","排数",2,1,10],["cols","每排人数",3,1,10]], run:v=>{const x=api.shape(v.rows,v.cols);return {result:{matrix:api.reshape(x.data,v.rows,v.cols),shape:x.shape,ndim:x.ndim,size:x.size},code:`a = np.arange(1, ${x.size+1}).reshape(${v.rows}, ${v.cols})\nprint(a.shape)  # (${v.rows}, ${v.cols})\nprint(a.ndim)   # 2\nprint(a.size)   # ${x.size}`};}},
    "numpy-slicing": { fields: [["start","start（含）",1,-9,9],["stop","stop（不含）",5,-9,9],["step","step",2,-9,9]], run:v=>{const values=[10,20,30,40,50,60,70,80], ix=api.sliceIndices(values.length,v.start,v.stop,v.step);return {result:{座位索引:ix,选中成绩:ix.map(i=>values[i])},code:`a = np.array(${JSON.stringify(values)})\nprint(a[${v.start}:${v.stop}:${v.step}])  # ${JSON.stringify(ix.map(i=>values[i]))}`};}},
    "numpy-axis": { fields: [["rows","学生人数",2,1,8],["cols","科目数",3,1,8],["axis","axis（0每列/1每行）",0,0,1],["operation","统计方式","sum","sum","max"]], run:v=>{const m=api.matrix(v.rows,v.cols),out=api.axis(m,v.axis,v.operation);return {result:{成绩矩阵:m, [`axis=${v.axis} ${v.operation}`]:out},code:`a = np.array(${JSON.stringify(m)})\nprint(a.${v.operation}(axis=${v.axis}))  # ${JSON.stringify(out)}`};}},
    "numpy-reshape": { fields: [["rows","目标行数",2,1,10],["cols","目标列数",3,1,10]], run:v=>{const values=[1,2,3,4,5,6],out=api.reshape(values,v.rows,v.cols);return {result:{原数据:values,新形状:out},code:`a = np.array(${JSON.stringify(values)})\nb = a.reshape(${v.rows}, ${v.cols})\nprint(b)`};}},
    "numpy-nan": { fields: [["values","数值（NaN表示缺失）","12,NaN,18,20","","" ]], run:v=>{const tokens=v.values.split(",").map(s=>s.trim());if(tokens.some(s=>s.toLowerCase()!=="nan"&&(s===""||!Number.isFinite(Number(s)))))throw Error("请填写数字或NaN");const a=tokens.map(s=>s.toLowerCase()==="nan"?NaN:Number(s));const x=api.missing(a);return {result:{原数据:a.map(x=>Number.isNaN(x)?"NaN":x),缺失数量:x.count,sum:x.sum??"NaN（结果被缺失值影响）",nansum:x.nansum,mean:x.mean??"NaN（结果被缺失值影响）",nanmean:x.nanmean},code:`a = np.array(${JSON.stringify(a.map(x=>Number.isNaN(x)?null:x))}, dtype=float)\nprint(np.sum(a))      # nan\nprint(np.nansum(a))   # ${x.nansum}\nprint(np.nanmean(a))  # ${x.nanmean}`};}},
    "numpy-boolean": { fields: [["values","成绩（逗号分隔）","58,72,90,65,88","",""],["threshold","及格线",60,0,100]], run:v=>{const a=v.values.split(",").map(Number);if(a.some(x=>!Number.isFinite(x)))throw Error("请用逗号分隔数字");const x=api.booleanFilter(a,v.threshold);return {result:{原成绩:a,及格条件:a.map(n=>n>=v.threshold),筛选结果:x.selected},code:`scores = np.array(${JSON.stringify(a)})\npassed = scores >= ${v.threshold}\nprint(passed)\nprint(scores[passed])  # ${JSON.stringify(x.selected)}`};}},
    "numpy-argsort": { fields: [["values","成绩（逗号分隔）","76,92,68,85","",""],["descending","排序方向","升序","升序","降序"]], run:v=>{const a=v.values.split(",").map(Number);if(a.some(x=>!Number.isFinite(x)))throw Error("请用逗号分隔数字");const x=api.argsort(a,v.descending==="降序");return {result:{原始成绩:a,排序索引:x.indices,排序成绩:x.sorted},code:`scores = np.array(${JSON.stringify(a)})\norder = np.argsort(scores)${v.descending==="降序"?"[::-1]":""}\nprint(order)\nprint(scores[order])  # ${JSON.stringify(x.sorted)}`};}},
    "numpy-csv": { fields: [["text","CSV文本", "姓名,数学,英语\n小林,88,92\n小周,缺考,76","",""],["delimiter","分隔符",",",",",";"],["skip","跳过首行标题","是","是","否"]], run:v=>{const x=api.parseCsv(v.text,v.delimiter,v.skip==="是");return {result:{解析数据:x},code:`rows = np.genfromtxt(text.splitlines(), delimiter=${JSON.stringify(v.delimiter)}, skip_header=${v.skip==="是"?1:0}, dtype=str)\nprint(rows)  # ${JSON.stringify(x)}`};}}
  };
  const config=configs[id]; if(!config)return;
  const inputMap={};
  function makeField(spec){const [name,label,initial,min,max]=spec,wrap=document.createElement("label");wrap.className="visual-field";wrap.append(document.createTextNode(label));let input;
    if(name==="text"){input=document.createElement("textarea");input.rows=5;input.value=initial;}
    else if(name==="operation"||name==="descending"||name==="skip"||name==="delimiter"){input=document.createElement("select");[min,max].forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;input.append(o);});input.value=initial;}
    else {input=document.createElement("input");input.type=(name==="values")?"text":"number";input.value=initial;if(input.type==="number"&&Number.isFinite(min))input.min=min;if(input.type==="number"&&Number.isFinite(max))input.max=max;if(input.type==="number"&&Number.isFinite(min)&&Number.isFinite(max))input.step="1";}
    input.name=name;inputMap[name]=input;wrap.append(input);controls.append(wrap);input.addEventListener("input",update);}
  config.fields.forEach(makeField);
  const restart=document.createElement("button");restart.type="button";restart.className="btn btn-ghost";restart.textContent="恢复示例";restart.addEventListener("click",()=>{config.fields.forEach(f=>inputMap[f[0]].value=f[2]);update();});controls.append(restart);
  function values(){const out={};for(const [key,input] of Object.entries(inputMap))out[key]=input.type==="number"?Number(input.value):input.value;return out;}
  function drawValue(parent,key,value){
    if(key){const title=document.createElement("h4");title.className="visual-label";title.textContent=key;parent.append(title);}
    if(Array.isArray(value)){
      if(value.length&&value.every(Array.isArray)){
        const table=document.createElement("table");table.className="visual-array";
        value.forEach(row=>{const tr=document.createElement("tr");row.forEach(cell=>{const td=document.createElement("td");td.textContent=String(cell);if(cell===true)td.className="visual-true";if(cell===false)td.className="visual-false";tr.append(td);});table.append(tr);});parent.append(table);
      } else {const row=document.createElement("div");row.className="visual-vector";value.forEach(cell=>{const box=document.createElement("span");box.className="visual-cell"+(cell===true?" visual-true":cell===false?" visual-false":"");box.textContent=String(cell);row.append(box);});parent.append(row);}
    } else if(value&&typeof value==="object") {Object.entries(value).forEach(([k,v])=>drawValue(parent,k,v));}
    else {const out=document.createElement("span");out.className="visual-value";out.textContent=value===null?"NaN（受缺失值影响）":String(value);parent.append(out);}
  }
  function update(){try{const x=config.run(values());result.replaceChildren();Object.entries(x.result).forEach(([k,v])=>drawValue(result,k,v));code.textContent=x.code;memory.textContent=root.querySelector("p").textContent;tip.textContent="注意确认维度、索引范围和数据类型；结果可在对应课程Notebook中用NumPy复算。";}
    catch(e){const p=document.createElement("p");p.className="err";p.textContent="参数还不合法："+e.message;result.replaceChildren(p);code.textContent="";}}
  update();
})();
