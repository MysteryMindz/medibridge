import {useEffect, useState} from 'react';
import qr from 'qrcode-generator';
import {api} from './api';

type Display = {image:string; url:string; expires:number};

export function PatientInvite({auth,version,care=false,judge=false}:{judge?:boolean;auth:string;version:string;care?:boolean}) {
  const [code,setCode]=useState<Display|null>(null);
  const [personal,setPersonal]=useState(false);
  const [busy,setBusy]=useState(false);
  const [notice,setNotice]=useState('');
  const local=['127.0.0.1','localhost','[::1]'].includes(location.hostname);
  const permitted=local || location.protocol==='https:';

  useEffect(()=>{
    if(!code)return;
    const timer=window.setTimeout(()=>{
      setCode(null);
      setNotice('Code expired. Create a new one to continue.');
    },Math.max(0,code.expires-Date.now()));
    return ()=>window.clearTimeout(timer);
  },[code]);

  async function revoke(){
    if(!window.confirm(care?'Cancel caregiver invitations and end invited caregiver access?':'Disconnect all patient phones and cancel pending access codes?'))return;
    setBusy(true);
    setCode(null);
    try{
      await api(care?'/reviewer/revoke-caregivers':'/reviewer/revoke-devices',auth,'POST',{});
      setNotice(care?'Invited caregiver access ended.':'All patient phones disconnected. Create a new QR to reconnect.');
    }catch{setNotice('Could not revoke access. Check your connection and retry.')}
    finally{setBusy(false)}
  }

  async function issue(){
    if(care&&!window.confirm("Has the patient agreed to share reports, practice checks and help requests with this caregiver?"))return;
    setBusy(true);
    setCode(null);
    setNotice('');
    try{
      const result=await api<{token:string;expires_at:string}>(care?'/reviewer/caregiver-invites':'/reviewer/invites',auth,'POST',care?{version_id:version,consent_confirmed:true}:{version_id:version,personal});
      const url=location.origin+(care?'/caregiver#invite=':'/patient#invite=')+encodeURIComponent(result.token);
      const symbol=qr(0,'M');
      symbol.addData(url);
      symbol.make();
      setCode({image:symbol.createDataURL(6,24),url,expires:Date.parse(result.expires_at)});
    }catch{
      setNotice('Unable to create access. Refresh the workspace and check the active plan.');
    }finally{setBusy(false)}
  }

  return <aside className="patient-invite" aria-label={care?'Caregiver access':'Patient access'}>
    <div>
      <h3>{care?'Invite a caregiver':'Open the patient plan'}</h3>
      <p>{care?'Optional read-only access for 30 minutes. Show this code privately to the caregiver.':local?'Local preview only. Use the button below on this laptop. A phone needs an HTTPS address it can reach.':
        permitted?'Let the patient scan this private code with their phone camera.':'Patient access requires HTTPS.'}</p>
      {!care&&!judge&&location.protocol==='https:'&&<label>
        <input type="checkbox" checked={personal} disabled={busy||!!code} onChange={e=>setPersonal(e.target.checked)}/>
        Patient agrees to remember this personal phone for 7 days. Anyone using this browser can reopen the plan.
      </label>}
      <p>{care?'Scan within three minutes. Refreshing ends the view.':personal?'Bookmark the patient page on this phone after scanning.':'Temporary access. Closing or refreshing ends the session.'}</p>
      <button type="button" className="quiet" disabled={busy} onClick={revoke}>{care?'Revoke invited caregivers':'Disconnect all patient phones'}</button>
      <button type="button" disabled={!permitted||busy} onClick={issue}>{code?'Replace access QR':care?'Create caregiver QR':'Create patient access QR'}</button>
      {code&&<>
        {(local||judge)&&<button type="button" className="quiet" onClick={()=>{
          if(Date.now()<code.expires)window.open(code.url,'_blank','noopener,noreferrer');
          setCode(null);
        }}>{care?'Open caregiver preview':'Open patient preview'}</button>}
        <button type="button" className="quiet" onClick={()=>setCode(null)}>Hide QR</button>
        <small>Single use · Expires at {new Date(code.expires).toLocaleTimeString()}. Keep private. Use separate labels for packages.</small>
      </>}
      {notice&&<p role="status">{notice}</p>}
    </div>
    {code&&<img src={code.image} alt={care?'Single-use caregiver QR':'Single-use patient access QR'} width="246" height="246"/>}
  </aside>
}
