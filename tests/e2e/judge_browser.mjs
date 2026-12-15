/** Run against a disposable local Render launcher with judge mode enabled. */
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';

const base=process.env.MB_SMOKE_ORIGIN || 'http://127.0.0.1:18479';
assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(base));
const browser=await chromium.launch({executablePath:process.env.MB_CHROMIUM_EXECUTABLE||undefined});
try {
  const context=await browser.newContext();
  context.setDefaultTimeout(8000);
  const p=await context.newPage();
  p.on('dialog',d=>d.accept());
  await p.goto(base+'/reviewer');
  await p.getByLabel('Pharmacist email').fill('judge@medibridge.example');
  await p.getByLabel('Password',{exact:true}).fill('TryMediBridge');
  const click=name=>p.getByRole('button',{name,exact:true}).click();
  await click('Sign in');
  await p.getByLabel(/I checked the saved/).check();
  await click('Approve saved instructions');
  const labels={};
  for(const [i,shape] of ['circle','square'].entries()){
    await p.getByRole('button',{name:'Generate package label'}).nth(i).click();
    const ready=p.waitForEvent('download');
    await p.getByRole('link',{name:'Download '+shape+' PNG'}).click();
    const file=await ready;
    labels[shape]={name:file.suggestedFilename(),mimeType:'image/png',buffer:await readFile(await file.path())};
  }
  console.log('Judge approval and both PNG downloads passed');
  async function preview(role){
    await click('Create '+role+(role==='patient'?' access':'')+' QR');
    const opened=context.waitForEvent('page');
    await click('Open '+role+' preview');
    return opened;
  }
  const patient=await preview('patient');
  const tap=name=>patient.getByRole('button',{name,exact:typeof name==='string'}).click();
  for(const name of ['English','Choose circle','Check answer','Add one object','Check answer','Choose 08:00','Check answer'])await tap(name);
  await patient.locator('.guided-steps .finished').nth(2).waitFor();
  await tap(/Select scheduled occurrence/);
  for(const shape of ['square','circle']){
    const check=patient.waitForResponse(r=>r.url().endsWith('/packages/validate'));
    await patient.getByLabel('Package QR image',{exact:true}).setInputFiles(labels[shape]);
    assert.equal((await check).status(),shape==='square'?409:200);
    if(shape==='square')assert.equal(await patient.getByRole('button',{name:/Record patient self-report/}).count(),0);
  }
  await tap(/Record patient self-report/);
  await patient.getByRole('status',{name:'Self-report recorded'}).waitFor();
  const caregiver=await preview('caregiver');
  await caregiver.getByRole('button',{name:'Accept read-only invitation'}).click();
  await caregiver.locator('#reports li').first().waitFor();
  console.log('Practice, wrong label, correct label and caregiver report passed');
}finally{await browser.close()}
