import copy
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import create_app

BASE = json.loads(Path('contracts/fixtures/complete-draft.json').read_text())
SESSIONS = {role:{'role':role,'patient_id':'demo-patient','actor':f'test-{role}'} for role in ('reviewer','patient','caregiver')}
SESSIONS['other']={'role':'patient','patient_id':'other-patient','actor':'test-other'}


@pytest.fixture
def client(tmp_path):
    app=create_app(tmp_path/'test.db',SESSIONS)
    with TestClient(app) as c:
        yield c


def call(c,method,path,role='reviewer',body=None,key=None):
    headers={'Authorization':f'Bearer {role}'}
    if key: headers['Idempotency-Key']=key
    return c.request(method,'/api/v1'+path,headers=headers,json=body)


def draft(c,data=None):
    r=call(c,'POST','/drafts',body=data or copy.deepcopy(BASE))
    assert r.status_code==200,r.text
    return r.json()['data']


def approve(c,d,previous=None):
    return call(c,'POST',f"/drafts/{d['id']}/approve",body={'expected_revision':d['revision'],'expected_current_version':previous,'confirmed':True})


def prepared(c):
    p=approve(c,draft(c)).json()['data']
    context={'version_id':p['version_id'],'item_id':'item-circle'}
    binding=call(c,'POST','/packages/enroll',body=context).json()['data']
    payload={**context,'occurrence_id':'2026-12-15T08:00'}
    proof=call(c,'POST','/packages/validate','patient',{**payload,'token':binding['token']}).json()['data']
    return p,binding,{**payload,'validation_id':proof['validation_id']}


@pytest.mark.parametrize('field,value',[('quantity',None),('medicine',' '),('times',['25:00']),('food_instruction',None),('evidence',''),('end_date','2026-12-01')])
def test_incomplete_blocks_publication(client,field,value):
    data=copy.deepcopy(BASE); data['items'][0][field]=value
    response=approve(client,draft(client,data))
    assert response.status_code==409
    assert response.json()['code']=='REVIEW_REQUIRED'
    assert call(client,'GET','/patient/plan','patient').status_code==409


def test_unsupported_and_unresolved(client):
    data=copy.deepcopy(BASE); data['items'][0]['form']='liquid'
    assert approve(client,draft(client,data)).json()['code']=='UNSUPPORTED_REGIMEN'
    data=copy.deepcopy(BASE); data['unresolved_flags']=['contradictory instructions']
    assert approve(client,draft(client,data)).status_code==409


def test_roles_and_patient_isolation(client):
    assert client.get('/api/v1/patient/plan').status_code==401
    assert call(client,'POST','/drafts','patient',BASE).status_code==403
    p,b,body=prepared(client)
    assert call(client,'GET','/patient/plan','other').status_code==409
    assert call(client,'POST','/reports','other',body,'key').status_code==409
    assert call(client,'GET','/caregiver/summary','patient').status_code==403


def test_correction_and_immutable_approval(client):
    data=copy.deepcopy(BASE); data['items'][0]['quantity']=None
    d=draft(client,data)
    revised=call(client,'PATCH',f"/drafts/{d['id']}",body={**BASE,'expected_revision':1}).json()['data']
    assert approve(client,d).json()['code']=='VERSION_CONFLICT'
    assert approve(client,revised).status_code==200
    assert call(client,'PATCH',f"/drafts/{d['id']}",body={**BASE,'expected_revision':2}).status_code==409


def test_idempotent_reports_and_scoped_summary(client):
    p,b,body=prepared(client)
    one=call(client,'POST','/reports','patient',body,'first').json()['data']
    same=call(client,'POST','/reports','patient',body,'first').json()['data']
    different_key=call(client,'POST','/reports','patient',body,'second').json()['data']
    assert one==same==different_key
    assert one['event_type']=='PATIENT_REPORTED'
    changed={**body,'occurrence_id':'2026-12-16T08:00'}
    assert call(client,'POST','/reports','patient',changed,'first').json()['code']=='IDEMPOTENCY_CONFLICT'
    assert len(call(client,'GET','/caregiver/summary','caregiver').json()['data']['reports'])==1


