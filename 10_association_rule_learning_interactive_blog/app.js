(() => {
"use strict";
const fallback = [
["bread","milk"],["bread","diapers","beer","eggs"],["milk","diapers","beer","cola"],
["bread","milk","diapers","beer"],["bread","milk","diapers","cola"],["bread","eggs"],
["milk","eggs"],["bread","milk","eggs"],["diapers","beer"],["bread","milk","diapers","beer"],
["milk","bread"],["bread","butter"],["bread","butter","milk"],["coffee","sugar"],["coffee","milk","sugar"],
["tea","sugar"],["tea","milk"],["coffee","milk"],["bread","jam"],["bread","jam","milk"],
["eggs","cheese"],["bread","eggs","cheese"],["milk","cheese"],["diapers","beer","chips"],
["chips","cola"],["beer","chips"],["bread","milk","butter"],["coffee","sugar","milk"],
["tea","sugar","biscuits"],["milk","biscuits"],["bread","milk","jam"],["bread","cheese"],
["eggs","milk"],["bread","eggs","milk"],["coffee","biscuits"],["tea","biscuits","milk"]
];
let transactions = fallback.map(x => [...new Set(x)]);
let sourceName = "Bundled fallback dataset (offline-safe)";
const $ = id => document.getElementById(id);
const unique = arr => [...new Set(arr)].sort();
const pct = n => `${(n*100).toFixed(1)}%`;
const fmt = n => Number.isFinite(n) ? n.toFixed(2) : "—";
let rules = [], score = 0, attempts = 0, currentCase = null, answered = false;
function setStatus(text, ok) { $("dataStatus").textContent = text; const dot=document.querySelector(".pulse"); dot.style.background=ok?"#39d9b4":"#f4b942"; }
function normalizeRemote(rows) {
  if (!Array.isArray(rows) || rows.length < 8) throw new Error("Unexpected remote data format");
  const parsed = rows.map(row => {
    if (Array.isArray(row)) return row.map(x=>String(x).trim().toLowerCase()).filter(Boolean);
    if (row && typeof row === "object") {
      const values = Object.values(row);
      return values.flatMap(v => {
        if (Array.isArray(v)) return v.map(x=>String(x).trim().toLowerCase());
        if (typeof v === "string") return v.split(/[,;|]/).map(x=>x.trim().toLowerCase()).filter(Boolean);
        return [];
      });
    }
    return [];
  }).filter(x=>x.length);
  if (parsed.length < 8 || parsed.every(x=>x.length<1)) throw new Error("Remote rows contained no usable baskets");
  return parsed.map(x=>[...new Set(x)]);
}
async function loadRemote() {
  // Public dataset source; CORS/network failures safely fall back to bundled baskets.
  const urls = [
    "https://raw.githubusercontent.com/IBM/employee-attrition-aif360/master/data/online_retail.csv",
    "https://raw.githubusercontent.com/plotly/datasets/master/supermarket.csv"
  ];
  for (const url of urls) {
    try {
      const controller = new AbortController();
      const timer = setTimeout(()=>controller.abort(), 4500);
      const res = await fetch(url, {signal:controller.signal, cache:"no-store"});
      clearTimeout(timer);
      if (!res.ok) continue;
      const text = await res.text();
      const rows = parseCsv(text);
      const remote = rowsToBaskets(rows);
      if (remote.length >= 8) {
        transactions = remote.slice(0,250).map(x=>[...new Set(x.map(s=>s.toLowerCase()))]);
        sourceName = "Remote public dataset loaded at page visit";
        $("sourceDescription").textContent = "Remote public dataset loaded successfully when this page opened. The source is public and may contain historical transactions; this is not a continuous live transaction feed.";
        setStatus("Remote dataset loaded · fetched at page visit", true);
        return;
      }
    } catch (e) { /* Continue to next source; fallback is intentional. */ }
  }
  sourceName = "Bundled fallback dataset (remote source unavailable)";
  $("sourceDescription").textContent = "Remote sources were unavailable or incompatible, so the bundled example transactions are being used. The lab remains fully functional offline.";
  setStatus("Offline-safe fallback dataset active", false);
}
function parseCsv(text) {
  const out=[]; let row=[], cell="", quoted=false;
  for(let i=0;i<text.length;i++){
    const c=text[i];
    if(c==='"' && quoted && text[i+1]==='"'){cell+='"';i++;}
    else if(c==='"') quoted=!quoted;
    else if(c===',' && !quoted){row.push(cell);cell="";}
    else if((c==='\n'||c==='\r')&&!quoted){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell);if(row.some(v=>v.trim()))out.push(row);row=[];cell="";}
    else cell+=c;
  }
  row.push(cell);if(row.some(v=>v.trim()))out.push(row);
  return out;
}
function rowsToBaskets(rows) {
  if(rows.length<9) return [];
  const headers=rows[0].map(x=>x.trim().toLowerCase());
  const itemIndex=headers.findIndex(h=>/item|product|description|name/.test(h));
  const transactionIndex=headers.findIndex(h=>/invoice|transaction|basket|order|receipt/.test(h));
  if(itemIndex>=0 && transactionIndex>=0){
    const map=new Map();
    rows.slice(1).forEach(r=>{
      const key=(r[transactionIndex]||"").trim(), item=(r[itemIndex]||"").trim();
      if(key && item){if(!map.has(key))map.set(key,[]);map.get(key).push(item);}
    });
    return [...map.values()].filter(x=>x.length);
  }
  // A row-per-basket source can provide items in one or more columns.
  const candidates=rows.slice(1).map(r=>r.map(v=>v.trim()).filter(Boolean)).filter(r=>r.length>=2);
  return candidates.length>=8?candidates:[];
}
function calculateRules() {
  const n=transactions.length, counts=new Map();
  transactions.forEach(b=>unique(b).forEach(i=>counts.set(i,(counts.get(i)||0)+1)));
  const items=[...counts.keys()].sort();
  const supportCount=(a,b)=>transactions.reduce((sum,t)=>sum+(t.includes(a)&&t.includes(b)?1:0),0);
  const minS=Number($("minSupport").value)/100, minC=Number($("minConfidence").value)/100, minL=Number($("minLift").value);
  const chosen=$("antecedent").value;
  rules=[];
  for(const a of items) for(const b of items) {
    if(a===b || (chosen!=="all" && chosen!==a)) continue;
    const both=supportCount(a,b)/n, sa=counts.get(a)/n, sb=counts.get(b)/n;
    const confidence=both/sa, lift=confidence/sb;
    if(both>=minS && confidence>=minC && lift>=minL) rules.push({a,b,support:both,confidence,lift});
  }
  rules.sort((x,y)=>y.lift-x.lift || y.confidence-x.confidence || y.support-x.support);
  $("ruleCount").textContent=`${rules.length} rule${rules.length===1?"":"s"}`;
  $("transactionCount").textContent=`${n} baskets · ${items.length} distinct items`;
  $("rulesBody").innerHTML="";
  $("emptyRules").classList.toggle("hidden",rules.length!==0);
  rules.slice(0,60).forEach(r=>{
    const tr=document.createElement("tr");
    [ `${r.a} → ${r.b}`, pct(r.support), pct(r.confidence), fmt(r.lift) ].forEach((v,i)=>{const td=document.createElement("td");td.textContent=v;if(i===3)td.style.color=r.lift>1?"#07856d":r.lift<1?"#b54708":"#667085";tr.appendChild(td);});
    $("rulesBody").appendChild(tr);
  });
  if(!rules.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=4;td.textContent="No rules match the selected thresholds.";tr.appendChild(td);$("rulesBody").appendChild(tr);}
  renderFrequencies(counts,n);
  renderPreview();
  return {counts,items};
}
function renderFrequencies(counts,n) {
  const top=[...counts.entries()].sort((a,b)=>b[1]-a[1]).slice(0,10), max=top[0]?.[1]||1;
  $("frequencyChart").innerHTML="";
  top.forEach(([name,count])=>{
    const row=document.createElement("div");row.className="bar-row";
    const label=document.createElement("span");label.textContent=name;
    const track=document.createElement("div");track.className="bar-track";
    const fill=document.createElement("div");fill.className="bar-fill";fill.style.width=(count/max*100)+"%";track.appendChild(fill);
    const value=document.createElement("span");value.className="bar-value";value.textContent=pct(count/n);
    row.append(label,track,value);$("frequencyChart").appendChild(row);
  });
}
function renderPreview(){
  $("transactionsPreview").innerHTML="";
  transactions.slice(0,60).forEach((basket,i)=>{
    const div=document.createElement("div");div.className="transaction";
    const strong=document.createElement("strong");strong.textContent=`Basket ${i+1}`;
    div.appendChild(strong);div.appendChild(document.createTextNode(unique(basket).join(", ")));
    $("transactionsPreview").appendChild(div);
  });
}
function populateItems() {
  const current=$("antecedent").value;
  const items=unique(transactions.flat());
  $("antecedent").innerHTML='<option value="all">All items</option>';
  items.forEach(item=>{const opt=document.createElement("option");opt.value=item;opt.textContent=item;$("antecedent").appendChild(opt);});
  if(items.includes(current))$("antecedent").value=current;
}
function nextGameCase() {
  const items=unique(transactions.flat());
  if(items.length<2){$("casePrompt").textContent="Not enough items to create a case.";return;}
  const pairs=[];
  for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){
    const a=items[i],b=items[j],n=transactions.length;
    const ca=transactions.filter(t=>t.includes(a)).length/n, cb=transactions.filter(t=>t.includes(b)).length/n;
    const both=transactions.filter(t=>t.includes(a)&&t.includes(b)).length/n;
    if(ca>0&&cb>0)pairs.push({a,b,support:both,lift:both/(ca*cb),ca,cb});
  }
  // Prefer varied cases with non-identical lift categories.
  const pool=pairs.filter(p=>p.support>0);
  currentCase=pool[Math.floor(Math.random()*pool.length)];
  if(!currentCase){$("casePrompt").textContent="No usable pair found.";return;}
  answered=false;
  $("casePrompt").textContent=`Do customers who buy “${currentCase.a}” also tend to buy “${currentCase.b}”?`;
  $("caseStats").innerHTML="";
  [["Joint support",pct(currentCase.support)],["A frequency",pct(currentCase.ca)],["B frequency",pct(currentCase.cb)]].forEach(([label,val])=>{
    const span=document.createElement("span");span.textContent=`${label}: ${val}`;$("caseStats").appendChild(span);
  });
  $("gameFeedback").textContent="Predict the lift category. Use joint support and each item's baseline frequency.";
  $("gameFeedback").className="feedback";
  document.querySelectorAll(".choice").forEach(b=>b.disabled=false);
}
function answerGame(answer) {
  if(answered||!currentCase)return;answered=true;attempts++;
  const lift=currentCase.lift, actual=lift>1.05?"above":lift<0.95?"below":"equal";
  const correct=answer===actual;
  if(correct)score++;
  $("score").textContent=score;$("attempts").textContent=attempts;
  $("gameFeedback").textContent=`${correct?"Correct.":"Not quite."} Lift = ${lift.toFixed(2)} (${lift>1.05?"above 1":lift<0.95?"below 1":"approximately 1"}). A lift of 1 means the items occur together about as often as independence would predict.`;
  $("gameFeedback").className="feedback "+(correct?"correct":"incorrect");
  document.querySelectorAll(".choice").forEach(b=>b.disabled=true);
}
function wire(){
  const pairs=[["minSupport","supportOut",v=>v+"%"],["minConfidence","confidenceOut",v=>v+"%"],["minLift","liftOut",v=>Number(v).toFixed(2)]];
  pairs.forEach(([id,out,format])=>$(id).addEventListener("input",()=>$(out).textContent=format($(id).value)));
  $("refreshRules").addEventListener("click",calculateRules);
  $("resetRules").addEventListener("click",()=>{$("minSupport").value=20;$("minConfidence").value=50;$("minLift").value=1;$("antecedent").value="all";$("supportOut").textContent="20%";$("confidenceOut").textContent="50%";$("liftOut").textContent="1.00";calculateRules();});
  $("antecedent").addEventListener("change",calculateRules);
  document.querySelectorAll(".choice").forEach(b=>b.addEventListener("click",()=>answerGame(b.dataset.answer)));
  $("nextCase").addEventListener("click",nextGameCase);
}
async function init(){
  wire();
  // Render immediately, so network delay never blocks the lab.
  populateItems();calculateRules();nextGameCase();
  await loadRemote();
  populateItems();calculateRules();nextGameCase();
}
document.addEventListener("DOMContentLoaded",init);
})();