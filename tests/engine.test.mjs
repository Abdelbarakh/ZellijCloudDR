import test from 'node:test';import assert from 'node:assert/strict';import {fileRecord,backup,verifySnapshot,restore,coverage,drill,from64} from '../src/engine.mjs';
const enc=new TextEncoder();const file=async(s='one')=>fileRecord('data.txt',enc.encode(s));
test('exact file bytes restored',async()=>{const f=await file();const s=await backup([f]);assert.deepEqual(from64((await restore(s))[0].data),enc.encode('one'))});
test('tampering rejected',async()=>{const s=await backup([await file()]);s.files[0].data='dHdv';await assert.rejects(verifySnapshot(s),/mismatch/)});
test('manifest tampering rejected',async()=>{const s=await backup([await file()]);s.created-=1;await assert.rejects(verifySnapshot(s),/Manifest/)});
test('unsafe name and duplicate rejected',async()=>{await assert.rejects(fileRecord('../x',enc.encode('a')));let f=await file();await assert.rejects(backup([f,f]),/Duplicate/)});
test('coverage and measured recovery',async()=>{let f=await file(),s=await backup([f]);assert.equal(coverage([f],s).percent,100);let g=await file('two');assert.equal(coverage([g],s).percent,0);let now=0;const r=await drill(s,[g],()=>now+=4,()=>s.created+2000);assert.equal(r.rtoMs,4);assert.equal(r.rpoMs,2000);assert.equal(r.missingOrChanged,1)});
test('empty point rejected',async()=>await assert.rejects(backup([]),/schema/));
