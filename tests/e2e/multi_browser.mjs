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
  const reviewer=await context.newPage();
  await reviewer.goto(base+'/reviewer');
  await reviewer.getByLabel('Reviewer credential',{exact:true}).fill(credential('reviewer'));
  await reviewer.getByRole('button',{name:'Connect workspace'}).click();
  await reviewer.getByRole('button',{name:'Create patient access QR'}).click();
  const image=await reviewer.getByAltText('Single-use patient access QR').evaluate(async img=>{
    await img.decode();
    const c=document.createElement('canvas');
    c.width=img.naturalWidth;c.height=img.naturalHeight;
    const ctx=c.getContext('2d');
    ctx.drawImage(img,0,0);
    return {pixels:Array.from(ctx.getImageData(0,0,c.width,c.height).data),w:c.width,h:c.height};
  });
  const link=jsQR(new Uint8ClampedArray(image.pixels),image.w,image.h)?.data;
  assert(link?.startsWith(base+'/patient#invite='));
  const patient=await context.newPage();
  await patient.goto(link);
  const button=name=>patient.getByRole('button',{name,exact:typeof name==='string'});
  const wordless=async()=>{
    assert.doesNotMatch(await patient.locator('main').innerText(),/[\p{L}\p{N}]/u);
    assert(await patient.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  };
  await button('Choose circle').waitFor();
  await button('Return to approved plan').click();
  assert.equal(patient.url(),base+'/patient');
  assert.equal(await patient.getByLabel('Plan changed').count(),0);
  await wordless();
  const replay=await context.newPage();
  const denied=replay.waitForResponse(r=>r.url().endsWith('/patient/redeem'));
  await replay.goto(link);
  assert(!(await denied).ok());
  await replay.getByLabel('Patient credential',{exact:true}).waitFor();
  await replay.close();
  for(const [shape,count,other] of [['circle',1,'square'],['square',2,'circle']]){
    await button('Package '+shape).click();
    await button('Practise again').click();
    await button('Choose '+shape).click();
    await button('Check answer').click();
    for(let i=0;i<count;i++)await button('Add one object').click();
    await button('Check answer').click();
    await patient.getByRole('status',{name:'Check passed'}).waitFor();
    await button('Choose '+(shape==='circle'?'08:00':'20:00')).click();
    await button('Check answer').click();
    await patient.locator('.guided-steps .finished').nth(2).waitFor();
    await button(/Select scheduled occurrence/).click();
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
  assert.deepEqual(errors,[]);
  console.log('PASS: decoded invite, wordless login, replay rejection, two quantity checks, swapped tags rejected, two caregiver reports.');
} finally {await browser.close()}
