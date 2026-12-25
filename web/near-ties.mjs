const shortName=s=>s.replace(/ National (?:Historic Site|Park|Marine Park)(?: Reserve)?$/,'');
const slug=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
export const minimum=10000;
export const featured={
  atlantic:['2012-13','Grand-Pré National Historic Site',"L'Anse aux Meadows National Historic Site"],
  ships:['2017-18','HMCS Haida National Historic Site','S.S. Klondike National Historic Site'],
  canal:['2015-16','Cape Breton Highlands National Park','Chambly Canal National Historic Site']
};
export function pairList(data){
  const pairs=[];
  const names=Object.keys(data.sites).sort();
  for(let j=1;j<data.years.length-1;j++){
    const years=data.years.slice(j-1,j+2);
    if(!years.every((y,i)=>parseInt(y)===parseInt(years[0])+i))continue;
    const sides=names.map(name=>({name,short:shortName(name),counts:years.map(y=>data.sites[name][y])}))
      .filter(site=>site.counts[1]>=minimum&&site.counts.every(c=>Number.isInteger(c)&&c>0));
    for(let i=0;i<sides.length;i++){
      const a=sides[i];
      for(const b of sides.slice(i+1)){
        const gaps=a.counts.map((v,k)=>Math.abs(v-b.counts[k]));
        if(100*gaps[1]>Math.max(a.counts[1],b.counts[1]))continue;
        const key=Object.keys(featured).find(id=>{
          const [year,x,y]=featured[id];
          return years[1]===year&&[x,y].includes(a.name)&&[x,y].includes(b.name);
        });
        const id=key||[years[1],slug(a.name),slug(b.name)].join('.');
        pairs.push({id,years,a,b,gaps,scale:Math.max(...a.counts,...b.counts)});
      }
    }
  }
  return pairs.sort((l,r)=>l.gaps[1]-r.gaps[1]||l.id.localeCompare(r.id));
}
export function resolve(list,query){
  if(!list.length)return null;
  const params=new URLSearchParams(query),id=params.get('tie');
  const selected=list.find(p=>p.id===id);
  const pair=selected||list.find(p=>p.id==='atlantic')||list[0];
  const pos=pair.years.indexOf(params.get('at'));
  return {pair,i:selected&&pos>=0?pos:1,missing:params.has('tie')&&(!selected||params.has('at')&&pos<0)};
}
