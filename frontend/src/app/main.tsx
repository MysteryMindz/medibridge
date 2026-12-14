import { createRoot } from 'react-dom/client';
import { Reviewer } from '../reviewer/Reviewer';
import { Patient } from '../patient/Patient';
import { Caregiver } from '../caregiver/Caregiver';

import { Landing } from './Landing';
import './theme.css';

function App() {
  const path=location.pathname.replace(/\/+$/,'');
  if (!path) return <Landing/>;
  if (path==='/patient') return <Patient/>;
  if (path==='/caregiver') return <Caregiver/>;
  return <Reviewer/>;
}
createRoot(document.getElementById('root')!).render(<App/>);
