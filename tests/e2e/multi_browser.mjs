/** Run against a fresh seed_multi rehearsal. No credential or QR content is printed. */
import {chromium} from 'playwright';
import jsQR from 'jsqr';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';

const dir=process.env.MB_MULTI_DIR;
const base=process.env.MB_SMOKE_ORIGIN || 'http://127.0.0.1:8038';
assert(dir && /^http:\/\/127\.0\.0\.1:\d+$/.test(base));
const sessions=JSON.parse(await readFile(join(dir,'sessions.json'),'utf8'));
const credential=role=>Object.keys(sessions).find(key=>sessions[key].role===role);
const browser=await chromium.launch({executablePath:process.env.MB_CHROMIUM_EXECUTABLE||undefined});
const errors=[];
try {
  const context=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
  context.setDefaultTimeout(7000);
  context.on('page',p=>p.on('pageerror',()=>errors.push('script error')));
  // Simulate a hosted origin while sending all requests only to the loopback fixture.
  const origin='https://medibridge.test';
  await context.route(origin+'/**',async route=>{
    const path=new URL(route.request().url());
    const response=await route.fetch({url:base+path.pathname+path.search,maxRedirects:0});
    await route.fulfill({response});
  });
  const reviewer=await context.newPage();
  await reviewer.goto(origin+'/reviewer');
  await reviewer.getByLabel('Reviewer credential',{exact:true}).fill(credential('reviewer'));
  await reviewer.getByRole('button',{name:'Connect workspace'}).click();
  await reviewer.getByLabel(/Patient agrees/).check();
  await reviewer.getByRole('button',{name:'Create patient access QR'}).click();
  const pixelsFor=label=>reviewer.getByAltText(label).evaluate(async img=>{
    await img.decode();
    const c=document.createElement('canvas');
    c.width=img.naturalWidth;c.height=img.naturalHeight;
    const ctx=c.getContext('2d');
    ctx.drawImage(img,0,0);
    return {pixels:Array.from(ctx.getImageData(0,0,c.width,c.height).data),w:c.width,h:c.height};
  });
  const image=await pixelsFor('Single-use patient access QR');
  const link=jsQR(new Uint8ClampedArray(image.pixels),image.w,image.h)?.data;
  assert(link?.startsWith(origin+'/patient#invite='));
  const patient=await context.newPage();
  await patient.goto(origin+'/patient');
  const scan=patient.getByRole('button',{name:'Scan patient access QR'});
  await scan.waitFor();
  assert.equal(await patient.locator('input').count(),0);
  let redemptionCount=0;
  patient.on('request',r=>{if(r.url().endsWith('/patient/redeem'))redemptionCount++});
  await patient.evaluate(pixels=>{
    const canvas=document.createElement('canvas');
    canvas.width=pixels.w;canvas.height=pixels.h;
    const ctx=canvas.getContext('2d');
    const data=new ImageData(new Uint8ClampedArray(pixels.pixels),pixels.w,pixels.h);
    Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:async()=>{
      const stream=canvas.captureStream(10);
      const timer=setInterval(()=>{
        if(stream.getTracks()[0].readyState==='ended')clearInterval(timer);
        else ctx.putImageData(data,0,0);
      },70);
      return stream;
    }});
    Object.defineProperty(window,'BarcodeDetector',{configurable:true,value:class {
      async detect(){return [{rawValue:'https://unrelated.invalid/patient#invite='+'x'.repeat(43)}]}
    }});
  },image);
  await scan.click();
  await patient.getByRole('status',{name:'Unable to complete, retry or request help'}).waitFor();
  assert.equal(redemptionCount,0);
  assert.equal(patient.url(),origin+'/patient');
  await patient.evaluate(()=>Object.defineProperty(window,'BarcodeDetector',{value:undefined}));
  await scan.click();
  const button=name=>patient.getByRole('button',{name,exact:typeof name==='string'});
  const wordless=async()=>{
    assert.doesNotMatch(await patient.locator('main').innerText(),/[\p{L}\p{N}]/u);
    assert(await patient.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  };
  await button('English').click();
  await button('Choose circle').waitFor();
  await button('Return to approved plan').click();
  assert.equal(patient.url(),origin+'/patient');
  assert.equal(await patient.getByLabel('Plan changed').count(),0);
  await wordless();
  for(const [before,after] of [['English','Tamil'],['Tamil','English']]){
    await button('Choose audio language: '+before).click();
    await button(after).waitFor();
    const menu = patient.getByRole('navigation', {name:'Audio languages'});
    const names = ['English', 'தமிழ்', 'हिन्दी', 'తెలుగు', 'മലയാളം'];
    assert.deepEqual(await menu.getByRole('button').allInnerTexts(), names);
    assert.equal((await patient.locator('main').innerText()).replace(/\s/g, ''), names.join(''));
    assert(await patient.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await button(after).click();
    await button('Choose audio language: '+after).waitFor();
    await wordless();
  }
  // Exercise the foreground bell with a simulated scheduled minute and server reply.
  const slot=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Kolkata'}).format(new Date())+'T08:00';
  await patient.clock.setFixedTime(new Date(slot+':00+05:30'));
  const endpoint='**/api/v1/patient/reminder?*';
  let reminders=0;
  await patient.route(endpoint,route=>{
    reminders++;
    return route.fulfill({json:{data:{slot}}});
  });
  const bell=button('Schedule reminders while open');
  assert.equal(await bell.getAttribute('aria-pressed'),'false');
  await bell.click();
  await button('Dismiss plan reminder').waitFor();
  await wordless();
  await button('Dismiss plan reminder').click();
  await bell.click();
  assert.equal(await bell.getAttribute('aria-pressed'),'false');
  assert.equal(reminders,1);
  await patient.unroute(endpoint);
  await patient.clock.setFixedTime(new Date());
  const replay=await context.newPage();
  const denied=replay.waitForResponse(r=>r.url().endsWith('/patient/redeem'));
  await replay.goto(link);
  assert(!(await denied).ok());
  await replay.getByRole('button',{name:'Scan patient access QR'}).waitFor();
  assert.equal(redemptionCount,1);
  await replay.close();
  for(const [shape,count,other] of [['circle',1,'square'],['square',2,'circle']]){
    await button('Package '+shape).click();
    await button('Practise again').click();
    await button('Tamil').click();
    await button('Choose '+shape).click();
    await button('Check answer').click();
    for(let i=0;i<count;i++)await button('Add one object').click();
    await button('Check answer').click();
    await patient.getByRole('status',{name:'Check passed'}).waitFor();
    await button('Choose '+(shape==='circle'?'08:00':'20:00')).click();
    await button('Check answer').click();
    await patient.locator('.guided-steps .finished').nth(2).waitFor();
    await button(/Select scheduled occurrence/).click();
    if(shape==='circle'){
      await patient.evaluate(()=>{
        Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:async()=>{
          throw new DOMException('Denied','NotAllowedError');
        }});
      });
      await button('Scan package QR').click();
      await button('Retry camera access').waitFor();
      await button('Use a saved QR photo').waitFor();
      await button('Stop camera').click();
    }
    const validate=async label=>{
      const result=patient.waitForResponse(r=>r.url().endsWith('/packages/validate'));
      await patient.getByLabel('Package QR image',{exact:true}).setInputFiles(join(dir,'qr-'+label+'.png'));

      return (await result).status();
    };
    assert.equal(await validate(other),409);
    assert.equal(await button(/Record patient self-report/).count(),0);
    await wordless();
    assert.equal(await validate(shape),200);
    await button(/Record patient self-report/).click();
    await patient.getByRole('status',{name:'Self-report recorded'}).waitFor();
    await wordless();
  }
  const caregiver=await context.newPage();
  await caregiver.goto(base+'/caregiver');
  await caregiver.getByLabel('Caregiver credential',{exact:true}).fill(credential('caregiver'));
  await caregiver.getByRole('button',{name:'Open caregiver view'}).click();
  await caregiver.locator('#reports li').nth(1).waitFor();
  assert.equal(await caregiver.locator('#reports li').count(),2);
  reviewer.once('dialog',dialog=>dialog.accept());
  await reviewer.getByRole('button',{name:'Create caregiver QR'}).click();
  const care=await pixelsFor('Single-use caregiver QR');
  const invitation=jsQR(new Uint8ClampedArray(care.pixels),care.w,care.h)?.data;
  assert(invitation?.startsWith(origin+'/caregiver#invite='));
  const invited=await context.newPage();
  await invited.goto(invitation);
  await invited.getByText('Accept read-only invitation').click();
  await invited.locator('#reports li').nth(1).waitFor();
  assert.equal(invited.url(),origin+'/caregiver');
  reviewer.once('dialog',dialog=>dialog.accept());
  await reviewer.getByText('Revoke invited caregivers').click();
  await reviewer.getByText('Invited caregiver access ended.').waitFor();
  await invited.getByText('Refresh evidence').click();
  await invited.getByLabel('Caregiver credential',{exact:true}).waitFor();
  assert.equal(await invited.locator('#reports li').count(),0);
  const resumed=patient.waitForResponse(r=>r.url().endsWith('/patient/resume'));
  await patient.reload();
  assert.equal((await resumed).status(),200);
  await button('Package circle').waitFor();
  await wordless();
  await patient.getByLabel('Plan tools',{exact:true}).click();
  await button('End session').click();
  await scan.waitFor();
  await patient.reload();
  await scan.waitFor();
  await reviewer.getByRole('button',{name:'Replace access QR'}).click();
  await reviewer.getByAltText('Single-use patient access QR').waitFor();
  const nextImage=await pixelsFor('Single-use patient access QR');
  const nextLink=jsQR(new Uint8ClampedArray(nextImage.pixels),nextImage.w,nextImage.h)?.data;
  assert(nextLink?.startsWith(origin+'/patient#invite=')&&nextLink!==link);
  await patient.goto(origin+'/');
  await patient.goto(nextLink);
  await button('Package circle').waitFor();
  reviewer.once('dialog',dialog=>dialog.accept());
  const revoked=reviewer.waitForResponse(r=>r.url().endsWith('/reviewer/revoke-devices'));
  await reviewer.getByRole('button',{name:'Disconnect all patient phones'}).click();
  assert.equal((await revoked).status(),200);
  await patient.reload();
  await scan.waitFor();
  const profiles=reviewer.getByRole('combobox',{name:'Fictional patient'});
  const first=await profiles.inputValue();
  await reviewer.getByText('New fictional patient',{exact:true}).click();
  await reviewer.getByText('No active version loaded',{exact:true}).waitFor();
  await profiles.locator('option').nth(1).waitFor({state:'attached'});
  assert.notEqual(await profiles.inputValue(),first);
  assert.equal(await reviewer.getByLabel('Patient access',{exact:true}).count(),0);
  await profiles.selectOption(first);
  await reviewer.getByRole('button',{name:'Create patient access QR'}).waitFor();
  await reviewer.evaluate(()=>{
    Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:async()=>{
      const canvas=document.createElement('canvas');
      const ctx=canvas.getContext('2d');
      const stream=canvas.captureStream(10);
      window.testTrack=stream.getVideoTracks()[0];
      const timer=setInterval(()=>{
        if(window.testTrack.readyState==='ended')clearInterval(timer);
        ctx.fillText('Fictional prescription',10,30);
      },80);
      return stream;
    }});
  });
  await reviewer.getByText('Scan prescription',{exact:true}).click();
  await reviewer.getByText('Capture and upload').click();
  await reviewer.getByText('Request draft extraction').waitFor();
  assert.equal(await reviewer.evaluate(()=>window.testTrack.readyState),'ended');
  if(process.env.MB_TEST_PASSWORD){
    const staff=await context.newPage();
    await staff.goto(origin+'/reviewer');
    await staff.getByLabel('Pharmacist email').fill('staff@example.invalid');
    await staff.getByLabel('Password',{exact:true}).fill(process.env.MB_TEST_PASSWORD);
    await staff.getByRole('button',{name:'Sign in',exact:true}).click();
    await staff.getByRole('button',{name:'Sign out'}).waitFor();
    assert.notEqual(await staff.getByRole('combobox',{name:'Fictional patient'}).inputValue(),first);
    await staff.getByRole('button',{name:'Sign out'}).click();
    await staff.getByLabel('Pharmacist email').waitFor();
  }
  await context.unrouteAll({behavior:'wait'});
  assert.deepEqual(errors,[]);
  console.log('PASS: decoded invite, wordless login, replay rejection, two quantity checks, swapped tags rejected, two caregiver reports.');
} finally {await browser.close()}
