// Only supply a static reconnect screen on network failure. Never cache, queue,
// replay or synthesize API calls, session data, invitations, or reviewed plans.
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || req.mode !== 'navigate') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin ||
      !['/', '/patient', '/reviewer', '/caregiver'].includes(url.pathname)) return;
  event.respondWith(fetch(req, {cache: 'no-store'}).catch(() => offline(url.pathname)));
});

function offline(path) {
  const patient = path === '/patient';
  const message = patient ? '' : '<h1>Connection lost</h1><p>Reconnect to open MediBridge.</p>';
  return new Response(`<!doctype html><html lang="en"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>MediBridge</title>
    <style>
      body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7faf6;color:#093f3a;font:18px system-ui;text-align:center}
      main{padding:24px}svg{display:block;margin:auto}a{display:inline-flex;gap:12px;align-items:center;background:#07594f;color:white;padding:18px;margin-top:24px;text-decoration:none;border-radius:18px}
      a:focus-visible{outline:4px solid #b0740c;outline-offset:4px}
    </style></head><body>
    <main aria-label="Offline. Reconnect before opening your plan.">
      <svg viewBox="0 0 48 48" width="100" height="100" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" aria-hidden="true">
        <path d="M5 18Q24 1 43 18M11 24Q24 12 37 24M17 30Q24 24 31 30"/>
        <circle cx="24" cy="36" r="1"/><path d="M6 6L42 42" stroke="#f7faf6" stroke-width="8"/><path d="M6 6L42 42"/>
      </svg>
      ${message}
      <a href="${path}" aria-label="Reconnect">
        <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M20 10a8 8 0 1 0-1 7M20 3v7h-7"/>
        </svg>${patient ? '' : 'Try again'}
      </a>
    </main><script>history.replaceState(null,'',location.pathname)</script></body></html>`, {
    headers: {'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store',
      'Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'}
  });
}
