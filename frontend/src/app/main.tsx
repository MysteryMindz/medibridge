import { createRoot } from 'react-dom/client';
import { Reviewer } from '../reviewer/Reviewer';
import { Patient } from '../patient/Patient';
import { Caregiver } from '../caregiver/Caregiver';

function App() {
  const path=location.pathname.replace(/\/+$/,'');
  if (path==='/patient') return <Patient/>;
  if (path==='/caregiver') return <Caregiver/>;
  return <Reviewer/>;
}
createRoot(document.getElementById('root')!).render(<App/>);
