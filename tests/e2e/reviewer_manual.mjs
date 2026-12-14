import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({executablePath:process.env.MB_CHROMIUM_EXECUTABLE});
try {
 const p=await browser.newPage(); await p.goto('http://127.0.0.1:8000/reviewer');
 await p.getByLabel('Reviewer credential',{exact:true}).fill('reviewer');
 await p.getByRole('button',{name:'Connect workspace',exact:true}).click();
 await p.getByRole('button',{name:'Load fictional example',exact:true}).click();
 await p.getByRole('button',{name:'Save draft',exact:true}).click();
 const approve=p.getByRole('button',{name:'Approve saved instructions',exact:true});
 await p.getByText('Draft saved. Review every field before approving.',{exact:true}).waitFor();
 assert.equal(await approve.isDisabled(),true);
 await p.getByRole('checkbox',{name:/I checked the saved instructions/}).check();
 await approve.click();
 await p.getByText('Plan approved. Enroll its packages before patient reporting.',{exact:true}).waitFor();
 await p.getByRole('button',{name:'Inspect instruction evidence',exact:true}).click();
 await p.getByText('No responses recorded. Understanding remains unobserved.',{exact:true}).waitFor();
 console.log('PASS: actual reviewer manual fallback approval and new-version evidence isolation.');
}finally{await browser.close()}
