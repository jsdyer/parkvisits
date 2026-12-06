const controls=document.querySelector('#presets'), select=document.querySelector('#location');
const params=new URLSearchParams(location.search);
if([...select.options].some(o=>o.value===params.get('site')))select.value=params.get('site');
function show(key){
 for(const button of controls.children)button.setAttribute('aria-pressed',String(button.dataset.pick===key));
 for(const card of document.querySelectorAll('[data-case]'))card.hidden=card.dataset.case!==key;
}
function place(){
 for(const card of document.querySelectorAll('[data-place]'))card.hidden=card.dataset.place!==select.value;
}
for(const button of controls.children)button.onclick=()=>show(button.dataset.pick);
select.onchange=place;
show('film');
place();
controls.hidden=select.parentElement.hidden=false;
