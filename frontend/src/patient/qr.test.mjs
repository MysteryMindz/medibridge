// Run: node --experimental-strip-types --test frontend/src/patient/qr.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {opaqueTag,imageDimensions,decodePhoto,decodePixels} from './qr.ts';
test('opaque tag accepts enrolled-token shape, not URLs or controls',()=>{
 assert.equal(opaqueTag('a'.repeat(32)),true);assert.equal(opaqueTag('_-'.repeat(64)),true);
 for(const value of ['https://example.test/'+ 'a'.repeat(32),'a'.repeat(31),'a'.repeat(129),'a'.repeat(32)+'\n','<img src=x>'])assert.equal(opaqueTag(value),false);
});
test('PNG and JPEG dimensions are read before decompression',()=>{
 const png=new Uint8Array(24);png.set([137,80,78,71,13,10,26,10]);const v=new DataView(png.buffer);v.setUint32(12,0x49484452);v.setUint32(16,640);v.setUint32(20,480);assert.deepEqual(imageDimensions(png),[640,480]);
 assert.deepEqual(imageDimensions(Uint8Array.from([255,216,255,192,0,8,8,1,224,2,128,0])),[640,480]);
 assert.throws(()=>imageDimensions(new Uint8Array(30)));assert.throws(()=>imageDimensions(Uint8Array.from([255,216,255,192,255,255])));
});
test('rejects unsupported, oversized bytes and oversized intrinsic image before browser APIs',async()=>{
 await assert.rejects(decodePhoto(new File(['bad'],'bad.svg',{type:'image/svg+xml'})));
 await assert.rejects(decodePhoto(new File([new Uint8Array(5*1024*1024+1)],'huge.png',{type:'image/png'})));
 const png=new Uint8Array(24);png.set([137,80,78,71,13,10,26,10]);const v=new DataView(png.buffer);v.setUint32(12,0x49484452);v.setUint32(16,8192);v.setUint32(20,8192);
 await assert.rejects(decodePhoto(new File([png],'huge.png',{type:'image/png'})),/IMAGE_TOO_LARGE/);
 assert.equal(decodePixels(null,0,0),null);
});
