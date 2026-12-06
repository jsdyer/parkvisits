import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {quote} from '../web/money/model.mjs';

const {sites}=JSON.parse(readFileSync(new URL('../web/data/money.json',import.meta.url)));
test('one application and a daily charge at each band boundary',()=>{
 const t=sites.fort.tiers;
 assert.deepEqual(quote(t,6,3),{min:1,app:17725,daily:58925,location:176775,total:194500,next:7,increase:203325,previous:null});
 assert.equal(quote(t,7,3).total,397825);
 for(const [min,app,daily] of t){
  assert.equal(quote(t,min,2).total,app+2*daily);
  if(min>1)assert.equal(quote(t,min-1,2).next,min);
 }
 assert.equal(quote(t,101,7).increase,null);
});
test('site-specific amounts survive conflicting schedules',()=>{
 assert.equal(quote(sites.banff.tiers,16,1).app,84400);
 assert.equal(quote(sites.wapusk.tiers,16,1).app,88400);
 assert.equal(quote(sites.banff.tiers,100,1).app,353500);
 assert.equal(quote(sites.fort.tiers,100,1).app,353550);
});
test('invalid durations and crew sizes never produce zero-cost shoots',()=>{
 for(const n of [0,-1,NaN,Infinity,2.5,10001]){
  assert.equal(quote(sites.fort.tiers,n,1),null);
  assert.equal(quote(sites.fort.tiers,1,n),null);
 }
});
