// Published amounts and calculations use integer Canadian cents.
export function quote(tiers,crew,days){
 if(!Number.isInteger(crew)||crew<1||crew>10000||!Number.isInteger(days)||days<1||days>365)return null;
 const i=tiers.findLastIndex(([min])=>min<=crew);
 if(i<0)return null;
 const total=([,app,daily])=>app+days*daily;
 const [min,app,daily]=tiers[i],next=tiers[i+1];
 return {min,app,daily,location:days*daily,total:total(tiers[i]),next:next?.[0],increase:next?total(next)-total(tiers[i]):null,
         previous:i?total(tiers[i])-total(tiers[i-1]):null};
}
