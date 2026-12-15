import {useEffect, useState} from 'react';
import qr from 'qrcode-generator';
import {api} from './api';

type Display = {image:string; url:string; expires:number};

export function PatientInvite({auth,version}:{auth:string;version:string}) {
  const [code,setCode]=useState<Display|null>(null);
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

  async function issue(){
    setBusy(true);
    setCode(null);
    setNotice('');
    try{
      const result=await api<{token:string;expires_at:string}>('/reviewer/invites',auth,'POST',{version_id:version});
      const url=location.origin+'/patient#invite='+encodeURIComponent(result.token);
      const symbol=qr(0,'M');
      symbol.addData(url);
      symbol.make();
      setCode({image:symbol.createDataURL(6,24),url,expires:Date.parse(result.expires_at)});
    }catch{
      setNotice('Unable to create access. Refresh the workspace and check the active plan.');
    }finally{setBusy(false)}
  }

  return <aside className="patient-invite" aria-label="Patient access">
    <div>
      <h3>Open the patient plan</h3>
      <p>{local?'Local preview only. Use the button below on this laptop. A phone needs an HTTPS address it can reach.':
        permitted?'Let the patient scan this private code with their phone camera.':'Patient access requires HTTPS.'}</p>
      <button type="button" disabled={!permitted||busy} onClick={issue}>{code?'Replace access QR':'Create patient access QR'}</button>
      {code&&<>
        {local&&<button type="button" className="quiet" onClick={()=>{
          if(Date.now()<code.expires)window.open(code.url,'_blank','noopener,noreferrer');
          setCode(null);
        }}>Open patient preview</button>}
        <button type="button" className="quiet" onClick={()=>setCode(null)}>Hide QR</button>
        <small>Single use · Expires at {new Date(code.expires).toLocaleTimeString()}. Keep private. Use separate labels for packages.</small>
      </>}
      {notice&&<p role="status">{notice}</p>}
    </div>
    {code&&<img src={code.image} alt="Single-use patient access QR" width="246" height="246"/>}
  </aside>
}
