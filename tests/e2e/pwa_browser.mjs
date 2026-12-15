// Use Playwright against a built site with an isolated local rehearsal server.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';

const base=process.env.MB_SMOKE_ORIGIN || 'http://127.0.0.1:8062';
assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(base));
const browser=await chromium.launch({executablePath:process.env.MB_CHROMIUM_EXECUTABLE || undefined});
try {
  const context=await browser.newContext({viewport:{width:390,height:844}});
  context.setDefaultTimeout(8000);
  const page=await context.newPage();
  await page.goto(base+'/');
  await page.waitForFunction(()=>navigator.serviceWorker?.controller);
  const session=await context.newCDPSession(page);
  const {errors}=await session.send('Page.getAppManifest');
  assert.deepEqual(errors,[]);
  await page.evaluate(async()=>{
    const manifest=await (await fetch(document.querySelector('link[rel=manifest]').href)).json();
    if(manifest.display!=='standalone'||manifest.start_url!=='/')throw Error('Unsafe app entry');
    for(const icon of manifest.icons){
      const img=new Image();
      img.src=icon.src;
      await img.decode();
      if(img.naturalWidth+'x'+img.naturalHeight!==icon.sizes)throw Error('Wrong icon size');
    }
  });
  await context.setOffline(true);
  await page.goto(base+'/patient#invite=fictional');
  await page.getByRole('link',{name:'Reconnect'}).waitFor();
  assert.equal(page.url(),base+'/patient');
  assert.equal(await page.locator('body').innerText(),'');
  assert.equal(await page.locator('input,button').count(),0);
  for(const [path,method] of [['/api/v1/health','GET'],['/api/v1/reports','POST']]){
    assert.equal(await page.evaluate(async ([p,m])=>{
      try{await fetch(p,{method:m});return false}catch{return true}
    },[path,method]),true);
  }
  assert.deepEqual(await page.evaluate(()=>caches.keys()),[]);
  await context.setOffline(false);
  await page.getByRole('link',{name:'Reconnect'}).click();
  await page.getByLabel('Patient credential',{exact:true}).waitFor();
  assert.equal(await page.evaluate(async()=>(await fetch('/api/v1/health')).status),200);
  console.log('PASS: manifest, sizes, service worker, wordless offline, no API interception/cache, online recovery.');
} finally {await browser.close()}
