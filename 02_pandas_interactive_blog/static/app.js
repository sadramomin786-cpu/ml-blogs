(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  let rawRows = [];
  let cityName = 'Mumbai';
  const fields = ['temperature_2m','relative_humidity_2m','precipitation','wind_speed_10m'];
  const fmt = (n, digits=1) => Number.isFinite(Number(n)) ? Number(n).toFixed(digits) : '—';
  function visibleRows() {
    const min = Number($('minTemp').value);
    const sort = $('sortBy').value;
    return rawRows.filter(r => Number(r.temperature_2m) >= min).slice().sort((a,b) => {
      if (sort === 'time') return String(a.time).localeCompare(String(b.time));
      return Number(a[sort] ?? 0) - Number(b[sort] ?? 0);
    });
  }
  function render() {
    const rows = visibleRows();
    $('recordCount').textContent = rows.length;
    const avg = (key) => rows.length ? rows.reduce((s,r)=>s+Number(r[key]||0),0)/rows.length : NaN;
    $('meanTemp').textContent = Number.isFinite(avg('temperature_2m')) ? `${fmt(avg('temperature_2m'))} °C` : '—';
    $('maxTemp').textContent = rows.length ? `${fmt(Math.max(...rows.map(r=>Number(r.temperature_2m))))} °C` : '—';
    $('meanHumidity').textContent = Number.isFinite(avg('relative_humidity_2m')) ? `${fmt(avg('relative_humidity_2m'),0)}%` : '—';
    const body = $('weatherRows');
    if (!rows.length) { body.innerHTML = '<tr><td colspan="5" class="empty">No rows match this filter.</td></tr>'; return; }
    body.replaceChildren();
    rows.forEach(r => {
      const tr = document.createElement('tr');
      [r.time,fmt(r.temperature_2m),fmt(r.relative_humidity_2m,0),fmt(r.precipitation,2),fmt(r.wind_speed_10m)].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.appendChild(td);});
      body.appendChild(tr);
    });
  }
  async function load() {
    const parts = $('city').value.split(',');
    const [lat,lon,...name] = parts; cityName = name.join(',');
    const url = `https://api.open-meteo.com/v1/forecast?latitude=${encodeURIComponent(lat)}&longitude=${encodeURIComponent(lon)}&hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m&forecast_days=3&timezone=auto`;
    $('loadBtn').disabled = true; $('status').className = 'status'; $('status').textContent = 'Fetching the latest forecast…';
    try {
      const response = await fetch(url, {headers:{'Accept':'application/json'}});
      if (!response.ok) throw new Error(`Weather API returned HTTP ${response.status}.`);
      const data = await response.json();
      if (!data.hourly || !Array.isArray(data.hourly.time)) throw new Error('The API response did not contain hourly records.');
      rawRows = data.hourly.time.map((time,i)=>({time,temperature_2m:data.hourly.temperature_2m?.[i],relative_humidity_2m:data.hourly.relative_humidity_2m?.[i],precipitation:data.hourly.precipitation?.[i],wind_speed_10m:data.hourly.wind_speed_10m?.[i]})).filter(r=>fields.every(k=>r[k]!==undefined && r[k]!==null));
      if (!rawRows.length) throw new Error('No complete weather rows were returned.');
      render(); $('csvBtn').disabled = false;
      $('status').textContent = `${rawRows.length} hourly forecast records loaded for ${cityName}. Forecast updated from Open-Meteo; times use the selected location's time zone.`;
    } catch (err) {
      $('status').className = 'status error';
      $('status').textContent = `Could not load live data: ${err.message} Check your internet connection and try again. If opened as a local file, use a static host such as Netlify or GitHub Pages.`;
    } finally { $('loadBtn').disabled = false; }
  }
  function downloadCSV() {
    const rows = visibleRows(); if (!rows.length) return;
    const cols = ['time',...fields];
    const quote = v => `"${String(v ?? '').replaceAll('"','""')}"`;
    const csv = [cols.join(','),...rows.map(r=>cols.map(k=>quote(r[k])).join(','))].join('\r\n');
    const blob = new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8;'});
    const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href=url; a.download=`${cityName.toLowerCase().replace(/[^a-z0-9]+/g,'-')}-weather.csv`; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
  }
  $('loadBtn').addEventListener('click',load); $('csvBtn').addEventListener('click',downloadCSV);
  $('minTemp').addEventListener('input',()=>{if(rawRows.length)render();}); $('sortBy').addEventListener('change',()=>{if(rawRows.length)render();});
  const quiz = [
    {q:'Which Pandas function reads a CSV file?',a:['pd.open_csv()','pd.read_csv()','pd.load_table()','pd.import()'],correct:1,why:'pd.read_csv() reads a comma-separated file into a DataFrame.'},
    {q:'What does df.head() show by default?',a:['Last five rows','Only column names','First five rows','Only missing values'],correct:2,why:'head() previews the first five rows by default.'},
    {q:'Which expression filters rows where temperature is above 30?',a:['df[temperature > 30]','df[df["temperature"] > 30]','df.filter(30)','df > rows(30)'],correct:1,why:'A Boolean condition inside df[...] selects matching rows.'},
    {q:'Which method gives a quick statistical summary of numeric columns?',a:['df.describe()','df.summary()','df.stats()','df.overview()'],correct:0,why:'describe() reports count, mean, standard deviation, quartiles, and range.'},
    {q:'What does groupby("city").mean() usually do?',a:['Sorts cities alphabetically only','Deletes duplicate cities','Calculates the mean for each city group','Converts cities to numbers'],correct:2,why:'groupby splits rows into groups, then mean calculates group-wise averages.'}
  ];
  let qIndex=0, score=0, locked=false;
  function showQuestion(){
    locked=false; const q=quiz[qIndex]; $('roundLabel').textContent=`QUESTION ${qIndex+1} OF ${quiz.length}`; $('score').textContent=score; $('progressBar').style.width=`${(qIndex+1)/quiz.length*100}%`; $('question').textContent=q.q; $('feedback').textContent=''; $('nextBtn').disabled=true; $('nextBtn').textContent=qIndex===quiz.length-1?'See final score →':'Next question →';
    const box=$('answers');box.replaceChildren(); q.a.forEach((answer,i)=>{const b=document.createElement('button');b.className='answer';b.textContent=answer;b.addEventListener('click',()=>choose(i));box.appendChild(b);});
  }
  function choose(choice){if(locked)return;locked=true;const q=quiz[qIndex];const buttons=[...$('answers').children];buttons.forEach((b,i)=>{b.disabled=true;if(i===q.correct)b.classList.add('correct');else if(i===choice)b.classList.add('wrong');});if(choice===q.correct)score+=10;$('score').textContent=score;$('feedback').textContent=(choice===q.correct?'Correct! +10 points. ':'Not quite. ')+q.why;$('nextBtn').disabled=false;}
  $('nextBtn').addEventListener('click',()=>{if(!locked)return;if(qIndex<quiz.length-1){qIndex++;showQuestion();}else{ $('roundLabel').textContent='CHALLENGE COMPLETE';$('question').textContent=`Final score: ${score} / ${quiz.length*10}`;$('answers').replaceChildren();$('feedback').textContent=score>=40?'Strong data instincts. Try the live dataset and explain your analysis.':'Review the lessons, then take the challenge again.';$('nextBtn').textContent='Play again ↻';$('nextBtn').disabled=false;$('nextBtn').onclick=()=>{qIndex=0;score=0;$('nextBtn').onclick=null;showQuestion();};}});
  showQuestion();
})();
