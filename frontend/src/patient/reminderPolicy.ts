/** Foreground comprehension cue only. Never a dose schedule or notification. */
export type CueDimension='package'|'quantity'|'time';
export type CueObservation={itemId:string;dimension:CueDimension;correct:boolean};
export type CuePreference='icon'|'audio'|'highlight';
export type ReviewCue={key:string;itemId:string;dimension:CueDimension;preference:CuePreference};
export function planReviewCue(input:{enabled:boolean;observations:CueObservation[];preference:CuePreference;dismissedKeys:string[];refreshKey:string}):ReviewCue|null {
 if(!input.enabled||!input.refreshKey)return null;
 const groups=new Map<string,{itemId:string;dimension:CueDimension;errors:number}>();
 // Observations must be oldest to newest, scoped by caller to active version.
 for(const o of input.observations){
  if(!o.itemId||!['package','quantity','time'].includes(o.dimension)||typeof o.correct!=='boolean')continue;
  const id=JSON.stringify([o.itemId,o.dimension]);
  const g=groups.get(id)??{itemId:o.itemId,dimension:o.dimension,errors:0};
  g.errors=o.correct?0:g.errors+1;groups.set(id,g);
 }
 const ranked=[...groups.values()].filter(g=>g.errors>0).sort((a,b)=>b.errors-a.errors||(a.itemId<b.itemId?-1:a.itemId>b.itemId?1:0)||['package','quantity','time'].indexOf(a.dimension)-['package','quantity','time'].indexOf(b.dimension));
 for(const g of ranked){
  const key=JSON.stringify([input.refreshKey,g.itemId,g.dimension]);
  if(!input.dismissedKeys.includes(key))return {key,itemId:g.itemId,dimension:g.dimension,preference:input.preference};
 }
 return null;
}
