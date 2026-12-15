import { HomeLink } from '../app/Landing';
import { useState } from 'react';
import { api } from '../app/api';
import './caregiver.css';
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
  async function refresh() {
    setBusy(true);
    setError('');
    try {
      const session = await api<{ role: string }>('/session', token);
      if (session.role !== 'caregiver') throw Error('Caregiver credential required');
      const s = await api<Summary>('/caregiver/summary', token);
      const h = await api<{ requests: Help[] }>('/reviewer/help', token);
      setInsight(await api<Intelligence>('/caregiver/intelligence', token));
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
  return (
    <main className="caregiver">
      <header>
        <HomeLink />
        <p className="demo-label">Fictional demonstration</p>
        <h1>Caregiver evidence</h1>
        <p>Review requests for help, practice attempts and patient reports.</p>
      </header>
      <section>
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
        <button disabled={busy || !token} onClick={() => void refresh()}>
          {busy ? 'Loading…' : connected ? 'Refresh evidence' : 'Open caregiver view'}
        </button>
      </section>
      {error && <p role="alert">{error}</p>}
      {summary && insight && (
        <>
          <nav className="evidence-overview" aria-label="Evidence for follow-up">
            <a href="#help">
              <b>{help.filter((h) => !h.resolved).length}</b>Open help requests
            </a>
            <a href="#understanding">
              <b>{insight.comprehension.filter((c) => c.current && c.recurring_difficulty).length}</b>
              Current checks with repeated difficulty
            </a>
            <a href="#reports">
              <b>{summary.reports?.length ?? '—'}</b>Patient self-reports
            </a>
          </nav>
          <section id="reports">
            <h2>Patient self-reports</h2>
            <p>
              A scan checks enrollment only. A self-report cannot confirm ingestion. If no report appears,
              the outcome is unknown.
            </p>
            {summary.reports?.length ? (
              <ul>
                {summary.reports.map((r) => (
                  <li key={r.id}>
                    <strong>Patient reported</strong> · {r.item_id}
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
          <section>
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
            <section id="understanding">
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
          <section id="help">
            <h2>Help requests</h2>
            {help.length ? (
              <ul>
                {help.map((h) => (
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
            <p>Requests stay in this prototype. No external notification is sent.</p>
          </section>
        </>
      )}
    </main>
  );
}
