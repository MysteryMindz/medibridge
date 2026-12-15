import { useRef, useState } from 'react';
import { Badge, Icon, Pack } from '../patient/Pictures';
export function Mark() {
  return (
    <svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true">
      <rect width="48" height="48" rx="15" fill="#07594f" />
      <circle cx="24" cy="13" r="5" fill="#ffcf63" />
      <path
        d="M8 33v-4a8 8 0 0 1 16 0v4-4a8 8 0 0 1 16 0v4"
        fill="none"
        stroke="white"
        strokeWidth="4"
        strokeLinecap="round"
      />
    </svg>
  );
}

export function HomeLink() {
  return (
    <a className="home-link" href="/" aria-label="MediBridge home">
      <Mark />
      MediBridge
    </a>
  );
}

function Illustration() {
  return (
    <svg className="scene" viewBox="0 0 580 500" aria-hidden="true">
      <defs>
        <linearGradient id="indigo" x2=".9" y2="1">
          <stop stopColor="#468189" />
          <stop offset="1" stopColor="#031926" />
        </linearGradient>
        <linearGradient id="paper" x2=".5" y2="1">
          <stop stopColor="#fff" />
          <stop offset="1" stopColor="#f4e9cd" />
        </linearGradient>
        <filter id="lift" x="-60%" y="-60%" width="220%" height="240%">
          <feDropShadow dx="2" dy="14" stdDeviation="12" floodColor="#031926" floodOpacity=".22" />
        </filter>
        <clipPath id="sky">
          <rect x="207" y="105" width="186" height="132" rx="23" />
        </clipPath>
      </defs>
      <circle cx="296" cy="252" r="214" fill="#9dbebb" />
      <circle cx="296" cy="252" r="238" stroke="#77aca2" strokeDasharray="2 9" fill="none" />
      <path
        d="M26 318C121 402 502 375 555 180"
        fill="none"
        stroke="#468189"
        strokeWidth="2"
        strokeDasharray="6 8"
      />
      <g transform="rotate(8 300 250)" filter="url(#lift)">
        <rect x="172" y="27" width="256" height="450" rx="48" fill="#031926" />
        <rect
          x="178"
          y="24"
          width="250"
          height="448"
          rx="46"
          fill="url(#indigo)"
          stroke="#77aca2"
          strokeWidth="2"
        />
        <rect x="186" y="32" width="234" height="432" rx="39" fill="url(#paper)" />
        <rect x="268" y="44" width="70" height="13" rx="7" fill="#031926" />
        <g clipPath="url(#sky)">
          <rect x="207" y="105" width="186" height="132" fill="#9dbebb" />
          <circle cx="298" cy="173" r="45" fill="#f4e9cd" />
          <path d="M206 163Q265 164 319 204T409 185V250H206" fill="#77aca2" />
          <path d="M196 233Q319 160 410 180V250H196" fill="#468189" />
          <path d="M193 241Q322 178 417 222V250H193" fill="#031926" />
        </g>
        <g fill="white" stroke="#9dbebb">
          <rect x="207" y="252" width="85" height="73" rx="19" />
          <rect x="305" y="252" width="88" height="73" rx="19" />
        </g>
        <circle cx="250" cy="288" r="18" fill="#468189" />
        <g fill="#77aca2" stroke="#031926" strokeWidth="2">
          <circle cx="336" cy="288" r="11" />
          <circle cx="363" cy="288" r="11" />
        </g>
        <circle cx="300" cy="390" r="42" fill="#9dbebb" />
        <circle cx="300" cy="390" r="34" fill="#031926" />
        <path d="M293 374L316 390 293 406Z" fill="white" />
      </g>
      <g transform="translate(12 136) rotate(-8)" filter="url(#lift)">
        <rect width="218" height="87" rx="35" fill="white" />
        <path d="M21 37h9l13-10v33L30 50h-9Z" fill="#031926" />
        <path d="M51 35q6 9 0 17" stroke="#031926" strokeWidth="4" fill="none" strokeLinecap="round" />
        {[9, 20, 33, 14, 46, 29, 54, 32, 15, 35, 22, 12, 25, 8].map((h, i) => (
          <rect
            className="wave"
            style={{ animationDelay: i * 65 + 'ms' }}
            key={i}
            x={72 + i * 9.5}
            y={43 - h / 2}
            width="5"
            height={h}
            rx="3"
            fill="#468189"
          />
        ))}
      </g>
      <g transform="translate(391 282) rotate(-10)" filter="url(#lift)">
        <rect width="146" height="132" rx="28" fill="#77aca2" />
        <rect x="16" y="16" width="100" height="100" rx="15" fill="white" />
        <path
          fill="none"
          stroke="#031926"
          strokeWidth="7"
          d="M31 31h24v24H31zM76 31h24v24H76zM31 76h24v24H31zM73 72h13v14h14M73 84v18h13M100 72h4"
        />
        <circle cx="130" cy="111" r="33" fill="#031926" stroke="white" strokeWidth="5" />
        <path
          d="M116 111l10 10 18-21"
          stroke="white"
          strokeWidth="6"
          fill="none"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </g>
    </svg>
  );
}

