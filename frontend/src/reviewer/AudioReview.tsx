import {useEffect,useState} from 'react';
import {api} from '../app/api';
import {languages,type Language} from '../patient/voiceCues';
import type {components} from '../generated/api';

type Plan=components['schemas']['PlanView'];
type Dimension='package'|'quantity'|'time';

export function AudioReview({plan,token}:{plan:Plan;token:string}) {
  const [item,setItem]=useState(plan.items[0]?.item_id??'');
  const [dimension,setDimension]=useState<Dimension>('package');
  const [purpose,setPurpose]=useState<'base'|'retry'>('base');
  const [language,setLanguage]=useState<Language>('en');
  const [script,setScript]=useState('');
  const [clip,setClip]=useState<File|null>(null);
  const [url,setUrl]=useState('');
  const [reviewed,confirm]=useState(false);
  const [busy,setBusy]=useState(false);
  const [status,note]=useState('');
  const [candidate,setCandidate]=useState('');
  const [published,setPublished]=useState(false);
  const reset=()=>{confirm(false);setCandidate('');setPublished(false);note('');};
  useEffect(()=>{
    if(!clip){setUrl('');return;}
    const preview=URL.createObjectURL(clip);
    setUrl(preview);
    return ()=>URL.revokeObjectURL(preview);
  },[clip]);
  async function publish(){
    if(!clip||!reviewed||!script.trim()||!item||busy||published)return;
    if(clip.size>8*1024*1024){note('Choose a PCM WAV under 8 MB.');return;}
    const variant=candidate||('reviewed-'+crypto.randomUUID()+(purpose==='retry'?'-02-retry':'-01-base'));
    setCandidate(variant);setBusy(true);note('');
    try{
      const response=await fetch('/api/v1/assets',{
        method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'audio/wav'},body:clip
      });
      const value=await response.json();
      if(!response.ok)throw new Error(value.code||'Audio upload failed.');
      await api('/variants',token,'POST',{
        version_id:plan.version_id,item_id:item,dimension,language,
        variant_id:variant,script:script.trim(),audio_asset_id:value.data.asset_id,confirmed:true
      });
      setPublished(true);confirm(false);note(`Reviewed ${languages[language].label} explanation is available for this plan version.`);
    }catch(error){
      const message=error instanceof Error?error.message:'Upload failed.';
      if(message==='VARIANT_EXISTS'){setPublished(true);confirm(false);note('This explanation was already added. Refresh the patient view to check it.');}
      else note(message==='VERSION_CONFLICT'?'The plan changed. Refresh the reviewer and check the clip against the new version.':message);
    }finally{setBusy(false);}
  }
  return <section className="enrollment" aria-label={languages[language].label+" audio review"}>
    <div className="section-heading"><span className="step">04</span><h2>Review {languages[language].label} audio</h2></div>
    <p>Only use a fictional clip checked by a fluent speaker of the selected language. An upload remains private until it is approved for this exact plan version.</p>
    <fieldset disabled={busy}>
      <div className="field-grid">
        <label>Approved item<select value={item} onChange={e=>{setItem(e.target.value);reset();}}>
          {plan.items.map(i=><option key={i.item_id} value={i.item_id}>{i.medicine??i.item_id}</option>)}
        </select></label>
        <label>Explanation topic<select value={dimension} onChange={e=>{setDimension(e.target.value as Dimension);reset();}}>
          <option value="package">Package</option><option value="quantity">Quantity</option><option value="time">Time</option>
        </select></label>
        <label>Audio language<select aria-label="Audio language" value={language} onChange={e=>{setLanguage(e.target.value as Language);setClip(null);setScript('');reset();}}>{Object.entries(languages).map(([i,l])=><option key={i} value={i}>{l.label}</option>)}</select></label>
        <label>When to play<select value={purpose} onChange={e=>{setPurpose(e.target.value as 'base'|'retry');reset();}}>
          <option value="base">Initial explanation</option><option value="retry">Different cue after an incorrect answer</option>
        </select></label>
      </div>
      <label>Reviewed {languages[language].label} transcript<textarea value={script} rows={2} maxLength={2000} onChange={e=>{setScript(e.target.value);reset();}}/></label>
      <label>{languages[language].label} WAV file<input key={language} type="file" accept=".wav,audio/wav" onChange={e=>{setClip(e.target.files?.[0]??null);reset();}}/></label>
      {url&&<audio controls src={url} aria-label={`Preview candidate ${languages[language].label} audio`}/>}
      <label className="check"><input type="checkbox" checked={reviewed} disabled={!clip||!script.trim()||published}
        onChange={e=>confirm(e.target.checked)}/>I listened to this clip and checked the audio against the approved instructions.</label>
      <button disabled={!reviewed||busy||published} onClick={()=>void publish()}>Publish reviewed audio</button>
    </fieldset>
    {status&&<p role="status">{status}</p>}
  </section>;
}
