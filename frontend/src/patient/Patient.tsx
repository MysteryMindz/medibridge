import { PracticePicture, ScanPicture, AskPerson } from './ActionPictures';
import { ScheduleBell } from './ScheduleBell';
import { Mark } from '../app/Landing';
import { useEffect, useRef, useState } from 'react';
import { api } from '../app/api';
import type { components } from '../generated/api';
import './patient.css';
import { announceLanguage, languages, requestLocalTamil, tamilCue, type Language } from './voiceCues';
import { OfflineReference } from './offlineReference';
import { planReviewCue, type CueObservation } from './reminderPolicy';
import { decodePixels, decodePhoto, opaqueTag } from './qr';
type Plan = components['schemas']['PatientPlanView'];
type Item = components['schemas']['PatientItem'];
type Task = components['schemas']['TaskView'];
type Attempt = components['schemas']['AttemptView'];
type Dimension = 'package' | 'quantity' | 'time';
import { Badge, Clock, Count, Food, GuideBackdrop, Icon, MedicinePack, DoseUnit, TakeHome } from './Pictures';
export { Clock } from './Pictures';
const dimensionIcons = { package: 'pack', quantity: 'tablet', time: 'clock' } as const;
function practiceIcon(d: Dimension, item?: Item) {
  return d === 'quantity' && item?.form === 'capsule' ? 'capsule' : dimensionIcons[d];
}
function clipIcon(item: Item, n: number) {
  const clip = item.explanation_variants[n];
  if (
    !clip ||
    clip.audio_asset_id !== item.audio_asset_ids[n] ||
    !Object.hasOwn(dimensionIcons, clip.dimension)
  )
    return null;
  return <Icon name={practiceIcon(clip.dimension as Dimension,item)} />;
}
const steps: Dimension[] = ['package', 'quantity', 'time'];
const seenHere = new Set<string>();
function firstOpening(version: string) {
  const key = 'mb:practice-opened:' + version;
  if (seenHere.has(key)) return false;
  seenHere.add(key);
  try {
    if (localStorage.getItem(key)) return false;
    localStorage.setItem(key, '1');
  } catch {
    /* Storage unavailable. Remember this opening only in this page. */
  }
  return true;
}
function distinct(plan: Plan) {
  return (
    plan.items.length > 0 &&
    new Set(plan.items.map((i) => i.symbol)).size === plan.items.length &&
    plan.items.every((i) => ['square', 'triangle', 'circle'].includes(i.symbol))
  );
}
function today(timezone: string) {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: timezone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).formatToParts(new Date());
  return ['year', 'month', 'day'].map((t) => parts.find((p) => p.type === t)?.value).join('-');
}
// The host supplies a session only after its secure onboarding exchange.
export function Patient({ patientSession }: { patientSession?: string }) {
  return <PatientSession key={patientSession} initial={patientSession} />;
}

