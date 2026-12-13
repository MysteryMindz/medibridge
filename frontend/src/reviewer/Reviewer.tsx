import { useState } from 'react';
import { api } from '../app/api';
import fixture from '../../../contracts/fixtures/complete-draft.json';
import './reviewer.css';
import type { components } from '../generated/api';

type Draft = components['schemas']['DraftInput'] & {id: string; revision: number; approved: boolean};
type Plan = components['schemas']['DraftInput'] & {version_id: string};

export function Reviewer() {
  const [token,setToken]=useState('');
  const [source,setSource]=useState(JSON.stringify(fixture,null,2));
  const [draft,setDraft]=useState<Draft|null>(null);
  const [plan,setPlan]=useState<Plan|null>(null);
  const [previous,setPrevious]=useState('');
  const [confirmed,setConfirmed]=useState(false);
  const [status,setStatus]=useState('Create a fictional draft to begin.');
  const [tag,setTag]=useState('');
  const [busy,setBusy]=useState(false);
  const [dirty,setDirty]=useState(false);
  async function run(action:()=>Promise<void>) {setBusy(true); try {await action();} catch(e) {setStatus(e instanceof Error ? e.message : 'Request failed');} finally {setBusy(false);}}
  return <main className="reviewer"><header><span className="eyebrow">MEDIBRIDGE / REVIEWER</span><h1>Clarity starts<br/>with a verified plan.</h1><p>Fictional demonstration · manual entry · professional role simulated</p></header>
    <section className="access"><label>Reviewer session credential<input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="From your local session file"/></label><p>Credentials stay in this tab’s memory. Never paste them into chat or commit them.</p></section>
    <div className="columns"><section><h2>01 / Source and corrections</h2><p>Edit the fictional source fields below. Unknown values must remain null until clarified.</p><label>Draft fields<textarea spellCheck={false} value={source} onChange={e=>{setSource(e.target.value);setConfirmed(false);setDirty(true);}}/></label>
    <button disabled={busy||!token} onClick={()=>run(async()=>{const d=await api<Draft>('/drafts',token,'POST',JSON.parse(source));setDraft(d);setDirty(false);setPlan(null);setTag('');setConfirmed(false);setStatus('Draft created. Review every field before approval.');})}>Create draft</button>
    <button disabled={busy||!draft||draft.approved} onClick={()=>run(async()=>{const d=await api<Draft>(`/drafts/${draft!.id}`,token,'PATCH',{...JSON.parse(source),expected_revision:draft!.revision});setDraft(d);setDirty(false);setConfirmed(false);setStatus('Corrections saved. Approval still required.');})}>Save corrections</button></section>
    <section><h2>02 / Explicit approval</h2><p>The server blocks missing instructions, unsupported regimens and stale revisions.</p><label>Current version being replaced (blank for first plan)<input value={previous} onChange={e=>setPrevious(e.target.value)}/></label><label className="check"><input type="checkbox" checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/>I reviewed the saved draft against its source and resolved all required instructions.</label>
    <button disabled={busy||!draft||draft.approved||!confirmed||dirty} onClick={()=>run(async()=>{const p=await api<Plan>(`/drafts/${draft!.id}/approve`,token,'POST',{expected_revision:draft!.revision,expected_current_version:previous||null,confirmed});setPlan(p);setDraft({...draft!,approved:true});setStatus('Plan approved. Enroll each physical package before patient reporting.');})}>Approve saved draft</button>{dirty&&<p>Save corrections before approving.</p>}
    {draft&&<p>Draft revision {draft.revision} · {draft.approved?'approved':'awaiting review'}</p>}
    {plan&&<><h3>Active approved version</h3><code>{plan.version_id}</code><h2>03 / Package enrollment</h2>{plan.items.map(item=><button key={item.item_id} disabled={busy} onClick={()=>run(async()=>{const binding=await api<{token:string}>('/packages/enroll',token,'POST',{version_id:plan.version_id,item_id:item.item_id});setTag(binding.token);setStatus('Association created. This tag does not authenticate contents or prove ingestion.');})}>Enroll {item.medicine}</button>)}</>}
    {tag&&<label>Package token (encode this opaque value into the package QR)<textarea readOnly value={tag} rows={3}/></label>}</section></div><aside role="status" aria-live="polite">{busy?'Working…':status}</aside><footer>Patient experience and reviewed audio are separate integration milestones.</footer></main>;
}
