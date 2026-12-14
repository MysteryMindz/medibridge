import {useState} from 'react';

export function PackageReference({binding,token}:{binding:string;token:string}){
 const [file,setFile]=useState<File>(),[busy,setBusy]=useState(false),[done,setDone]=useState(false),[message,setMessage]=useState('');
 async function enroll(){
   if(!file||busy||done)return;
   setBusy(true);setMessage('');
   try{
     const r=await fetch('/api/v1/reviewer/package-appearance/'+encodeURIComponent(binding),{
       method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':file.type},body:file});
     if(!r.ok)throw Error();
     setDone(true);setMessage('Fictional appearance reference enrolled. QR association remains required.');
   }catch{setMessage('Reference unavailable. Use a supported fictional PNG or JPEG and an active binding.');}
   finally{setBusy(false);}
 }
 return <details><summary>Optional fictional package appearance reference</summary>
   <p>Use a wordless fictional prop. This is a resemblance check, not medicine identification or authentication.</p>
   <label>Reference image<input type="file" accept="image/png,image/jpeg" disabled={busy} onChange={e=>{setFile(e.target.files?.[0]);setDone(false);setMessage('');}}/></label>
   <button className="quiet" disabled={!file||busy||done} onClick={()=>void enroll()}>Enroll this fictional reference</button>
   {message&&<p role="status">{message}</p>}
 </details>
}
