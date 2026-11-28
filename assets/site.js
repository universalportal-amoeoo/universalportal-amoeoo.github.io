/* Universal Portal client code. Static site: no secrets, no backend calls except same-site data/visitors.json. */
(function(){
  "use strict";
  var C=window.PORTAL_CONFIG||{};
  function q(s,r){return (r||document).querySelector(s)}
  function qa(s,r){return [].slice.call((r||document).querySelectorAll(s))}
  function mailto(to,subject,body){return "mailto:"+to+"?subject="+encodeURIComponent(subject)+"&body="+encodeURIComponent(body)}

  /* Register form -> mailto with prefilled body */
  var f=q("#reg-form");
  if(f){
    var out=q("#reg-out"),box=q("#reg-text"),go=q("#reg-mail");
    function build(){
      var v=function(n){return (f.elements[n]&&f.elements[n].value||"").replace(/\r?\n/g," ").trim()};
      var lines=["REGISTER","name: "+v("name"),"email: "+v("email"),"organisation: "+v("org"),"reason: "+v("reason")];
      var planEl=f.elements.plan;
      if(planEl){
        var opt=planEl.options&&planEl.options[planEl.selectedIndex];
        var key=v("plan"), name=opt&&opt.getAttribute("data-name")||"", tok=opt&&opt.getAttribute("data-tokens")||"";
        lines.push("plan: "+(key?(key+" ("+name+", "+tok+" tokens)"):""));
      }
      lines.push("");
      lines.push("(Send this from the same email address you are registering. Do not include passwords or card numbers. Payment is demo only; Aung sets privilege and tokens when he approves.)");
      return lines.join("\n");
    }
    function refresh(){var b=build();if(box)box.value=b;if(go)go.setAttribute("href",mailto(C.registerTo,"REGISTER",b))}
    f.addEventListener("input",refresh);
    f.addEventListener("change",refresh);
    f.addEventListener("reset",function(){setTimeout(refresh,0)});
    f.addEventListener("submit",function(e){
      e.preventDefault();
      if(!f.checkValidity()){f.reportValidity();return}
      refresh();if(out)out.hidden=false;window.location.href=go.getAttribute("href");
    });
    qa("[data-register-plan]").forEach(function(btn){
      btn.addEventListener("click",function(){
        var key=btn.getAttribute("data-register-plan");
        if(f.elements.plan){f.elements.plan.value=key}
        refresh();
        var section=q("#register");
        if(section&&section.scrollIntoView)section.scrollIntoView({behavior:"smooth",block:"start"});
        if(f.elements.name)f.elements.name.focus();
      });
    });
    refresh();
  }

  /* Plans: demo "Buy" = mailto TOKEN REQUEST <plan> (no payment provider) */
  var acct=q("#acct-id");
  function plansRefresh(){
    var id=(acct&&acct.value||"").trim().toUpperCase(),okId=/^UP-\d{4}$/.test(id),msg=q("#acct-msg");
    if(msg)msg.textContent=okId?"Account ID accepted.":"Enter your account ID (UP-0000 format) from your approval email to enable Buy (demo).";
    qa("a[data-plan]").forEach(function(a){
      var plan=a.getAttribute("data-plan"),name=a.getAttribute("data-name"),tok=a.getAttribute("data-tokens");
      if(!okId){a.setAttribute("aria-disabled","true");a.removeAttribute("href");a.textContent="Buy (demo): enter account ID";return}
      var body=["TOKEN REQUEST "+plan,"account: "+id,"plan: "+name+" ("+tok+" tokens)","","(DEMO. No payment. Send from your registered email address. Aung decides and grants tokens by hand.)"].join("\n");
      a.removeAttribute("aria-disabled");a.setAttribute("href",mailto(C.registerTo,"TOKEN REQUEST "+plan,body));a.textContent="Buy (demo)";
    });
  }
  if(qa("a[data-plan]").length){if(acct)acct.addEventListener("input",plansRefresh);plansRefresh()}

  /* Account lookup mailto */
  var al=q("#acct-mail");
  if(al){al.setAttribute("href",mailto(C.registerTo,"ACCOUNT STATUS","ACCOUNT STATUS\n\n(Send from your registered email address. The statement is emailed back to that address only.)"))}
  qa("a[data-newtenant]").forEach(function(a){a.setAttribute("href","mailto:"+C.newTenantTo+"?subject="+encodeURIComponent("New Tenant"))});

  /* Visitor badge from same-site data/visitors.json (empty until a collector fills it) */
  var b=qa(".uvc");
  if(b.length){
    fetch("/data/visitors.json?"+Date.now()).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){
      var p=location.pathname.replace(/\/index\.html$/,"").replace(/\/+$/,"")||"/";
      var n=0;(d.pages||[]).forEach(function(x){var xp=String(x.path||"").replace(/\/+$/,"")||"/";if(xp===p)n+=(+x.count||0)});
      b.forEach(function(e){e.textContent=(d.pages&&d.pages.length)?n:"not collected"});
    }).catch(function(){b.forEach(function(e){e.textContent="not collected"})});
  }

  /* GoatCounter (only when a site code is configured) */
  if(C.goatcounter){
    window.goatcounter={path:function(){return location.pathname.replace(/\/index\.html$/i,"").replace(/\/+$/,"")||"/"}};
    var g=document.createElement("script");g.async=true;g.src="//gc.zgo.at/count.js";
    g.setAttribute("data-goatcounter","https://"+C.goatcounter+".goatcounter.com/count");document.head.appendChild(g);
  }

  /* Giscus (only when configured; repo differs from the main site) */
  var m=q("#comments-mount");
  if(m){
    var G=C.giscus||{};
    if(G.repo&&G.repoId&&G.categoryId){
      var s=document.createElement("script");s.src="https://giscus.app/client.js";
      s.setAttribute("data-repo",G.repo);s.setAttribute("data-repo-id",G.repoId);
      s.setAttribute("data-category",G.category||"Announcements");s.setAttribute("data-category-id",G.categoryId);
      s.setAttribute("data-mapping","pathname");s.setAttribute("data-strict","1");s.setAttribute("data-reactions-enabled","1");
      s.setAttribute("data-input-position","top");s.setAttribute("data-theme","preferred_color_scheme");s.setAttribute("data-lang","en");
      s.setAttribute("data-loading","lazy");s.crossOrigin="anonymous";s.async=true;m.appendChild(s);
    }else{
      m.innerHTML='<p class="small">Comments are not configured yet (Giscus repo not set in <code>config.js</code>). Not collected.</p>';
    }
  }
})();
