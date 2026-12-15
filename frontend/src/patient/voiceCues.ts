import { languageNames } from './languageNames.mjs';
export type VoiceDimension='package'|'quantity'|'time';
const phrases:Record<string,VoiceDimension>={
  'எந்தப் பொட்டலம்':'package','எந்த பொட்டலம்':'package','பொட்டலத்தை விளக்குங்கள்':'package',
  'எத்தனை':'quantity','எத்தனை மாத்திரைகள்':'quantity','எண்ணிக்கையை விளக்குங்கள்':'quantity',
  'எந்த நேரம்':'time','நேரத்தை விளக்குங்கள்':'time','எப்போது':'time',
};
// Only these full utterances, not substrings, can route to a reviewed cue.
export function tamilCue(text:string):VoiceDimension|null{
 const key=text.normalize('NFC').trim().replace(/[?.!।]+$/u,'').trim().replace(/\s+/gu,' ');
 return Object.hasOwn(phrases,key)?phrases[key]:null;
}
type Recognizer={
 lang:string;processLocally:boolean;interimResults:boolean;continuous:boolean;
 onresult:((event:{results:ArrayLike<ArrayLike<{transcript:string}>>})=>void)|null;
 onerror:(()=>void)|null;onend:(()=>void)|null;start:()=>void;abort:()=>void;
};
type LocalRecognizer={
 new():Recognizer;
 available?:(options:{langs:string[];processLocally:true})=>Promise<string>;
};
export function requestLocalTamil(signal:AbortSignal):Promise<string>{
 const Native=(window as unknown as {SpeechRecognition?:LocalRecognizer}).SpeechRecognition;
 if(!Native?.available||!window.isSecureContext||signal.aborted)return Promise.reject(Error('LOCAL_VOICE_UNAVAILABLE'));
 return new Promise((resolve,reject)=>{
  let instance:Recognizer|undefined,done=false;
  const limit=setTimeout(()=>finish(),8000);
  const onAbort=()=>finish();
  function finish(value?:string){
   if(done)return;done=true;
   clearTimeout(limit);signal.removeEventListener('abort',onAbort);
   if(instance){instance.onend=instance.onerror=instance.onresult=null;try{instance.abort();}catch{/* No active capture */}}
   if(value)resolve(value.slice(0,240));else reject(Error('LOCAL_VOICE_UNAVAILABLE'));
  }
  signal.addEventListener('abort',onAbort,{once:true});
  void Promise.resolve().then(()=>Native.available!({langs:['ta-IN'],processLocally:true})).then(status=>{
   if(done)return;
   if(status!=='available'){finish();return;}
   instance=new Native();
   if(!('processLocally' in instance)){finish();return;}
   instance.lang='ta-IN';instance.processLocally=true;instance.continuous=false;instance.interimResults=false;
   instance.onresult=event=>finish(event.results[0]?.[0]?.transcript);
   instance.onerror=()=>finish();instance.onend=()=>finish();
   instance.start();
  }).catch(()=>finish());
 });
}

export const languages={
 en:{label:'English',local:'English',locale:'en-IN',icon:'◆'},
 ta:{label:'Tamil',local:'தமிழ்',locale:'ta-IN',icon:'●'},
 hi:{label:'Hindi',local:'हिन्दी',locale:'hi-IN',icon:'■'},
 te:{label:'Telugu',local:'తెలుగు',locale:'te-IN',icon:'▲'},
 ml:{label:'Malayalam',local:'മലയാളം',locale:'ml-IN',icon:'⬟'},
} as const;
export type Language=keyof typeof languages;
let promptPlayer: HTMLAudioElement | undefined;
let announcement = 0;

export function announceLanguage(language: Language) {
  const current = ++announcement;
  promptPlayer?.pause();
  const speech = window.speechSynthesis;
  speech?.cancel();
  function playName() {
    if (current !== announcement) return;
    promptPlayer = new Audio('data:audio/wav;base64,' + languageNames[language]);
    void promptPlayer.play().catch(() => {});
  }
  const voice = speech?.getVoices().find(v => v.localService && v.lang.toLowerCase().split('-')[0] === language);
  if (!voice) {
    playName();
    return;
  }
  const utterance = new SpeechSynthesisUtterance(languages[language].local);
  utterance.lang = languages[language].locale;
  utterance.voice = voice;
  utterance.onerror = playName;
  speech.speak(utterance);
}
