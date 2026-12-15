import { PatientInvite } from '../app/PatientInvite';
import { HomeLink } from '../app/Landing';
import { useEffect, useState, useRef } from 'react';
import { api } from '../app/api';
import fixture from '../../../contracts/fixtures/complete-draft.json';
import type { components } from '../generated/api';
import './reviewer.css';
import { InstructionEvidence } from './InstructionEvidence';
import { AudioReview } from './AudioReview';
import { PackageReference } from './PackageReference';

type Input = components['schemas']['DraftInput'];
type Item = components['schemas']['Item'];
type Draft = components['schemas']['DraftView'];
type Plan = components['schemas']['PlanView'];
type Audit = {id:number; kind:string; ref:string; at:string; actor:string};
type Binding = {id:string;version:string;item:string;revoked:number};
type Help = {id:string;reason:string;item_id:string|null;at:string;resolved:string|null};
type Delta = {item_id:string;kind:'added'|'removed'|'changed';before:Item|null;after:Item|null};
const fields = ['medicine','form','symbol','quantity','unit','times','start_date','end_date','food_instruction'] as const;

function Revision({change}:{change:Delta}){
  const {before,after,kind}=change;
  const display=(value:Item[typeof fields[number]])=>Array.isArray(value)?value.join(', '):String(value??'Unspecified');
  return <div style={{overflowWrap:'anywhere'}}>
    <p><b>{after?.medicine??before?.medicine??change.item_id}</b> · {kind}</p>
    {before&&after&&<ul>{fields.filter(key=>JSON.stringify(before[key])!==JSON.stringify(after[key])).map(key=>
      <li key={key}>{key.replace('_',' ')}: {display(before[key])} → <strong>{display(after[key])}</strong></li>
    )}</ul>}
  </div>;
}
type Tag = {binding_id:string;token:string;qr_svg:string};
const empty:Input = {patient_id:'demo-patient',source_reference:'',items:[],unresolved_flags:[]};
const symbolNames = {circle:'Circle',triangle:'Triangle',square:'Square'};
const symbolGlyphs = {circle:'●',triangle:'▲',square:'■'};

function LabelDownload({tag,symbol}:{tag:Tag;symbol:string}) {
  const [png,setPng]=useState('');
  return <>
    <img style={{display:'none'}} alt="" src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(tag.qr_svg)}
      onLoad={e=>{
        const canvas=document.createElement('canvas');
        canvas.width=canvas.height=640;
        const ctx=canvas.getContext('2d');
        if(!ctx)return;
        ctx.fillStyle='#fff';
        ctx.fillRect(0,0,640,640);
        ctx.drawImage(e.currentTarget,0,0,640,640);
        setPng(canvas.toDataURL('image/png'));
      }}/>
    {png&&<a download={'package-'+symbol+'.png'} href={png}>Download {symbol} PNG</a>}
  </>;
}

export function Reviewer() {
  const [scope,setScope]=useState('');
  return <Workspace key={scope} initial={scope} switchTo={setScope}/>;
}

