import test from 'node:test';import assert from 'node:assert/strict';
import {planReviewCue} from './reminderPolicy.ts';
const error={itemId:'circle',dimension:'quantity',correct:false};
const base={enabled:true,observations:[error],preference:'icon',dismissedKeys:[],refreshKey:'version1-session1'};
test('opt-in and observed errors required',()=>{assert.equal(planReviewCue({...base,enabled:false}),null);assert.equal(planReviewCue({...base,observations:[]}),null);assert.equal(planReviewCue({...base,observations:[{...error,correct:true}]}),null);});
test('success resolves prior errors; later failure reopens',()=>{assert.equal(planReviewCue({...base,observations:[error,error,{...error,correct:true}]}),null);assert.equal(planReviewCue({...base,observations:[{...error,correct:true},error]}).dimension,'quantity');});
test('repeated errors outrank one and preserve preference',()=>{const r=planReviewCue({...base,preference:'audio',observations:[{...error,dimension:'time'},error,error]});assert.equal(r.dimension,'quantity');assert.equal(r.preference,'audio');});
test('dismissed cue stays dismissed through rerenders and preference change until explicit refresh',()=>{const key=planReviewCue(base).key;assert.equal(planReviewCue({...base,preference:'highlight',dismissedKeys:[key]}),null);assert.ok(planReviewCue({...base,refreshKey:'version1-session2',dismissedKeys:[key]}));});
