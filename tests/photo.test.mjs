import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pairList} from '../web/near-ties.mjs';
import {historyLink, photoLink, photoRoute, photoRounds} from '../web/photo-model.mjs';

const data = JSON.parse(readFileSync(new URL('../web/data/edition.json', import.meta.url)));
const pairs = pairList(data);
const rounds = photoRounds(data, pairs);

test('Photo Finish starts with the one-visit Atlantic match and rotates the three presets', () => {
  const [atlantic, ships, canal] = rounds;
  assert.deepEqual(rounds.slice(0,3).map(r => r.id), ['atlantic','ships','canal']);
  assert.deepEqual([atlantic.answer,ships.answer,canal.answer], [1,0,2]);
  assert.deepEqual(atlantic.rows.map(r => r.gap),[3389,1,3041]);
  assert.deepEqual(atlantic.rows[1],{year:'2012-13',counts:[24249,24248],gap:1});
  const history = new URL(historyLink(atlantic,'2012-13'),'https://example.org/project/');
  assert.equal(history.searchParams.get('first'), 'Grand-Pré National Historic Site');
  assert.equal(history.searchParams.get('second'), "L'Anse aux Meadows National Historic Site");
  assert.equal(history.searchParams.get('year'),'2012-13');
  assert.equal(history.hash,'#explore');
});

test('each round has a unique answer and links to six exact published counts', () => {
  assert.ok(rounds.length >= 323);
  assert.equal(new Set(rounds.map(r => r.id)).size,rounds.length);
  for (const r of rounds) {
    const target = r.rows[r.answer];
    assert.equal(r.rows.length,3);
    assert.equal(target.gap, r.gap);
    assert.equal(r.rows.filter(t => t.gap === r.gap).length,1);
    assert.ok(!r.id.includes(target.year));
    assert.ok(Math.min(...target.counts) >= 10000);
    assert.ok(r.gap * 100 <= Math.max(...target.counts));
    r.rows.forEach((row,i) => {
      assert.ok(data.sources[row.year]);
      assert.equal(row.gap,Math.abs(row.counts[0]-row.counts[1]));
      assert.equal(parseInt(row.year),parseInt(r.rows[0].year)+i);
      row.counts.forEach((n,s) => {
        assert.ok(Number.isInteger(n) && n>0);
        assert.equal(n,data.sites[r.sides[s].name][row.year]);
      });
    });
  }
});

test('exclude ambiguous years, blank rows and closure codes without altering main comparison', () => {
  const years = ['2011-12','2012-13','2013-14'];
  const tiny = {years, sites:{A:Object.fromEntries(years.map(k=>[k,10000])),B:Object.fromEntries(years.map(k=>[k,10004]))}};
  assert.equal(pairList(tiny).length,1);
  assert.equal(photoRounds(tiny,pairList(tiny)).length,0);
  tiny.sites.B['2011-12']=10030;
  tiny.sites.B['2013-14']=12000;
  const candidate = pairList(tiny);
  assert.equal(photoRounds(tiny,candidate).length,1);
  for (const bad of ['TC', 'UR', null, 0]) {
    tiny.sites.B['2011-12']=bad;
    assert.equal(photoRounds(tiny,candidate).length,0);
  }
});

test('published quiz links round-trip and do not take over old pair, city or archive links', () => {
  const route = (hash,search='') => photoRoute({hash,search});
  const [p] = rounds;
  assert.equal(photoLink(p,null),'#photo=atlantic&view=play');
  assert.equal(photoLink(p,1),'#photo=atlantic&view=answer');
  assert.deepEqual(route(photoLink(p,0)), {id:'atlantic', answer:true, year:'2011-12'});
  assert.deepEqual(route(''),route(photoLink(p,null)));
  for (const hash of ['#nearby','#near-ties','#explore']) assert.equal(route(hash),null);
  for (const search of ['?town=Langley','?tie=ships','?first=Test','?year=2013-14']) assert.equal(route('',search),null);
});
