import {quote} from './model.mjs';
const get=id=>document.getElementById(id),site=get('site'),crew=get('crew'),days=get('days'),bill=get('bill');
const money=n=>'$'+(n/100).toLocaleString('en-CA',{minimumFractionDigits:2,maximumFractionDigits:2});
const cards=[...document.querySelectorAll('[data-site]')];
const presets=[...get('presets').querySelectorAll('button')];
const query=new URLSearchParams(location.search);
if(cards.some(c=>c.dataset.site===query.get('site')))site.value=query.get('site');
for(const field of [crew,days])if(query.has(field.id))field.value=query.get(field.id);

function item(tag,text,cls){
 const el=document.createElement(tag);
 if(cls)el.className=cls;
 el.textContent=text;
 return el;
}
function render(){
 const n=crew.valueAsNumber,d=days.valueAsNumber;
 for(const c of cards)c.hidden=c.dataset.site!==site.value;
 const card=cards.find(c=>!c.hidden);
 const rows=[...card.querySelectorAll('tbody tr')];
 const tiers=rows.map(({dataset:r})=>[+r.min,+r.app,+r.daily]);
 const q=quote(tiers,n,d);
 for(const row of rows)row.classList.toggle('active',Number(row.dataset.min)===q?.min);
 for(const button of presets)button.setAttribute('aria-pressed',String(+button.dataset.crew===n));
 get('share').hidden=!q;
 if(!q){
  bill.textContent='Enter whole numbers from 1 to 10,000 people and 1 to 365 days for this example.';
  return;
 }
 const split=item('div','','split');
 split.setAttribute('aria-hidden','true');
 split.style.setProperty('--app',100*q.app/q.total+'%');
 const receipt=item('div','','receipt');
 receipt.append(item('span',n+' '+(n===1?'person':'people')+' · '+d+' '+(d===1?'day':'days')+' · CAD'),
   item('strong',money(q.total)),split,item('p','Application · '+money(q.app),'application'),
   item('p','Location · '+money(q.daily)+' × '+d+' = '+money(q.location),'location'));
 const jump=item('div','','jump');
 jump.append(item('strong',q.next?'What happens at '+q.next+' people?':'The highest listed crew band'));
 if(q.next)jump.append(item('p','At the same duration, the next band adds '+money(q.increase)+', bringing the example to '+money(q.total+q.increase)+'.'));
 if(q.previous!==null)jump.append(item('p','This crew costs '+money(q.previous)+' more than the band ending at '+(q.min-1)+' people.'));
 bill.replaceChildren(receipt,jump);
 if(card.querySelector('.warning'))bill.prepend(item('p','Saved rates only. This schedule needs review. See the source below.','warning'));
 const url=new URL(location.href);
 url.search=new URLSearchParams({site:site.value,crew:n,days:d});
 url.hash='film';
 get('share').href=url.href;
}
for(const field of [crew,days,site])field.addEventListener('input',render);
for(const button of presets)button.onclick=()=>{crew.value=button.dataset.crew;render()};
render();
get('calculator').hidden=false;
if(location.hash==='#revenue'||location.hash==='#film')get(location.hash.slice(1)).scrollIntoView();
