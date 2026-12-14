"""Read-only observed comprehension evidence; never an adherence inference."""
import json
from fastapi import APIRouter, Depends, Request
from .workflow import identity, require, result
from ..core.models import Envelope
router = APIRouter(prefix='/api/v1')

@router.get('/caregiver/intelligence', response_model=Envelope)
def intelligence(request: Request, who=Depends(identity)):
    require(who, 'caregiver')
    patient = who['patient_id']
    with request.app.state.database.transaction() as db:
        active = db.execute('SELECT version FROM active WHERE patient=?', (patient,)).fetchone()
        version = active['version'] if active else None
        rows = db.execute('SELECT version,item,dimension,result,at FROM attempts WHERE patient=? ORDER BY rowid', (patient,)).fetchall()
        groups = {}
        if version:
            plan = db.execute('SELECT data FROM plans WHERE patient=? AND id=?', (patient, version)).fetchone()
            for item in json.loads(plan['data'])['items'] if plan else []:
                for dimension in ('package', 'quantity', 'time'):
                    groups[(version,item['item_id'],dimension)] = []
        for row in rows:
            groups.setdefault((row['version'],row['item'],row['dimension']), []).append(row)
        cells = []
        for (v,item,dimension), attempts in groups.items():
            outcomes = [json.loads(a['result'])['correct'] for a in attempts]
            errors = outcomes.count(False)
            cells.append(dict(version_id=v,item_id=item,dimension=dimension,current=v==version,attempts=len(outcomes),incorrect_attempts=errors,status='not_assessed' if not outcomes else 'passed_latest' if outcomes[-1] else 'unresolved',recurring_difficulty=errors>=2,last_observed_at=attempts[-1]['at'] if attempts else None))
        timeline = [dict(kind=r['kind'],at=r['at']) for r in db.execute('SELECT kind,at FROM events WHERE patient=? ORDER BY id DESC LIMIT 100',(patient,))]
        return result(request,dict(active_version_id=version,comprehension=cells,timeline=timeline,timeline_limit=100,interpretation='Recorded checks only. Repeated errors mean two or more incorrect attempts within the same version, item and dimension; not a diagnosis. Historical results do not establish current understanding. Reports are self-reports, not verified ingestion.'))
