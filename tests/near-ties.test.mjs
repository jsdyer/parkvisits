import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {pairList,resolve} from '../web/near-ties.mjs';
const data=JSON.parse(fs.readFileSync(new URL('../web/data/edition.json',import.meta.url)));
const pairs=pairList(data);
test('Atlantic near tie, ships, and canal reproduce the two named rows in each file',()=>{
  const {pair:p}=resolve(pairs,'');
  assert.equal(p.id,'atlantic');
  assert.deepEqual(p.a.counts,[25234,24249,24993]);
  assert.deepEqual(p.b.counts,[28623,24248,21952]);
  assert.deepEqual(p.gaps,[3389,1,3041]);
  assert.deepEqual(resolve(pairs,'?tie=ships').pair.gaps,[13022,153,25249]);
  assert.deepEqual(resolve(pairs,'?tie=canal').pair.gaps,[64756,7,49764]);
  assert.equal(resolve(pairs,'?tie=atlantic&at=2013-14').i,2);
  assert.ok(resolve(pairs,'?tie=bad').missing&&resolve(pairs,'?tie=ships&at=bad').missing);
});
test('Each shareable pair has six positive counts with a gap at most one percent in the middle',()=>{
  assert.ok(pairs.length>=323);
  assert.equal(new Set(pairs.map(p=>p.id)).size,pairs.length);
  for(const p of pairs){
    assert.equal(resolve(pairs,'?tie='+p.id).pair,p);
    assert.ok(p.years.every(y=>data.sources[y]));
    assert.ok(p.gaps[1]<=Math.max(p.a.counts[1],p.b.counts[1])*.01);
    assert.equal(p.scale,Math.max(...p.a.counts,...p.b.counts));
    for(const site of [p.a,p.b]){
      assert.ok(site.counts[1]>=10000);
      assert.ok(site.counts.every((n,i)=>n>0&&n===data.sites[site.name][p.years[i]]));
    }
  }
});
test('Additional sites work at the threshold, exclusions leave the main archive untouched',()=>{
  const years=['2020-21','2021-22','2022-23'];
  const row=(v,n)=>Object.fromEntries(years.map((y,i)=>[y,[1,n,v][i]]));
  const sample=(v,n=19800)=>pairList({years,sites:{A:row(2,20000),B:row(v,n)}});
  assert.equal(sample(3).length,1);
  for(const v of ['UR','TC',undefined,0,'Blank'])assert.equal(sample(v).length,0);
  assert.equal(sample(4,19799).length,0);
  assert.equal(resolve([],''),null);
});
