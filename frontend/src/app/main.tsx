import { createRoot } from 'react-dom/client';
import { Reviewer } from '../reviewer/Reviewer';

function App() {
  if (location.pathname.startsWith('/patient') || location.pathname.startsWith('/caregiver')) return <main aria-label="Patient experience integration pending"/>;
  return <Reviewer/>;
}
createRoot(document.getElementById('root')!).render(<App/>);
