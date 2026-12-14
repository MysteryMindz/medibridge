from datetime import datetime, timedelta, timezone
from app.api.teachback import recall_eligibility


def test_exact_boundary_and_no_success():
    start = datetime(2026,12,14,8,tzinfo=timezone.utc)
    assert recall_eligibility([],start)['reason']=='no_success'
    assert not recall_eligibility([start.isoformat()], start+timedelta(minutes=19,seconds=59))['eligible']
    result=recall_eligibility([start.isoformat()], start+timedelta(minutes=20))
    assert result['eligible'] and not result['challenge_available']


def test_invalid_naive_future_and_offset_timestamps():
    now=datetime(2026,12,14,8,tzinfo=timezone.utc)
    assert not recall_eligibility([None,'bad','2026-12-14T07:00:00',(now+timedelta(hours=1)).isoformat()],now)['eligible']
    assert recall_eligibility(['2026-12-14T13:00:00+05:30'],now)['eligible']


def test_status_requires_patient_current_version_and_matching_language(tmp_path):
    import json
    from pathlib import Path
    from fastapi.testclient import TestClient
    from app.main import create_app
    sessions={r:{'role':r,'patient_id':'demo-patient','actor':'test-'+r} for r in ('patient','reviewer','caregiver')}
    with TestClient(create_app(tmp_path/'recall.db',sessions)) as c:
        def post(path,body,role='patient'):
            return c.post('/api/v1'+path,json=body,headers={'Authorization':'Bearer '+role})
        draft=post('/drafts',json.loads(Path('contracts/fixtures/complete-draft.json').read_text()),'reviewer').json()['data']
        version=post('/drafts/'+draft['id']+'/approve',{'expected_revision':draft['revision'],'expected_current_version':None,'confirmed':True},'reviewer').json()['data']['version_id']
        scope={'version_id':version,'item_id':'item-circle','dimension':'quantity','language':'ta'}
        assert post('/teachback/recall-status',scope,'caregiver').status_code==403
        assert post('/teachback/recall-status',dict(scope,version_id='old')).status_code!=200
        assert post('/teachback/recall-status',scope).json()['data']['reason']=='no_success'
        task=post('/teachback/tasks',scope).json()['data']
        assert post('/teachback/attempts',{'task_id':task['task_id'],'quantity':1}).status_code==200
        status=post('/teachback/recall-status',scope).json()['data']
        assert status['reason']=='waiting' and status['challenge_available'] is False
        assert post('/teachback/recall-status',dict(scope,language='en')).json()['data']['reason']=='no_success'

        first_time=datetime.fromisoformat(status["eligible_at"])-timedelta(minutes=20)
        c.app.state.clock=lambda: first_time+timedelta(seconds=1199)
        assert not post('/teachback/recall-status',scope).json()['data']['challenge_available']
        c.app.state.clock=lambda: first_time+timedelta(seconds=1201)
        assert post('/teachback/recall-status',scope).json()['data']['challenge_available']
        second=post('/teachback/tasks',scope).json()['data']
        assert second['recall_delay_seconds']==1201 and second['task_id']!=task['task_id']
        assert second['attempt_number']==2
        assert post('/teachback/tasks',scope).json()['data']==second
        answer=post('/teachback/attempts',{'task_id':second['task_id'],'quantity':1}).json()['data']
        assert answer['recall_delay_seconds']==1201 and answer['correct']
        assert not post('/teachback/recall-status',scope).json()['data']['challenge_available']
