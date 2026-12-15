import { useState } from 'react';
import type { components } from '../generated/api';
export type Medicine = components['schemas']['PatientItem'];

const paths = {
  settings: 'M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11M8 4h4v4H8zM14 10h4v4h-4zM6 16h4v4H6z',
  down: 'M12 3v17m-6-6 6 6 6-6',
  refresh: 'M20 9a8.5 8.5 0 1 0 0 6M20 3v6h-6',
  exit: 'M10 4H4v16h6M10 12h11m-4-4 4 4-4 4',
  next: 'M4 12h16m-7-7 7 7-7 7',
  back: 'M20 12H4m7 7-7-7 7-7',
  check: 'M4 12l5 5L20 6',
  close: 'M5 5l14 14M19 5 5 19',
  help: 'M4 4l4-1 3 6-3 2q2 4 5 5l2-3 6 3-1 4C12 24 0 12 4 4Z',
  voice: 'M4 9h4l5-5v16l-5-5H4ZM16 8q4 4 0 8M19 4q7 8 0 16',
  mute: 'M4 9h4l5-5v16l-5-5H4ZM17 10l5 5m0-5-5 5',
  mic: 'M9 6a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0ZM5 11a7 7 0 0 0 14 0M12 18v4',
  globe: 'M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
  scan: 'M2 8V3h5m10 0h5v5M2 16v5h5m10 0h5v-5M7 7h3v3H7zM14 7h3v3h-3zM7 14h3v3H7zm7 0h3v3m-3 0h.1',
  photo: 'M3 4h18v16H3zM3 17l5-5 4 4 4-5 5 6M8 8h.1',
  camera: 'M3 7h4l2-3h6l2 3h4v13H3zm5 6a4 4 0 1 0 8 0 4 4 0 1 0-8 0',
  hand: 'M8 13V5a1.5 1.5 0 1 1 3 0v6-8a1.5 1.5 0 1 1 3 0v8-6a1.5 1.5 0 1 1 3 0v7-4a1.5 1.5 0 1 1 3 0v7q0 7-7 7-4 0-6-3l-4-6q-1-3 2-2l3 3',
  print: 'M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v8H6zM17 11h1',
  plus: 'M4 12h16M12 4v16',
  minus: 'M4 12h16',
  plate: 'M3 3v6h4V3M5 3v18M21 21V3q-4 5-2 11h2M9 12a4 5 0 1 0 8 0 4 5 0 1 0-8 0',
  tap: 'M10 13V7a2 2 0 0 1 4 0v4l6 2v4l-2 5H9l-5-7q0-3 3-1l3 2M6 8a6 6 0 1 1 12 0',
  bell: 'M5 16h14l-2-4V9a5 5 0 0 0-10 0v3zM10 20q2 2 4 0M12 4V2',
  offline: 'M3 3l18 18M3 9l2-1M9 6q7-2 12 3M6 13q2-2 4-2m1 6h2',
  clock: 'M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0M12 6v6l4 2',
  pack: 'M5 3h14v18H5zM5 6h14M9 13a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  capsule: 'M4 12 12 4a5.66 5.66 0 0 1 8 8l-8 8a5.66 5.66 0 0 1-8-8ZM8 8l8 8',
  tablet: 'M4 12a8 8 0 1 0 16 0 8 8 0 1 0-16 0M7 17 17 7',
  transfer: 'M3 8h17l-4-4M21 16H4l4 4',
  keyboard: 'M2 5h20v14H2zM6 9h.1M10 9h.1M14 9h.1M18 9h.1M8 14h8',
};
export function Icon({ name }: { name: keyof typeof paths }) {
  return (
    <svg
      className="mb-icon"
      aria-hidden="true"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.9"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={paths[name]} />
    </svg>
  );
}
export function Badge({ symbol }: { symbol: string }) {
  return (
    <svg className="mb-badge" width="60" height="60" viewBox="0 0 60 60" aria-hidden="true">
      {symbol === 'circle' ? (
        <circle cx="30" cy="30" r="24" fill="#006b60" />
      ) : symbol === 'triangle' ? (
        <path d="M30 4 58 54H2Z" fill="#ae491b" />
      ) : symbol === 'square' ? (
        <rect x="6" y="6" width="48" height="48" rx="3" fill="#4e4697" />
      ) : null}
    </svg>
  );
}
export function Pack({ symbol }: { symbol: string }) {
  return (
    <svg className="mb-pack" viewBox="0 0 110 124" role="img" aria-label={'Package ' + symbol}>
      <ellipse cx="55" cy="115" rx="44" ry="6" fill="#193934" opacity=".12" />
      <rect x="12" y="5" width="86" height="108" rx="10" fill="#fff" stroke="#174a41" strokeWidth="3" />
      <path d="M14 21h82v-6q0-8-8-8H22q-8 0-8 8Z" fill="#ffd06b" />
      <path d="M13 22h84M13 97h84" stroke="#174a41" strokeWidth="2" />
      <path d="M22 105h66" stroke="#9dbcb2" strokeWidth="4" strokeDasharray="2 4" />
      <g transform="translate(25 29)">
        <Badge symbol={symbol} />
      </g>
    </svg>
  );
}
// Crimped edges and the shape label identify a fictional pouch without showing
// any extra units that could be mistaken for the prescribed quantity.
export function MedicinePack({ symbol }: { symbol: string }) {
  return (
    <svg className="mb-pack pouch" viewBox="0 0 112 132" role="img" aria-label={'Package ' + symbol}>
      <ellipse cx="56" cy="124" rx="48" ry="6" fill="#031926" opacity=".14" />
      <path
        d="M10 9 18 4H99L105 9 101 29 104 113 99 124H16L8 119 12 31Z"
        fill="#9dbebb"
        stroke="#031926"
        strokeWidth="2.5"
        strokeLinejoin="round"
      />
      <path
        d="M10 9H99L96 31 99 117H9L13 31Z"
        fill="#fffcf5"
        stroke="#031926"
        strokeWidth="2.3"
        strokeLinejoin="round"
      />
      <path d="M11 10H98L96 24H13Z" fill="#ffcc66" />
      <path d="M14 25H96M10 104H98" stroke="#031926" strokeWidth="2" />
      <path
        d="M17 17H94M16 111H94"
        stroke="#031926"
        strokeOpacity=".38"
        strokeWidth="7"
        strokeDasharray="1.5 3.5"
      />
      <path fill="#f4e9cd" d="M14 26H24L20 36 18 96 26 103H11ZM86 26H95L98 103H86L92 94 90 34Z" />
      <path d="M97 32L103 17M99 114L103 110" fill="none" stroke="#031926" strokeWidth="1.7" />
      <g transform="translate(24 34)">
        <Badge symbol={symbol} />
      </g>
    </svg>
  );
}
export function DoseUnit({ form }: { form: Medicine['form'] }) {
  if (form === 'capsule') return (
    <svg className="mb-tablet mb-capsule" viewBox="0 0 48 48" aria-hidden="true">
      <g transform="rotate(-45 24 24)" stroke="#26284e" strokeWidth="2.6">
        <rect x="2" y="14" width="44" height="20" rx="10" fill="white" />
        <path d="M24 14H12a10 10 0 0 0 0 20h12Z" fill="#91d5c2" />
        <path d="M11 19h7" stroke="white" strokeLinecap="round" />
      </g>
    </svg>
  );
  if (form !== 'tablet') return null;
  return (
    <svg className="mb-tablet" viewBox="0 0 48 48" aria-hidden="true" stroke="#26284e" strokeWidth="2.6">
      <circle cx="24" cy="26" r="19" fill="#dba950" />
      <circle cx="24" cy="21" r="18.5" fill="#fff1c9" />
      <path d="M13 32 35 10" />
    </svg>
  );
}
export function Count({ count, form, tray = false }: { form: Medicine['form']; count: number; tray?: boolean }) {
  const [pass, replay] = useState(0);
  return (
    <button
      type="button"
      className={'mb-count' + (tray ? ' tray' : '')}
      aria-label={'Replay count of ' + count + ' objects'}
      onClick={() => replay((n) => n + 1)}
    >
      <span className="objects" key={pass}>
        {Array.from({ length: count }, (_, n) => (
          <span key={n} style={{ animationDelay: n * 480 + 'ms' }}>
            <DoseUnit form={form} />
          </span>
        ))}
      </span>
      <Icon name="refresh" />
    </button>
  );
}
export function Clock({ time }: { time: string }) {
  const [h, m] = time.split(':').map(Number),
    night = h < 6 || h >= 18;
  const x = h < 10 ? 16 : h < 15 ? 34 : 51;
  return (
    <span className="clock-wrap" role="img" aria-label={time}>
      <svg className="sky" viewBox="0 0 68 56" aria-hidden="true">
        <rect width="68" height="56" rx="16" fill={night ? '#292c56' : h < 15 ? '#f8d9af' : '#ffe0ae'} />
        {night ? (
          <path fill="#ffffe1" d="M33 6a14 14 0 1 0 15 19Q28 25 33 6M13 11h3v3h-3zM51 9h3v3h-3z" />
        ) : (
          <circle
            cx={x}
            cy={h >= 10 && h < 15 ? 16 : 26}
            r="11"
            fill="#ffbc2d"
            stroke="#975a04"
            strokeWidth="1.5"
          />
        )}
        <path fill={night ? '#8baabe' : '#e98d6a'} d="M0 38Q19 17 46 47L0 40Z" />
        <path
          fill={night ? '#666aa1' : '#b7513d'}
          d="M0 39Q14 48 45 34Q60 28 68 34V40Q68 56 52 56H16Q0 56 0 39"
        />
      </svg>
      <svg viewBox="0 0 64 64" aria-hidden="true">
        <circle cx="32" cy="32" r="30" fill="white" stroke="currentColor" strokeWidth="2.6" />
        {Array.from({ length: 60 }, (_, i) => (
          <path
            key={i}
            d={i % 5 ? 'M32 5v1' : 'M32 5v4'}
            stroke="currentColor"
            strokeWidth={i % 5 ? 1 : 2.6}
            transform={'rotate(' + i * 6 + ' 32 32)'}
          />
        ))}
        <path
          d="M32 32V17"
          stroke="currentColor"
          strokeLinecap="round"
          strokeWidth="5"
          transform={'rotate(' + (h * 30 + m / 2) + ' 32 32)'}
        />
        <path
          d="M32 32V10"
          stroke="#a44219"
          strokeWidth="2.6"
          strokeLinecap="round"
          transform={'rotate(' + m * 6 + ' 32 32)'}
        />
        <circle cx="32" cy="32" r="3" fill="currentColor" />
      </svg>
    </span>
  );
}
export function Food({ mode, form }: { mode: string; form: Medicine['form'] }) {
  if (!['before', 'with', 'after'].includes(mode)) return null;
  return (
    <div className="food-cue" role="img" aria-label={mode + ' food'}>
      <Icon name={mode === 'after' ? 'plate' : form} />
      <Icon name={mode === 'with' ? 'plus' : 'next'} />
      <Icon name={mode === 'after' ? form : 'plate'} />
    </div>
  );
}
export function TakeHome({ items }: { items: Medicine[] }) {
  return (
    <section className="take-home" aria-label="Approved visual prescription">
      {items.map((i) => (
        <article key={i.item_id}>
          <MedicinePack symbol={i.symbol} />
          <div className="objects">
            {Array.from({ length: i.quantity }, (_, n) => (
              <DoseUnit form={i.form} key={n} />
            ))}
          </div>
          <div className="clock-list">
            {i.times.map((t) => (
              <Clock key={t} time={t} />
            ))}
            <Food form={i.form} mode={i.food_instruction} />
          </div>
        </article>
      ))}
    </section>
  );
}

// The package and object count come only from the approved item. No scene depicts a dose.
export function GuideBackdrop() {
  return (
    <svg className="guide-scenery" aria-hidden="true" viewBox="0 0 460 180" preserveAspectRatio="none">
      <path fill="#f8debf" d="M0 44Q85 21 196 97T460 85V180H0Z" />
      <path fill="#e9a17b" d="M0 126Q61 81 207 131T460 90V180H0Z" />
      <path fill="#bd5844" d="M0 158Q139 184 275 144T460 137V180H0Z" />
      <g stroke="#35376f" strokeWidth="2" fill="none" strokeLinecap="round">
        <path d="M17 180Q20 129 7 105m12 52 16-27M436 180q3-38 19-66m-16 46-7-24" />
      </g>
      <path
        fill="#373967"
        d="M17 141Q-2 132 6 101q17 13 11 40m3 10q-3-24 20-30-3 24-20 30m423-9q-6-16 14-37 4 24-14 37m-4 16q-19-6-16-33 19 5 16 33"
      />
    </svg>
  );
}
