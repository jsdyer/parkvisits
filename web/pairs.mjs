import {pairList,resolve,minimum} from './near-ties.mjs';
import {fmt} from './ui.mjs';

const $=id=>document.getElementById('tie-'+id);
const pretty=year=>year.replace('-','–');
const places={
  atlantic:[['Nova Scotia','https://parks.canada.ca/lhn-nhs/ns/grandpre'],['Newfoundland and Labrador','https://parks.canada.ca/lhn-nhs/nl/meadows']],
  ships:[['Hamilton, Ontario','https://parks.canada.ca/lhn-nhs/on/haida'],['Whitehorse, Yukon','https://parks.canada.ca/lhn-nhs/yt/ssklondike']],
  canal:[['Nova Scotia','https://parks.canada.ca/pn-np/ns/cbreton'],['Quebec','https://parks.canada.ca/lhn-nhs/qc/chambly']]
};
function make(tag,text){
  const e=document.createElement(tag);
  if(text!=null)e.textContent=text;
  return e;
}
export function mountPairs(data){
  const list=pairList(data);
  const initial=resolve(list,location.search);
  if(!initial)return;
  let {pair,i}=initial;
  const panel=document.getElementById('near-ties');
  const presets=[...$('featured').querySelectorAll('button')];
  const yearButtons=[0,1,2].map(pos=>{
    const button=make('button');
    button.type='button';
    button.onclick=()=>{i=pos;draw(true)};
    $('years').append(button);
    return button;
  });
  $('select').replaceChildren(...list.map(p=>new Option(pretty(p.years[1])+' · '+p.a.short+' / '+p.b.short,p.id)));
  $('summary').textContent='Check the records and how we found '+fmt(list.length)+' pairs';
  $('warning').hidden=!initial.missing;
  function draw(write){
    const {years,a,b,gaps,id,scale}=pair, year=years[i];
    for(const [pos,button] of yearButtons.entries()){
      button.textContent=pretty(years[pos]);
      button.setAttribute('aria-pressed',pos===i);
    }
    for(const [pos,side] of [a,b].entries()){
      $('count'+pos).textContent=fmt(side.counts[i]);
      $('width'+pos).style.width=100*side.counts[i]/scale+'%';
    }
    const gap=gaps[i],mark=pretty(years[1]);
    $('answer').textContent=i===1?
      (gap?'Only '+fmt(gap)+(gap===1?' visit':' visits')+' apart in '+mark+'.':'Exactly the same count in '+mark+'.')+' Try the year before or after.':
      'The gap in '+pretty(year)+' was '+fmt(gap)+(gap===1?' visit':' visits')+', compared with '+fmt(gaps[1])+' in '+mark+'.';
    $('source').href=data.sources[year];
    $('share').href='?tie='+id+'&at='+year+'#near-ties';
    $('history').href='?'+new URLSearchParams({first:a.name,second:b.name,year})+'#explore';
    if(write){
      $('warning').hidden=true;
      history.replaceState(null,'',$('share').getAttribute('href'));
    }
  }
  function setup(write){
    const {a,b,years,gaps,id,scale}=pair;
    $('select').value=id;
    panel.dataset.story=Object.hasOwn(places,id)?id:'other';
    for(const button of presets)button.setAttribute('aria-pressed',button.dataset.id===id);
    $('info').replaceChildren();
    for(const [j,side] of [a,b].entries()){
      $('site'+j).textContent=side.short;
      $(j?'b':'a').textContent=side.short;
      const info=places[id]?.[j];
      $('place'+j).textContent=info?.[0]||'';
      if(info){
        const link=make('a',side.short);
        link.href=info[1];
        if(j)$('info').append(' · ');
        $('info').append(link);
      }
    }
    $('ships').hidden=id!=='ships';
    $('names').textContent='In the Parks Canada CSV, find “'+a.name+'” and “'+b.name+'” in Place and read the selected year’s attendance column. Files retrieved '+data.retrieved+'.';
    $('rule').textContent='The middle year has at least '+fmt(minimum)+' visits to each site. The gap is at most 1% of the larger count. Both sites need positive numeric counts in all three consecutive years. Bars share a scale from zero to '+fmt(scale)+' visits. The gap is the absolute difference.';
    $('rows').replaceChildren(...years.map((y,n)=>{
      const tr=make('tr'),th=make('th'),link=make('a',pretty(y));
      th.scope='row';link.href=data.sources[y];th.append(link);
      tr.append(th,...[a.counts[n],b.counts[n],gaps[n]].map(v=>make('td',fmt(v))));
      return tr;
    }));
    draw(write);
  }
  const switchTo=item=>{pair=item;i=1;setup(true)};
  for(const button of presets){
    const item=list.find(p=>p.id===button.dataset.id);
    button.hidden=!item;
    button.onclick=()=>switchTo(item);
  }
  $('select').onchange=()=>switchTo(list[$('select').selectedIndex]);
  $('next').onclick=()=>switchTo(list[(list.indexOf(pair)+1)%list.length]);
  setup(false);
  panel.hidden=false;
  const direct=location.hash==='#near-ties'||new URLSearchParams(location.search).has('tie');
  if(direct){
    document.getElementById('nearby').before(panel);
    panel.scrollIntoView({behavior:'instant'});
  }else if(!location.search&&!location.hash)$('invite').hidden=false;
}
