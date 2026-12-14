import json
from fastapi.testclient import TestClient
from app.main import create_app

def test_scoped_observations(tmp_path):
    app=create_app(tmp_path/'db',sessions={'c':{'role':'caregiver','patient_id':'p','actor':'c'},'x':{'role':'patient','patient_id':'p','actor':'x'}})
    with app.state.database.transaction() as db:
        db.execute('INSERT INTO plans VALUES(?,?,?)',('v','p',json.dumps({'items':[{'item_id':'i'}]})))
        db.execute('INSERT INTO active VALUES(?,?)',('p','v'))
        for n,(patient,version,correct) in enumerate([('p','old',False),('p','v',False),('p','v',False),('p','v',True),('other','v',False)]):
            db.execute('INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?)',(str(n),patient,version,'i','quantity','{}',json.dumps({'correct':correct}),'2026-12-14'))
    client=TestClient(app)
    assert client.get('/api/v1/caregiver/intelligence').status_code==401
    assert client.get('/api/v1/caregiver/intelligence',headers={'Authorization':'Bearer x'}).status_code==403
    data=client.get('/api/v1/caregiver/intelligence',headers={'Authorization':'Bearer c'}).json()['data']
    cells=data['comprehension'];current=next(c for c in cells if c['current'] and c['dimension']=='quantity')
    assert current['attempts']==3 and current['recurring_difficulty'] and current['status']=='passed_latest'
    assert next(c for c in cells if c['current'] and c['dimension']=='time')['status']=='not_assessed'
    assert next(c for c in cells if not c['current'])['attempts']==1