function Workspace({initial,switchTo}:{initial:string;switchTo:(token:string)=>void}) {
  const [token,setToken]=useState(initial);
  const [profiles,setProfiles]=useState<string[]>([]);
  useEffect(()=>{if(initial)void run(connect);},[initial]);

  async function choose(patient?:string){
    if(dirty&&!window.confirm('Discard unsaved edits and change patient?'))return;
    const patient_id=patient??(await api<{patient_id:string}>('/reviewer/profiles',token,'POST',{})).patient_id;
    const next=await api<{credential:string}>('/reviewer/select-profile',token,'POST',{patient_id});
    switchTo(next.credential);
  }
  const [judge,setJudge]=useState(false);
  const [connected,setConnected]=useState(false);
  const [input,setInput]=useState<Input>(empty);
  const [draft,setDraft]=useState<Draft|null>(null);
  const [drafts,setDrafts]=useState<Draft[]>([]);
  const [plan,setPlan]=useState<Plan|null>(null);
  const [audit,setAudit]=useState<Audit[]>([]);
  const [bindings,setBindings]=useState<Binding[]>([]);
  const [help,setHelp]=useState<Help[]>([]);
  const [changes,setChanges]=useState<Delta[]>([]);
  const [preview,setPreview]=useState('');
  const [confirmed,setConfirmed]=useState(false);
  const [dirty,setDirty]=useState(false);
  const [busy,setBusy]=useState(false);
  const [status,setStatus]=useState('Sign in with your assigned pharmacist account or use the rehearsal credential.');
  const [error,setError]=useState(false);
  const [tag,setTag]=useState<Tag|null>(null);
  const [tagSymbol,setTagSymbol]=useState<keyof typeof symbolNames>('circle');
  const [tab,setTab]=useState<'review'|'history'>('review');

  useEffect(()=>()=>{if(preview) URL.revokeObjectURL(preview);},[preview]);
  function notice(message:string,isError=false){setStatus(message);setError(isError);}
  async function run(action:()=>Promise<void>){setBusy(true);setError(false);try{await action();}catch(e){const message=e instanceof Error?e.message:'Request failed';
    if(message.startsWith('PROVIDER_UNAVAILABLE')||message.startsWith('EXTRACTION_TIMEOUT')){
      const reason=message.startsWith('EXTRACTION_TIMEOUT')?'Extraction timed out.':
        message.replace(/^PROVIDER_UNAVAILABLE: ?/,'').replace(/^PROVIDER_UNAVAILABLE$/,'Extraction unavailable.');
      notice(reason+' Your saved draft is unchanged. Enter the fields manually from the source.',true);
    }else notice(message,true);
  }finally{setBusy(false);}}
  function change(next:Input){setInput(next);setDirty(true);setConfirmed(false);}
  function updateItem(index:number,patch:Partial<Item>){change({...input,items:input.items.map((item,i)=>i===index?{...item,...patch}:item)});}
  const [scanning,setScanning]=useState(false);
  function upload(file:Blob){
    void run(async()=>{if(file.size>8*1024*1024)throw new Error('Choose an image smaller than 8 MB.');const response=await fetch('/api/v1/assets',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':file.type},body:file});const body=await response.json();if(!response.ok)throw new Error(body.code);const d=await api<Draft>('/drafts/from-source',token,'POST',{source_id:body.data.asset_id});await loadDraft(d);await refresh();notice('Source uploaded. Unknown fields remain blank until reviewed.');});
  }
  async function showSource(reference:string){
    setPreview('');
    if(!reference.startsWith('asset:')) return;
    const response=await fetch('/api/v1/assets/'+reference.slice(6),{headers:{Authorization:'Bearer '+token}});
    if(!response.ok) throw new Error('Source image unavailable');
    setPreview(URL.createObjectURL(await response.blob()));
  }
  async function loadDraft(d:Draft){
    setDraft(d);setInput({patient_id:d.patient_id,source_reference:d.source_reference,items:d.items,unresolved_flags:d.unresolved_flags??[]});setDirty(false);setConfirmed(false);setTag(null);
    await showSource(d.source_reference);
    notice(d.approved?'Approved snapshot loaded. Create a new draft to make changes.':'Saved draft loaded for review.');
  }
  async function refresh(){
    const results=await Promise.allSettled([
      api<{drafts:Draft[]}>('/reviewer/drafts',token),
      api<Plan>('/reviewer/plan',token),
      api<{events:Audit[]}>('/reviewer/timeline',token),
      api<{bindings:Binding[]}>('/packages',token),
      api<{requests:Help[]}>('/reviewer/help',token)
    ]);
    if(results[0].status==='fulfilled') setDrafts(results[0].value.drafts);
    if(results[1].status==='fulfilled'){
      setPlan(results[1].value);
      setChanges([]);
      const diff=await api<{predecessor_id:string|null;changes:Delta[]}>('/plans/'+results[1].value.version_id+'/changes',token);
      setChanges(diff.predecessor_id ? diff.changes : []);
    }else {setPlan(null);setChanges([]);}
    if(results[2].status==='fulfilled') setAudit(results[2].value.events);
    if(results[3].status==='fulfilled') setBindings(results[3].value.bindings);
    if(results[4].status==='fulfilled') setHelp(results[4].value.requests);
  }
  async function connect(){
    const session=await api<{role:string;patient_id:string;judge?:boolean}>('/session',token);
    if(session.role!=='reviewer') throw new Error('A reviewer credential is required.');
    setProfiles((await api<{patients:string[]}>('/reviewer/profiles',token)).patients);
    if(session.judge){
      const {drafts}=await api<{drafts:Draft[]}>('/reviewer/drafts',token);
      await loadDraft(drafts[0]);
      setJudge(true);
      setConnected(true);
      await refresh();
      notice('Judge demo · 30 minutes. Compare the two entries with the exercise card, then confirm and approve.');
      return;
    }
    setConnected(true);setInput({...empty,patient_id:session.patient_id});await refresh();notice('Connected. Upload a fictional source or load the example.');
  }
  // API inputs are rebuilt explicitly: response-only metadata must never be sent back.
  function cleanInput():Input{return {patient_id:input.patient_id,source_reference:input.source_reference,items:input.items,unresolved_flags:(input.unresolved_flags??[]).map(x=>x.trim()).filter(Boolean)};}

  const repeatedSymbol = new Set(input.items.map(i=>i.symbol)).size !== input.items.length;
  const concerns = input.items.flatMap((item,index) => {
    const missing = [...fields,'evidence' as const].filter(field => {
      const value = item[field];
      return value == null || !String(value).trim() || (Array.isArray(value) && value.some(v=>!v.trim()));
    });
    return missing.length ? ['Medicine '+(index+1)+' needs '+missing.map(f=>f.replaceAll('_',' ')).join(', ')] : [];
  });
  if(repeatedSymbol) concerns.push('Assign each medicine a different package shape. Three shapes are available.');
  if(input.unresolved_flags?.some(flag=>flag.trim())) concerns.push('Resolve the flagged issues against the source before approval.');
  const nextStep = !input.source_reference.trim() ? 'Add a source reference' :
    !input.items.length ? 'Add a medicine' : concerns.length ? 'Resolve the highlighted issues' :
    dirty || !draft ? 'Save the draft for review' : draft.approved ? 'Approved snapshot' :
    !confirmed ? 'Compare the saved instructions with the source' : 'Review the approval before sharing';
  return <main className="reviewer">
    <header className="topbar"><HomeLink/><small>REVIEWER</small><span className="mode">Fictional demonstration</span></header>
    <div className={connected?"hero signed-in":"hero"}><div><p className="eyebrow">REVIEWER WORKSPACE</p><h1>Prescription review</h1><p>Check the instructions against the source before approving a plan.</p></div>{!connected&&<div className="session-card">
      <form onSubmit={e=>{
        e.preventDefault();
        const form=e.currentTarget;
        const fields=new FormData(form);
        form.reset();
        void run(async()=>{
          const response=await fetch('/api/v1/reviewer/login',{
            method:'POST',headers:{'Content-Type':'application/json'},redirect:'error',
            body:JSON.stringify({email:fields.get('email'),password:fields.get('password')}),
          });
          if(!response.ok)throw Error(response.status===429?'Try again in a minute.':'Check your pharmacist email and password.');
          switchTo((await response.json()).data.credential);
        });
      }}>
        <label>Pharmacist email<input required type="email" name="email" autoComplete="username"/></label>
        <label>Password<input required type="password" name="password" autoComplete="current-password"/></label>
        <button disabled={busy}>Sign in</button>
      </form>
      <label>Reviewer credential<input type="password" autoComplete="off" value={initial?'':token} disabled={!!initial}
        onChange={e=>setToken(e.target.value)} placeholder="Demo access only"/></label>
      <button disabled={busy||!token} onClick={()=>run(connect)}>Connect workspace</button>
    </div>}</div>
    {connected&&<div className="section-heading">
      <label>Fictional patient
        <select disabled={busy} value={input.patient_id} onChange={e=>{const id=e.target.value;void run(()=>choose(id));}}>
          {profiles.map((id,i)=><option key={id} value={id}>Patient {i+1} · {id.slice(-6)}</option>)}
        </select>
      </label>
      {!judge&&<button className="quiet" disabled={busy||profiles.length>=10} onClick={()=>void run(()=>choose())}>New fictional patient</button>}
      <button className="quiet" disabled={busy} onClick={()=>void run(refresh)}>Refresh session</button>
      <button className="quiet" disabled={busy} onClick={()=>void run(async()=>{
        await api('/reviewer/logout',token,'POST',{});
        window.location.reload();
      })}>Sign out</button>
    </div>}
    <nav aria-label="Reviewer sections"><button className={tab==='review'?'selected':'quiet'} onClick={()=>setTab('review')}>Review & enrollment</button><button className={tab==='history'?'selected':'quiet'} onClick={()=>{setTab('history');if(connected)void run(refresh);}}>Evidence & help</button><span>{plan?'An approved version is active':'No active version loaded'}</span></nav>
    {connected&&tab==='review'&&<>
      <div className="review-path" aria-label="Jump to review steps" role="group">
<a href="#source"><span>01</span>Source</a>
<a href="#instructions"><span>02</span>Instructions</a>
<a href="#approval"><span>03</span>Approval</a>
{plan?<a href="#packages"><span>04</span>Active packages</a>:<span aria-disabled="true"><span>04</span>After approval</span>}
</div>
{judge?<div id="source" className="toolbar"><strong>Judge demo · 30 minutes</strong> This example is fixed. Signing in again starts a fresh exercise. Uploads and live AI are disabled.</div>:<div id="source" className="toolbar">
      <button disabled={busy} onClick={()=>setScanning(true)}>Scan prescription</button>
      {scanning&&<PrescriptionCamera close={()=>setScanning(false)} upload={upload}/>}
      <label className="upload">Upload fictional prescription<input type="file" accept="image/png,image/jpeg" disabled={busy} onChange={e=>{
        const file=e.target.files?.[0];
        e.target.value='';
        if(file)upload(file);
      }}/></label>
      <button className="quiet" disabled={busy} onClick={()=>{setInput({...fixture,items:fixture.items.map(item => ({...item,form:'capsule',unit:'capsule'})),patient_id:input.patient_id} as Input);setDraft(null);setDirty(true);setConfirmed(false);setTag(null);setPreview('');notice('Fictional example loaded. Save it before approval.');}}>Load fictional example</button>
      <label className="saved-label">Saved drafts<select value={draft?.id??''} onChange={e=>{const d=drafts.find(x=>x.id===e.target.value);if(d)void run(()=>loadDraft(d));}}><option value="">Select a saved draft{dirty?' (discards edits)':''}</option>{drafts.map(d=><option key={d.id} value={d.id}>{d.approved?'Approved':'Draft'} · {d.id.slice(0,8)} · revision {d.revision}</option>)}</select></label></div>}
      <div className="review-prompt"><strong>{nextStep}</strong><a href={!input.source_reference.trim()?'#source-ref':concerns.length||!input.items.length?'#instructions':'#approval'}>Go to section ↓</a></div>
<div className="columns"><section className="source-panel"><div className="section-heading"><span className="step">01</span><h2>Original source</h2></div>{judge?<p>Compare both medicines with the card below before confirming.</p>:preview?<img className="source-image" src={preview} alt="Uploaded fictional prescription source"/>:<div className="source-empty"><span aria-hidden="true">▤</span><p>Upload a source image for side-by-side review.<br/>The fictional example can be entered manually.</p></div>}
      <label>Source reference<textarea readOnly={judge} id="source-ref" rows={3} value={input.source_reference} onChange={e=>change({...input,source_reference:e.target.value})}/></label>
      {draft&&input.source_reference.startsWith('asset:')&&<button className="quiet" disabled={busy||dirty||draft.approved} onClick={()=>run(async()=>{const d=await api<Draft>('/drafts/'+draft.id+'/extract',token,'POST',{expected_revision:draft.revision});await loadDraft(d);await refresh();notice('Extraction produced a draft. Review is still required.');})}>Request draft extraction</button>}
      {!judge&&<p className="hint">Extraction requires server-side provider configuration. A configured provider is not a verified live result; manual review remains available if it fails.</p>}</section>
      <section id="instructions" className="fields-panel"><div className="section-heading"><span className="step">02</span><h2>Reviewed instructions</h2><span className="badge">{dirty?'Unsaved':draft?.approved?'Approved snapshot':'Draft'}</span></div>
      {concerns.length>0&&<div className="concerns" role="status"><strong>Needs clarification</strong><ul>{concerns.map(c=><li key={c}>{c}</li>)}</ul></div>}
      {input.items.map((item,index)=><fieldset disabled={judge} key={item.item_id}><legend>Medicine {index+1} <span className={'symbol '+item.symbol}>{symbolGlyphs[item.symbol??'circle']}</span></legend>
        <div className="field-grid"><label>Medicine identity<input value={item.medicine??''} onChange={e=>updateItem(index,{medicine:e.target.value||null})}/></label><label>Package symbol<select value={item.symbol??'circle'} onChange={e=>updateItem(index,{symbol:e.target.value as Item['symbol']})}>{Object.entries(symbolNames).map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></label>
        <label>Form<select value={item.form??''} onChange={e=>updateItem(index,{form:e.target.value||null})}><option value="">Unknown</option><option value="tablet">Tablet</option><option value="capsule">Capsule</option></select></label>
        <label>Quantity<input type="number" min={1} max={12} step={1} value={item.quantity??''} onChange={e=>updateItem(index,{quantity:e.target.value===''?null:Number(e.target.value)})}/></label>
        <label>Quantity unit<select value={item.unit??''} onChange={e=>updateItem(index,{unit:e.target.value||null})}><option value="">Unknown</option><option value="tablet">Tablet</option><option value="capsule">Capsule</option></select></label>
        <label>Times (HH:MM, comma separated)<input value={(item.times??[]).join(', ')} onChange={e=>updateItem(index,{times:e.target.value ? e.target.value.split(',').map(x=>x.trim()) : []})} placeholder="Unknown until clarified"/></label>
        <label>Start date<input type="date" value={item.start_date??''} onChange={e=>updateItem(index,{start_date:e.target.value||null})}/></label>
        <label>End date<input type="date" value={item.end_date??''} onChange={e=>updateItem(index,{end_date:e.target.value||null})}/></label>
        <label>Food instruction<select value={item.food_instruction??''} onChange={e=>updateItem(index,{food_instruction:(e.target.value||null) as Item['food_instruction']})}><option value="">Unknown</option><option value="before">Before food</option><option value="after">After food</option><option value="with">With food</option><option value="not_applicable">Explicitly not applicable</option></select></label>
        <label>Source evidence / clarification<input value={item.evidence??''} onChange={e=>updateItem(index,{evidence:e.target.value})}/></label></div>
        {input.items.length>1&&<button className="text-button" onClick={()=>change({...input,items:input.items.filter((_,i)=>i!==index)})}>Remove this item</button>}
      </fieldset>)}
      {!judge&&<button className="quiet" disabled={input.items.length>=10} onClick={()=>change({...input,items:[...input.items,{item_id:'item-'+crypto.randomUUID(),medicine:null,form:null,quantity:null,unit:null,times:[],start_date:null,end_date:null,food_instruction:null,symbol: (['circle','triangle','square'] as const).find(s=>!input.items.some(i=>i.symbol===s))??'circle',evidence:''}]})}>Add medicine</button>}
      <label>Unresolved issues (one per line)<textarea readOnly={judge} rows={2} value={(input.unresolved_flags??[]).join('\n')} onChange={e=>change({...input,unresolved_flags:e.target.value.split('\n')})}/></label>
      <div id="approval" className="section-heading"><span className="step">03</span><h2>Approval</h2></div>
<p className="review-next" role="status">{nextStep}</p>
{!judge&&<button disabled={busy||!input.items.length||!input.source_reference.trim()} onClick={()=>run(async()=>{const body=cleanInput();const d=await api<Draft>(draft&&!draft.approved?'/drafts/'+draft.id:'/drafts',token,draft&&!draft.approved?'PATCH':'POST',draft&&!draft.approved?{...body,expected_revision:draft.revision}:body);await loadDraft(d);await refresh();notice('Draft saved. Review every field before approving.');})}>{draft?.approved?'Save as new draft':'Save draft'}</button>}
      <div className="approval"><label className="check"><input type="checkbox" checked={confirmed} disabled={dirty||!draft||draft.approved} onChange={e=>setConfirmed(e.target.checked)}/>I checked the saved instructions against the source and resolved all uncertainty.</label><p>Approval replaces the active version. Existing package bindings must be re-enrolled.</p>
      <button disabled={busy||!draft||draft.approved||!confirmed||dirty||concerns.length>0} onClick={()=>run(async()=>{const p=await api<Plan>('/drafts/'+draft!.id+'/approve',token,'POST',{expected_revision:draft!.revision,expected_current_version:plan?.version_id??null,confirmed});setPlan(p);setDraft({...draft!,approved:true});setTag(null);await refresh();notice('Plan approved. Enroll its packages before patient reporting.');})}>Approve saved instructions</button>
      {dirty&&<small>Save changes before approval.</small>}</div></section></div>
      {plan&&<section id="packages" className="enrollment"><div className="section-heading"><span className="step">04</span><h2>Active plan & package enrollment</h2></div><p>Approved {new Date(plan.approved_at).toLocaleString()} · <code>{plan.version_id}</code></p>
      <PatientInvite judge={judge} key={plan.version_id} auth={token} version={plan.version_id}/>
      <PatientInvite judge={judge} care key={'care-'+plan.version_id} auth={token} version={plan.version_id}/>
      {changes.length>0&&<div className="change-note"><strong>Changes since the previous approval</strong>{changes.map(c=><Revision key={c.item_id} change={c}/>)}<p>Re-teach new or changed instructions. Check package enrollment for the active plan.</p></div>}
      <InstructionEvidence key={plan.version_id} token={token} version={plan.version_id}/><div className="package-grid">{plan.items.map(item=><article key={item.item_id}><span className={'symbol large '+item.symbol}>{symbolGlyphs[item.symbol??'circle']}</span><h3>{item.medicine}</h3><p>{item.quantity} {item.unit} · {(item.times??[]).join(', ')}</p><button disabled={busy} onClick={()=>run(async()=>{const t=await api<Tag>('/packages/enroll',token,'POST',{version_id:plan.version_id,item_id:item.item_id});setTag(t);setTagSymbol(item.symbol??'circle');await refresh();notice('Package association enrolled. Attach the generated label to the reviewed package.');})}>Generate package label</button></article>)}</div>
      {tag&&<div className="label-area"><div className="print-label"><span className={'symbol large '+tagSymbol} aria-label={symbolNames[tagSymbol]}>{symbolGlyphs[tagSymbol]}</span><img src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(tag.qr_svg)} alt="Opaque package association QR code"/></div><div><h3>Ready to attach</h3><p>The label contains a package-association token. It does not authenticate medicine contents.</p><button onClick={()=>window.print()}>Print wordless label</button><LabelDownload key={tag.binding_id} tag={tag} symbol={tagSymbol}/><a download="package-label.svg" href={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(tag.qr_svg)}>Download SVG</a><details><summary>Manual tag fallback</summary><p>Reviewer only. Use this code with the fictional patient session if the camera cannot scan. Do not put it in a URL or show it in the recording.</p><input aria-label="Fictional package tag code" readOnly value={tag.token} autoComplete="off" spellCheck={false} onFocus={e=>e.currentTarget.select()}/><button className="quiet" onClick={()=>void run(async()=>{if(!navigator.clipboard){notice('Select the code and copy it manually.');return;}try{await navigator.clipboard.writeText(tag.token);notice('Fictional tag code copied.');}catch{notice('Clipboard access is unavailable. Select and copy the code manually.');}})}>Copy fictional tag code</button></details>{!judge&&<PackageReference key={tag.binding_id} binding={tag.binding_id} token={token}/>}</div></div>}
      {bindings.length>0&&<details><summary>Manage package associations</summary>{bindings.map(b=><div className="binding" key={b.id}><span>{b.item} · {b.version===plan.version_id?'active version':'old version'} · {b.revoked?'revoked':'enrolled'}</span><button className="quiet" disabled={busy||!!b.revoked} onClick={()=>run(async()=>{await api('/packages/'+b.id+'/revoke',token,'POST',{reason:'Reviewer requested revocation'});await refresh();notice('Package association revoked.');})}>Revoke</button></div>)}</details>}</section>}
      {plan&&!judge&&<AudioReview key={plan.version_id} plan={plan} token={token}/>}
    </>}
    {connected&&tab==='history'&&<div className="columns history"><section><h2>Help requests</h2><p>These are recorded requests. No external message is sent automatically.</p>{help.length===0?<p className="empty">No recorded help requests.</p>:help.map(h=><article className="help-card" key={h.id}><strong>{h.reason.replaceAll('_',' ')}</strong><p>{h.item_id??'Plan'} · {new Date(h.at).toLocaleString()}</p><button disabled={busy||!!h.resolved} onClick={()=>run(async()=>{await api('/help/'+h.id+'/resolve',token,'POST',{confirmed:true,note:'Reviewer marked help handled in demo'});await refresh();notice('Help request marked handled.');})}>{h.resolved?'Handled':'Mark handled'}</button></article>)}</section>
    <section><h2>Recorded evidence</h2><p>Source actions, approvals, observed answers and rejected operations.</p><ol className="timeline">{audit.map(a=><li key={a.id}><strong>{a.kind.replaceAll('_',' ')}</strong><time>{new Date(a.at).toLocaleString()}</time><small>{a.actor} · {a.ref}</small></li>)}</ol>{audit.length===0&&<p className="empty">No events recorded yet.</p>}</section></div>}
    {!connected&&<section className="welcome"><h2>Every instruction starts as a draft.</h2><p>Connect your reviewer session to upload a source, inspect fields and approve a version. Only fictional data belongs in this prototype.</p></section>}
    <aside className={error?'error':''} role="status" aria-live="polite">{busy?'Working…':status}{!busy&&status&&<button aria-label="Dismiss message" onClick={()=>notice('')}>×</button>}</aside>
    <footer>Prototype scope: fixed oral-solid regimens · patient events are self-reports · package association does not prove contents or ingestion.</footer>
  </main>;
}


function PrescriptionCamera({close,upload}:{close:()=>void;upload:(file:Blob)=>void}) {
  const dialog=useRef<HTMLDialogElement>(null);
  const video=useRef<HTMLVideoElement>(null);
  const [ready,setReady]=useState(false);
  const [error,setError]=useState('');
  useEffect(()=>{
    dialog.current?.showModal();
    let disposed=false;
    let stream:MediaStream|undefined;
    function stop(){stream?.getTracks().forEach(track=>track.stop());}
    async function start(){
      try{
        stream=await navigator.mediaDevices.getUserMedia({
          video:{facingMode:{ideal:'environment'},width:{ideal:2560},height:{ideal:1920}},audio:false,
        });
        if(disposed||!video.current){stop();return;}
        video.current.srcObject=stream;
        await video.current.play();
      }catch{
        stop();
        if(!disposed)setError('Camera unavailable. Allow camera access over HTTPS or upload a photo.');
      }
    }
    void start();
    const hide=()=>{if(document.hidden)close();};
    document.addEventListener('visibilitychange',hide);
    return ()=>{disposed=true;stop();document.removeEventListener('visibilitychange',hide);};
  },[]);
  function capture(){
    const source=video.current;
    if(!source?.videoWidth||!source.videoHeight)return;
    setReady(false);
    const canvas=document.createElement('canvas');
    const scale=Math.min(1,3000/Math.max(source.videoWidth,source.videoHeight));
    canvas.width=Math.round(source.videoWidth*scale);
    canvas.height=Math.round(source.videoHeight*scale);
    canvas.getContext('2d')!.drawImage(source,0,0,canvas.width,canvas.height);
    canvas.toBlob(blob=>{
      if(!dialog.current?.open)return;
      if(!blob){setError('Capture failed. Close and upload a photo.');return;}
      close();
      upload(blob);
    },'image/jpeg',0.92);
  }
  return <dialog ref={dialog} aria-label="Prescription camera" onCancel={close}
    style={{width:'min(92vw,42rem)',border:0,borderRadius:20,padding:20}}>
    <h2>Scan prescription</h2>
    <p>Fictional prescriptions only. Fit the entire page in the frame.</p>
    {error?<p role="alert">{error}</p>:<video ref={video} muted playsInline onPlaying={()=>setReady(true)}
      style={{width:'100%',maxHeight:'55dvh',background:'#132c32',borderRadius:12}}/>}
    <div className="toolbar">
      <button disabled={!ready||!!error} onClick={capture}>Capture and upload</button>
      <button className="quiet" onClick={close}>Cancel</button>
    </div>
  </dialog>;
}
