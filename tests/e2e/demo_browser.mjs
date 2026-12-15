import {chromium as pw} from 'playwright';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {dirname,join} from 'node:path';
const base=process.env.MB_SMOKE_ORIGIN??'http://127.0.0.1:8000';
if (!['127.0.0.1','localhost'].includes(new URL(base).hostname)) throw Error('Fictional smoke test must run on loopback');
if (!process.env.MB_SMOKE_FIXTURE) throw Error('Set MB_SMOKE_FIXTURE to the fresh synthetic smoke.json');
const {tag,appearance}=JSON.parse(await readFile(process.env.MB_SMOKE_FIXTURE,'utf8'));
const browser=await pw.launch({executablePath:process.env.MB_CHROMIUM_EXECUTABLE||undefined,args:['--autoplay-policy=no-user-gesture-required'],headless:true});
try{
  const p=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  const check=async label=>{
    assert.doesNotMatch(await p.locator('main').innerText(),/[\p{L}\p{N}]/u,label);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),label+' overflow');
  };
  const button=name=>p.getByRole('button',{name,exact:true});
  await p.addInitScript(()=>Object.defineProperty(window,'BarcodeDetector',{value:undefined,configurable:true}));
  // The public shape preview must never submit an attempt or use patient data.
  const previewCalls=[];
  const logPreview=request=>{if(request.url().includes('/api/'))previewCalls.push(request.method())};
  p.on('request',logPreview);
  await p.goto(base+'/');
  await button('Try a picture match').click();
  await button('Choose square').click();
  await p.getByText('Look at the mark on the package, then try again.').waitFor();
  for(const target of ['triangle','circle','square']){
    await button('Choose '+target).click();
    await button('Try another shape').click();
    await p.waitForFunction(()=>document.activeElement===document.querySelector('.sample-options button'));
  }
  await p.keyboard.press('Escape');
  await p.locator('dialog').waitFor({state:'hidden'});
  p.off('request',logPreview);
  assert.deepEqual(previewCalls,[]);
  await p.goto(base+'/patient');
  await p.getByLabel('Patient credential',{exact:true}).fill('patient');
  await check('login');
  await button('Open plan').click();
  await button('English').click();
  await button('Choose circle').waitFor();await check('automatic package practice');
  await button('Return to approved plan').click();
  await p.reload();
  await p.getByLabel('Patient credential',{exact:true}).fill('patient');
  await button('Open plan').click();
  await button('Practise again').waitFor();await check('returning plan');
  await p.getByLabel('Plan tools',{exact:true}).click();
  await button('Print approved visual plan').waitFor();
  await check('wordless plan tools');
  await p.keyboard.press('Escape');
  await button('End session').waitFor({state:'hidden'});
  // Drive the actual print action under print media. Never invoke an OS print dialog in CI.
  await p.emulateMedia({media:'print'});
  await p.evaluate(()=>{
    window.print=()=>{
      const sheet=document.querySelector('.take-home');
      window.printProof=sheet&&{
        visible:getComputedStyle(sheet).visibility==='visible'&&sheet.getBoundingClientRect().height>0,
        text:sheet.innerText,rows:sheet.querySelectorAll('article').length,
        icons:sheet.querySelectorAll('.mb-pack, .mb-tablet, .clock-wrap').length
      };
    };
    document.querySelector('[aria-label="Print approved visual plan"]').click();
  });
  await p.waitForFunction(()=>window.printProof);
  const proof=await p.evaluate(()=>window.printProof);
  assert.ok(proof.visible&&proof.rows===1&&proof.icons>=3,'print must visibly render the approved package, objects and clock');
  assert.doesNotMatch(proof.text,/[\p{L}\p{N}]/u);
  await p.emulateMedia({media:'screen'});
  await button('Choose audio language: English').click();
  await button('Tamil').click();
  await button('Choose audio language: Tamil').waitFor();
  // Verify the bounded voice routing with a fake device recognizer; never use a real language pack in CI.
  await p.evaluate(()=>{
    let calls=0;
    class FixtureVoice {
      processLocally=false;
      static async available(options){return options.processLocally?'available':'unavailable';}
      start(){if(!this.processLocally)throw Error('Remote recognizer is not allowed');this.onresult({results:[[{transcript:++calls===1?'Can I double the dose?':'எத்தனை?'}]]});}
      abort(){}
    }
    Object.defineProperty(window,'SpeechRecognition',{value:FixtureVoice,configurable:true});
  });
  const voice=button('Ask for a reviewed explanation in Tamil');
  await voice.click();
  await button('Voice answer unavailable. Request human assistance.').waitFor();
  const authorizedClip=p.waitForResponse(r=>r.url().includes('/api/v1/assets/')&&r.request().method()==='GET');
  await voice.click();
  assert.equal((await authorizedClip).status(),200);
  await button('Choose audio language: Tamil').click();
  await button('English').click();
  await button('Choose audio language: English').waitFor();
  assert.equal(await p.getByRole('button',{name:/Replay reviewed audio/}).count(),0);
  await check('no substitute for unavailable English clip');
  await button('Choose audio language: English').click();
  await button('Tamil').click();
  await button('Choose audio language: Tamil').waitFor();

  await p.getByLabel('Plan tools',{exact:true}).click();
  await button('Enable personal practice cues').click();
  await button('End session').waitFor({state:'hidden'});
  await button('Practise again').click();
    await button('Tamil').click();
  await button('Choose circle').click();await button('Check answer').click();
  await button('Add one object').click();await button('Add one object').click();
  await button('Check answer').click();
  await button('Try again with a fresh task').waitFor();await check('retry');
  await button('Replay visual demonstration').click();
  assert.equal(await p.locator('.explain .tray .mb-tablet').count(),1);
  await button('Review quantity based on your practice').waitFor();
  await button('Dismiss this practice cue').click();
  assert.equal(await button('Review quantity based on your practice').count(),0);
  await button('Try again with a fresh task').click();
  await button('Add one object').click();
  await button('Check answer').click();
  await p.getByRole('status',{name:'Check passed'}).waitFor();await check('passed');
  await button('Choose 08:00').click();await button('Check answer').click();
  await p.locator('.guided-steps .finished').nth(2).waitFor();
  await p.getByLabel('Plan tools',{exact:true}).click();
  await button('Check quantity using another format').click();
  await button('Select object position 4').click();
  await check('alternate quantity format');
  await button('Check answer').click();
  await p.getByRole('status',{name:'Check passed'}).waitFor();
  assert.equal(await button('Check quantity using another format').count(),0);
  await p.context().setOffline(true);
  await p.getByRole('region',{name:'Previously approved reference only. Connect and refresh before acting.'}).waitFor();
  assert.equal(await button('Validate package association').count(),0);
  assert.equal(await p.getByRole('button',{name:/Record patient self-report/}).count(),0);
  assert.equal(await button('Practise again').count(),0);
  await check('offline status');
  await p.context().setOffline(false);
  // Connectivity alone must not restore report permissions.
  assert.equal(await button('Validate package association').count(),0);
  await button('Reconnect and check current plan').click();
  await button('Practise again').waitFor();

  await button('Scan package QR').click();
  await p.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
  await check('camera-unavailable fallback');
  await p.getByRole('button',{name:/Select scheduled occurrence/}).click();
  const photo=p.getByLabel('Package QR image',{exact:true});
  const fixtures=dirname(process.env.MB_SMOKE_FIXTURE);
  const safeLocation=p.url();
  const unexpectedUpload=[];
  p.on('request',r=>{if(r.method()==='POST'&&r.url().endsWith('/api/v1/assets'))unexpectedUpload.push(r.url());});
  const tagField=p.getByLabel('Package tag manual entry',{exact:true});
  await photo.setInputFiles(join(fixtures,'qr-url.png'));
  await p.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
  assert.equal(await tagField.inputValue(),'');
  assert.equal(p.url(),safeLocation);
  await check('unsafe QR payload');
  const rejected=p.waitForResponse(r=>r.url().endsWith('/packages/validate'));
  await photo.setInputFiles(join(fixtures,'qr-unenrolled.png'));
  await p.waitForFunction(()=>document.querySelector('[aria-label="Package tag manual entry"]')?.value==='X'.repeat(43));
  assert.deepEqual(unexpectedUpload,[]);
  assert.equal((await rejected).status(),409);
  await p.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
  assert.equal(await p.getByRole('button',{name:/Record patient self-report/}).count(),0);
  await check('wrong tag');
  await p.getByRole('img',{name:'Package rejected'}).waitFor();
  await photo.setInputFiles(join(fixtures,'qr-package.png'));
  await p.waitForFunction(expected=>document.querySelector('[aria-label="Package tag manual entry"]')?.value===expected,tag);
  assert.deepEqual(unexpectedUpload,[]);
  await check('photo QR');
  await button('Start a new package scan').click();
  // Supply a fixture stream only in the software test, not in the app.
  const imageBytes=await readFile(join(fixtures,'qr-package.png'));
  await p.evaluate(async data=>{
    const image=new Image();
    image.src='data:image/png;base64,'+data;
    await image.decode();
    const canvas=document.createElement('canvas');
    canvas.width=400;canvas.height=400;
    const ctx=canvas.getContext('2d');
    if(!ctx)throw Error('Cannot create fixture stream');
    ctx.imageSmoothingEnabled=false;
    const draw=()=>window.releaseFrame&&ctx.drawImage(image,0,0,400,400);
    draw();
    Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:async()=>{
      const stream=canvas.captureStream(10);
      const timer=setInterval(()=>{if(stream.getVideoTracks()[0]?.readyState==='ended')clearInterval(timer);else draw();},80);
      draw();
      return stream;
    }});
  },imageBytes.toString('base64'));
  await button('Scan package QR').click();
  await p.locator('dialog.viewfinder[open]').waitFor();
  await check('scanner');
  await p.evaluate(()=>{window.releaseFrame=true;});
  await p.waitForFunction(expected=>document.querySelector('[aria-label="Package tag manual entry"]')?.value===expected,tag);
  await check('local frame decoder');

  if(appearance){
    const compare=button('Compare photo with the reviewed fictional reference');
    await compare.waitFor();
    assert.equal(await p.getByRole('button',{name:/Record patient self-report/}).count(),0);
    const photo=p.getByLabel('Package appearance photo',{exact:true});
    const wrong=p.waitForResponse(r=>r.url().includes('/patient/package-appearance/'));
    await photo.setInputFiles(join(fixtures,'different.png'));
    assert.equal((await wrong).status(),200);
    await p.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
    assert.equal(await p.getByRole('button',{name:/Record patient self-report/}).count(),0);
    const right=p.waitForResponse(r=>r.url().includes('/patient/package-appearance/'));
    await photo.setInputFiles(join(fixtures,'reference.png'));
    assert.equal((await right).status(),200);
    await p.getByRole('button',{name:/Record patient self-report/}).waitFor();
    await check('appearance check');
  }
  let retryKey='';
  await p.route('**/api/v1/reports',async route=>{retryKey=route.request().headers()['idempotency-key'];await route.abort();},{times:1});
  await p.getByRole('button',{name:/Record patient self-report/}).click();
  await p.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
  const recorded=p.waitForResponse(r=>r.url().endsWith('/reports'));
  await p.getByRole('button',{name:/Record patient self-report/}).click();
  assert.equal((await recorded).request().headers()['idempotency-key'],retryKey);
  await p.getByRole('status',{name:'Self-report recorded'}).waitFor();await check('report');
  const caregiver=await p.request.get(base+'/api/v1/caregiver/summary',{headers:{Authorization:'Bearer caregiver'}});
  assert.equal((await caregiver.json()).data.reports.length,1);
  await p.goto(base+'/caregiver');
  await p.getByLabel('Caregiver credential',{exact:true}).fill('caregiver');
  await button('Open caregiver view').click();
  await p.getByText(/patient self.report/i).first().waitFor();
  await p.getByRole('heading',{name:'Comprehension evidence map'}).waitFor();
  await p.getByRole('heading',{name:/Latest evidence timeline/}).waitFor();
  await p.goto(base+'/reviewer');
  await p.getByLabel('Reviewer credential',{exact:true}).fill('reviewer');
  await button('Connect workspace').click();
  await p.getByRole('heading',{name:'Review English audio'}).waitFor();
  const language=p.getByLabel('Audio language',{exact:true});
  assert.equal(await language.inputValue(),'en');
  await language.selectOption('ta');
  await p.getByRole('heading',{name:'Review Tamil audio'}).waitFor();
  await language.selectOption('en');
  await button('Inspect instruction evidence').click();
  await p.getByText(/object selection/).waitFor();
  await button('Generate package label').first().click();
  await p.getByText('Manual tag fallback',{exact:true}).click();
  const manualCode=p.getByRole('textbox',{name:'Fictional package tag code'});
  await manualCode.waitFor();
  assert.match(await manualCode.inputValue(),/^[A-Za-z0-9_-]{32,128}$/);
  assert.equal(await manualCode.getAttribute('readonly'),'');
  assert.ok(!p.url().includes(await manualCode.inputValue()));

  const clip=Buffer.alloc(1644);
  clip.write('RIFF',0);clip.writeUInt32LE(1636,4);clip.write('WAVEfmt ',8);
  clip.writeUInt32LE(16,16);clip.writeUInt16LE(1,20);clip.writeUInt16LE(1,22);
  clip.writeUInt32LE(8000,24);clip.writeUInt32LE(16000,28);clip.writeUInt16LE(2,32);
  clip.writeUInt16LE(16,34);clip.write('data',36);clip.writeUInt32LE(1600,40);
  await p.getByLabel('Reviewed English transcript').fill('Silent synthetic test cue; not reviewed Tamil.');
  await p.getByLabel('English WAV file').setInputFiles({name:'fixture.wav',mimeType:'audio/wav',buffer:clip});
  assert.equal(await button('Publish reviewed audio').isDisabled(),true);
  await p.getByRole('checkbox',{name:/I listened to this clip/}).check();
  await button('Publish reviewed audio').click();
  await p.getByText('Reviewed English explanation is available for this plan version.').waitFor();
  assert.deepEqual(errors,[]);
  console.log('PASS: wordless patient plan/retry; local photo/frame QR and URL rejection; wrong tag blocked; self-report retry and caregiver; reviewer approval gate.');
} finally{await browser.close();}
