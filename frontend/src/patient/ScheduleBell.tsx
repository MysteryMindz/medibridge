import {useEffect, useRef, useState} from 'react';
import {api} from '../app/api';
import type {components} from '../generated/api';

type Plan = components['schemas']['PatientPlanView'];

function minute(timeZone:string) {
  const parts=new Intl.DateTimeFormat('en-GB',{timeZone,year:'numeric',month:'2-digit',
    day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date());
  const read=(key:string)=>parts.find(p=>p.type===key)?.value;
  return read('year')+'-'+read('month')+'-'+read('day')+'T'+read('hour')+':'+read('minute');
}

function chime(ctx:AudioContext) {
  for(const [delay,frequency] of [[0,523],[0.32,659]]){
    const tone=ctx.createOscillator(), volume=ctx.createGain(), start=ctx.currentTime+delay;
    tone.frequency.value=frequency;
    volume.gain.setValueAtTime(0,start);
    volume.gain.linearRampToValueAtTime(0.13,start+0.025);
    volume.gain.exponentialRampToValueAtTime(0.001,start+0.65);
    tone.connect(volume).connect(ctx.destination);
    tone.start(start);
    tone.stop(start+0.7);
  }
}

export function ScheduleBell({plan,token,reported}:{plan:Plan;token:string;reported:boolean}){
  const [enabled,setEnabled]=useState(false);
  const [ringing,setRinging]=useState(false);
  const audio=useRef<AudioContext|null>(null);
  const last=useRef('');
  function toggle(){
    if(ringing){setRinging(false);return;}
    if(!enabled && window.AudioContext){
      try{
        const ctx=audio.current??=new AudioContext();
        void ctx.resume().catch(()=>{});
      }catch{/* Visual reminders still work. */}
    }
    setEnabled(!enabled);
  }
  useEffect(()=>()=>{void audio.current?.close().catch(()=>{});},[]);
  useEffect(()=>{if(reported)setRinging(false);},[reported]);
  useEffect(()=>{
    if(!enabled)return;
    let closed=false, pending=false;
    const check=async()=>{
      if(document.hidden||!navigator.onLine){setRinging(false);return;}
      const slot=minute(plan.timezone);
      if(slot!==last.current)setRinging(false);
      if(pending||last.current===slot||!plan.items.some(i=>i.occurrences.includes(slot)))return;
      pending=true;
      try{
        const confirmed=await api<{slot:string|null}>('/patient/reminder?version_id='+encodeURIComponent(plan.version_id),token);
        if(closed||document.hidden||!navigator.onLine||minute(plan.timezone)!==slot||confirmed.slot!==slot)return;
        last.current=slot;
        setRinging(true);
        if(audio.current?.state==='running')chime(audio.current);
      }catch{/* A failed or stale check must stay silent. */}
      finally{pending=false;}
    };
    void check();
    const timer=window.setInterval(check,15000);
    document.addEventListener('visibilitychange',check);
    return ()=>{closed=true;window.clearInterval(timer);document.removeEventListener('visibilitychange',check);};
  },[enabled,plan,token]);
  return <button type="button" aria-pressed={enabled} aria-label={ringing?'Dismiss plan reminder':'Schedule reminders while open'}
    onClick={toggle} style={ringing?{background:'#ffcf64',color:'#082632',boxShadow:'0 0 0 5px #c87527'}:undefined}>
    <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round">
      <path d="M6 23h20l-3-5v-5a7 7 0 0 0-14 0v5z M14 26q2 4 4 0 M16 4v2"/>
      {enabled?<path d="M5 6q-4 4-3 10 M27 6q4 4 3 10"/>:<path d="M4 3l24 26"/>}
    </svg>
  </button>;
}
