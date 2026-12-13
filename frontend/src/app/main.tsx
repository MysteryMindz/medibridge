import { createRoot } from 'react-dom/client';
import { useState } from 'react';

function App() {
  const [status, setStatus] = useState('Ready to check backend');
  return <main><h1>MediBridge · Reviewer workspace</h1><p>Fictional demonstration · providers use fixtures</p><button onClick={async () => {try {const r = await fetch('/api/v1/health'); if (!r.ok) throw new Error(); const body = await r.json(); setStatus(body.data.status);} catch {setStatus('Backend unavailable');}}}>Check connection</button><p role="status">{status}</p></main>;
}
createRoot(document.getElementById('root')!).render(<App/>);
