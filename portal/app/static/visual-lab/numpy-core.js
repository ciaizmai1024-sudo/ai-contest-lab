/* Browser-local reference calculations for the first eight NumPy lessons.
 * Keep this file dependency-free so its pure functions run in browser and Node tests. */
(function (root) {
  "use strict";
  const range = n => Array.from({ length: n }, (_, i) => i);
  function shape(rows, cols) {
    if (!Number.isInteger(rows) || !Number.isInteger(cols) || rows < 1 || cols < 1 || rows * cols > 100)
      throw new Error("行列数需为1到100个格子");
    return { data: range(rows * cols).map(x => x + 1), shape: [rows, cols], ndim: 2, size: rows * cols };
  }
  function sliceIndices(length, start, stop, step) {
    if (!Number.isInteger(step) || step === 0) throw new Error("step不能为0");
    const norm = (x, fallback) => {
      if (x === null || x === undefined) return fallback;
      x = Number(x); if (!Number.isInteger(x)) throw new Error("start/stop必须是整数");
      if (x < 0) x += length;
      return step > 0 ? Math.max(0, Math.min(length, x)) : Math.max(-1, Math.min(length - 1, x));
    };
    let a = norm(start, step > 0 ? 0 : length - 1), b = norm(stop, step > 0 ? length : -1), out = [];
    if (step > 0) for (let i = a; i < b; i += step) out.push(i);
    else for (let i = a; i > b; i += step) out.push(i);
    return out;
  }
  function matrix(rows, cols) {
    if (!Number.isInteger(rows) || !Number.isInteger(cols) || rows < 1 || cols < 1 || rows * cols > 100)
      throw new Error("矩阵最多100个数字");
    return Array.from({ length: rows }, (_, r) => Array.from({ length: cols }, (_, c) => r * cols + c + 1));
  }
  function axis(matrixData, axis, operation) {
    if (!Array.isArray(matrixData) || !matrixData.length || !matrixData[0].length || ![0, 1].includes(axis))
      throw new Error("需要非空二维矩阵，axis为0或1");
    if (matrixData.some(r => r.length !== matrixData[0].length)) throw new Error("每行列数必须相同");
    const lines = axis === 0 ? matrixData[0].map((_, c) => matrixData.map(r => r[c])) : matrixData;
    return lines.map(line => operation === "mean" ? line.reduce((a,b)=>a+b,0)/line.length :
      operation === "max" ? Math.max(...line) : line.reduce((a,b)=>a+b,0));
  }
  function reshape(values, rows, cols) {
    if (values.length !== rows * cols) throw new Error(`元素有${values.length}个，目标形状需要${rows * cols}个，数量必须相同`);
    return Array.from({ length: rows }, (_, r) => values.slice(r * cols, (r + 1) * cols));
  }
  function missing(values) {
    const valid = values.filter(x => x !== null && !Number.isNaN(x));
    return { count: values.length - valid.length,
      sum: values.some(x => x === null || Number.isNaN(x)) ? null : values.reduce((a,b)=>a+b,0),
      nansum: valid.reduce((a,b)=>a+b,0),
      mean: values.some(x => x === null || Number.isNaN(x)) ? null : values.reduce((a,b)=>a+b,0)/values.length,
      nanmean: valid.length ? valid.reduce((a,b)=>a+b,0)/valid.length : null };
  }
  function booleanFilter(values, threshold) {
    return { mask: values.map(v => v >= threshold), selected: values.filter(v => v >= threshold) };
  }
  function argsort(values, descending) {
    const indices = values.map((_, i) => i).sort((a,b) => (values[a] - values[b]) * (descending ? -1 : 1) || a - b);
    return { indices, sorted: indices.map(i => values[i]) };
  }
  function parseCsv(text, delimiter, skipHeader) {
    if (!delimiter || delimiter.length !== 1) throw new Error("分隔符必须是单个字符");
    // Small teaching parser supports quoted fields and escaped double quotes; multiline quoted
    // fields are intentionally out of scope and documented in the lesson.
    const rows = []; let row = [], field = "", quoted = false;
    for (let i=0; i<text.length; i++) {
      const ch = text[i];
      if (quoted && ch === '"' && text[i+1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = !quoted;
      else if (!quoted && ch === delimiter) { row.push(field); field=""; }
      else if (!quoted && (ch === "\n" || ch === "\r")) {
        if (ch === "\r" && text[i+1] === "\n") i++;
        row.push(field); if (row.some(x=>x!=="")) rows.push(row); row=[]; field="";
      } else field += ch;
    }
    if (quoted) throw new Error("CSV中有未配对的双引号");
    if (field || row.length) { row.push(field); rows.push(row); }
    return rows.slice(skipHeader ? 1 : 0);
  }
  const api = { shape, sliceIndices, matrix, axis, reshape, missing, booleanFilter, argsort, parseCsv };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.AIContestNumpy = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
