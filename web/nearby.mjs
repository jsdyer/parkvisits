import { el, put, fmt } from './ui.mjs';
import { nearest, display } from './model.mjs';

function node(tag, text, href) {
  const element = document.createElement(tag);
  element.textContent = text;
  if (href) element.href = href;
  return element;
}

function choose(name, side) {
  const other = el(side==='first' ? 'second' : 'first');
  if (other.value===name) other.value=el(side).value;
  el(side).value=name;
  el(side).dispatchEvent(new Event('change',{bubbles:true}));
  history.replaceState(null,'','#explore');
  el(side).focus({preventScroll:true});
  el('explore').scrollIntoView({block:'start'});
}

export async function nearby(data) {
  const response=await fetch('./data/nearby.json');
  if (!response.ok) throw Error('No point index');
  const {points, towns, checked, paths}=await response.json();
  const select=el('town'), list=el('matches'), year=data.end;
  let version=0, sorted=[], limit=5;
  for (const name of Object.keys(towns)) select.add(new Option(name,name));
  put('mapped',fmt(Object.keys(points).length)+' of '+fmt(Object.keys(data.sites).length)+
    ' attendance records have matched points. Map checked '+checked+'.');
  function draw() {
    el('near-source').hidden=!sorted.length;
    el('near-source').querySelector('a').href=data.sources[year];
    list.replaceChildren();
    for (const {name,point,combined,km} of sorted.slice(0,limit)) {
      const row=node('li',''), info=node('div',''), count=data.sites[name][year];
      info.append(node('a',name,'./places/'+paths[name]+'/'),
        node('small',(km<1?'Under 1':fmt(Math.round(km)))+' km · '),
        node('a',combined?'Near '+point.name+' · combined visits':'Parks Canada',point.url));
      const total=node('div','');
      total.append(node('strong',display(count)),node('small',typeof count==='number'?' visits · '+year:year));
      const actions=node('div','');
      for (const side of ['first','second']) {
        const button=node('button',side==='first'?'Set first':'Set second');
        button.setAttribute('aria-label',button.textContent+' place to '+name);
        button.onclick=()=>choose(name,side);
        actions.append(button);
      }
      row.append(info,total,actions);
      list.append(row);
    }
    el('more').hidden=limit>=sorted.length;
  }
  function clearPreset() {
    const url=new URL(location.href);
    if (url.searchParams.has('town')) {
      url.searchParams.delete('town');
      history.replaceState(null,'',url);
    }
  }
  function show(lat,lng,label) {
    version++;
    sorted=nearest(lat,lng,points);
    limit=5;
    draw();
    put('near-status','Closest matches to '+label+'. Choose a name for its history or set either side of the chart.');
  }
  select.onchange=()=>{
    clearPreset();
    version++;
    if (select.value) show(...towns[select.value],select.value);
    else {sorted=[]; draw(); put('near-status','');}
  };
  el('coordinates').onsubmit=e=>{
    e.preventDefault();
    clearPreset();
    select.value='';
    show(el('latitude').valueAsNumber,el('longitude').valueAsNumber,'the entered coordinates');
  };
  el('locate').onclick=()=>{
    clearPreset();
    const request=++version;
    select.value='';
    sorted=[]; draw();
    const failed=()=>{
      if(request===version) put('near-status','Location unavailable. Choose a town or enter coordinates instead.');
    };
    if (!navigator.geolocation) return failed();
    put('near-status','Waiting for your device location…');
    navigator.geolocation.getCurrentPosition(({coords})=>{
      if(request===version) show(coords.latitude,coords.longitude,'your device location');
    },failed,{timeout:12000,maximumAge:60000});
  };
  el('more').onclick=()=>{
    const old=limit;
    limit+=5; draw();
    list.children[old]?.querySelector('a')?.focus();
  };
  el('near-controls').hidden=false;
  const town=new URLSearchParams(location.search).get('town');
  if (Object.hasOwn(towns,town)) {
    select.value=town;
    show(...towns[town],town);
  }
}
