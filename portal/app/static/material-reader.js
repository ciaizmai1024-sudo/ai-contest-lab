(() => {
  "use strict";
  const box=document.querySelector(".material-reader");if(!box)return;
  const id=box.dataset.material,user=box.dataset.userId,total=Number(box.dataset.totalPages),input=document.getElementById("page-number");
  const key=`acl-material-page:${user}:${id}`;
  const url=new URL(location.href);
  if(!url.searchParams.has("page")){const saved=Number(localStorage.getItem(key));if(saved>=1&&saved<=total){url.searchParams.set("page",saved);location.replace(url);return;}}
  let page=Number(box.dataset.currentPage);if(page<1||page>total)page=1;
  input.addEventListener("input",()=>{const n=Number(input.value);document.getElementById("page-prev").disabled=n<=1;document.getElementById("page-next").disabled=n>=total;});
  document.getElementById("page-prev").addEventListener("click",()=>{input.value=Math.max(1,Number(input.value)-1);document.getElementById("page-form").requestSubmit();});
  document.getElementById("page-next").addEventListener("click",()=>{input.value=Math.min(total,Number(input.value)+1);document.getElementById("page-form").requestSubmit();});
  localStorage.setItem(key,String(page));
})();
