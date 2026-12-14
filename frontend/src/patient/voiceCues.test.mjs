import {test} from 'node:test';
import assert from 'node:assert/strict';
import {tamilCue, requestLocalTamil} from './voiceCues.ts';

test('accepts only scoped simple replay prompts, not new instructions',()=>{
 assert.equal(tamilCue('  எத்தனை மாத்திரைகள்? '),'quantity');
 assert.equal(tamilCue('எந்த   நேரம்?'),'time');
 assert.equal(tamilCue('எந்த பொட்டலம்?'),'package');
 for(const utterance of ['எத்தனை மாத்திரைகள் அதிகம் எடுக்கலாம்?', 'Can I double the dose?', 'Can I skip it?', ''])
  assert.equal(tamilCue(utterance),null);
});
test('does not instantiate a recognizer without a verified local pack',async()=>{
 let started=0;
 class Native{static async available(){return 'downloadable';} constructor(){started++;}}
 globalThis.window={SpeechRecognition:Native,isSecureContext:true};
 await assert.rejects(requestLocalTamil(new AbortController().signal));
 assert.equal(started,0);
 delete globalThis.window;
});
test('sets on-device mode and cleans up with a local mocked recognizer',async()=>{
 let aborted=0;
 class Native{
  processLocally=false;
  static async available(opts){assert.deepEqual(opts,{langs:['ta-IN'],processLocally:true});return 'available';}
  start(){assert.equal(this.processLocally,true);assert.equal(this.lang,'ta-IN');this.onresult({results:[[{transcript:'எப்போது?'}]]});}
  abort(){aborted++;}
 }
 globalThis.window={SpeechRecognition:Native,isSecureContext:true};
 assert.equal(await requestLocalTamil(new AbortController().signal),'எப்போது?');
 assert.equal(aborted,1);
 delete globalThis.window;
});
