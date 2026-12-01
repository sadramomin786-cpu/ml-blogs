(() => {
"use strict";
const $ = id => document.getElementById(id);
const palette = ["#1f6f5c","#f28b62","#688bd6","#b58acb","#d0a82d","#55a9a2","#dc6687"];
const cities = [
 {name:"Mumbai",lat:19.076,lon:72.8777},{name:"Delhi",lat:28.6139,lon:77.209},
 {name:"Bengaluru",lat:12.9716,lon:77.5946},{name:"Chennai",lat:13.0827,lon:80.2707},
 {name:"Kolkata",lat:22.5726,lon:88.3639},{name:"Pune",lat:18.5204,lon:73.8567},
 {name:"Jaipur",lat:26.9124,lon:75.7873},{name:"Hyderabad",lat:17.385,lon:78.4867},
 {name:"London",lat:51.5072,lon:-0.1276},{name:"Tokyo",lat:35.6762,lon:139.6503}
];
let weather = [], clusters = [], mergeHistory = [];
const status = $("status");
$("kRange").addEventListener("input", () => { $("kOut").value = $("kRange").value; renderWeather(); });
$("linkage").addEventListener("change", renderWeather);
$("refreshBtn").addEventListener("click", fetchWeather);
function setStatus(msg, kind=""){status.textContent=msg;status.className="status "+kind;}
async function fetchWeather(){
 $("refreshBtn").disabled=true; setStatus("Fetching current weather from Open-Meteo…");
 try {
  const lats=cities.map(c=>c.lat).join(","), lons=cities.map(c=>c.lon).join(",");
  const url=`https://api.open-meteo.com/v1/forecast?latitude=${lats}&longitude=${lons}&current=temperature_2m,relative_humidity_2m,wind_speed_10m&timezone=auto`;
  const response=await fetch(url,{cache:"no-store"});
  if(!response.ok) throw new Error(`Weather service returned HTTP ${response.status}.`);
  const data=await response.json();
  const items=Array.isArray(data)?data:[data];
  if(items.length!==cities.length || !items[0]?.current) throw new Error("The API response did not contain all expected current observations.");
  weather=cities.map((c,i)=>({ ...c,temp:Number(items[i].current.temperature_2m),humidity:Number(items[i].current.relative_humidity_2m),wind:Number(items[i].current.wind_speed_10m),time:items[i].current.time }))
   .filter(x=>Number.isFinite(x.temp)&&Number.isFinite(x.humidity)&&Number.isFinite(x.wind));
  if(weather.length<3) throw new Error("Not enough valid observations to cluster.");
  clusterWeather();
  const updated=items[0].current.time || "latest available";
  setStatus(`Loaded ${weather.length} cities. API timestamp: ${updated}. Last fetched: ${new Date().toLocaleTimeString()}.`,"success");
  $("countTag").textContent=`${weather.length} cities`;
 } catch(err) {
  setStatus(`Could not load live data: ${err.message} Check your internet connection or try again. The page itself is still available; live results require the API.`,"error");
 } finally {$("refreshBtn").disabled=false;}
}
function standardize(rows){
 const keys=["temp","humidity","wind"], means={}, sds={};
 keys.forEach(k=>{means[k]=rows.reduce((s,r)=>s+r[k],0)/rows.length;sds[k]=Math.sqrt(rows.reduce((s,r)=>s+(r[k]-means[k])**2,0)/rows.length)||1;});
 return rows.map(r=>keys.map(k=>(r[k]-means[k])/sds[k]));
}
function euclid(a,b){return Math.sqrt(a.reduce((s,v,i)=>s+(v-b[i])**2,0));}
function clusterDistance(a,b,method){
 const ds=[]; a.members.forEach(i=>b.members.forEach(j=>ds.push(euclid(a.vecs[i],b.vecs[j]))));
 if(method==="single")return Math.min(...ds); if(method==="complete")return Math.max(...ds); return ds.reduce((s,v)=>s+v,0)/ds.length;
}
function agglomerate(rows,method){
 const vecs=standardize(rows); let active=rows.map((r,i)=>({members:[i],vecs, name:r.name}));
 const history=[]; let id=rows.length;
 while(active.length>1){
  let bestA=0,bestB=1,best=Infinity;
  for(let i=0;i<active.length;i++)for(let j=i+1;j<active.length;j++){
   const d=clusterDistance(active[i],active[j],method);
   if(d<best){best=d;bestA=i;bestB=j;}
  }
  const a=active[bestA],b=active[bestB],merged={members:[...a.members,...b.members],vecs,name:`C${id}`};
  history.push({left:a.name,right:b.name,distance:best,members:merged.members.slice(),id:id++});
  active=active.filter((_,i)=>i!==bestA&&i!==bestB); active.push(merged);
 }
 return history;
}
function cutClusters(rows,history,k){
 let groups=rows.map((_,i)=>({members:[i],name:rows[i].name}));
 const needed=rows.length-k;
 history.slice(0,needed).forEach(m=>{
  const a=groups.findIndex(g=>g.name===m.left), b=groups.findIndex(g=>g.name===m.right);
  // Merge-history node names may refer to a previous merged cluster. Track by member sets instead.
  const target=new Set(m.members);
  groups=groups.filter(g=>!g.members.every(x=>target.has(x)));
  groups.push({members:m.members,name:`C${m.id}`});
 });
 const result=Array(rows.length).fill(0);
 groups.forEach((g,ci)=>g.members.forEach(i=>result[i]=ci));
 return result;
}
function clusterWeather(){
 mergeHistory=agglomerate(weather,$("linkage").value);
 renderWeather();
}
function renderWeather(){
 if(!weather.length){drawEmpty($("scatter"),"Fetch live data to view clusters.");return;}
 const k=Math.min(Number($("kRange").value),weather.length);
 mergeHistory=agglomerate(weather,$("linkage").value);
 clusters=cutClusters(weather,mergeHistory,k);
 const rows=$("weatherRows");rows.innerHTML="";
 weather.forEach((w,i)=>{
  const tr=document.createElement("tr"),c=clusters[i];
  tr.innerHTML=`<td>${w.name}</td><td>${w.temp.toFixed(1)}</td><td>${Math.round(w.humidity)}%</td><td>${w.wind.toFixed(1)}</td><td><span class="cluster-dot" style="background:${palette[c%palette.length]}"></span>${c+1}</td>`;
  rows.appendChild(tr);
 });
 drawScatter();
 const visible=mergeHistory.slice(0,weather.length-1);
 $("mergeTag").textContent=`${visible.length} merges`;
 const d=$("dendrogram");d.innerHTML="";
 const max=Math.max(...visible.map(m=>m.distance),1);
 visible.forEach((m,i)=>{const el=document.createElement("div");el.className="merge-bar";el.title=`${m.left} + ${m.right}, distance ${m.distance.toFixed(2)}`;el.innerHTML=`<i style="height:${Math.max(7,80*m.distance/max)}px"></i><span>${i+1}</span>`;d.appendChild(el);});
 const ml=$("mergeList");ml.innerHTML="";
 visible.forEach((m,i)=>{const chip=document.createElement("span");chip.className="merge-chip";chip.textContent=`${i+1}. ${m.left} + ${m.right} · d=${m.distance.toFixed(2)}`;ml.appendChild(chip);});
}
function drawEmpty(canvas,message){const ctx=canvas.getContext("2d");ctx.clearRect(0,0,canvas.width,canvas.height);ctx.fillStyle="#778279";ctx.font="16px Manrope, Arial";ctx.textAlign="center";ctx.fillText(message,canvas.width/2,canvas.height/2);}
function drawScatter(){
 const canvas=$("scatter"),ctx=canvas.getContext("2d"),W=canvas.width,H=canvas.height,p={l:55,r:25,t:20,b:45},pw=W-p.l-p.r,ph=H-p.t-p.b;
 ctx.clearRect(0,0,W,H);ctx.strokeStyle="#e2e6de";ctx.fillStyle="#647168";ctx.font="12px Manrope, Arial";
 for(let i=0;i<=4;i++){let x=p.l+pw*i/4;ctx.beginPath();ctx.moveTo(x,p.t);ctx.lineTo(x,p.t+ph);ctx.stroke();ctx.fillText(String(Math.round(-5+10*i/4)),x-7,H-20);let y=p.t+ph*i/4;ctx.beginPath();ctx.moveTo(p.l,y);ctx.lineTo(p.l+pw,y);ctx.stroke();}
 const tmin=Math.min(...weather.map(x=>x.temp))-2,tmax=Math.max(...weather.map(x=>x.temp))+2;
 weather.forEach((w,i)=>{const x=p.l+(w.temp-tmin)/(tmax-tmin||1)*pw,y=p.t+(100-w.humidity)/100*ph;ctx.beginPath();ctx.arc(x,y,7,0,Math.PI*2);ctx.fillStyle=palette[clusters[i]%palette.length];ctx.fill();ctx.strokeStyle="#fff";ctx.lineWidth=2;ctx.stroke();ctx.fillStyle="#293b32";ctx.font="11px Manrope, Arial";ctx.fillText(w.name,x+9,y-8);});
 ctx.fillStyle="#647168";ctx.font="12px Manrope, Arial";ctx.fillText("Temperature (°C)",W/2,H-3);ctx.save();ctx.translate(15,H/2);ctx.rotate(-Math.PI/2);ctx.fillText("Humidity (%)",0,0);ctx.restore();
}
// Game uses five fixed mini datasets. For each round, closest pair of individual points is the expected merge.
const gameRounds=[
 {pts:[[90,90],[115,105],[255,220],[285,235],[465,85],[490,105]],names:["A","B","C","D","E","F"]},
 {pts:[[80,245],[108,260],[250,90],[280,105],[440,240],[465,210]],names:["A","B","C","D","E","F"]},
 {pts:[[100,100],[130,125],[200,280],[225,250],[440,100],[455,130]],names:["A","B","C","D","E","F"]},
 {pts:[[90,180],[120,190],[250,80],[265,110],[430,260],[460,245]],names:["A","B","C","D","E","F"]},
 {pts:[[100,90],[125,100],[270,180],[300,190],[440,90],[465,115]],names:["A","B","C","D","E","F"]}
];
let gameRound=0,score=0,answered=false;
function pairDistance(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1]);}
function pairsForRound(round){
 const pts=gameRounds[round].pts,arr=[];
 for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++)arr.push({i,j,d:pairDistance(pts[i],pts[j])});
 arr.sort((a,b)=>a.d-b.d);
 const correct=arr[0],wrong=arr.filter(x=>x.i!==correct.i&&x.j!==correct.j).sort((a,b)=>a.d-b.d).slice(0,2);
 return [correct,...wrong].sort((a,b)=>((a.i*7+a.j*3+round)%11)-((b.i*7+b.j*3+round)%11));
}
function drawGame(){
 const canvas=$("gameCanvas"),ctx=canvas.getContext("2d"),W=canvas.width,H=canvas.height;ctx.clearRect(0,0,W,H);
 const round=gameRounds[gameRound];ctx.strokeStyle="#e1e5dc";
 for(let x=30;x<W;x+=45){ctx.beginPath();ctx.moveTo(x,20);ctx.lineTo(x,H-20);ctx.stroke();}
 for(let y=25;y<H;y+=45){ctx.beginPath();ctx.moveTo(20,y);ctx.lineTo(W-20,y);ctx.stroke();}
 round.pts.forEach((p,i)=>{ctx.beginPath();ctx.arc(p[0],p[1],10,0,Math.PI*2);ctx.fillStyle=palette[Math.floor(i/2)];ctx.fill();ctx.fillStyle="#18201e";ctx.font="bold 12px Manrope";ctx.fillText(round.names[i],p[0]+12,p[1]-9);});
}
function showChoices(){
 answered=false;$("round").textContent=gameRound+1;$("gameFeedback").textContent="Choose the closest pair of points."; $("nextRound").disabled=true;
 const holder=$("choices");holder.innerHTML="";
 pairsForRound(gameRound).forEach(pair=>{
  const b=document.createElement("button");b.className="choice";b.textContent=`${gameRounds[gameRound].names[pair.i]} + ${gameRounds[gameRound].names[pair.j]}`;
  b.addEventListener("click",()=>answer(pair,b));holder.appendChild(b);
 });
 drawGame();
}
function answer(pair,button){
 if(answered)return;answered=true;
 const correct=gameRounds[gameRound].pts.reduce((best,point,i,pts)=>{for(let j=i+1;j<pts.length;j++){const d=pairDistance(point,pts[j]);if(!best||d<best.d)best={i,j,d};}return best;},null),isCorrect=pair.i===correct.i&&pair.j===correct.j;
 if(isCorrect){score+=10;$("gameFeedback").textContent=`Correct. Distance = ${pair.d.toFixed(1)} units. +10 points.`;button.classList.add("correct");}
 else {$("gameFeedback").textContent=`Not quite. The closest pair is ${gameRounds[gameRound].names[correct.i]} + ${gameRounds[gameRound].names[correct.j]} (distance ${correct.d.toFixed(1)}).`;button.classList.add("wrong");[...$("choices").children].forEach(b=>{if(b.textContent===`${gameRounds[gameRound].names[correct.i]} + ${gameRounds[gameRound].names[correct.j]}`)b.classList.add("correct");});}
 $("score").textContent=score;[...$("choices").children].forEach(b=>b.disabled=true);$("nextRound").disabled=false;
 if(gameRound===4)$("nextRound").textContent="See final score ↺";
}
$("nextRound").addEventListener("click",()=>{if(gameRound<4){gameRound++;showChoices();}else{$("gameFeedback").textContent=`Game complete. Final score: ${score}/50. Restart to play again.`;$("nextRound").disabled=true;}});
$("restartGame").addEventListener("click",()=>{gameRound=0;score=0;$("score").textContent="0";$("nextRound").textContent="Next round →";showChoices();});
showChoices();
drawEmpty($("scatter"),"Fetch live data to view clusters.");
})();