import { Mark } from '../app/Landing';
import {useEffect,useRef,useState} from 'react';
import {api} from '../app/api';
import type {components} from '../generated/api';
import './patient.css';
import {announceLanguage,languages,requestLocalTamil,tamilCue,type Language} from './voiceCues';
import {OfflineReference} from './offlineReference';
import {planReviewCue,type CueObservation} from './reminderPolicy';
import {decodePixels,decodePhoto,opaqueTag} from './qr';
type Plan=components['schemas']['PatientPlanView'];
type Item=components['schemas']['PatientItem'];
type Task=components['schemas']['TaskView'];
type Attempt=components['schemas']['AttemptView'];
type Dimension='package'|'quantity'|'time';
const shapes:Record<string,string>={circle:'●',square:'■',triangle:'▲'};
const dimensionIcons:Record<Dimension,string>={package:'◇',quantity:'💊',time:'◷'};
export function Clock({time}:{time:string}) {const [h,m]=time.split(':').map(Number);return <span className="clock-wrap"><span aria-hidden="true">{h>=6&&h<18?'☀':'☾'}</span><svg viewBox="0 0 60 60" role="img" aria-label={time}><circle cx="30" cy="30" r="27" fill="none" stroke="currentColor" strokeWidth="2"/>{Array.from({length:12},(_,i)=><line key={i} x1="30" y1="5" x2="30" y2="9" stroke="currentColor" transform={`rotate(${i*30} 30 30)`}/>)}<line x1="30" y1="30" x2="30" y2="15" stroke="currentColor" strokeWidth="3" transform={`rotate(${h*30+m/2} 30 30)`}/><line x1="30" y1="30" x2="30" y2="9" stroke="currentColor" strokeWidth="2" transform={`rotate(${m*6} 30 30)`}/></svg></span>}
function Pills({count}:{count:number}){return <span className="pills" aria-label={`${count} objects`}>{Array.from({length:count},(_,i)=><span key={i} aria-hidden="true">●</span>)}</span>}
function today(timezone:string){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:timezone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());return ['year','month','day'].map(t=>parts.find(p=>p.type===t)?.value).join('-')}
export function Patient(){
 const [joining,setJoining]=useState(()=>location.hash.startsWith('#invite='));
 useEffect(()=>{
   if(!location.hash.startsWith('#invite='))return;
   const invite=new URLSearchParams(location.hash.slice(1)).get('invite');
   history.replaceState(null,'',location.pathname);
   void perform(async()=>{
     const response=await fetch('/api/v1/patient/redeem',{
       method:'POST',headers:{'Content-Type':'application/json'},
       body:JSON.stringify({token:invite}),cache:'no-store',redirect:'error'
     });
     if(!response.ok)throw Error('INVALID_INVITE');
     const {data}=await response.json();
     await load(data.credential);
   },true).finally(()=>setJoining(false));
 },[]);
 const [credential,setCredential]=useState(''),[token,setToken]=useState(''),[plan,setPlan]=useState<Plan|null>(null),[index,setIndex]=useState(0),[busy,setBusy]=useState(false),[signal,setSignal]=useState<'none'|'error'|'help'|'passed'|'reported'>('none');
 const [task,setTask]=useState<Task|null>(null),[quantity,setQuantity]=useState(0),[choices,setChoices]=useState<string[]>([]),[retry,setRetry]=useState<Dimension|null>(null),[tag,setTag]=useState(''),[occurrence,setOccurrence]=useState(''),[validation,setValidation]=useState<string|null>(null),[key,setKey]=useState(''),[changed,setChanged]=useState<Record<string,string[]>>({}),[camera,setCamera]=useState(false);
 const cameraDeadline=useRef<ReturnType<typeof setTimeout>|null>(null);
 const photoInput=useRef<HTMLInputElement>(null);
 const video=useRef<HTMLVideoElement>(null),stream=useRef<MediaStream|null>(null),audio=useRef<HTMLAudioElement|null>(null),audioUrl=useRef(''),generation=useRef(0),scanNonce=useRef(0),scanTimer=useRef<ReturnType<typeof setTimeout>|null>(null);
 const [referenceOnly,setReferenceOnly]=useState(false),[expired,setExpired]=useState(false);
 const [visual,setVisual]=useState<'none'|'unneeded'|'required'|'consistent'|'uncertain'>('none');
 const referenceFile=useRef<HTMLInputElement>(null);
 const [language,setLanguage]=useState<Language>('en'),[languageMenu,setLanguageMenu]=useState(false),[voiceHelp,setVoiceHelp]=useState(false);
 const recognition=useRef<AbortController|null>(null);
 const [cueEnabled,setCueEnabled]=useState(false),[cueMode,setCueMode]=useState<'icon'|'audio'|'highlight'>('highlight');
 const [observations,setObservations]=useState<CueObservation[]>([]),[dismissedKeys,setDismissedKeys]=useState<string[]>([]);
 const [transferReady,setTransferReady]=useState(false);
 const [selectedObjects,setSelectedObjects]=useState<number[]>([]);
 const [checkedDimensions,setCheckedDimensions]=useState<string[]>([]);
 const reference=useRef(new OfflineReference()),locked=useRef(false),connectionEpoch=useRef(0);
 const item=plan?.items[index];
 function stopCamera(){scanNonce.current++;if(cameraDeadline.current)clearTimeout(cameraDeadline.current);if(scanTimer.current)clearTimeout(scanTimer.current);stream.current?.getTracks().forEach(t=>t.stop());stream.current=null;setCamera(false)}
 function stopAudio(){audio.current?.pause();if(audioUrl.current)URL.revokeObjectURL(audioUrl.current);audioUrl.current=''}
 function reset(){setTransferReady(false);recognition.current?.abort();setVoiceHelp(false);generation.current++;stopCamera();stopAudio();setTask(null);setRetry(null);setQuantity(0);setChoices([]);setTag('');setOccurrence('');setValidation(null);setVisual('none');setKey('');setSignal('none')}
 useEffect(()=>()=>{recognition.current?.abort();generation.current++;scanNonce.current++;if(cameraDeadline.current)clearTimeout(cameraDeadline.current);stream.current?.getTracks().forEach(t=>t.stop());if(scanTimer.current)clearTimeout(scanTimer.current);audio.current?.pause();if(audioUrl.current)URL.revokeObjectURL(audioUrl.current)},[]);
 function goReference(){connectionEpoch.current++;locked.current=true;reset();setReferenceOnly(true);}
 useEffect(()=>{
   const disconnected=()=>goReference();
   window.addEventListener('offline',disconnected);
   return ()=>window.removeEventListener('offline',disconnected);
 },[]);
 useEffect(()=>{
   if(!referenceOnly||!plan)return;
   const check=()=>{const outside=!reference.current.available(plan.version_id);setExpired(outside);if(outside)stopAudio();};
   check();const timer=setInterval(check,1000);return ()=>clearInterval(timer);
 },[referenceOnly,plan]);
 async function perform(fn:()=>Promise<void>,allowRecovery=false){
   if(locked.current&&!allowRecovery)return;
   setBusy(true);
   try{await fn()}catch(e){
     if(e instanceof Error&&/VERSION_CONFLICT|PLAN_REVOKED|NO_ACTIVE_PLAN|REVIEW_REQUIRED|AUTH_REQUIRED|UNAUTHORIZED|FORBIDDEN/.test(e.message)){
       reference.current.clear();reset();setPlan(null);setToken("");setCredential("");
     } else if(e instanceof TypeError&&token&&(allowRecovery||!navigator.onLine))goReference();
     setSignal(e instanceof Error&&/HELP_REQUIRED/.test(e.message)?'help':'error');
   }finally{setBusy(false)}
 }
 async function load(auth=token,lang=language){
   const epoch=connectionEpoch.current;
   if(!navigator.onLine){goReference();return;}
   const session=await api<{role:string}>('/session',auth);
   if(session.role!=='patient')throw Error('FORBIDDEN');
   const p=await api<Plan>('/patient/plan?language='+lang,auth);
   const diff=await api<{predecessor_id:string|null;changes:{item_id:string;dimensions:string[]}[]}>('/plans/'+p.version_id+'/changes',auth);
   if(epoch!==connectionEpoch.current||!navigator.onLine)return;
   if(plan?.version_id!==p.version_id){setObservations([]);setDismissedKeys([]);setCheckedDimensions([]);}
   reference.current.update(p.version_id);
   reset();locked.current=false;setReferenceOnly(false);setExpired(false);setLanguage(lang);setLanguageMenu(false);setToken(auth);setPlan(p);setIndex(0);
   setChanged(diff.predecessor_id?Object.fromEntries(diff.changes.map(c=>[c.item_id,c.dimensions])):{});
 }
 async function play(asset:string){
   stopAudio();const g=generation.current;const r=await fetch('/api/v1/assets/'+encodeURIComponent(asset),{headers:{Authorization:'Bearer '+token}});
   if(!r.ok)throw Error('AUDIO_UNAVAILABLE');
   const blob=await r.blob();if(g!==generation.current||locked.current)return;
   if(plan)reference.current.rememberClip(plan.version_id,asset,blob);
   audioUrl.current=URL.createObjectURL(blob);audio.current=new Audio(audioUrl.current);await audio.current.play();
 }
 async function help(reason='comprehension'){if(!plan)return;await api('/help',token,'POST',{version_id:plan.version_id,item_id:item?.item_id,reason});setSignal('help');setTask(null);setRetry(null)}
 async function start(dimension:Dimension){setTransferReady(false);if(!plan||!item)return;setSignal('none');setRetry(null);setChoices([]);setSelectedObjects([]);setQuantity(0);setTask(await api<Task>('/teachback/tasks',token,'POST',{version_id:plan.version_id,item_id:item.item_id,dimension,language}))}
 async function answer(){if(!task)return;const body=task.dimension==='quantity'?{quantity}:task.dimension==='package'?{choice_id:choices[0]}:{choice_ids:choices};const epoch=connectionEpoch.current;const result=await api<Attempt>('/teachback/attempts',token,'POST',{task_id:task.task_id,...body});if(locked.current||epoch!==connectionEpoch.current)return;const d=result.dimension;if(d==='package'||d==='quantity'||d==='time')setObservations(o=>[...o,{itemId:result.item_id,dimension:d as Dimension,correct:result.correct}].slice(-100));setTask(null);if(result.action==='passed'){setTransferReady(result.dimension==='quantity'&&result.attempt_number<3&&task.interaction_mode!=='select_objects');setSignal('passed');setRetry(null);setCheckedDimensions(c=>[...c,result.item_id+':'+result.dimension])}else if(result.action==='help'){setSignal('help');setRetry(null)}else{setSignal('error');setRetry(task.dimension);if(result.variant_id){const v=await api<{audio_asset_id:string;language:string}>('/variants/'+encodeURIComponent(result.variant_id),token);if(v.language===language&&!locked.current)await play(v.audio_asset_id)}}}
 function beginScan(){stopCamera();setTag('');setValidation(null);setVisual('none');setKey('');setSignal('none')}
 async function photo(file:File){const g=generation.current,n=scanNonce.current;const value=await decodePhoto(file);if(g===generation.current&&n===scanNonce.current)setTag(value)}
 async function scan(){beginScan();setCamera(true);const scanId=scanNonce.current,started=Date.now();cameraDeadline.current=setTimeout(()=>{stopCamera();setSignal('error')},30000);try{const Detector=(window as unknown as {BarcodeDetector?:new(o:{formats:string[]})=>{detect:(v:HTMLVideoElement)=>Promise<{rawValue:string}[]>}}).BarcodeDetector;if(!navigator.mediaDevices?.getUserMedia)throw Error('CAMERA_UNAVAILABLE');let detector:InstanceType<NonNullable<typeof Detector>>|null=null;try{if(Detector)detector=new Detector({formats:['qr_code']})}catch{/* Local decoder is the fallback. */}const g=generation.current;const s=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment',width:{ideal:1024},height:{ideal:768}}});if(g!==generation.current||scanId!==scanNonce.current){s.getTracks().forEach(t=>t.stop());return}stream.current=s;await new Promise(r=>setTimeout(r,50));if(!video.current){stopCamera();return}video.current.srcObject=s;await video.current.play();const tick=async()=>{if(!stream.current||!video.current||scanId!==scanNonce.current)return;if(Date.now()-started>30000){stopCamera();setSignal('error');return;}try{let value:string|null=null;if(detector){try{let timer:ReturnType<typeof setTimeout>|undefined;const found=await Promise.race([detector.detect(video.current),new Promise<never>((_,reject)=>{timer=setTimeout(()=>reject(Error('DETECT_TIMEOUT')),1000)})]).finally(()=>clearTimeout(timer));value=found[0]?.rawValue??null}catch{detector=null}}if(!detector)value=decodePixels(video.current,video.current.videoWidth,video.current.videoHeight);if(scanId!==scanNonce.current)return;if(value!==null){if(!opaqueTag(value)){stopCamera();setSignal('error');return}setTag(value);setValidation(null);stopCamera();return}}catch{stopCamera();setSignal('error');return}scanTimer.current=setTimeout(tick,350)};await tick()}catch(e){stopCamera();throw e}}
 async function validate(){if(!plan||!item)return;setValidation(null);if(!opaqueTag(tag))throw Error('INVALID_TAG');const epoch=connectionEpoch.current;const r=await api<{validation_id:string}>('/packages/validate',token,'POST',{token:tag,version_id:plan.version_id,item_id:item.item_id,occurrence_id:occurrence});if(locked.current||epoch!==connectionEpoch.current)return;const requirement=await api<{reference_required:boolean}>('/packages/appearance/'+encodeURIComponent(r.validation_id),token);if(locked.current||epoch!==connectionEpoch.current)return;setValidation(r.validation_id);setVisual(requirement.reference_required?'required':'unneeded');setKey(crypto.randomUUID());setSignal(requirement.reference_required?'none':'passed')}
 async function compareAppearance(file:File){
   if(!validation||locked.current)return;setVisual('required');
   const epoch=connectionEpoch.current;
   const r=await fetch('/api/v1/patient/package-appearance/'+encodeURIComponent(validation),{
    method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':file.type},body:file});
   if(!r.ok)throw Error('APPEARANCE_UNAVAILABLE');
   const response=await r.json();
   if(epoch!==connectionEpoch.current||locked.current)return;
   const consistent=response.data?.status==='consistent';
   setVisual(consistent?'consistent':'uncertain');setSignal(consistent?'passed':'error');
 }
 async function report(){if(!validation||!plan||!item||(visual!=='unneeded'&&visual!=='consistent'))return;const epoch=connectionEpoch.current;const r=await fetch('/api/v1/reports',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token,'Idempotency-Key':key},body:JSON.stringify({validation_id:validation,version_id:plan.version_id,item_id:item.item_id,occurrence_id:occurrence})});if(!r.ok){setValidation(null);const b=await r.json();throw Error(b.code)}if(locked.current||epoch!==connectionEpoch.current)return;setSignal('reported');setValidation(null)}
 async function askTamil(){
   if(!plan||!item||locked.current||language!=='ta')return;
   recognition.current?.abort();const controller=new AbortController();
   recognition.current=controller;const epoch=connectionEpoch.current;setVoiceHelp(false);stopAudio();
   try{
     const dimension=tamilCue(await requestLocalTamil(controller.signal));
     if(epoch!==connectionEpoch.current||controller.signal.aborted)return;
     if(!dimension){setVoiceHelp(true);return;}
     const current=await api<Plan>('/patient/plan?language=ta',token);
     if(epoch!==connectionEpoch.current||controller.signal.aborted)return;
     if(current.version_id!==plan.version_id){await load();setVoiceHelp(true);return;}
     const match=current.items.find(i=>i.item_id===item.item_id)?.explanation_variants.find(v=>v.dimension===dimension);
     if(!match){setVoiceHelp(true);return;}
     await play(match.audio_asset_id);
   }catch{if(!controller.signal.aborted&&epoch===connectionEpoch.current)setVoiceHelp(true);}
   finally{if(recognition.current===controller)recognition.current=null;}
 }
 const cue=plan&&!referenceOnly?planReviewCue({enabled:cueEnabled,observations,preference:cueMode,dismissedKeys,refreshKey:plan.version_id}):null;
 async function openCue(){
   if(!cue||!item||cue.itemId!==item.item_id)return;
   if(cue.preference==='audio'){
     const match=item.explanation_variants.find(v=>v.dimension===cue.dimension);
     if(match){await play(match.audio_asset_id);return;}
   }
   await start(cue.dimension);
 }
 const occurrences=item?.occurrences.filter(o=>o.startsWith(today(plan!.timezone)))??[];
 return <main className="patient" aria-label="Fictional medication plan demonstration"><header><Mark/>{token&&<><button aria-label="Refresh active plan" disabled={busy} onClick={()=>void perform(()=>load(),true)}>↻</button><button aria-label="End session" disabled={busy} onClick={()=>{reference.current.clear();reset();locked.current=false;setReferenceOnly(false);setObservations([]);setDismissedKeys([]);setCueEnabled(false);setLanguage('en');setLanguageMenu(false);setToken('');setCredential('');setPlan(null)}}>⇥</button></>}</header>
 {referenceOnly&&plan?<section className="patient-card offline-reference" aria-label={expired?'Offline reference expired':'Previously approved reference only. Connect and refresh before acting.'}>
 <span className="large-icon" aria-hidden="true">⚠ ◷</span>
 {!expired&&<div aria-label="Previously approved package symbols">{plan.items.map(i=><span className="package-shape" key={i.item_id} aria-label={`Saved package ${i.symbol}`}>{shapes[i.symbol]??'◇'}</span>)}</div>}
 <button aria-label="Reconnect and check current plan" disabled={busy} onClick={()=>void perform(()=>load(),true)}>↻</button>
 </section>:joining?<section className="patient-card" role="status" aria-label="Opening plan">◌</section>:!plan?<section className="patient-card"><svg className="key-icon" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="#ffe6ae"/><g fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round"><circle cx="61" cy="38" r="16"/><path d="M50 50 27 73m4-4 7 7m2-16 6 6"/></g></svg><input aria-label="Patient credential" disabled={busy} type="password" autoComplete="off" value={credential} onChange={e=>setCredential(e.target.value)}/><button aria-label="Open plan" disabled={busy||!credential} onClick={()=>void perform(()=>load(credential),true)}>→</button></section>:<>
 <nav aria-label="Choose package">{plan.items.map((i,n)=><button disabled={busy} aria-label={`Package ${i.symbol}`} aria-pressed={index===n} key={i.item_id} onClick={()=>{reset();setIndex(n)}}>{shapes[i.symbol]??'◇'}{Boolean(changed[i.item_id]?.length)&&<span aria-label="Plan changed">↻</span>}</button>)}</nav>
 <div className="patient-actions">
 <button aria-label={`Choose audio language: ${languages[language].label}`} aria-expanded={languageMenu} disabled={busy} onClick={()=>{setLanguageMenu(v=>!v);announceLanguage(language)}}>🌐 {languages[language].icon}</button>
 </div>
 {languageMenu&&<nav aria-label="Audio languages">{(Object.keys(languages) as Language[]).map(lang=><button key={lang} aria-label={languages[lang].label} aria-pressed={lang===language} disabled={busy} onClick={()=>{announceLanguage(lang);void perform(()=>load(token,lang),true)}}>{languages[lang].icon}</button>)}</nav>}
 {item&&<section className="patient-card">{task?.recall_delay_seconds?<div className="patient-actions" aria-label="Delayed practice">
 <span aria-hidden="true">◷ ↻</span>
 <button disabled={busy} aria-label="Return to approved plan" onClick={()=>reset()}>←</button>
 </div>:<><span className="package-shape" aria-label={`Package ${item.symbol}`}>{shapes[item.symbol]??'◇'}</span><Pills count={item.quantity}/>{item.food_instruction!=='not_applicable'&&<div className="food-cue" aria-label={`${item.food_instruction} food`}>{item.food_instruction==='before'?'💊 → 🍽':item.food_instruction==='after'?'🍽 → 💊':'🍽 + 💊'}</div>}<div className="clock-list">{item.times.map(t=><Clock key={t} time={t}/>)}</div>
 <div className="patient-actions">{item.audio_asset_ids.map((a,n)=><button key={a} aria-label={`Replay reviewed audio ${n+1}`} disabled={busy} onClick={()=>void perform(()=>play(a))}>▶ ◖</button>)}{!item.audio_asset_ids.length&&<span aria-label="Reviewed audio unavailable">◖ ×</span>}<button aria-label="Request audio help" disabled={busy} onClick={()=>void perform(()=>help('audio'))}>☏</button></div>
 {language==='ta'&&<div className="patient-actions">
 <button aria-label="Ask for a reviewed explanation in Tamil" disabled={busy} onClick={()=>void perform(askTamil)}>🎙</button>
 {voiceHelp&&<button aria-label="Voice answer unavailable. Request human assistance." disabled={busy} onClick={()=>void perform(async()=>{await help('other');setVoiceHelp(false)})}>⚠ ☏</button>}
 </div>}
 <div className="patient-actions" aria-label="Optional practice cues">
 <button aria-label="Enable personal practice cues" aria-pressed={cueEnabled} disabled={busy} onClick={()=>{setCueEnabled(v=>!v);setDismissedKeys([])}}>✦</button>
 {cueEnabled&&<button aria-label={`Practice cue style: ${cueMode}`} disabled={busy} onClick={()=>setCueMode(v=>v==='highlight'?'icon':v==='icon'?'audio':'highlight')}>{cueMode==='highlight'?'◉':cueMode==='audio'?'◖':'✧'}</button>}
 </div>
 {cue&&cue.itemId===item.item_id&&!task&&<div className={cue.preference==='highlight'?'patient-actions practice-cue':'patient-actions'}>
 <button aria-label={`Review ${cue.dimension} based on your practice`} disabled={busy} onClick={()=>void perform(openCue)}>✦ {dimensionIcons[cue.dimension]}</button>
 <button aria-label="Dismiss this practice cue" disabled={busy} onClick={()=>setDismissedKeys(keys=>[...keys,cue.key])}>×</button>
 </div>}
 <div className="patient-actions">{(['package','quantity','time'] as Dimension[]).map(d=><button key={d} disabled={busy} aria-label={`Practice ${d}`} className={changed[item.item_id]?.includes(d)?'changed-dimension':''} onClick={()=>void perform(()=>start(d))}>{dimensionIcons[d]} ?{changed[item.item_id]?.includes(d)&&<span aria-label={checkedDimensions.includes(item.item_id+':'+d)?'Changed instruction checked in this session':'Changed instruction needs a fresh check'}>{checkedDimensions.includes(item.item_id+':'+d)?' ✓':' ↻'}</span>}</button>)}</div>
 </>}
 {task&&<section className="practice" aria-label="Show your understanding">{task.dimension==='quantity'&&task.interaction_mode==='select_objects'?<div aria-label="Select matching number of objects">{Array.from({length:12},(_,n)=><button key={n} aria-label={`Select object position ${n+1}`} aria-pressed={selectedObjects.includes(n)} disabled={busy} onClick={()=>{const next=selectedObjects.includes(n)?selectedObjects.filter(v=>v!==n):[...selectedObjects,n];setSelectedObjects(next);setQuantity(next.length)}}>● {selectedObjects.includes(n)?'✓':''}</button>)}</div>:task.dimension==='quantity'?<><Pills count={quantity}/><button aria-label="Remove one object" disabled={busy||quantity===0} onClick={()=>setQuantity(q=>q-1)}>−</button><button aria-label="Add one object" disabled={busy||quantity>=12} onClick={()=>setQuantity(q=>q+1)}>+</button></>:task.options.map(o=><button key={o.choice_id} disabled={busy} aria-label={o.time?`Choose ${o.time}`:`Choose ${o.symbol}`} aria-pressed={choices.includes(o.choice_id)} onClick={()=>setChoices(c=>task.dimension==='package'?[o.choice_id]:c.includes(o.choice_id)?c.filter(v=>v!==o.choice_id):[...c,o.choice_id])}>{o.time?<Clock time={o.time}/>:shapes[o.symbol??'']??'◇'}</button>)}<button aria-label="Check answer" disabled={busy||(task.dimension!=='quantity'&&!choices.length)} onClick={()=>void perform(answer)}>✓</button></section>}
 {transferReady&&!task&&<button aria-label="Check quantity using another format" disabled={busy} onClick={()=>void perform(()=>start('quantity'))}>● ⇄ ●</button>}
 {retry&&<button aria-label="Try again with a fresh task" disabled={busy} onClick={()=>void perform(()=>start(retry))}>↻ ?</button>}
 {!task?.recall_delay_seconds&&<section className="scan-card" aria-label="Check package and record a self-report"><div className="clock-list">{occurrences.map(o=><button key={o} disabled={busy} aria-label={`Select scheduled occurrence ${o}`} aria-pressed={occurrence===o} onClick={()=>{setOccurrence(o);setValidation(null);setSignal('none')}}><Clock time={o.slice(11,16)}/></button>)}</div>{!occurrences.length&&<span aria-label="No scheduled occurrence today">◷ ×</span>}
 <input type="password" disabled={busy} aria-label="Package tag manual entry" autoComplete="off" value={tag} onChange={e=>{setTag(e.target.value);setValidation(null);setSignal('none')}}/>
 <input ref={photoInput} className="patient-file-input" type="file" accept="image/png,image/jpeg" aria-label="Package QR image" disabled={busy} onChange={e=>{const f=e.target.files?.[0];e.target.value='';if(f){beginScan();void perform(()=>photo(f))}}}/><button aria-label="Choose package QR image" disabled={busy} onClick={()=>{beginScan();photoInput.current?.click()}}>▧</button>
 <button aria-label="Scan package QR" disabled={busy} onClick={()=>void perform(scan)}>▣</button>{camera&&<><video ref={video} muted playsInline aria-label="Camera preview"/><button aria-label="Stop camera" onClick={stopCamera}>×</button></>}
 <button aria-label="Validate package association" disabled={busy||!tag||!occurrence} onClick={()=>void perform(validate)}>◇ ✓</button>{validation&&visual!=='unneeded'&&visual!=='none'&&<>
 <input ref={referenceFile} className="patient-file-input" type="file" accept="image/png,image/jpeg" capture="environment"
   aria-label="Package appearance photo" disabled={busy} onChange={e=>{const file=e.target.files?.[0];e.target.value='';if(file)void perform(()=>compareAppearance(file));}}/>
 <button aria-label="Compare photo with the reviewed fictional reference" disabled={busy} onClick={()=>referenceFile.current?.click()}>▧ ◇</button>
 {(visual==='required'||visual==='uncertain')&&<button aria-label="Request help with package appearance" disabled={busy} onClick={()=>void perform(()=>help('scanner'))}>⚠ ☏</button>}
 </>}
 {validation&&(visual==='unneeded'||visual==='consistent')&&<button aria-label="Record patient self-report, not verified ingestion" disabled={busy} onClick={()=>void perform(report)}>✋ ✓</button>}</section>}
 <button aria-label="Request human help" disabled={busy} onClick={()=>void perform(()=>help())}>☏</button></section>}</>}
 <div role="status" aria-label={busy?'Working':signal==='reported'?'Self-report recorded':signal==='passed'?'Check passed':signal==='error'?'Unable to complete, retry or request help':signal==='help'?'Help request recorded':'Ready'}>{busy?'◌':signal==='reported'?'✋ ✓':signal==='passed'?'✓':signal==='error'?'⚠ ↻':signal==='help'?'☏ ✓':''}</div></main>
}
