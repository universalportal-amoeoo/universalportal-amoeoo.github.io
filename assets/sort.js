/* Click-to-sort table headers. No CDN, no dependencies. Natural (numeric-aware) ordering. */
(function(){
  "use strict";
  function txt(td){return String((td&&td.textContent)||"").replace(/\s+/g," ").trim()}
  function cmp(a,b){
    var x=a.split(/(\d+)/).filter(Boolean),y=b.split(/(\d+)/).filter(Boolean),n=Math.max(x.length,y.length);
    for(var i=0;i<n;i++){
      if(x[i]===undefined)return -1;if(y[i]===undefined)return 1;
      var nx=/^\d+$/.test(x[i]),ny=/^\d+$/.test(y[i]);
      if(nx&&ny){var d=parseInt(x[i],10)-parseInt(y[i],10);if(d)return d;continue}
      var s=x[i].toLowerCase(),t=y[i].toLowerCase();if(s<t)return -1;if(s>t)return 1;
    }return 0;
  }
  document.querySelectorAll("table.sortable").forEach(function(tb){
    var ths=[].slice.call(tb.querySelectorAll("thead th")),body=tb.tBodies[0];if(!body)return;
    ths.forEach(function(th,ci){
      th.classList.add("ltopo-sort");th.tabIndex=0;th.setAttribute("role","button");
      var ind=document.createElement("span");ind.className="sort-ind";th.appendChild(ind);
      function go(){
        var dir=th.getAttribute("data-dir")==="asc"?"desc":"asc";
        ths.forEach(function(o){o.removeAttribute("data-dir");o.querySelector(".sort-ind").textContent=""});
        th.setAttribute("data-dir",dir);ind.textContent=dir==="asc"?"\u25B2":"\u25BC";
        var rows=[].slice.call(body.rows);
        rows.sort(function(r1,r2){return (dir==="asc"?1:-1)*cmp(txt(r1.cells[ci]),txt(r2.cells[ci]))});
        rows.forEach(function(r){body.appendChild(r)});
      }
      th.addEventListener("click",go);
      th.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();go()}});
    });
  });
})();
