const $ = id => document.getElementById(id);
const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
async function api(path, options={}) {
  const response = await fetch(path, options);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "Request failed");
  return payload;
}
const post = (path, data) => api(path, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
function message(id,text,ok=false) {
  const el=$(id); el.textContent=text; el.className=ok?"error success":"error";
}
function busy(button, value) { button.disabled=value; }
const money = cents => new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(cents/100);
const localNow = () => { const d=new Date();return new Date(d-d.getTimezoneOffset()*60000).toISOString().slice(0,16);};
$("case-form").elements.happened_at.value=localNow();
async function refresh(){
  try{
    const query=new URLSearchParams({day:$("day").value,status:$("status").value});
    const {summary:s,overall:o,cases} = await api("/api/cases?"+query);
    $("count").textContent=s.count;$("value").textContent=money(s.total_cents);$("loss").textContent=money(s.loss_cents);
    $("rate").textContent=s.recovery_rate+"%";$("recovered").textContent=s.recovered+" recovered cases";
    $("history-info").textContent=cases.length+" matching incident"+(cases.length===1?"":"s");
    $("cases").innerHTML=cases.map(c=>`<tr><td>${escapeHtml(c.case_id)}</td><td>${escapeHtml(c.happened_at.replace("T"," "))}</td><td>${escapeHtml(c.merchandise)}</td><td>${c.quantity}</td><td>${money(c.total_cents)}</td><td><span class="pill ${c.recovered?"":"bad"}">${c.recovered?"Recovered":"Not recovered"}</span></td><td>${money(c.loss_cents)}</td></tr>`).join("");
    $("empty").classList.toggle("hidden",cases.length>0);
    const entries=o.by_day.slice(-14), max=Math.max(1,...entries.map(d=>d.count));
    $("bars").className=entries.length?"":"empty";
    $("bars").innerHTML=entries.length?entries.map(d=>`<div class="bar-row"><button data-day="${escapeHtml(d.day)}">${escapeHtml(d.day)}</button><div class="bar-track"><div class="bar" style="width:${100*d.count/max}%"></div></div><strong>${d.count} case${d.count===1?"":"s"}</strong></div>`).join(""):"No cases yet. Add an incident or load demo cases.";
    $("bars").querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{$("day").value=b.dataset.day;refresh();}));
    message("load-message","");
  }catch(e){message("load-message",e.message);}
}
$("case-form").addEventListener("submit",async e=>{
 e.preventDefault();const btn=e.target.querySelector("button"); busy(btn,true);
 const data=Object.fromEntries(new FormData(e.target));data.recovered=data.recovered==="true";
 try{await post("/api/cases",data);e.target.reset();e.target.elements.happened_at.value=localNow();$("day").value="";$("status").value="all";await refresh();message("form-message","Case saved.",true);}catch(e){message("form-message",e.message);}finally{busy(btn,false);}
});
$("demo").addEventListener("click",async()=>{busy($("demo"),true);try{await post("/api/demo",{});$("day").value="";$("status").value="all";await refresh();message("load-message","Fictional demo cases loaded.",true);}catch(e){message("load-message",e.message);}finally{busy($("demo"),false);}});
$("day").addEventListener("change",refresh);$("status").addEventListener("change",refresh);$("reset").addEventListener("click",()=>{$("day").value="";$("status").value="all";refresh();});refresh();
