import { Badge, DoseUnit, type Medicine } from './Pictures';
// Patient controls use a single illustration of each action, never a written label.
function Hand() {
  return (
    <g className="pointing" stroke="#031926" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M1 -7v-4M-5 -5l-4-3M7 -5l4-3" stroke="#ad4930" />
      <path fill="#ffcf85" d="M0 14V2a3 3 0 0 1 6 0v8q3-2 6 1 4-1 6 2 6 0 5 6l-3 12H5L-6 17q-2-5 3-5Z" />
      <path fill="#468189" d="M4 30h17v6H4Z" />
    </g>
  );
}
export function PracticePicture({
  form,
  kind,
  symbol,
  time,
}: {
  form: Medicine['form'];
  kind: 'package' | 'quantity' | 'time';
  symbol: string;
  time?: string;
}) {
  const [h, m] = (time ?? '').split(':').map(Number);
  return (
    <svg
      className="practice-picture"
      aria-hidden="true"
      viewBox="0 0 90 68"
      stroke="#031926"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      fill="none"
    >
      {kind === 'package' ? (
        <g>
          <path fill="#fffdf4" d="M16 6h40l-2 10 2 42H16l2-42Z" />
          <path fill="#ffcd69" d="M16 6h40l-2 9H18Z" />
          <path d="M17 51h38" />
          <g stroke="none" transform="translate(21 18) scale(.5)">
            <svg width="60" height="60" viewBox="0 0 60 60">
              <Badge symbol={symbol} />
            </svg>
          </g>
        </g>
      ) : kind === 'time' ? (
        <g>
          <circle cx="36" cy="29" r="23" fill="white" />
          <path d="M36 10v3m0 32v3M17 29h3m32 0h3" strokeWidth="3.5" />
          {time && (
            <>
              <path d="M36 29V18" strokeWidth="4" transform={'rotate(' + (h * 30 + m / 2) + ' 36 29)'} />
              <path
                d="M36 29V13"
                transform={'rotate(' + m * 6 + ' 36 29)'}
                stroke="#ae4630"
                strokeWidth="3"
              />
            </>
          )}
          <circle cx="36" cy="29" r="2" fill="#031926" />
        </g>
      ) : (
        <g>
          <path fill="#fffdf4" d="M10 43h56l-6 14H16Z" />
          <path fill="#9dbebb" d="M16 51h44l-2 6H18Z" stroke="none" />
          <g className="drop-unit">
            <svg x="12" y="1" width="40" height="40" viewBox="0 0 48 48" stroke="none">
              <DoseUnit form={form} />
            </svg>
          </g>
        </g>
      )}
      <g transform={kind === 'quantity' ? 'translate(43 24)' : 'translate(46 30)'}>
        <Hand />
      </g>
    </svg>
  );
}
function Code() {
  return (
    <path d="M0 0h8v8H0zM13 0h8v8h-8zM0 13h8v8H0zm13 0h4v4h4m-8 3h1m7-7h.1" strokeWidth="2.6" fill="none" />
  );
}
export function ScanPicture({ photo = false }: { photo?: boolean }) {
  return (
    <svg
      className={photo ? 'photo-code' : 'scan-code'}
      aria-hidden="true"
      viewBox={photo ? '0 0 52 48' : '0 0 108 52'}
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth="2.2"
      stroke="currentColor"
    >
      {photo ? (
        <>
          <rect x="5" y="7" width="35" height="35" rx="5" fill="#9dbebb" transform="rotate(-10 22 24)" />
          <rect x="13" y="4" width="35" height="35" rx="5" fill="#fff" />
          <g transform="translate(20 11)">
            <Code />
          </g>
        </>
      ) : (
        <>
          <path d="M6 8h35v36H6Z" fill="#fffdf6" stroke="#f4e9cd" />
          <path d="M6 9h35" stroke="#ffcf63" strokeWidth="5" />
          <g transform="translate(13 17)" stroke="#031926">
            <Code />
          </g>
          <path stroke="#ffcf63" d="M48 26h11m-5-5 5 5-5 5" />
          <rect x="66" y="2" width="34" height="48" rx="6" fill="#468189" stroke="white" />
          <rect x="70" y="9" width="26" height="32" rx="2" fill="white" stroke="none" />
          <g transform="translate(75 17) scale(.76)" stroke="#031926">
            <Code />
          </g>
          <path d="M80 6h6m-5 39h4" />
          <path className="scan-light" d="M69 25h28" stroke="#de582c" strokeWidth="3" />
        </>
      )}
    </svg>
  );
}
export function AskPerson({ audio = false }: { audio?: boolean }) {
  return (
    <svg
      className="ask-person"
      aria-hidden="true"
      viewBox="0 0 48 44"
      stroke="#031926"
      strokeWidth="2.3"
      strokeLinejoin="round"
      strokeLinecap="round"
      fill="#fffaf0"
    >
      <circle cx="16" cy="17" r="8" />
      <path d="M3 39v-4a13 9 0 0 1 26 0v4Z" fill="#77aca2" />
      <path d="M28 4h14q4 0 4 4v9q0 4-4 4h-7l-7 5v-5q-4 0-4-4V8q0-4 4-4Z" />
      {audio ? <path d="M29 12h2m4-4v9m5-7v5" /> : <path d="M30 12h.1m5 0h.1m5 0h.1" strokeWidth="3" />}
    </svg>
  );
}
