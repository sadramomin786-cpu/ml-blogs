(() => {
const $=id=>document.getElementById(id);
const angle=$('angle'), spread=$('spread'), canvas=$('plot'), ctx=canvas.getContext('2d');
let points=[];
function seededPoints(noise){let arr=[];for(let i=0;i<90;i++){let t=(i/89)*5.4-2.7;let n1=Math.sin(i*12.9898)*0.5+Math.sin(i*4.141)*0.25;let n2=Math.cos(i*7.123)*0.5+Math.sin(i*2.71)*0.25;arr.push({x:t+n1*noise,y:t*.68+n2*noise*1.45});}return arr}
function renderPlot(){let w=canvas.width,h=canvas.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h);ctx.strokeStyle='#edf0e8';ctx.lineWidth=1;for(let x=40;x<w;x+=40){ctx.beginPath();ctx.moveTo(x,15);ctx.lineTo(x,h-25);ctx.stroke()}for(let y=20;y<h;y+=40){ctx.beginPath();ctx.moveTo(25,y);ctx.lineTo(w-15,y);ctx.stroke()}let minX=-4,maxX=4,minY=-4,maxY=4;const X=x=>25+(x-minX)/(maxX-minX)*(w-45),Y=y=>h-25-(y-minY)/(maxY-minY)*(h-45);
points=seededPoints(Number(spread.value)/100*1.8);let a=Number(angle.value)*Math.PI/180;let ux=Math.cos(a),uy=Math.sin(a);
ctx.strokeStyle='#e7826d';ctx.lineWidth=2;ctx.setLineDash([7,5]);ctx.beginPath();ctx.moveTo(X(-4*ux),Y(-4*uy));ctx.lineTo(X(4*ux),Y(4*uy));ctx.stroke();ctx.setLineDash([]);
ctx.fillStyle='#4d8ab0';for(let p of points){ctx.beginPath();ctx.arc(X(p.x),Y(p.y),3.4,0,Math.PI*2);ctx.fill()}
let meanX=points.reduce((s,p)=>s+p.x,0)/points.length,meanY=points.reduce((s,p)=>s+p.y,0)/points.length;
let vx=0,vy=0,cov=0;points.forEach(p=>{let dx=p.x-meanX,dy=p.y-meanY;vx+=dx*dx;vy+=dy*dy;cov+=dx*dy});let total=vx+vy;let retained=points.reduce((s,p)=>{let proj=(p.x-meanX)*ux+(p.y-meanY)*uy;return s+proj*proj},0)/total;
$('variance').textContent=(retained*100).toFixed(1)+'%';$('angleOut').textContent=angle.value+'°';$('noiseOut').textContent=(Number(spread.value)/100).toFixed(2);
$('plotNote').textContent='Current direction captures '+(retained*100).toFixed(1)+'% of the total variance. Rotate toward the main diagonal to capture more.';
}
angle.addEventListener('input',renderPlot);spread.addEventListener('input',renderPlot);$('reset').addEventListener('click',()=>{angle.value=35;spread.value=35;renderPlot()});renderPlot();

const questions=[
{q:'What does the first principal component maximize?',o:['The number of features','The variance of the projected data','The number of class labels','The training accuracy'],a:1,e:'PC1 is the direction that captures the greatest possible variance in the data.'},
{q:'Does standard PCA use target labels to find components?',o:['Yes, always','Only for two classes','No; ordinary PCA is unsupervised','Only when features are standardized'],a:2,e:'Ordinary PCA is unsupervised: it uses feature values, not target labels.'},
{q:'Why might you standardize features before PCA?',o:['To make every feature normally distributed','To prevent large-scale features from dominating due to units','To remove every outlier','To guarantee better prediction accuracy'],a:1,e:'Standardization puts features on comparable scales; it does not make them normally distributed or guarantee accuracy.'},
{q:'If you keep fewer components, what is the main trade-off?',o:['Fewer dimensions but some information/variance may be lost','More dimensions and no information loss','The labels become numeric','The data cannot be plotted'],a:0,e:'Dimensionality reduction compresses the representation, usually at the cost of discarding some variance.'},
{q:'In a predictive pipeline, where should scaling and PCA be fitted?',o:['On the full dataset before splitting','On test data only','On training data only, then applied to held-out data','Separately on every row'],a:2,e:'Fit preprocessing on training data only to avoid information leakage; transform validation/test data with the fitted steps.'}
];let qi=0,score=0,answered=false,done=Array(questions.length).fill(false);
function showQuestion(){answered=false;let q=questions[qi];$('qCount').textContent=`QUESTION ${qi+1} OF ${questions.length}`;$('progressText').textContent=Math.round(qi/questions.length*100)+'% complete';$('progressFill').style.width=(qi/questions.length*100)+'%';$('question').textContent=q.q;$('feedback').textContent='';$('feedback').className='feedback';$('options').innerHTML='';q.o.forEach((opt,i)=>{let b=document.createElement('button');b.className='option';b.textContent=String.fromCharCode(65+i)+'. '+opt;b.addEventListener('click',()=>choose(i));$('options').appendChild(b)});$('nextQuestion').disabled=true;$('nextQuestion').textContent=qi===questions.length-1?'See results →':'Next question →';$('score').textContent=score+' / '+questions.length}
function choose(i){if(answered)return;answered=true;let q=questions[qi],opts=[...$('options').children];opts.forEach((b,j)=>{b.disabled=true;if(j===q.a)b.classList.add('correct');if(j===i&&i!==q.a)b.classList.add('wrong')});if(i===q.a){score++;$('feedback').className='feedback good';$('feedback').textContent='Correct. '+q.e}else{$('feedback').className='feedback bad';$('feedback').textContent='Not quite. '+q.e}done[qi]=true;$('score').textContent=score+' / '+questions.length;$('progressText').textContent=Math.round((qi+1)/questions.length*100)+'% complete';$('progressFill').style.width=((qi+1)/questions.length*100)+'%';$('nextQuestion').disabled=false}
$('nextQuestion').addEventListener('click',()=>{if(!answered)return;if(qi<questions.length-1){qi++;showQuestion()}else{ $('question').textContent=`Challenge complete: ${score} out of ${questions.length}`;$('options').innerHTML='';$('feedback').className='feedback';$('feedback').textContent=score===5?'Perfect score. You understand the core PCA ideas.':score>=3?'Good baseline. Review the explanations for the questions you missed.':'Review the field notes and try again.';$('nextQuestion').disabled=true;$('nextQuestion').textContent='Completed';$('progressFill').style.width='100%';$('progressText').textContent='100% complete';$('qCount').textContent='RESULTS'}});$('restartQuiz').addEventListener('click',()=>{qi=0;score=0;done.fill(false);showQuestion()});showQuestion();

// Small dependency-free PCA: standardize numeric columns, estimate eigenvectors by power iteration + deflation.
function pca(data){const n=data.length,p=data[0].length;let means=Array(p).fill(0),std=Array(p).fill(0);for(let row of data)row.forEach((v,j)=>means[j]+=v/n);for(let row of data)row.forEach((v,j)=>std[j]+=(v-means[j])**2);std=std.map(s=>Math.sqrt(s/(n-1))||1);let z=data.map(row=>row.map((v,j)=>(v-means[j])/std[j]));let cov=Array.from({length:p},()=>Array(p).fill(0));for(let i=0;i<p;i++)for(let j=0;j<p;j++){let s=0;for(let k=0;k<n;k++)s+=z[k][i]*z[k][j];cov[i][j]=s/(n-1)}let residual=cov.map(r=>r.slice()),comps=[],eigs=[];for(let c=0;c<p;c++){let v=Array(p).fill(1/Math.sqrt(p));for(let it=0;it<300;it++){let nv=residual.map(row=>row.reduce((s,x,j)=>s+x*v[j],0));let norm=Math.sqrt(nv.reduce((s,x)=>s+x*x,0));if(norm<1e-12)break;v=nv.map(x=>x/norm)}let ev=0;for(let i=0;i<p;i++)for(let j=0;j<p;j++)ev+=v[i]*residual[i][j]*v[j];if(!Number.isFinite(ev)||ev<1e-10)break;eigs.push(ev);comps.push(v);for(let i=0;i<p;i++)for(let j=0;j<p;j++)residual[i][j]-=ev*v[i]*v[j]}let total=eigs.reduce((a,b)=>a+b,0);return {means,std,eigs,ratios:eigs.map(e=>e/total),components:comps}}
function parseCSV(txt){let lines=txt.trim().split(/\r?\n/);let header=lines.shift().split(',');let rows=[];for(let line of lines){let cells=line.split(',');if(cells.length<header.length){continue}let nums=cells.slice(0,4).map(Number);if(nums.every(Number.isFinite))rows.push(nums)}return {header:header.slice(0,4),rows}}
const fallback=`sepal_length,sepal_width,petal_length,petal_width
5.1,3.5,1.4,0.2
4.9,3.0,1.4,0.2
4.7,3.2,1.3,0.2
4.6,3.1,1.5,0.2
5.0,3.6,1.4,0.2
5.4,3.9,1.7,0.4
4.6,3.4,1.4,0.3
5.0,3.4,1.5,0.2
7.0,3.2,4.7,1.4
6.4,3.2,4.5,1.5
6.9,3.1,4.9,1.5
5.5,2.3,4.0,1.3
6.5,2.8,4.6,1.5
5.7,2.8,4.5,1.3
6.3,3.3,6.0,2.5
5.8,2.7,5.1,1.9
7.1,3.0,5.9,2.1
6.3,2.9,5.6,1.8
6.5,3.0,5.8,2.2
7.6,3.0,6.6,2.1`;
function showPCA(parsed,source){if(parsed.rows.length<4)throw Error('The CSV did not contain enough numeric observations.');let result=pca(parsed.rows);$('rows').textContent=parsed.rows.length;$('sourceLabel').textContent=source;$('pcaStatus').textContent='Calculated from '+parsed.rows.length+' observations';$('featureStats').innerHTML='';parsed.header.forEach((name,j)=>{let tr=document.createElement('tr');tr.innerHTML=`<td>${name}</td><td>${result.means[j].toFixed(3)}</td><td>${result.std[j].toFixed(3)}</td>`;$('featureStats').appendChild(tr)});$('varianceBars').innerHTML='';result.ratios.forEach((r,i)=>{let row=document.createElement('div');row.className='bar-row';row.innerHTML=`<span>PC${i+1}</span><div class="bar-track"><div class="bar-fill" style="width:${(r*100).toFixed(2)}%"></div></div><span class="pct">${(r*100).toFixed(1)}%</span>`;$('varianceBars').appendChild(row)});let cum=0;result.ratios.forEach(r=>cum+=r);let total=result.ratios.slice(0,2).reduce((a,b)=>a+b,0);let note=document.createElement('p');note.className='small';note.textContent=`PC1 + PC2 explain ${(total*100).toFixed(1)}% of the variance in this standardized dataset.`;$('varianceBars').appendChild(note)}
$('loadData').addEventListener('click',async()=>{let btn=$('loadData');btn.disabled=true;btn.textContent='Loading…';$('dataStatus').textContent='Requesting UCI dataset…';try{const url='https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data';const res=await fetch(url,{cache:'no-store'});if(!res.ok)throw Error('HTTP '+res.status);const txt=await res.text();const lines=txt.trim().split(/\r?\n/).filter(x=>x.trim());const rows=[];for(let line of lines){const c=line.split(',');if(c.length>=5){const nums=c.slice(0,4).map(Number);if(nums.every(Number.isFinite))rows.push(nums)}}if(rows.length<100)throw Error('Unexpected CSV format');showPCA({header:['sepal_length','sepal_width','petal_length','petal_width'],rows},'Live UCI CSV');$('dataStatus').textContent='Loaded live source successfully.'}catch(err){try{const parsed=parseCSV(fallback);showPCA(parsed,'Built-in fallback');$('dataStatus').textContent='Live source unavailable ('+err.message+'). Loaded fallback sample instead.'}catch(e){$('dataStatus').textContent='Could not load data. '+e.message}}finally{btn.disabled=false;btn.textContent='Load live CSV'}});
})();