import test from 'node:test';
import assert from 'node:assert/strict';
import { change, display } from '../web/model.mjs';
test('unavailable attendance and numeric zero are distinct', () => {
  assert.equal(change(0,12),12);
  assert.equal(change('UR',12),null);
  assert.equal(display(0),'0');
  assert.equal(display('TC'),'Temporarily closed');
});

import { distance, nearest } from '../web/model.mjs';
test('rank by the closest representative point without duplicating a combined count', () => {
  const near={lat:49,lng:-123}, far={lat:50,lng:-123};
  const results=nearest(49,-123,{other:[far],pair:[far,near]});
  assert.equal(results.length,2);
  assert.equal(results[0].combined,true);
  assert.equal(results[0].km,0);
  assert.equal(Math.round(distance(49,-123,far)),111);
  assert.throws(()=>nearest(91,0,{}),RangeError);
});