const roles = [
  [
    'reviewer',
    'Reviewer',
    'Check the prescription, approve the plan and enroll a package.',
    'M8 5H5v17h14V5h-3M9 3h6v4H9zM8 14l3 3 5-6',
  ],
  [
    'patient',
    'Patient',
    'See which package, how much and when. Practise, scan and report.',
    'M3 14v-2a9 9 0 0 1 18 0v2M3 13h5v7H5a2 2 0 0 1-2-2zM21 13h-5v7h3a2 2 0 0 0 2-2z',
  ],
  [
    'caregiver',
    'Caregiver',
    'View practice attempts, self-reports and requests for help.',
    'M12 21C7 17 2 14 2 8a5 5 0 0 1 10-1 5 5 0 0 1 10 1c0 6-5 9-10 13Z',
  ],
];

const samples = ['triangle', 'circle', 'square'] as const;
type Shape = (typeof samples)[number];

function PicturePreview() {
  const dialog = useRef<HTMLDialogElement>(null);
  const [round, setRound] = useState(0);
  const [answer, setAnswer] = useState<Shape | null>(null);
  const target = samples[round];
  const matched = answer === target;
  const options = [samples[1], samples[0], samples[2]];
  // Rotate the positions between rounds, keeping each choice still during practice.
  const ordered =
    round === 2
      ? [samples[2], samples[1], samples[0]]
      : [...options.slice(round), ...options.slice(0, round)];
  function open() {
    setRound(0);
    setAnswer(null);
    dialog.current?.showModal();
  }
  return (
    <>
      <button className="try-preview" onClick={open} aria-haspopup="dialog">
        <Icon name="tap" /> Try a picture match
      </button>
      <dialog
        className="preview"
        ref={dialog}
        aria-labelledby="preview-title"
        aria-describedby="preview-note"
        onClick={(e) => {
          if (e.target === e.currentTarget) dialog.current?.close();
        }}
      >
        <div className="preview-content">
          <header>
            <h2 id="preview-title">Find the same shape</h2>
            <button
              className="close-preview"
              aria-label="Close preview"
              onClick={() => dialog.current?.close()}
            >
              <Icon name="close" />
            </button>
          </header>
          <p id="preview-note">
            Fictional example. Choose the package with the matching mark. This practice stays on this
            screen.
          </p>
          <div
            className={'preview-demo ' + (matched ? 'match-ok' : answer ? 'match-retry' : '')}
          >
            <div className="sample-mark" role="img" aria-label={'Find the ' + target}>
              <Badge symbol={target} />
              {answer && (
                <>
                  <Icon name={matched ? 'check' : 'next'} />
                  <Pack symbol={target} />
                </>
              )}
            </div>
            <div className="sample-options">
              {ordered.map((shape) => (
                <button
                  key={shape}
                  aria-pressed={answer === shape}
                  aria-label={'Choose ' + shape}
                  aria-disabled={matched}
                  onClick={() => {
                    if (!matched) setAnswer(shape);
                  }}
                >
                  <Pack symbol={shape} />
                  {answer === shape && <Icon name={matched ? 'check' : 'refresh'} />}
                </button>
              ))}
            </div>
          </div>
          <div className="preview-result" role="status">
            {matched
              ? 'The shapes match.'
              : answer
                ? 'Look at the mark on the package, then try again.'
                : 'Choose a package to practise.'}
          </div>
          {matched && (
            <button
              className="enter"
              onClick={() => {
                setRound((n) => (n + 1) % samples.length);
                setAnswer(null);
                requestAnimationFrame(()=>dialog.current?.querySelector<HTMLButtonElement>('.sample-options button')?.focus());
              }}
            >
              Try another shape <Icon name="next" />
            </button>
          )}
        </div>
      </dialog>
    </>
  );
}

export function Landing() {
  return (
    <main className="landing">
      <header>
        <HomeLink />
        <div className="demo-label">Fictional demonstration</div>
        <a href="#workspaces">
          Workspaces <Icon name="down" />
        </a>
      </header>
      <section className="intro">
        <div>
          <h1>
            A prescription
            <br />
            <em>in pictures.</em>
          </h1>
          <p className="lead">
            A pharmacist checks the instructions. Patients practise with pictures, get a new explanation
            after a mistake, and scan the enrolled package before reporting back.
          </p>
          <div className="entry-actions">
            <a className="enter" href="/reviewer">
              Open reviewer <Icon name="next" />
            </a>
            <PicturePreview />
          </div>
        </div>
        <Illustration />
      </section>
      <nav id="workspaces" aria-label="Workspaces">
        {roles.map(([path, name, description, icon]) => (
          <a href={'/' + path} key={path}>
            <svg aria-hidden="true" width="30" height="30" viewBox="0 0 24 24">
              <path
                d={icon}
                fill="none"
                stroke="currentColor"
                strokeWidth="1.8"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <div>
              <strong>
                {name} <Icon name="next" />
              </strong>
              <p>{description}</p>
            </div>
          </a>
        ))}
      </nav>
      <footer>
        Fictional demonstration. Use mock records only. A matching tag confirms enrollment. A self-report cannot verify
        ingestion.
      </footer>
    </main>
  );
}