function PatientSession({ initial }: { initial?: string }) {
  const [rejected, setRejected] = useState(false);
  const [printing, setPrinting] = useState(false);
  const [joining, setJoining] = useState(true);
  const [audioLive, setAudioLive] = useState<number | null>(null);
  const [manual, setManual] = useState(false);
  const [completed, setCompleted] = useState<Dimension | null>(null);
  const schedule = useRef<HTMLDivElement>(null);
  const scanner = useRef<HTMLDivElement>(null);
  const focus = useRef<HTMLDivElement>(null);
  const [replay, setReplay] = useState(0);
  useEffect(() => {
    if (location.hash.startsWith('#invite=')) {
      const invite = new URLSearchParams(location.hash.slice(1)).get('invite');
      history.replaceState(null, '', location.pathname);
      void joinPlan(invite);
    } else if (initial) void perform(() => load(initial), true).finally(() => setJoining(false));
    else void resumePlan();
  }, [initial]);

  // Keep only a pending sign-out flag if the phone goes offline mid-request.
  async function disconnect(auth = '') {
    try { localStorage.setItem('mb:disconnect', '1'); } catch { /* storage disabled */ }
    const response = await fetch('/api/v1/patient/disconnect', {
      method:'POST', headers:{'X-MB-Return':'1', ...(auth ? {Authorization:'Bearer '+auth} : {})},
      cache:'no-store', redirect:'error', keepalive:true,
    });
    if (!response.ok) throw Error('DISCONNECT_FAILED');
    try { localStorage.removeItem('mb:disconnect'); } catch { /* storage disabled */ }
  }

  async function finishDisconnect() {
    let pending = false;
    try { pending = localStorage.getItem('mb:disconnect') === '1'; } catch { /* storage disabled */ }
    if (pending) await disconnect();
    return pending;
  }

  async function resumePlan() {
    setJoining(true);
    try {
      if (await finishDisconnect()) return;
      const response = await fetch('/api/v1/patient/resume', {
        method:'POST', headers:{'X-MB-Return':'1'}, cache:'no-store', redirect:'error',
      });
      if (response.status === 401) return;
      if (!response.ok) throw Error('RETURN_FAILED');
      const {data} = await response.json();
      await perform(() => load(data.credential), true);
    } catch { setSignal('error'); }
    finally { setJoining(false); }
  }

  const [credential, setCredential] = useState(''),
    [token, setToken] = useState(''),
    [plan, setPlan] = useState<Plan | null>(null),
    [index, setIndex] = useState(0),
    [busy, setBusy] = useState(false),
    [signal, setSignal] = useState<'none' | 'error' | 'help' | 'passed' | 'reported'>('none');
  const [task, setTask] = useState<Task | null>(null),
    [quantity, setQuantity] = useState(0),
    [choices, setChoices] = useState<string[]>([]),
    [retry, setRetry] = useState<Dimension | null>(null),
    [tag, setTag] = useState(''),
    [occurrence, setOccurrence] = useState(''),
    [validation, setValidation] = useState<string | null>(null),
    [key, setKey] = useState(''),
    [changed, setChanged] = useState<Record<string, string[]>>({}),
    [camera, setCamera] = useState(false);
  const scannerDialog = useRef<HTMLDialogElement>(null);
  const [visual, setVisual] = useState<'none' | 'unneeded' | 'required' | 'consistent' | 'uncertain'>(
    'none',
  );
  const [cameraFailed, setCameraFailed] = useState(false);
  const [decoded, setDecoded] = useState(false);
  useEffect(() => {
    if (!camera) return;
    const dialog = scannerDialog.current;
    dialog?.showModal();
    const close = () => {
      if (document.hidden) stopCamera();
    };
    document.addEventListener('visibilitychange', close);
    return () => {
      dialog?.close();
      document.removeEventListener('visibilitychange', close);
    };
  }, [camera]);
  useEffect(() => {
    if (
      (rejected || visual === 'uncertain') &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches
    )
      navigator.vibrate?.(65);
  }, [rejected, visual]);
  const cameraDeadline = useRef<ReturnType<typeof setTimeout> | null>(null);
  const photoInput = useRef<HTMLInputElement>(null);
  const video = useRef<HTMLVideoElement>(null),
    stream = useRef<MediaStream | null>(null),
    audio = useRef<HTMLAudioElement | null>(null),
    audioUrl = useRef(''),
    generation = useRef(0),
    scanNonce = useRef(0),
    scanTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [referenceOnly, setReferenceOnly] = useState(false),
    [expired, setExpired] = useState(false);

  const referenceFile = useRef<HTMLInputElement>(null);
  const [language, setLanguage] = useState<Language>('en'),
    [languageMenu, setLanguageMenu] = useState(false),
    [voiceHelp, setVoiceHelp] = useState(false);
  const recognition = useRef<AbortController | null>(null);
  const [cueEnabled, setCueEnabled] = useState(false),
    [cueMode, setCueMode] = useState<'icon' | 'audio' | 'highlight'>('highlight');
  const [observations, setObservations] = useState<CueObservation[]>([]),
    [dismissedKeys, setDismissedKeys] = useState<string[]>([]);
  const [transferReady, setTransferReady] = useState(false);
  const [selectedObjects, setSelectedObjects] = useState<number[]>([]);
  const item = plan?.items[index];
  const [choosePracticeLanguage, setChoosePracticeLanguage] = useState(false);
  const [guided, setGuided] = useState(false);
  const [advance, setAdvance] = useState<Dimension | null>(null);
  const [autoStart, setAutoStart] = useState(false);
  const guiding = guided && (!!task || !!retry || !!advance);
  const stage = task?.dimension ?? retry ?? advance;
  useEffect(() => {
    if (!autoStart || !plan || !item || busy || referenceOnly) return;
    setAutoStart(false);
    if (distinct(plan) && firstOpening(plan.version_id)) setChoosePracticeLanguage(true);
  }, [autoStart, plan, item, busy, referenceOnly]);
  useEffect(() => {
    if (!advance || busy || referenceOnly) return;
    const timer = setTimeout(() => {
      setAdvance(null);
      void perform(() => start(advance, true));
    }, 850);
    return () => clearTimeout(timer);
  }, [advance, busy, referenceOnly]);
  const reference = useRef(new OfflineReference()),
    locked = useRef(false),
    connectionEpoch = useRef(0);

  function stopCamera() {
    scanNonce.current++;
    if (cameraDeadline.current) clearTimeout(cameraDeadline.current);
    if (scanTimer.current) clearTimeout(scanTimer.current);
    stream.current?.getTracks().forEach((t) => t.stop());
    stream.current = null;
    setCamera(false);
  }
  function stopAudio() {
    setAudioLive(null);
    audio.current?.pause();
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    audioUrl.current = '';
  }
  function reset() {
    setChoosePracticeLanguage(false);
    setCameraFailed(false);
    setDecoded(false);
    setGuided(false);
    setAdvance(null);
    setAutoStart(false);
    setRejected(false);
    setCompleted(null);
    setManual(false);
    setTransferReady(false);
    recognition.current?.abort();
    setVoiceHelp(false);
    generation.current++;
    stopCamera();
    stopAudio();
    setTask(null);
    setRetry(null);
    setQuantity(0);
    setChoices([]);
    setTag('');
    setOccurrence('');
    setValidation(null);
    setVisual('none');
    setKey('');
    setSignal('none');
  }
  useEffect(
    () => () => {
      recognition.current?.abort();
      generation.current++;
      scanNonce.current++;
      if (cameraDeadline.current) clearTimeout(cameraDeadline.current);
      stream.current?.getTracks().forEach((t) => t.stop());
      if (scanTimer.current) clearTimeout(scanTimer.current);
      audio.current?.pause();
      if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    },
    [],
  );
  function goReference() {
    connectionEpoch.current++;
    locked.current = true;
    reset();
    setReferenceOnly(true);
  }
  useEffect(() => {
    const disconnected = () => goReference();
    window.addEventListener('offline', disconnected);
    return () => window.removeEventListener('offline', disconnected);
  }, []);
  useEffect(() => {
    if (!referenceOnly || !plan) return;
    const check = () => {
      const outside = !reference.current.available(plan.version_id);
      setExpired(outside);
      if (outside) stopAudio();
    };
    check();
    const timer = setInterval(check, 1000);
    return () => clearInterval(timer);
  }, [referenceOnly, plan]);
  async function perform(fn: () => Promise<void>, allowRecovery = false) {
    if (locked.current && !allowRecovery) return;
    setBusy(true);
    setRejected(false);
    try {
      await fn();
    } catch (e) {
      if (
        e instanceof Error &&
        /VERSION_CONFLICT|PLAN_REVOKED|NO_ACTIVE_PLAN|REVIEW_REQUIRED|AUTH_REQUIRED|UNAUTHORIZED|FORBIDDEN/.test(
          e.message,
        )
      ) {
        reference.current.clear();
        reset();
        setPlan(null);
        setToken('');
        setCredential('');
        if (token && !initial && /AUTH_REQUIRED|UNAUTHORIZED/.test(e.message)) window.location.reload();
      } else if (e instanceof TypeError && token && (allowRecovery || !navigator.onLine)) goReference();
      if (e instanceof Error && /WRONG_PACKAGE|UNKNOWN_TAG|TAG_REVOKED|INVALID_TAG/.test(e.message))
        setRejected(true);
      setSignal(e instanceof Error && /HELP_REQUIRED/.test(e.message) ? 'help' : 'error');
    } finally {
      setBusy(false);
    }
  }
  async function load(auth = token, lang = language, forPractice = false) {
    const epoch = connectionEpoch.current;
    if (!navigator.onLine) {
      goReference();
      return;
    }
    const session = await api<{ role: string }>('/session', auth);
    if (session.role !== 'patient') throw Error('FORBIDDEN');
    const p = await api<Plan>('/patient/plan?language=' + lang, auth);
    const diff = await api<{ predecessor_id:string|null; changes: { item_id: string; dimensions: string[] }[] }>(
      '/plans/' + p.version_id + '/changes',
      auth,
    );
    if (epoch !== connectionEpoch.current || !navigator.onLine) return;
    if (plan?.version_id !== p.version_id) {
      setObservations([]);
      setDismissedKeys([]);
    }
    reference.current.update(p.version_id);
    reset();
    locked.current = false;
    setReferenceOnly(false);
    setExpired(false);
    setLanguage(lang);
    setLanguageMenu(false);
    setToken(auth);
    setPlan(p);
    setAutoStart(true);
    const selected = p.items.findIndex(candidate => candidate.item_id === item?.item_id);
    setIndex(forPractice && selected >= 0 ? selected : 0);
    setChanged(diff.predecessor_id ? Object.fromEntries(diff.changes.map((c) => [c.item_id, c.dimensions])) : {});
    if (forPractice && p.version_id === plan?.version_id && selected >= 0 && distinct(p)) {
      await start('package', true, lang);
    }
  }
  async function play(asset: string, clipIndex?: number) {
    stopAudio();
    const g = generation.current;
    const r = await fetch('/api/v1/assets/' + encodeURIComponent(asset), {
      headers: { Authorization: 'Bearer ' + token },
    });
    if (!r.ok) throw Error('AUDIO_UNAVAILABLE');
    const blob = await r.blob();
    if (g !== generation.current || locked.current) return;
    if (plan) reference.current.rememberClip(plan.version_id, asset, blob);
    audioUrl.current = URL.createObjectURL(blob);
    audio.current = new Audio(audioUrl.current);
    audio.current.onended = () => setAudioLive(null);
    await audio.current.play();
    if (g === generation.current) setAudioLive(clipIndex ?? null);
  }
  async function help(reason = 'comprehension') {
    if (!plan) return;
    await api('/help', token, 'POST', { version_id: plan.version_id, item_id: item?.item_id, reason });
    stopCamera();
    setValidation(null);
    setSignal('help');
    setGuided(false);
    setAdvance(null);
    setTask(null);
    setRetry(null);
  }
  async function start(dimension: Dimension, sequence = false, taskLanguage = language) {
    const epoch = connectionEpoch.current;
    setGuided(sequence);
    setAdvance(null);
    stopAudio();
    setCompleted(null);
    beginScan();
    if (!sequence || dimension === 'package') setTransferReady(false);
    if (!plan || !item) return;
    setSignal('none');
    setRetry(null);
    setChoices([]);
    setSelectedObjects([]);
    setQuantity(0);
    const issued = await api<Task>('/teachback/tasks', token, 'POST', {
      version_id: plan.version_id,
      item_id: item.item_id,
      dimension,
      language: taskLanguage,
    });
    if (epoch !== connectionEpoch.current || locked.current) return;
    setTask(issued);
  }
  async function answer() {
    if (!task) return;
    const body =
      task.dimension === 'quantity'
        ? { quantity }
        : task.dimension === 'package'
          ? { choice_id: choices[0] }
          : { choice_ids: choices };
    const epoch = connectionEpoch.current;
    const result = await api<Attempt>('/teachback/attempts', token, 'POST', {
      task_id: task.task_id,
      ...body,
    });
    if (locked.current || epoch !== connectionEpoch.current) return;
    const d = result.dimension;
    if (d === 'package' || d === 'quantity' || d === 'time')
      setObservations((o) =>
        [...o, { itemId: result.item_id, dimension: d as Dimension, correct: result.correct }].slice(-100),
      );
    setTask(null);
    if (result.action === 'passed') {
      setCompleted(task.dimension);
      if (result.dimension === 'quantity')
        setTransferReady(
          result.dimension === 'quantity' &&
            result.attempt_number < 3 &&
            task.interaction_mode !== 'select_objects',
        );
      setSignal('passed');
      setRetry(null);
      if (guided) setAdvance(steps[steps.indexOf(task.dimension) + 1] ?? null);
    } else if (result.action === 'help') {
      setGuided(false);
      setTransferReady(false);
      setSignal('help');
      setRetry(null);
    } else {
      setSignal('error');
      setRetry(task.dimension);
      if (result.variant_id) {
        const v = await api<{ audio_asset_id: string; language: string }>(
          '/variants/' + encodeURIComponent(result.variant_id),
          token,
        );
        if (v.language === language && !locked.current) await play(v.audio_asset_id);
      }
    }
  }
  function beginScan() {
    setCameraFailed(false);
    setDecoded(false);
    setManual(false);
    setRejected(false);
    stopCamera();
    setTag('');
    setValidation(null);
    setVisual('none');
    setKey('');
    setSignal('none');
  }
  async function photo(file: File) {
    const g = generation.current,
      n = scanNonce.current;
    const value = await decodePhoto(file);
    if (g === generation.current && n === scanNonce.current) await acceptCode(value);
  }
  async function acceptCode(value: string) {
    setDecoded(true);
    setTag(value);
    if (occurrence) await validate(value, occurrence);
  }
  const localDemo = ['127.0.0.1','localhost','[::1]'].includes(location.hostname);
  async function joinPlan(invite: string | null) {
    setJoining(true);
    try {
      await perform(async () => {
        if (!invite || !/^[A-Za-z0-9_-]{43}$/.test(invite)) throw Error('INVALID_INVITE');
        await finishDisconnect();
        const response = await fetch('/api/v1/patient/redeem', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({token:invite}), cache:'no-store', redirect:'error',
        });
        if (!response.ok) throw Error('INVALID_INVITE');
        const {data} = await response.json();
        await load(data.credential);
      }, true);
    } finally { setJoining(false); }
  }

  async function scan(access = false) {
    beginScan();
    stopAudio();
    setCamera(true);
    const scanId = scanNonce.current,
      started = Date.now();
    function unavailable() {
      if (scanId !== scanNonce.current) return;
      stopCamera();
      setCameraFailed(true);
      setCamera(true);
      setSignal('error');
    }
    cameraDeadline.current = setTimeout(unavailable, 30000);
    try {
      const Detector = (
        window as unknown as {
          BarcodeDetector?: new (o: { formats: string[] }) => {
            detect: (v: HTMLVideoElement) => Promise<{ rawValue: string }[]>;
          };
        }
      ).BarcodeDetector;
      if (!navigator.mediaDevices?.getUserMedia) throw Error('CAMERA_UNAVAILABLE');
      let detector: InstanceType<NonNullable<typeof Detector>> | null = null;
      try {
        if (Detector) detector = new Detector({ formats: ['qr_code'] });
      } catch {
        /* Local decoder is the fallback. */
      }
      const g = generation.current;
      const s = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: { ideal: 1024 }, height: { ideal: 768 } },
      });
      if (g !== generation.current || scanId !== scanNonce.current) {
        s.getTracks().forEach((t) => t.stop());
        return;
      }
      stream.current = s;
      while (!video.current && scanId === scanNonce.current)
        await new Promise(resolve => setTimeout(resolve, 30));
      const preview = video.current;
      if (!preview || scanId !== scanNonce.current) return;
      preview.muted = true;
      preview.playsInline = true;
      preview.srcObject = s;
      await preview.play();
      const tick = async () => {
        if (!stream.current || !video.current || scanId !== scanNonce.current) return;
        if (Date.now() - started > 30000) return unavailable();
        if (preview.readyState < 2 || !preview.videoWidth || !preview.videoHeight) {
          scanTimer.current = setTimeout(tick, 100);
          return;
        }
        try {
          let value: string | null = null;
          if (detector) {
            try {
              let timer: ReturnType<typeof setTimeout> | undefined;
              const found = await Promise.race([
                detector.detect(video.current),
                new Promise<never>((_, reject) => {
                  timer = setTimeout(() => reject(Error('DETECT_TIMEOUT')), 1000);
                }),
              ]).finally(() => clearTimeout(timer));
              value = found[0]?.rawValue ?? null;
            } catch {
              detector = null;
            }
          }
          if (scanId !== scanNonce.current) return;
          if (!value) value = decodePixels(preview, preview.videoWidth, preview.videoHeight);
          if (scanId !== scanNonce.current) return;
          if (stream.current && value !== null) {
            if (access) {
              stopCamera();
              const prefix = location.origin + '/patient#invite=';
              await joinPlan(value.startsWith(prefix) ? value.slice(prefix.length) : null);
              return;
            }
            if (!opaqueTag(value)) {
              stopCamera();
              setSignal('error');
              return;
            }
            stopCamera();
            await perform(() => acceptCode(value));
            return;
          }
        } catch {
          // Frames can become unreadable during mobile autofocus or rotation.
          if (scanId !== scanNonce.current) return;
        }
        scanTimer.current = setTimeout(tick, 350);
      };
      await tick();
    } catch {
      unavailable();
    }
  }
  async function validate(code = tag, slot = occurrence) {
    if (!plan || !item) return;
    setValidation(null);
    if (!slot || !item.occurrences.includes(slot) || !slot.startsWith(today(plan.timezone)))
      throw Error('INVALID_OCCURRENCE');
    if (!opaqueTag(code)) throw Error('INVALID_TAG');
    const epoch = connectionEpoch.current;
    const r = await api<{ validation_id: string }>('/packages/validate', token, 'POST', {
      token: code,
      version_id: plan.version_id,
      item_id: item.item_id,
      occurrence_id: slot,
    });
    if (locked.current || epoch !== connectionEpoch.current) return;
    const requirement = await api<{ reference_required: boolean }>(
      '/packages/appearance/' + encodeURIComponent(r.validation_id),
      token,
    );
    if (locked.current || epoch !== connectionEpoch.current) return;
    setValidation(r.validation_id);
    setVisual(requirement.reference_required ? 'required' : 'unneeded');
    setKey(crypto.randomUUID());
    setSignal(requirement.reference_required ? 'none' : 'passed');
  }
  async function compareAppearance(file: File) {
    if (!validation || locked.current) return;
    setVisual('required');
    const epoch = connectionEpoch.current;
    const r = await fetch('/api/v1/patient/package-appearance/' + encodeURIComponent(validation), {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': file.type },
      body: file,
    });
    if (!r.ok) throw Error('APPEARANCE_UNAVAILABLE');
    const response = await r.json();
    if (epoch !== connectionEpoch.current || locked.current) return;
    const consistent = response.data?.status === 'consistent';
    setVisual(consistent ? 'consistent' : 'uncertain');
    setSignal(consistent ? 'passed' : 'error');
  }
  async function report() {
    if (!validation || !plan || !item || (visual !== 'unneeded' && visual !== 'consistent')) return;
    const epoch = connectionEpoch.current;
    const r = await fetch('/api/v1/reports', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + token,
        'Idempotency-Key': key,
      },
      body: JSON.stringify({
        validation_id: validation,
        version_id: plan.version_id,
        item_id: item.item_id,
        occurrence_id: occurrence,
      }),
    });
    if (!r.ok) {
      setValidation(null);
      const b = await r.json();
      throw Error(b.code);
    }
    if (locked.current || epoch !== connectionEpoch.current) return;
    setSignal('reported');
    setValidation(null);
    setTag('');
  }
  async function askTamil() {
    if (!plan || !item || locked.current || language !== 'ta') return;
    recognition.current?.abort();
    const controller = new AbortController();
    recognition.current = controller;
    const epoch = connectionEpoch.current;
    setVoiceHelp(false);
    stopAudio();
    try {
      const dimension = tamilCue(await requestLocalTamil(controller.signal));
      if (epoch !== connectionEpoch.current || controller.signal.aborted) return;
      if (!dimension) {
        setVoiceHelp(true);
        return;
      }
      const current = await api<Plan>('/patient/plan?language=ta', token);
      if (epoch !== connectionEpoch.current || controller.signal.aborted) return;
      if (current.version_id !== plan.version_id) {
        await load();
        setVoiceHelp(true);
        return;
      }
      const match = current.items
        .find((i) => i.item_id === item.item_id)
        ?.explanation_variants.find((v) => v.dimension === dimension);
      if (!match) {
        setVoiceHelp(true);
        return;
      }
      await play(match.audio_asset_id);
    } catch {
      if (!controller.signal.aborted && epoch === connectionEpoch.current) setVoiceHelp(true);
    } finally {
      if (recognition.current === controller) recognition.current = null;
    }
  }
  const cue =
    plan && !referenceOnly
      ? planReviewCue({
          enabled: cueEnabled,
          observations,
          preference: cueMode,
          dismissedKeys,
          refreshKey: plan.version_id,
        })
      : null;
  async function openCue() {
    if (!cue || !item || cue.itemId !== item.item_id) return;
    if (cue.preference === 'audio') {
      const match = item.explanation_variants.find((v) => v.dimension === cue.dimension);
      if (match) {
        await play(match.audio_asset_id);
        return;
      }
    }
    await start(cue.dimension);
  }
  const occurrences = item?.occurrences.filter((o) => o.startsWith(today(plan!.timezone))) ?? [];

  useEffect(() => {
    if (task || retry || camera || (tag && !manual) || signal !== 'none')
      (tag && !occurrence && !rejected
        ? schedule
        : camera || (!retry && !task && tag)
          ? scanner
          : focus
      ).current?.scrollIntoView({
        block: 'nearest',
        behavior: 'instant',
      });
  }, [task, retry, camera, signal, validation, tag, occurrence, rejected]);
  async function printPlan() {
    if (!plan || locked.current || !navigator.onLine) return;
    const current = await api<Plan>('/patient/plan?language=' + language, token);
    if (locked.current || current.version_id !== plan.version_id || !distinct(current))
      throw Error('VERSION_CONFLICT');
    setPrinting(true);
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    try {
      if (!locked.current && navigator.onLine) window.print();
    } finally {
      setPrinting(false);
    }
  }
  const ambiguous = !!plan && !distinct(plan);
  const showGuide = !task?.recall_delay_seconds;
  const manualField = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (manual) manualField.current?.focus();
  }, [manual]);
  const toolsRef = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const dismiss = (e: PointerEvent) => {
      const tools = toolsRef.current;
      if (tools?.open && e.target instanceof Node && !tools.contains(e.target)) tools.open = false;
    };
    document.addEventListener('pointerdown', dismiss);
    return () => document.removeEventListener('pointerdown', dismiss);
  }, []);
  const helpButton = (
    <button
      className="assist"
      aria-label="Request human help"
      disabled={busy}
      onClick={() => void perform(() => help())}
    >
      <AskPerson />
    </button>
  );
  const audioChoices = (
    <nav aria-label="Audio languages">
      {(Object.keys(languages) as Language[]).map((lang) => (
        <button
          key={lang}
          aria-label={languages[lang].label}
          aria-pressed={lang === language}
          disabled={busy}
          onClick={() => {
            announceLanguage(lang);
            void perform(() => load(token, lang, choosePracticeLanguage), true);
          }}
        >
          <Icon name="voice" />
          <span lang={lang}>{languages[lang].local}</span>
        </button>
      ))}
    </nav>
  );
  const feedback = (
    <div
      role="status"
      className={'response ' + (busy ? 'working' : signal)}
      data-inline={Boolean(!busy && (rejected || (signal === 'passed' && validation)))}
      aria-label={
        busy
          ? 'Working'
          : signal === 'reported'
            ? 'Self-report recorded'
            : signal === 'passed'
              ? 'Check passed'
              : signal === 'error'
                ? 'Unable to complete, retry or request help'
                : signal === 'help'
                  ? 'Help request recorded'
                  : 'Ready'
      }
    >
      {busy ? (
        <Icon name="refresh" />
      ) : signal === 'reported' ? (
        <>
          <Icon name="hand" />
          <Icon name="check" />
        </>
      ) : signal === 'passed' ? (
        <>
          {validation ? <Icon name="scan" /> : completed && <Icon name={practiceIcon(completed,item)} />}
          <Icon name="check" />
        </>
      ) : signal === 'help' ? (
        <>
          <Icon name="help" />
          <Icon name="check" />
        </>
      ) : signal === 'error' && !retry ? (
        <>
          {rejected || visual === 'uncertain' ? (
            <>
              <Icon name="scan" />
              <Icon name="close" />
            </>
          ) : (
            <Icon name="refresh" />
          )}
        </>
      ) : null}
    </div>
  );
  return (
    <main className="patient" aria-label="Fictional medication plan demonstration">
      <header>
        <Mark />
        {plan && !ambiguous && !referenceOnly && !printing && (
          <ScheduleBell key={plan.version_id} plan={plan} token={token} reported={signal==='reported'} />
        )}
        {plan && !ambiguous && !referenceOnly && helpButton}
        {token && (
          <details
            className="plan-tools"
            ref={toolsRef}
            onKeyDown={(event) => {
              if (event.key === 'Escape') {
                event.currentTarget.open = false;
                event.currentTarget.querySelector('summary')?.focus();
              }
            }}
            onBlur={(event) => {
              if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget))
                event.currentTarget.open = false;
            }}
          >
            <summary aria-label="Plan tools">
              <Icon name="settings" />
            </summary>
            <div className="plan-tool-grid"
              onClick={(e) => {
                const tools = e.currentTarget.closest('details');
                if (tools) tools.open = false;
              }}
            >
              {plan && !referenceOnly && !ambiguous && (
                <>
                  <div className="patient-actions" aria-label="Optional practice cues">
                    <button
                      aria-label="Enable personal practice cues"
                      aria-pressed={cueEnabled}
                      disabled={busy}
                      onClick={() => {
                        setCueEnabled((v) => !v);
                        setDismissedKeys([]);
                      }}
                    >
                      <Icon name="tap" /><Icon name="bell" />
                    </button>
                    {cueEnabled && (
                      <button
                        aria-label={`Practice cue style: ${cueMode}`}
                        disabled={busy}
                        onClick={() =>
                          setCueMode((v) =>
                            v === 'highlight' ? 'icon' : v === 'icon' ? 'audio' : 'highlight',
                          )
                        }
                      >
                        <Icon
                          name={cueMode === 'highlight' ? 'tap' : cueMode === 'audio' ? 'voice' : 'bell'}
                        />
                      </button>
                    )}
                  </div>
                  {transferReady && !task && !retry && !advance && (
                    <button
                      aria-label="Check quantity using another format"
                      disabled={busy}
                      onClick={() => void perform(() => start('quantity'))}
                    >
                      <Icon name={practiceIcon("quantity",item)} />
                      <Icon name="transfer" />
                    </button>
                  )}
                  {!task && !retry && !advance && !camera && !validation && signal !== 'reported' && (
                    <button
                      aria-label="Show manual tag entry"
                      aria-expanded={manual}
                      disabled={busy}
                      onClick={() => setManual((m) => !m)}
                    >
                      <Icon name="scan" /><Icon name="keyboard" />
                    </button>
                  )}
                </>
              )}
              {plan && !referenceOnly && !ambiguous && !task && !camera && (
                <button
                  disabled={busy}
                  aria-label="Print approved visual plan"
                  onClick={() => void perform(printPlan)}
                >
                  <Icon name="pack" /><Icon name="print" />
                </button>
              )}
              <button
                aria-label="Refresh active plan"
                disabled={busy}
                onClick={() => void perform(() => load(), true)}
              >
                <Icon name="pack" /><Icon name="refresh" />
              </button>
              <button
                aria-label="End session"
                disabled={busy}
                onClick={() => {
                  setJoining(true);
                  void disconnect(token).catch(()=>setSignal('error')).finally(()=>setJoining(false));
                  reference.current.clear();
                  reset();
                  locked.current = false;
                  setReferenceOnly(false);
                  setObservations([]);
                  setDismissedKeys([]);
                  setCueEnabled(false);
                  setLanguage('en');
                  setLanguageMenu(false);
                  setToken('');
                  setCredential('');
                  setPlan(null);
                }}
              >
                <Icon name="exit" />
              </button>
            </div>
          </details>
        )}
      </header>
      {printing && plan && !referenceOnly && !ambiguous && <TakeHome items={plan.items} />}
      {referenceOnly && plan ? (
        <section
          className="patient-card offline-reference"
          aria-label={
            expired
              ? 'Offline reference expired'
              : 'Previously approved reference only. Connect and refresh before acting.'
          }
        >
          <Icon name="offline" />
          {!expired && (
            <div aria-label="Previously approved package symbols">
              {plan.items.map((i) => (
                <MedicinePack key={i.item_id} symbol={i.symbol} />
              ))}
            </div>
          )}
          <button
            aria-label="Reconnect and check current plan"
            disabled={busy}
            onClick={() => void perform(() => load(), true)}
          >
            <Icon name="refresh" />
          </button>
          {feedback}
        </section>
      ) : !plan ? (
        <section className="patient-card patient-entry">
          {!joining && (camera ? (
            <div className="access-camera">
              {cameraFailed ? <button aria-label="Retry access camera" onClick={()=>void scan(true)}>
                <Icon name="camera" /><Icon name="refresh" />
              </button> : <video ref={video} muted playsInline aria-label="Access QR camera" />}
              <button aria-label="Stop access camera" onClick={stopCamera}><Icon name="close" /></button>
            </div>
          ) : (
            <button className="access-scan" disabled={busy} aria-label="Scan patient access QR"
              onClick={() => void scan(true)}>
              <Icon name="camera" /><Icon name="next" /><Icon name="scan" />
            </button>
          ))}
          {!joining && !camera && localDemo && (
            <form onSubmit={event => {event.preventDefault(); if (credential && !busy) void perform(() => load(credential), true);}}>
<div className="entry-guide" aria-hidden="true">
              <svg className="key-icon" viewBox="0 0 100 100" aria-hidden="true">
                <circle cx="50" cy="50" r="50" fill="#ffe6ae" />
                <g fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round">
                  <circle cx="61" cy="38" r="16" />
                  <path d="M50 50 27 73m4-4 7 7m2-16 6 6" />
                </g>
              </svg><Icon name="next"/><MedicinePack symbol="circle"/></div><label className="entry-field"><Icon name="keyboard"/>
              <input
                aria-label="Patient credential"
                disabled={busy}
                type="password"
                autoComplete="off"
                value={credential}
                onChange={(e) => setCredential(e.target.value)}
              />
              </label><button
                aria-label="Open plan"
                disabled={busy || !credential}
                type="submit"
              >
                <Icon name="next" /><Icon name="pack" />
              </button>
            </form>
          )}
          {feedback}
        </section>
      ) : ambiguous ? (
        <section
          className="patient-card"
          aria-label="Indistinguishable packages. Request a corrected plan."
        >
          <Icon name="pack" />
          <Icon name="close" />
          {helpButton}
          {feedback}
        </section>
      ) : choosePracticeLanguage && item ? (
        <section className="patient-card practice-language" aria-label="Choose audio before practice">
          <div className="patient-actions" aria-hidden="true">
            <Icon name="voice" />
            <Icon name="next" />
            <PracticePicture form={item.form} kind="package" symbol={item.symbol} />
          </div>
          {audioChoices}
          <button disabled={busy} aria-label="Return to approved plan" onClick={reset}>
            <Icon name="back" />
          </button>
          {feedback}
        </section>
      ) : (
        <>
          <nav aria-label="Choose package">
            {plan.items.map((i, n) => (
              <button
                disabled={busy}
                aria-label={'Package ' + i.symbol}
                aria-pressed={index === n}
                key={i.item_id}
                onClick={() => {
                  reset();
                  setIndex(n);
                }}
              >
                <MedicinePack symbol={i.symbol} />
                {index === n && <Icon name="check" />}
              </button>
            ))}
          </nav>
          {item && (
            <section
              className={'patient-card active-plan' + (task || retry ? ' practising' : '')}
              key={item.item_id}
            >
              {showGuide ? (
                <>
                  <div className="guide" key={item.item_id}>
                    <GuideBackdrop />
                    <MedicinePack symbol={item.symbol} />
                    <Icon name="next" />
                    <div>
                      <Count form={item.form} count={item.quantity} />
                      <Food form={item.form} mode={item.food_instruction} />
                    </div>
                  </div>
                  <div
                    className={'clock-list' + (decoded && tag && !occurrence ? ' awaiting-time' : '')}
                    ref={schedule}
                  >
                    {tag && !occurrence && !rejected && occurrences.length > 0 && <Icon name="tap" />}
                    {!task && !retry && !advance && occurrences.length ? (
                      <>
                        {occurrences.map((o) => (
                          <button
                            key={o}
                            disabled={busy}
                            aria-label={`Select scheduled occurrence ${o}`}
                            aria-pressed={occurrence === o}
                            onClick={() => {
                              stopCamera();
                              setRejected(false);
                              setSignal('none');
                              setValidation(null);
                              setVisual('none');
                              setKey('');
                              setOccurrence(o);
                              if (decoded && tag && !rejected) void perform(() => validate(tag, o));
                              else if (rejected) {
                                setTag('');
                                setDecoded(false);
                              }
                            }}
                          >
                            <Clock time={o.slice(11, 16)} />
                          </button>
                        ))}
                      </>
                    ) : (
                      item.times.map((t) => <Clock key={t} time={t} />)
                    )}
                  </div>
                  <div className="patient-actions sound-bar">
                    <button
                      aria-label={'Choose audio language: ' + languages[language].label}
                      aria-expanded={languageMenu}
                      disabled={busy}
                      onClick={() => {
                        stopAudio();
                        setLanguageMenu((v) => !v);
                        announceLanguage(language);
                      }}
                    >
                      <svg aria-hidden="true" width="34" height="32" viewBox="0 0 34 32"
                        fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                        <circle cx="12" cy="16" r="10" />
                        <ellipse cx="12" cy="16" rx="4" ry="10" />
                        <path d="M2 16h20 M25 12q3 4 0 8 M29 8q6 8 0 16" />
                      </svg>
                    </button>
                    {item.audio_asset_ids.map((a, n) => (
                      <button
                        className={'listen ' + (audioLive === n ? 'playing' : '')}
                        key={a + '-' + n}
                        aria-label={
                          'Replay reviewed audio ' +
                          (n + 1) +
                          ' ' +
                          (item.explanation_variants[n]?.dimension ?? '')
                        }
                        disabled={busy}
                        onClick={() => void perform(() => play(a, n))}
                      >
                        {clipIcon(item, n)}
                        <Icon name="voice" />
                      </button>
                    ))}
                    {!item.audio_asset_ids.length && (
                      <span aria-label="Reviewed audio unavailable">
                        <Icon name="mute" />
                      </span>
                    )}
                    {(!item.audio_asset_ids.length || languageMenu) && (
                      <button
                        aria-label="Request audio help"
                        disabled={busy}
                        onClick={() => void perform(() => help('audio'))}
                      >
                        <AskPerson audio />
                      </button>
                    )}
                    {language === 'ta' && (
                      <>
                        <button
                          aria-label="Ask for a reviewed explanation in Tamil"
                          disabled={busy}
                          onClick={() => void perform(askTamil)}
                        >
                          <Icon name="mic" />
                        </button>
                        {voiceHelp && (
                          <button
                            aria-label="Voice answer unavailable. Request human assistance."
                            disabled={busy}
                            onClick={() =>
                              void perform(async () => {
                                await help('other');
                                setVoiceHelp(false);
                              })
                            }
                          >
                            <Icon name="help" />
                          </button>
                        )}
                      </>
                    )}
                  </div>
                  {languageMenu && audioChoices}
                  {!task && !retry && !advance && (
                    <button
                      className="guided-replay"
                      aria-label="Practise again"
                      disabled={busy}
                      onClick={() => setChoosePracticeLanguage(true)}
                    >
                      <PracticePicture form={item.form} kind="package" symbol={item.symbol} />
                      <Icon name="refresh" />
                      {Boolean(changed[item.item_id]?.length) && completed !== 'time' && (
                        <span aria-label="Plan updated" role="img" className="updated-dot" />
                      )}
                    </button>
                  )}
                </>
              ) : (
                <div className="patient-actions" aria-label="Delayed practice">
                  <Icon name="clock" />
                  <button disabled={busy} aria-label="Return to approved plan" onClick={() => reset()}>
                    <Icon name="back" />
                  </button>
                </div>
              )}
              <div ref={focus}>
                {guided && (stage || completed === 'time') && (
                  <div className="guided-steps" role="group" aria-label="Guided practice progress">
                    {steps.map((d, i) => {
                      const passed = i < (stage ? steps.indexOf(stage) : steps.length);
                      return (
                        <span
                          key={d}
                          role="img"
                          aria-current={stage === d ? 'step' : undefined}
                          className={passed ? 'finished' : ''}
                          aria-label={d + (passed ? ' complete' : '')}
                        >
                          <Icon name={passed ? 'check' : practiceIcon(d,item)} />
                        </span>
                      );
                    })}
                  </div>
                )}
                {guiding && stage && showGuide && !advance && !retry && (
                  <div className="practice-model" aria-hidden="true">
                    <PracticePicture form={item.form} kind={stage} time={item.times[0]} symbol={item.symbol} />
                  </div>
                )}
                {(advance || retry) && (
                  <button disabled={busy} aria-label="Return to approved plan" onClick={() => reset()}>
                    <Icon name="back" />
                  </button>
                )}
                {task && (
                  <section className="practice" aria-label="Show your understanding">
                    {showGuide && (
                      <button
                        className="back-plan"
                        disabled={busy}
                        aria-label="Return to approved plan"
                        onClick={() => reset()}
                      >
                        <Icon name="back" />
                      </button>
                    )}
                    {task.dimension === 'quantity' && task.interaction_mode === 'select_objects' ? (
                      <div className="select-tray" aria-label="Select matching number of objects">
                        {Array.from({ length: 12 }, (_, n) => (
                          <button
                            key={n}
                            aria-label={'Select object position ' + (n + 1)}
                            aria-pressed={selectedObjects.includes(n)}
                            disabled={busy}
                            onClick={() => {
                              const next = selectedObjects.includes(n)
                                ? selectedObjects.filter((v) => v !== n)
                                : [...selectedObjects, n];
                              setSelectedObjects(next);
                              setQuantity(next.length);
                            }}
                          >
                            <DoseUnit form={item.form} />
                            {selectedObjects.includes(n) && <Icon name="check" />}
                          </button>
                        ))}
                      </div>
                    ) : task.dimension === 'quantity' ? (
                      <>
                        <div className="objects basket" role="img" aria-label={quantity + ' selected'}>
                          {quantity === 0 && (
                            <span className="touch-cue">
                              <Icon name="tap" />
                            </span>
                          )}
                          {Array.from({ length: quantity }, (_, i) => (
                            <DoseUnit form={item.form} key={i} />
                          ))}
                        </div>
                        <button
                          aria-label="Remove one object"
                          disabled={busy || quantity === 0}
                          onClick={() => setQuantity((q) => q - 1)}
                        >
                          <Icon name="minus" />
                        </button>
                        <button
                          className="add-object"
                          aria-label="Add one object"
                          disabled={busy || quantity >= 12}
                          onClick={() => setQuantity((q) => q + 1)}
                        >
                          <Icon name="plus" />
                          <DoseUnit form={item.form} />
                        </button>
                      </>
                    ) : (
                      task.options.map((o) => (
                        <button
                          key={o.choice_id}
                          disabled={busy}
                          aria-label={o.time ? 'Choose ' + o.time : 'Choose ' + o.symbol}
                          aria-pressed={choices.includes(o.choice_id)}
                          onClick={() =>
                            setChoices((c) =>
                              task.dimension === 'package'
                                ? [o.choice_id]
                                : c.includes(o.choice_id)
                                  ? c.filter((v) => v !== o.choice_id)
                                  : [...c, o.choice_id],
                            )
                          }
                        >
                          {o.time ? <Clock time={o.time} /> : <MedicinePack symbol={o.symbol ?? ''} />}
                        </button>
                      ))
                    )}
                    {task.dimension === 'quantity' && (
                      <button
                        aria-label="Reset selection"
                        disabled={busy || !quantity}
                        onClick={() => {
                          setQuantity(0);
                          setSelectedObjects([]);
                        }}
                      >
                        <Icon name="refresh" />
                      </button>
                    )}
                    <button
                      className="primary submit-practice"
                      aria-label="Check answer"
                      disabled={busy || (task.dimension === 'quantity' ? !quantity : !choices.length)}
                      onClick={() => void perform(answer)}
                    >
                      <Icon name="check" />
                    </button>
                  </section>
                )}
                {retry && (
                  <div className="explain" key={replay}>
                    <div className="example">
                      <MedicinePack symbol={item.symbol} />
                      <Icon name="next" />
                      {retry === 'quantity' ? (
                        <Count form={item.form} count={item.quantity} tray />
                      ) : retry === 'package' ? (
                        <Badge symbol={item.symbol} />
                      ) : (
                        <div className="clock-list">
                          {item.times.map((t) => (
                            <Clock time={t} key={t} />
                          ))}
                        </div>
                      )}
                    </div>
                    <button
                      aria-label="Replay visual demonstration"
                      onClick={() => setReplay((r) => r + 1)}
                    >
                      <Icon name="refresh" />
                    </button>
                    <button
                      className="primary"
                      aria-label="Try again with a fresh task"
                      disabled={busy}
                      onClick={() => void perform(() => start(retry, guided))}
                    >
                      <Icon name="tap" />
                      <Icon name="next" />
                    </button>
                  </div>
                )}
                {feedback}
              </div>
              {!task && !retry && !advance && (
                <section className="scan-card" aria-label="Check package and record a self-report">
                  {!occurrences.length && (
                    <span aria-label="No scheduled occurrence today">
                      <Icon name="clock" />
                      <Icon name="close" />
                    </span>
                  )}
                  <div
                    className={'scan-actions' + (cameraFailed ? ' camera-fallback' : '')}
                    hidden={!!validation || camera || signal === 'reported'}
                  >
                    <input
                      ref={manualField}
                      className={manual ? 'manual' : 'patient-file-input'}
                      tabIndex={manual ? 0 : -1}
                      type="password"
                      disabled={busy}
                      aria-label="Package tag manual entry"
                      autoComplete="off"
                      value={tag}
                      onChange={(e) => {
                        stopCamera();
                        setRejected(false);
                        setDecoded(false);
                        setCameraFailed(false);
                        setTag(e.target.value);
                        setValidation(null);
                        setSignal('none');
                      }}
                    />
                    <input
                      ref={photoInput}
                      className="patient-file-input"
                      type="file"
                      accept="image/png,image/jpeg"
                      aria-label="Package QR image"
                      disabled={busy}
                      onChange={(e) => {
                        const f = e.target.files?.[0];
                        e.target.value = '';
                        if (f) {
                          beginScan();
                          void perform(() => photo(f));
                        }
                      }}
                    />
                    <button
                      className="choose-photo"
                      aria-label="Choose package QR image"
                      disabled={busy}
                      onClick={() => {
                        beginScan();
                        photoInput.current?.click();
                      }}
                    >
                      <ScanPicture photo />
                    </button>
                    <button
                      className="primary"
                      aria-label="Scan package QR"
                      disabled={busy}
                      onClick={() => void scan()}
                    >
                      <ScanPicture />
                    </button>
                  </div>
                  {camera && (
                    <dialog
                      className="viewfinder"
                      ref={scannerDialog}
                      onCancel={stopCamera}
                      aria-label="Align the package tag in the frame"
                    >
                      {cameraFailed ? <button className="camera-retry" aria-label="Retry camera access"
                        onClick={()=>void scan()}><Icon name="camera" /><Icon name="refresh" /></button> : <>
                      <video ref={video} muted playsInline aria-label="Camera preview" />
                      <div className="scan-guide" aria-hidden="true">
                        <MedicinePack symbol={item.symbol} />
                        <Icon name="next" />
                        <ScanPicture />
                      </div>
                      <div className="frame" aria-hidden="true">
                        <div className="demo-tag">
                          <Icon name="scan" />
                        </div>
                      </div>
                      </>}
                      <div className="camera-controls">
                        <button aria-label="Stop camera" onClick={stopCamera}>
                          <Icon name="close" />
                        </button>
                        <button
                          aria-label="Use a saved QR photo"
                          onClick={() => {
                            beginScan();
                            photoInput.current?.click();
                          }}
                        >
                          <ScanPicture photo />
                        </button>
                      </div>
                    </dialog>
                  )}
                  <div ref={scanner} className="match">
                    {(validation || signal === 'reported') && (
                      <button
                        className="rescan"
                        aria-label="Start a new package scan"
                        disabled={busy}
                        onClick={beginScan}
                      >
                        <Icon name="camera" />
                        <Icon name="refresh" />
                      </button>
                    )}
                    {tag && !occurrence && !rejected && (
                      <div className="clock-prompt">
                        <Icon name="clock" />
                        <Icon name="tap" />
                      </div>
                    )}
                    {rejected && (
                      <div className="blocked">
                        <Icon name="hand" />
                        <span className="reject-tag" role="img" aria-label="Package rejected">
                          <Icon name="scan" />
                          <Icon name="close" />
                        </span>
                        <button
                          disabled={busy}
                          aria-label="Retry package scan"
                          onClick={() => void scan()}
                        >
                          <Icon name="refresh" />
                        </button>
                      </div>
                    )}
                    <button
                      className={tag && occurrence ? 'primary' : ''}
                      hidden={!tag || !occurrence || !!validation || rejected || camera}
                      aria-label="Validate package association"
                      disabled={busy || !tag || !occurrence}
                      onClick={() => void perform(validate)}
                    >
                      <Icon name="scan" />
                      <Icon name="check" />
                    </button>
                    {validation && visual !== 'unneeded' && visual !== 'none' && (
                      <>
                        <input
                          ref={referenceFile}
                          className="patient-file-input"
                          type="file"
                          accept="image/png,image/jpeg"
                          capture="environment"
                          aria-label="Package appearance photo"
                          disabled={busy}
                          onChange={(e) => {
                            const file = e.target.files?.[0];
                            e.target.value = '';
                            if (file) void perform(() => compareAppearance(file));
                          }}
                        />
                        <button
                          aria-label="Compare photo with the reviewed fictional reference"
                          disabled={busy}
                          onClick={() => referenceFile.current?.click()}
                        >
                          <Icon name="photo" />
                          <Icon name="pack" />
                        </button>
                        {(visual === 'required' || visual === 'uncertain') && (
                          <button
                            aria-label="Request help with package appearance"
                            disabled={busy}
                            onClick={() => void perform(() => help('scanner'))}
                          >
                            <Icon name="help" />
                          </button>
                        )}
                      </>
                    )}
                    {validation && (visual === 'unneeded' || visual === 'consistent') && (
                      <div className="matched">
                        <div role="img" aria-label="Enrolled package association matched">
                          <MedicinePack symbol={item.symbol} />
                          <Icon name="check" />
                        </div>
                        <button
                          className="primary"
                          aria-label="Record patient self-report, not verified ingestion"
                          disabled={busy}
                          onClick={() => void perform(report)}
                        >
                          <svg
                            className="report-person"
                            viewBox="0 0 84 56"
                            aria-hidden="true"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="3"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          >
                            <circle cx="23" cy="15" r="10" fill="#ffcf85" />
                            <path d="M5 50v-8q0-14 18-14t18 14v8Z" fill="#468189" />
                            <path
                              d="M45 5h30q5 0 5 5v22q0 5-5 5H54l-10 9v-9q-5 0-5-5V10q0-5 6-5Z"
                              fill="#fffaf0"
                            />
                            <path d="m50 21 6 6 13-14" stroke="#17606b" strokeWidth="5" />
                          </svg>
                        </button>
                      </div>
                    )}
                  </div>
                </section>
              )}
              <div className="support" hidden={!!advance || !cue || cue.itemId !== item.item_id || !!task}>
                {' '}
                {cue && cue.itemId === item.item_id && !advance && !task && (
                  <div
                    className={
                      cue.preference === 'highlight' ? 'patient-actions practice-cue' : 'patient-actions'
                    }
                  >
                    <button
                      aria-label={`Review ${cue.dimension} based on your practice`}
                      disabled={busy}
                      onClick={() => void perform(openCue)}
                    >
                      <Icon name="bell" />
                      <Icon name={practiceIcon(cue.dimension,item)} />
                    </button>
                    <button
                      aria-label="Dismiss this practice cue"
                      disabled={busy}
                      onClick={() => setDismissedKeys((keys) => [...keys, cue.key])}
                    >
                      <Icon name="close" />
                    </button>
                  </div>
                )}
              </div>
            </section>
          )}
        </>
      )}
    </main>
  );
}
