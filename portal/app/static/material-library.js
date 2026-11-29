(() => {
  "use strict";
  const storage = window.localStorage;
  document.querySelectorAll("[data-material]").forEach(card => {
    const id=card.dataset.material, user=card.dataset.userId;
    const last=storage.getItem(`acl-material-page:${user}:${id}`);
    const out=card.querySelector("[data-last-page]");
    if(out&&last) out.textContent=`本浏览器上次打开：第 ${last} 页`;
    const fav=card.querySelector("[data-favorite]");
    if(fav){const key=`acl-material-favorite:${user}:${id}`;const draw=()=>{const on=storage.getItem(key)==="1";fav.textContent=on?"★ 已收藏":"☆ 收藏";fav.setAttribute("aria-pressed",String(on));};draw();fav.addEventListener("click",()=>{storage.setItem(key,storage.getItem(key)==="1"?"0":"1");draw();});}
  });
  const search=document.getElementById("material-search");
  if(search) search.addEventListener("input",()=>{const query=search.value.trim().toLocaleLowerCase();document.querySelectorAll("[data-search]").forEach(item=>{item.hidden=!!query&&!item.dataset.search.includes(query);});});
})();
