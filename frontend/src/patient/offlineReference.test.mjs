import {test} from 'node:test';
import assert from 'node:assert/strict';
import {OfflineReference, REFERENCE_TTL_MS} from './offlineReference.ts';

test('only the last checked version is kept; old version and sign-out clear audio',()=>{
 const cache=new OfflineReference(), wav=new Blob(['fixture'],{type:'audio/wav'});
 cache.update('v1',100);
 cache.rememberClip('v1','clip',wav,101);
 assert.equal(cache.clip('v1','clip',102),wav);
 cache.update('v2',200);
 assert.equal(cache.clip('v1','clip',201),undefined);
 assert.equal(cache.clip('v2','clip',201),undefined);
 cache.clear();
 assert.equal(cache.available('v2',202),false);
});

test('expired or nonaudio clips and clock rollback cannot create usable references',()=>{
 const cache=new OfflineReference(),wav=new Blob(['fixture'],{type:'audio/wav'});
 cache.update('v1',200);
 cache.rememberClip('v1','json',new Blob(['fixture'],{type:'application/json'}),201);
 cache.rememberClip('v1','wav',wav,201);
 assert.equal(cache.clip('v1','json',202),undefined);
 assert.equal(cache.available('v1',199),false);
 assert.equal(cache.clip('v1','wav',200+REFERENCE_TTL_MS),undefined);
});