def test_concurrent_duplicate_reports(client):
    _,_,body=prepared(client)
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses=list(pool.map(lambda n:call(client,'POST','/reports','patient',body,str(n)),range(4)))
    assert all(r.status_code==200 for r in responses)
    assert len({r.json()['data']['id'] for r in responses})==1


def test_stale_scan_cannot_report(client):
    p,b,body=prepared(client)
    assert approve(client,draft(client),p['version_id']).status_code==200
    assert call(client,'POST','/reports','patient',body,'stale').json()['code']=='VERSION_CONFLICT'


def test_revoke_after_scan_blocks_report(client):
    p,b,body=prepared(client)
    assert call(client,'POST',f"/packages/{b['binding_id']}/revoke",body={'reason':'demo replacement'}).status_code==200
    assert call(client,'POST','/reports','patient',body,'revoked').json()['code']=='TAG_REVOKED'


def test_expired_proof_and_unknown_tag(client):
    p,b,body=prepared(client)
    client.app.state.clock=lambda:datetime.now(timezone.utc)+timedelta(minutes=3)
    assert call(client,'POST','/reports','patient',body,'expired').json()['code']=='VALIDATION_EXPIRED'
    payload={k:v for k,v in body.items() if k!='validation_id'}
    assert call(client,'POST','/packages/validate','patient',{**payload,'token':'unknown'}).json()['code']=='UNKNOWN_TAG'
    assert call(client,'POST','/packages/validate','patient',{**payload,'occurrence_id':'2027-01-01T08:00','token':b['token']}).json()['code']=='INVALID_OCCURRENCE'


def test_api_errors_do_not_echo_sensitive_input(client):
    r=call(client,'POST','/drafts',body={'secret':'do-not-echo'})
    assert r.status_code==422
    assert 'do-not-echo' not in r.text
    assert r.json()['request_id']


def test_database_persists_between_instances(tmp_path):
    path=tmp_path/'persistent.db'
    with TestClient(create_app(path,SESSIONS)) as first:
        p,_,_=prepared(first)
    with TestClient(create_app(path,SESSIONS)) as second:
        assert call(second,'GET','/patient/plan','patient').json()['data']['version_id']==p['version_id']


def test_approved_capsule_form_is_distinct_from_package_symbol(client):
    data = copy.deepcopy(BASE)
    data['items'][0].update(form='capsule',unit='capsule',symbol='square')
    assert approve(client,draft(client,data)).status_code == 200
    item = call(client,'GET','/patient/plan','patient').json()['data']['items'][0]
    assert (item['form'],item['symbol']) == ('capsule','square')
    assert 'medicine' not in item and 'evidence' not in item


def test_reminder_requires_current_unreported_plan_minute(client):
    plan, _, body = prepared(client)
    path = '/patient/reminder?version_id=' + plan['version_id']
    day, hour = body['occurrence_id'].split('T')
    from zoneinfo import ZoneInfo
    due = datetime.fromisoformat(day+'T'+hour).replace(tzinfo=ZoneInfo('Asia/Kolkata')).astimezone(timezone.utc)
    original = client.app.state.clock
    client.app.state.clock = lambda: due - timedelta(minutes=1)
    assert call(client,'GET',path,'patient').json()['data']['slot'] is None
    client.app.state.clock = lambda: due
    assert call(client,'GET',path,'patient').json()['data']['slot'] == body['occurrence_id']
    assert call(client,'GET',path,'caregiver').status_code == 403
    assert call(client,'GET',path+'stale','patient').status_code == 409
    client.app.state.clock = original
    assert call(client,'POST','/reports','patient',body,'reminder-test').is_success
    client.app.state.clock = lambda: due
    assert call(client,'GET',path,'patient').json()['data']['slot'] is None
