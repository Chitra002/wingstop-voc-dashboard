# -*- coding: utf-8 -*-
import pandas as pd, json, re

df = pd.read_csv('wingstop_reviews_analyzed.csv')
df['reviewDate'] = pd.to_datetime(df['reviewDate'], errors='coerce')
df['ym'] = df['reviewDate'].dt.strftime('%Y-%m')
df['theme'] = df['theme'].fillna('Unclassified')

recs = []
for _, r in df.iterrows():
    recs.append({
        "c": str(r['reviewersCountry']) if pd.notna(r['reviewersCountry']) else "Unknown",
        "r": int(r['reviewRatingScore']) if pd.notna(r['reviewRatingScore']) else None,
        "p": int(r['predicted_star']) if pd.notna(r['predicted_star']) else None,
        "s": str(r['sentiment_v2']),
        "t": str(r['theme']),
        "ym": r['ym'] if pd.notna(r['ym']) else None,
        "m": bool(r['rating_match']),
    })

# short representative sample per theme for rich hover
samp = {}
for t, g in df.groupby('theme'):
    gg = g[g['reviewRatingScore'] <= 2]
    src = gg if len(gg) else g
    txt = str(src.iloc[0].get('reviewTitle') or src.iloc[0].get('full_text') or '')
    txt = re.sub(r'\s+', ' ', txt).strip()
    txt = ''.join(ch for ch in txt if ord(ch) < 128)[:70]
    samp[t] = txt

data_json = json.dumps(recs, separators=(',', ':'))
samp_json = json.dumps(samp, ensure_ascii=True)

html = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Wingstop Voice of the Guest - Review Analytics</title>
<script src="plotly.min.js"></script>
<style>
:root{--blue:#0a7a52;--blue-d:#00684a;--lgreen:#6fb24a;--amber:#e8a13a;--amber-d:#c87812;--panel:#fff;--panel2:#f4f7fb;
--txt:#1f2933;--mut:#66727f;--line:#dfe6ee;}
*{box-sizing:border-box;font-family:'Segoe UI',system-ui,Arial,sans-serif}
body{margin:0;background:#eef2f7;color:var(--txt)}
.top{background:linear-gradient(90deg,#00513a,#0a7a52);padding:14px 26px;border-bottom:3px solid var(--amber);
display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;color:#fff}
.top h1{margin:0;font-size:19px} .top h1 .g{color:#ffd47e}
.brand{display:flex;align-items:center;gap:16px}
.top .sub{color:#d6e2f3;font-size:12.5px;margin-top:3px}
.bar{display:flex;gap:14px;flex-wrap:wrap;padding:14px 26px;background:var(--panel);border-bottom:1px solid var(--line);align-items:flex-end}
.bar label{display:block;font-size:11px;color:var(--mut);margin-bottom:4px;text-transform:uppercase;letter-spacing:.5px}
.bar select{background:#fff;color:var(--txt);border:1px solid var(--line);border-radius:7px;padding:7px 10px;font-size:13px;min-width:140px}
.bar button{background:var(--blue);color:#fff;border:0;border-radius:7px;padding:8px 16px;font-size:13px;cursor:pointer;font-weight:600}
.bar button.clear{background:#fff;border:1px solid var(--line);color:var(--mut)}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;padding:18px 26px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;position:relative;overflow:hidden;box-shadow:0 1px 3px rgba(31,79,147,.06)}
.kpi:before{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--blue)}
.kpi .v{font-size:30px;font-weight:700;line-height:1;color:#00684a}
.kpi .l{color:var(--mut);font-size:12px;margin-top:7px;text-transform:uppercase;letter-spacing:.5px}
.kpi.red:before{background:var(--amber-d)} .kpi.red .v{color:var(--amber-d)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:6px 26px 26px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px 6px;box-shadow:0 1px 3px rgba(31,79,147,.06)}
.card h3{margin:0 0 2px;font-size:14px;color:#00684a} .card .h{color:var(--mut);font-size:11.5px;margin-bottom:6px}
.full{grid-column:1/3}
.note{padding:0 26px 30px;color:var(--txt);font-size:12px}
.tag{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:20px;padding:2px 10px;margin:2px;font-size:11px}
</style></head><body>
<div class="top">
 <div class="brand">
  <img src="wingstop_logo.png" alt="Wingstop" style="height:82px;display:block"
   onerror="this.style.display='none';var w=document.getElementById('wmark');if(w)w.style.display='block';">
  <svg id="wmark" style="display:none" width="184" height="42" viewBox="0 0 184 42" xmlns="http://www.w3.org/2000/svg" aria-label="Wingstop">
   <text x="0" y="30" font-family="Segoe UI, Arial, sans-serif" font-size="30" font-weight="800" letter-spacing="-1.2" fill="#ffffff">wingstop</text>
   <path d="M3 35 Q 92 44 181 33" stroke="#e8a13a" stroke-width="3.2" fill="none" stroke-linecap="round"/>
   <circle cx="181" cy="33" r="2.6" fill="#e8a13a"/>
  </svg>
  <div><h1><span class="g">Voice of the Guest</span> - Review Analytics</h1>
  <div class="sub">750 Trustpilot reviews | US + UK + 13 markets | NLP sentiment + theme classification | model validated at 80% rating agreement</div></div>
 </div>
 <div class="sub">Built by Chitra Dubey - demo on live scraped data</div>
</div>
<div class="bar">
 <div><label>Country</label><select id="fCountry"><option value="">All countries</option></select></div>
 <div><label>Sentiment</label><select id="fSent"><option value="">All sentiment</option><option>negative</option><option>neutral</option><option>positive</option></select></div>
 <div><label>Theme</label><select id="fTheme"><option value="">All themes</option></select></div>
 <button onclick="applyF()">Apply</button>
 <button class="clear" onclick="clearF()">Reset</button>
 <div id="fcount" style="margin-left:auto;color:var(--mut);font-size:12px;align-self:center"></div>
</div>
<div class="kpis" id="kpis"></div>
<div class="grid">
 <div class="card full"><h3>Rolling timeline - market sentiment by quarter (press Play)</h3><div class="h">Bubble = a market each quarter. X = avg star rating, Y = review volume, bubble size = negative-review count. Hit Play to watch the markets move over time.</div><div id="cPlay" style="height:340px"></div></div>
 <div class="card"><h3>Sentiment waffle (current view)</h3><div class="h">Each square = 1% of reviews in view. Amber = negative, grey = neutral, green = positive. Filter to see it shift.</div><div id="cWaffle" style="height:300px"></div></div>
 <div class="card"><h3>Pain points ranked by damage</h3><div class="h">Sorted by severity - worst avg rating at top. Bar length = how often the theme is mentioned. Hover for a sample complaint.</div><div id="cTheme" style="height:300px"></div></div>
 <div class="card"><h3>Theme x Market heatmap</h3><div class="h">Where each pain point concentrates. Refunds/Manager is overwhelmingly a US issue.</div><div id="cHeat" style="height:300px"></div></div>
 <div class="card"><h3>Sentiment mix</h3><div class="h">NLP sentiment (RoBERTa). Negative skew is expected on Trustpilot - the signal is in the themes.</div><div id="cSent" style="height:300px"></div></div>
 <div class="card full"><h3>Charts on charts - volume &amp; average rating over time</h3><div class="h">Monthly review volume (bars) against average star rating (line) on a second axis. Watch the slope, not the level.</div><div id="cTrend" style="height:300px"></div></div>
 <div class="card"><h3>US vs UK - the global contrast</h3><div class="h">Sentiment by market. The US skews far more negative than the UK.</div><div id="cCountry" style="height:300px"></div></div>
 <div class="card"><h3>Star rating distribution</h3><div class="h">Actual reviewer ratings, 1-5 stars.</div><div id="cRating" style="height:300px"></div></div>
 <div class="card full"><h3>Model validation - predicted vs actual stars</h3><div class="h">NLP-predicted star vs reviewer's actual star. A tight diagonal = a trustworthy model.</div><div id="cConf" style="height:320px"></div></div>
</div>
<div class="note">
 <b>Read in 10 seconds:</b>
 <span class="tag">Refunds/Manager = #1 most damaging theme (avg 1.09 stars)</span>
 <span class="tag">120 of 150 refund complaints are US</span>
 <span class="tag">US 310 neg / 137 pos vs UK 115 / 120</span>
 <span class="tag">0 of 750 reviews got a company response</span>
 <span class="tag">Model agrees with reviewers 80% of the time</span>
 <br><br><b>Recommendation:</b> a refund/manager-escalation playbook in high-volume US markets, route those guests into a Club Wingstop recovery offer, and start responding to reviews - a 0% response rate is leaving recoverable guests on the table.
</div>
<script>
const RAW = __DATA__;
const SAMP = __SAMP__;
const COLORS={negative:'#e8a13a',neutral:'#b3ada4',positive:'#6fb24a'};
const PANEL='#ffffff',GRID='#e6ecf3',TXT='#1f2933',MUT='#66727f',BLUE='#0a7a52',BLUE_D='#00684a';
const baseLayout={paper_bgcolor:PANEL,plot_bgcolor:PANEL,font:{color:TXT,size:12},margin:{t:10,r:14,b:40,l:48},
 xaxis:{gridcolor:GRID,zerolinecolor:GRID},yaxis:{gridcolor:GRID,zerolinecolor:GRID},showlegend:false};
const CFG={displayModeBar:false,responsive:true};

const cCounts={}; RAW.forEach(r=>cCounts[r.c]=(cCounts[r.c]||0)+1);
function uniq(k){return [...new Set(RAW.map(r=>r[k]).filter(x=>x&&x!=='Unknown'))].sort();}
uniq('c').sort((a,b)=>cCounts[b]-cCounts[a]).forEach(c=>{let o=document.createElement('option');o.value=c;o.text=c+' ('+cCounts[c]+')';fCountry.add(o);});
uniq('t').forEach(t=>{let o=document.createElement('option');o.value=t;o.text=t;fTheme.add(o);});

function curF(){return {c:fCountry.value,s:fSent.value,t:fTheme.value};}
function filt(){const f=curF();return RAW.filter(r=>(!f.c||r.c===f.c)&&(!f.s||r.s===f.s)&&(!f.t||r.t===f.t));}
function clearF(){fCountry.value='';fSent.value='';fTheme.value='';applyF();}
function applyF(){render();}
function kpi(v,l,cls){return '<div class="kpi '+(cls||'')+'"><div class="v">'+v+'</div><div class="l">'+l+'</div></div>';}
function qof(ym){if(!ym)return null;const a=ym.split('-');return a[0]+'Q'+Math.ceil(Number(a[1])/3);}

function render(){
 const d=filt();
 document.getElementById('fcount').textContent=d.length+' reviews in view';
 const n=d.length||1;
 const avg=d.reduce((a,r)=>a+(r.r||0),0)/n;
 const neg=d.filter(r=>r.s==='negative').length;
 const match=d.filter(r=>r.m).length;
 const ctys=new Set(d.map(r=>r.c)).size;
 document.getElementById('kpis').innerHTML=
  kpi(d.length,'Reviews in view')+kpi(avg.toFixed(2)+'★','Avg star rating',avg<3?'red':'')+
  kpi(Math.round(neg/n*100)+'%','Negative sentiment','red')+
  kpi(Math.round(match/n*100)+'%','Model agreement')+kpi(ctys,'Markets');

 // ---- Rolling timeline (animated bubble / play axis) ----
 const topMk=Object.entries(cCounts).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0]).filter(c=>d.some(r=>r.c===c));
 const pal={}; ['#2e8b57','#e8a13a','#8cc084'].forEach((col,i)=>{if(topMk[i])pal[topMk[i]]=col;});
 const qmap={}; d.forEach(r=>{const q=qof(r.ym); if(q){(qmap[q]=qmap[q]||[]).push(r);}});
 const quarters=Object.keys(qmap).sort().slice(-8);
 let gmaxY=1,gmaxNeg=1;
 quarters.forEach(q=>{const rows=qmap[q]||[]; topMk.forEach(m=>{const mr=rows.filter(r=>r.c===m);
   if(mr.length>gmaxY)gmaxY=mr.length; const ng=mr.filter(r=>r.s==='negative').length; if(ng>gmaxNeg)gmaxNeg=ng;});});
 const SREF=2.0*gmaxNeg/(34*34);
 function frameTrace(q){
  const rows=qmap[q]||[],xs=[],ys=[],sz=[],tx=[],co=[];
  topMk.forEach(m=>{const mr=rows.filter(r=>r.c===m); if(!mr.length)return;
   xs.push(mr.reduce((a,r)=>a+(r.r||0),0)/mr.length); ys.push(mr.length);
   sz.push(mr.filter(r=>r.s==='negative').length); tx.push(m); co.push(pal[m]||'#888');});
  return {x:xs,y:ys,text:tx,mode:'markers+text',type:'scatter',textposition:'middle right',cliponaxis:false,
   marker:{size:sz,sizemode:'area',sizeref:SREF,sizemin:10,color:co,line:{color:'#fff',width:1.5},opacity:.85},
   textfont:{size:12,color:BLUE_D},
   hovertemplate:'<b>%{text}</b><br>Avg rating %{x:.2f}★<br>Reviews %{y}<br>Negative %{marker.size}<extra></extra>'};
 }
 if(quarters.length>=2){
  const frames=quarters.map(q=>({name:q,data:[frameTrace(q)]}));
  const lay={...baseLayout,margin:{t:10,r:30,b:70,l:50},hovermode:'closest',
   xaxis:{title:'Avg star rating',range:[0.5,5.5],gridcolor:GRID},yaxis:{title:'Review volume',gridcolor:GRID,range:[0,gmaxY*1.25]},
   updatemenus:[{type:'buttons',showactive:false,x:0,xanchor:'right',y:-0.18,yanchor:'top',direction:'left',
     buttons:[{label:'▶ Play',method:'animate',args:[null,{frame:{duration:900,redraw:true},transition:{duration:350},fromcurrent:true}]},
              {label:'❚❚ Pause',method:'animate',args:[[null],{mode:'immediate',frame:{duration:0,redraw:false},transition:{duration:0}}]}]}],
   sliders:[{active:0,x:0.12,len:0.85,pad:{t:35,b:0},currentvalue:{prefix:'Quarter: ',font:{color:BLUE_D,size:13}},
     steps:quarters.map(q=>({label:q,method:'animate',args:[[q],{mode:'immediate',frame:{duration:0,redraw:true},transition:{duration:0}}]}))}]};
  Plotly.newPlot('cPlay',[frameTrace(quarters[0])],lay,CFG).then(()=>Plotly.addFrames('cPlay',frames));
 } else {
  Plotly.react('cPlay',[frameTrace(quarters[0]||'')],{...baseLayout,xaxis:{title:'Avg star rating',range:[0.5,5.5]},yaxis:{title:'Review volume'}},CFG);
 }

 // ---- Waffle ----
 const sc={negative:0,neutral:0,positive:0}; d.forEach(r=>sc[r.s]++);
 const nn=Math.round(sc.negative/n*100), nu=Math.round(sc.neutral/n*100);
 let cells=[]; for(let i=0;i<100;i++)cells.push(i<nn?0:(i<nn+nu?1:2));
 let z=[]; for(let row=9;row>=0;row--)z.push(cells.slice(row*10,row*10+10));
 Plotly.react('cWaffle',[{type:'heatmap',z:z,xgap:3,ygap:3,zmin:0,zmax:2,showscale:false,hoverinfo:'skip',
   colorscale:[[0,'#e8a13a'],[0.33,'#e8a13a'],[0.34,'#b3ada4'],[0.66,'#b3ada4'],[0.67,'#6fb24a'],[1,'#6fb24a']]}],
   {...baseLayout,margin:{t:6,r:6,b:6,l:6},xaxis:{visible:false},yaxis:{visible:false,scaleanchor:'x'}},CFG);

 // ---- Theme bar with rich hover ----
 const tg={}; d.forEach(r=>{if(r.t&&r.t!=='Unclassified')(tg[r.t]=tg[r.t]||[]).push(r.r||0);});
 let tr=Object.entries(tg).map(([t,a])=>({t,n:a.length,avg:a.reduce((x,y)=>x+y,0)/a.length})).sort((a,b)=>b.avg-a.avg);
 const avgs=tr.map(r=>r.avg); let amin=Math.min.apply(null,avgs), amax=Math.max.apply(null,avgs);
 if(amax-amin<0.05)amax=amin+0.05;
 Plotly.react('cTheme',[{type:'bar',orientation:'h',x:tr.map(r=>r.n),y:tr.map(r=>r.t),
   marker:{color:tr.map(r=>r.avg),colorscale:[[0,'#7a2e00'],[0.5,'#d9821a'],[1,'#f4c88a']],cmin:amin,cmax:amax,
    colorbar:{title:'avg★',thickness:10,len:.7,tickvals:[amin,(amin+amax)/2,amax],
     ticktext:[amin.toFixed(2),((amin+amax)/2).toFixed(2),amax.toFixed(2)],tickfont:{color:MUT,size:9},titlefont:{color:MUT,size:10}}},
   text:tr.map(r=>r.n+' ('+r.avg.toFixed(2)+'★)'),textposition:'auto',textfont:{color:'#fff',size:11},
   customdata:tr.map(r=>[r.avg,SAMP[r.t]||'']),
   hovertemplate:'<b>%{y}</b><br>Mentions: %{x}<br>Avg rating: %{customdata[0]:.2f}★<br>e.g. "%{customdata[1]}..."<extra></extra>'}],
   {...baseLayout,margin:{t:6,r:10,b:30,l:110}},CFG);

 // ---- Heatmap theme x market ----
 const themes=uniq('t').filter(t=>t!=='Unclassified').sort(function(a,b){return d.filter(r=>r.t===a).length - d.filter(r=>r.t===b).length;});
 const z2=themes.map(t=>topMk.map(c=>d.filter(r=>r.t===t&&r.c===c).length));
 Plotly.react('cHeat',[{type:'heatmap',x:topMk,y:themes,z:z2,colorscale:[[0,'#f1f7f0'],[0.5,'#9ccc8f'],[1,'#2e8b57']],
   text:z2,texttemplate:'%{text}',textfont:{color:'#1f2933',size:11},
   hovertemplate:'%{y} in %{x}: %{z} reviews<extra></extra>',showscale:false}],
   {...baseLayout,margin:{t:6,r:10,b:30,l:110},xaxis:{type:'category',gridcolor:GRID},yaxis:{type:'category',gridcolor:GRID,automargin:true}},CFG);

 // ---- Sentiment donut ----
 Plotly.react('cSent',[{type:'pie',hole:.62,labels:['negative','neutral','positive'],values:[sc.negative,sc.neutral,sc.positive],
   marker:{colors:['#e8a13a','#9aa7b4','#6fb24a']},textinfo:'label+percent',textfont:{color:'#fff',size:12},sort:false,
   hovertemplate:'%{label}: %{value} (%{percent})<extra></extra>'}],
   {...baseLayout,margin:{t:6,r:6,b:6,l:6}},CFG);

 // ---- Charts on charts (combo) ----
 const mg={}; d.forEach(r=>{if(r.ym){if(!mg[r.ym])mg[r.ym]={n:0,sum:0};mg[r.ym].n++;mg[r.ym].sum+=(r.r||0);}});
 const months=Object.keys(mg).sort().slice(-24);
 Plotly.react('cTrend',[
   {type:'bar',x:months,y:months.map(m=>mg[m].n),name:'Volume',marker:{color:'#8cc084'},yaxis:'y',
    hovertemplate:'%{x}<br>%{y} reviews<extra></extra>'},
   {type:'scatter',mode:'lines+markers',x:months,y:months.map(m=>mg[m].sum/mg[m].n),name:'Avg rating',
    line:{color:'#e8a13a',width:3},marker:{size:6},yaxis:'y2',hovertemplate:'%{x}<br>Avg %{y:.2f}★<extra></extra>'}],
   {...baseLayout,showlegend:true,legend:{orientation:'h',y:1.12,font:{size:10}},margin:{t:24,r:46,b:50,l:44},
    xaxis:{gridcolor:GRID,tickangle:-45,tickfont:{size:9}},yaxis:{gridcolor:GRID,title:'Volume'},
    yaxis2:{overlaying:'y',side:'right',range:[1,5],title:'Avg★',gridcolor:'rgba(0,0,0,0)'}},CFG);

 // ---- Country stacked ----
 const series=['negative','neutral','positive'].map(s=>({name:s,type:'bar',x:topMk,
   y:topMk.map(c=>d.filter(r=>r.c===c&&r.s===s).length),marker:{color:COLORS[s]},
   hovertemplate:'%{x} - '+s+': %{y}<extra></extra>'}));
 Plotly.react('cCountry',series,{...baseLayout,barmode:'stack',showlegend:true,
   legend:{orientation:'h',y:1.12,font:{size:10}},margin:{t:24,r:10,b:34,l:46},
   xaxis:{type:'category',gridcolor:GRID},yaxis:{type:'linear',gridcolor:GRID,title:'Reviews'}},CFG);

 // ---- Rating distribution ----
 const rc=[1,2,3,4,5].map(s=>d.filter(r=>r.r===s).length);
 Plotly.react('cRating',[{type:'bar',orientation:'v',x:['1★','2★','3★','4★','5★'],y:rc,
   marker:{color:['#c8780f','#e8a13a','#cdbb6a','#a9d18e','#2e8b57']},text:rc,textposition:'outside',
   cliponaxis:false,textfont:{color:'#1f2933',size:12},hovertemplate:'%{x}: %{y} reviews<extra></extra>'}],
   {...baseLayout,margin:{t:16,r:10,b:30,l:46},xaxis:{type:'category',gridcolor:GRID},yaxis:{type:'linear',gridcolor:GRID}},CFG);

 // ---- Confusion ----
 const z3=[1,2,3,4,5].map(p=>[1,2,3,4,5].map(a=>d.filter(r=>r.p===p&&r.r===a).length));
 Plotly.react('cConf',[{type:'heatmap',x:['1','2','3','4','5'],y:['1','2','3','4','5'],z:z3,
   colorscale:[[0,'#f1f7f0'],[0.4,'#bfe0b0'],[1,'#5aa86a']],text:z3,texttemplate:'%{text}',
   textfont:{color:'#1f2933',size:10},hovertemplate:'Predicted %{y}, Actual %{x}: %{z}<extra></extra>',showscale:false}],
   {...baseLayout,margin:{t:6,r:10,b:40,l:46},xaxis:{title:'Actual star',gridcolor:GRID},yaxis:{title:'Predicted star',gridcolor:GRID}},CFG);
}
render();
if(location.hash==='#v'){setTimeout(function(){var e=document.getElementById('cTheme');if(e)e.scrollIntoView({block:'start'});},2200);}
</script></body></html>"""
html = html.replace("__DATA__", data_json).replace("__SAMP__", samp_json)
with open("Wingstop_VoG_Dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)
print("Saved Wingstop_VoG_Dashboard.html  (", len(html), "bytes )")
