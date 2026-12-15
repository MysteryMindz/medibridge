import { HomeLink } from '../app/Landing';
import { useEffect, useState } from 'react';
import { api } from '../app/api';
import './caregiver.css';
import { Icon } from '../patient/Pictures';
type Intelligence = {
  interpretation: string;
  comprehension: {
    version_id: string;
    item_id: string;
    dimension: string;
    current: boolean;
    attempts: number;
    incorrect_attempts: number;
    status: string;
    recurring_difficulty: boolean;
  }[];
  timeline: { kind: string; at: string }[];
};
type Summary = {
  version_id?: string;
  reports?: {
    id: string;
    event_type: string;
    reported_at: string;
    item_id: string;
    occurrence_id: string;
  }[];
  unresolved_dimensions?: { item_id: string; dimension: string }[];
  [key: string]: unknown;
};
type Help = { id: string; reason: string; at: string; resolved: string | null; item_id?: string };
function eventTime(value: string) {
  if (!/(Z|[+-]\d\d:\d\d)$/.test(value)) return value;
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    timeZoneName: 'short',
  }).format(date);
}
export function Caregiver() {
  const [token, setToken] = useState(''),
    [connected, setConnected] = useState(false),
    [summary, setSummary] = useState<Summary | null>(null),
    [insight, setInsight] = useState<Intelligence | null>(null),
    [help, setHelp] = useState<Help[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState('');
  const [invite,setInvite]=useState(()=>new URLSearchParams(location.hash.slice(1)).get('invite'));
  useEffect(()=>{
    if(invite) history.replaceState(null,'',location.pathname);
  },[invite]);
  async function accept(){
    setBusy(true);
    try{
      const response=await fetch('/api/v1/caregiver/redeem',{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({token:invite}),redirect:'error',cache:'no-store',
      });
      if(!response.ok)throw Error();
      const {data}=await response.json();
      setToken(data.credential);
      await refresh(data.credential);
    }catch{
      setError('Unable to open this invitation. Ask the reviewer for a new caregiver QR.');
    }finally{setInvite(null);setBusy(false)}
  }
  async function refresh(auth=token) {
    setBusy(true);
    setError('');
    try {
      const session = await api<{ role: string }>('/session', auth);
      if (session.role !== 'caregiver') throw Error('Caregiver credential required');
      const s = await api<Summary>('/caregiver/summary', auth);
      const h = await api<{ requests: Help[] }>('/reviewer/help', auth);
      setInsight(await api<Intelligence>('/caregiver/intelligence', auth));
      setSummary(s);
      setHelp(h.requests);
      setConnected(true);
    } catch {
      setError('Unable to load this caregiver view. Check the credential, connection, and active plan.');
      setInsight(null);
      setSummary(null);
      setHelp([]);
      setConnected(false);
    } finally {
      setBusy(false);
    }
  }
  const pending = help.filter((h) => !h.resolved);
  const issues =
    insight?.comprehension.filter(
      (c) =>
        c.current &&
        (c.recurring_difficulty ||
          summary?.unresolved_dimensions?.some(
            (d) => d.item_id === c.item_id && d.dimension === c.dimension,
          )),
    ) ?? [];
  return (
    <main className="caregiver">
      <header>
        <div className="care-brand">
          <HomeLink />
          <p className="demo-label">Fictional demonstration</p>
        </div>
        <h1>Caregiver dashboard</h1>
        <p>Review help requests, practice checks and patient self-reports.</p>
      </header>
      {invite&&<button disabled={busy} onClick={()=>void accept()}>Accept read-only invitation</button>}
      <form hidden={!!invite}
        onSubmit={(e) => {
          e.preventDefault();
          if (token && !busy) void refresh();
        }}
      >
        {' '}
        {!connected && (
          <>
            <label>
              Caregiver credential
              <input
                disabled={busy}
                type="password"
                autoComplete="off"
                value={token}
                onChange={(e) => {
                  setToken(e.target.value);
                  setInsight(null);
                  setConnected(false);
                  setSummary(null);
                  setHelp([]);
                }}
              />
            </label>
          </>
        )}
        <button disabled={busy || !token}>
          {connected && <Icon name="refresh" />}
          {busy ? 'Loading…' : connected ? 'Refresh evidence' : 'Open caregiver view'}
        </button>
        {connected && (
          <button
            type="button"
            disabled={busy}
            onClick={() => {
              setConnected(false);
              setToken('');
              setInsight(null);
              setHelp([]);
              setSummary(null);
            }}
          >
            Close view
          </button>
        )}
      </form>
      {error && <p role="alert">{error}</p>}
      {summary && insight && (
        <>
          <nav className="evidence-overview" aria-label="Evidence for follow-up">
            <a href="#help">
              <Icon name="clock" />
              <b>{pending.length}</b>Pending help
            </a>
            <a href="#checks">
              <Icon name="bell" />
              <b>{issues.length}</b>Checks to review
            </a>
            <a href="#reports">
              <Icon name="check" />
              <b>{summary.reports?.length ?? '—'}</b>Self-reports
            </a>
          </nav>
          <div className="care-grid">
            <section id="help">
              <h2>Help requests</h2>
              {help.length ? (
                <ul>
                  {[...pending, ...help.filter((h) => h.resolved)].map((h) => (
                    <li key={h.id} className={h.resolved ? '' : 'attention'}>
                      <strong>{h.reason.replaceAll('_', ' ')}</strong>
                      {h.item_id && ' · ' + h.item_id} · {h.resolved ? 'Resolved' : 'Awaiting review'} ·{' '}
                      {eventTime(h.at)}
                    </li>
                  ))}
                </ul>
              ) : (
                <p>No help requests recorded.</p>
              )}
              <p>No external notification is sent.</p>
            </section>

            <section id="checks">
              <h2>Practice follow-up</h2>
              {issues.length ? (
                <ul>
                  {issues.map((i) => (
                    <li key={i.item_id + '/' + i.dimension} className="attention">
                      <strong>
                        {i.item_id} · {i.dimension.replaceAll('_', ' ')}
                      </strong>
                      <small>
                        {i.recurring_difficulty ? 'Repeated difficulty' : 'Unresolved check'} ·{' '}
                        {i.incorrect_attempts} incorrect of {i.attempts}
                      </small>
                    </li>
                  ))}
                </ul>
              ) : (
                <p>
                  {insight.comprehension.some((c) => c.current)
                    ? 'No current checks flagged.'
                    : 'No current practice results yet.'}
                </p>
              )}
              <a href="#understanding">Review all checks →</a>
            </section>
          </div>
          <section id="reports">
            <h2>Patient self-reports</h2>
            <p>
              A scan checks package enrollment. Self-reports do not verify ingestion. Without a report, the
              outcome is unknown.
            </p>
            {summary.reports?.length ? (
              <ul>
                {[...summary.reports]
                  .sort((a, b) => Date.parse(b.reported_at) - Date.parse(a.reported_at))
                  .map((r) => (
                    <li key={r.id}>
                      <strong>
                        <Icon name="check" /> Reported taken
                      </strong>{' '}
                      · {r.item_id}
                      <br />
                      Scheduled slot: {r.occurrence_id.replace('T', ' · ')}
                      <br />
                      Recorded: {eventTime(r.reported_at)}
                    </li>
                  ))}
              </ul>
            ) : (
              <p>No patient self-reports recorded.</p>
            )}
          </section>
          <section id="understanding">
            <h2>Understanding checks</h2>
            <p>
              Unresolved dimensions:{' '}
              {summary.unresolved_dimensions?.length
                ? summary.unresolved_dimensions.map((d) => `${d.item_id}: ${d.dimension}`).join(', ')
                : 'None recorded. This does not establish understanding of unassessed instructions.'}
            </p>
            <details>
              <summary>Recorded assessment details</summary>
              <pre>
                {JSON.stringify(
                  Object.fromEntries(Object.entries(summary).filter(([k]) => k !== 'reports')),
                  null,
                  2,
                )}
              </pre>
            </details>
          </section>
          {insight && (
            <section>
              <h2>Comprehension evidence map</h2>
              <p>{insight.interpretation}</p>
              {[true, false].map((current) => (
                <div key={String(current)}>
                  <h3>{current ? 'Current plan' : 'Historical plans'}</h3>
                  <ul>
                    {insight.comprehension
                      .filter((c) => c.current === current)
                      .map((c) => (
                        <li
                          className={current && c.recurring_difficulty ? 'attention' : ''}
                          key={`${c.version_id}/${c.item_id}/${c.dimension}`}
                        >
                          <strong>
                            {c.item_id} · {c.dimension}
                          </strong>{' '}
                          · {c.status.replaceAll('_', ' ')} · {c.incorrect_attempts} incorrect of{' '}
                          {c.attempts} checks {c.recurring_difficulty && ' · Repeated difficulty recorded'}
                          <small>Version {c.version_id}</small>
                        </li>
                      ))}
                  </ul>
                </div>
              ))}
              <h3>Latest evidence timeline (up to 100 events)</h3>
              <ul>
                {insight.timeline.map((e, i) => (
                  <li className="evidence-event" key={i}>
                    <time>{eventTime(e.at)}</time>
                    <strong style={{ textTransform: 'capitalize' }}>
                      {e.kind.toLowerCase().replaceAll('_', ' ')}
                    </strong>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </>
      )}
    </main>
  );
}
