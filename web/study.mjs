import {$,num,el,link,action,state,saveCsv} from './explore.mjs';
const months='January February March April May June July August September October November December'.split(' ');
const ratio=(n,d)=>n==null||!d?null:100*n/d;
const percent=x=>x==null?'—':x.toFixed(2)+'%';
const views={mobile:'Mobile',desktop:'Desktop',Windows:'Windows',Android:'Android',iOS:'iOS',Macintosh:'Macintosh',Linux:'Linux', 'Chrome OS':'Chrome OS'};
export function start(data,params){
  $('study').innerHTML=`
  <div class="sheet">
  <div class="eyebrow">2025 · Canada.ca & US federal websites</div>
  <h2>When did mobile take the lead?</h2>
  <p>Compare the monthly mix on Canada.ca with sites participating in the US Digital Analytics Program. Try a single department, switch to Linux, or look for a change as tax season approaches.</p>
  <div class="controls-grid"><label>US group<select id="agency"></select></label><label>Device or system<select id="dimension"></select></label></div>
  <div class="tools" id="traffic-presets"></div>
  <div class="legend-traffic"><strong>Canada.ca · share of visits</strong><strong>US · share of active-user counts</strong></div>
  <div id="months-compare"></div><p class="note" id="scale-note"></p>
  <div id="compare-text" class="story" aria-live="polite"></div>
  <div class="tools"><a id="study-share">Link to this month</a><button id="export-world">Save monthly figures</button></div>
  </div>
  <div class="sheet">
  <h3>How did visits begin?</h3>
  <p>Explore the reported routes to each set of sites. Each list has its own labels. A visit can receive more than one referrer label in the Canadian report. The two lists cannot be matched one for one.</p>
  <div class="two" id="channels"></div>
  <p class="note">Bar lengths are relative to the largest entry in their own list. Canada covers January to December 2025. The US previous-calendar-year return filters some unassigned channels. These are channel counts, not unique visitors or total national traffic.</p>
  </div>
  <div class="sheet">
  <h3>What the two panels count</h3>
  <p>Canada divides monthly visits for the chosen category by all Canada.ca visits. US bars divide each GA4 category’s active-user count by the sum of the reported categories in its own monthly file. One person can use several devices or systems. Neither series counts a population.</p>
  <p>Coverage, analytics methods, sample sizes and bot filtering differ. Changes in participating sites can change the mix. Gaps mean a category was absent from the return. Linux includes only the exact US Linux category and Canadian GNU/Linux label.</p>
  <p class="note">Saved December 2026. For monthly reports we kept only rows labelled 2025. Month boundaries in the US annual downloads may be partial. Publisher links below are rolling releases. The saved values stay fixed.</p>
  <div class="tools" id="traffic-source"></div>
  <p class="note">Adapted from Employment and Social Development Canada under the <a href="https://open.canada.ca/en/open-government-licence-canada">Open Government Licence – Canada</a> and the US General Services Administration’s <a href="https://analytics.usa.gov/about/">Digital Analytics Program</a>.</p></div>`;
  const agency=$('agency'),measure=$('dimension');
  for(const [k,d] of Object.entries(data.agencies))agency.add(new Option(d.title,k));
  for(const [k,v] of Object.entries(views))measure.add(new Option(v,k));
  if(Object.hasOwn(data.agencies,params.get('groupUS')))agency.value=params.get('groupUS');
  if(Object.hasOwn(views,params.get('metricUS')))measure.value=params.get('metricUS');
  let index=+params.get('monthUS')-1;
  if(!Number.isInteger(index)||index<0||index>11)index=3;
  for(const [label,id,k,i] of [['Tax season','treasury','mobile',3],['Linux at NASA','national-aeronautics-space-administration','Linux',6],['Postal websites','postal-service','desktop',11],['All US sites','live','mobile',0]]){
    if(data.agencies[id])$('traffic-presets').append(action(label,()=>{agency.value=id;measure.value=k;index=i;draw()}));
  }
  function draw(){
    const id=agency.value,us=data.agencies[id],key=measure.value,device=['mobile','desktop'].includes(key),denom=us[device?'devices':'os'];
    const ca=data.ca[key],other=us[key];
    const rows=months.map((m,i)=>[m,ratio(ca[i],data.visits[i]),ratio(other[i],denom[i])]);
    const peak=Math.max(...rows.flatMap(r=>r.slice(1)));
    const ceiling=Math.max(.1,Math.ceil(peak/Math.pow(10,Math.floor(Math.log10(peak||1))))*Math.pow(10,Math.floor(Math.log10(peak||1))));
    const chart=$('months-compare');
    chart.replaceChildren();
    rows.forEach(([m,a,b],i)=>{
      const btn=action('',()=>{index=i;choose()},'traffic-month');
      btn.setAttribute('aria-label',m+' · Canada.ca '+percent(a)+' · US '+percent(b));
      const bars=el('span',null,'bar-area');
      for(const x of [a,b]){const bar=el('i');bar.style.height=(x==null?0:x*100/ceiling)+'%';if(x==null)bar.textContent='–';bars.append(bar)}
      btn.append(bars,el('span',m.slice(0,3)));chart.append(btn);
    });
    $('scale-note').textContent='Common scale from 0 to '+ceiling+'%. Select a month for exact values. The denominators differ, so compare the shape of each series.';
    function choose(){
      [...chart.children].forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
      const box=$('compare-text');
      box.replaceChildren(el('h3',views[key]+' · '+months[index]+' 2025'));
      for(const [j,name,ns,ds,unit] of [[1,'Canada.ca',ca,data.visits,'visits'],[2,us.title,other,denom,'category counts']]){
        const d=el('p'),high=rows.reduce((a,b)=>b[j]!=null&&(a[j]==null||a[j]<b[j])?b:a);
        d.append(el('strong',name+' · '+percent(rows[index][j])),ns[index]==null?'   No reported value.':'   '+num(ns[index])+' of '+num(ds[index])+' '+unit+'.');
        if(high[j]!=null)d.append(' Highest reported share in '+high[0]+' ('+percent(high[j])+').');
        box.append(d);
      }
      state({groupUS:id,metricUS:key,monthUS:index+1});
    }
    choose();
    const channels=$('channels');channels.replaceChildren();
    for(const [title,group] of [['Canada.ca',data.sources],[us.title,us.channels]]){
      const div=el('div'),entries=Object.entries(group).sort((a,b)=>b[1]-a[1]);
      div.append(el('h3',title));
      for(const [i,[k,n]] of entries.entries()){
        const track=el('span',null,'track'),line=el('i');line.style.width=n*100/entries[0][1]+'%';track.append(line);
        if(i===5){const more=el('details');more.append(el('summary','Other channels'));div.append(more)}
        const target=i<5?div:div.lastElementChild;
        target.append(el('p',k+' · '+num(n),'note'),track);
      }
      channels.append(div);
    }
    $('export-world').onclick=()=>saveCsv('web-mix-2025',[['Month','Category','Canada category visits','Canada visits','US group','US category active users','US reported sum across categories'],...rows.map(([m],i)=>[m+' 2025',key,ca[i],data.visits[i],us.title,other[i],denom[i]])]);
    const base='https://analytics.usa.gov/data/'+id+'/';
    $('traffic-source').replaceChildren(link('Canada.ca report','https://open.canada.ca/data/en/dataset/477da0bc-a3f8-4054-b7be-3a27a575f413'),link('US category CSV',base+(device?'devices':'os')+'-previous-year.csv'),link('US channel CSV',base+'top-session-channel-group-previous-year.csv'),link('Saved comparison','./study.json'));
  }
  agency.onchange=measure.onchange=draw;draw();
}
