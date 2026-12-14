from test_extensions import client, task, variant
from test_workflow import call, draft, approve


def test_instruction_evidence_scoped_and_versioned(client):
    plan=approve(client,draft(client)).json()['data']; version=plan['version_id']
    variant(client,version)
    t=task(client,version)
    call(client,'POST','/teachback/attempts','patient',{'task_id':t['task_id'],'quantity':1})
    path=f'/reviewer/plans/{version}/evidence'
    for role in ['patient','caregiver','other']:
        assert call(client,'GET',path,role).status_code==403
    evidence=call(client,'GET',path).json()['data']
    assert evidence['content_hash']==plan['content_hash']
    assert evidence['source_reference']==plan['source_reference']
    assert len(evidence['items'][0]['variants'])==1
    assert evidence['items'][0]['attempts'][0]['correct'] is True
    replacement=approve(client,draft(client),version).json()['data']
    assert call(client,'GET',path).status_code==409
    fresh=call(client,'GET',f"/reviewer/plans/{replacement['version_id']}/evidence").json()['data']
    assert fresh['items'][0]['attempts']==[]
    assert fresh['items'][0]['variants']==[]

def test_transfer_format_uses_same_authority_and_budget(client):
    plan=approve(client,draft(client)).json()['data']; version=plan['version_id']
    variant(client,version)
    first=task(client,version)
    assert first['interaction_mode']=='construct'
    call(client,'POST','/teachback/attempts','patient',{'task_id':first['task_id'],'quantity':1})
    second=task(client,version)
    assert second['interaction_mode']=='select_objects'
    assert task(client,version)['task_id']==second['task_id']
    wrong=call(client,'POST','/teachback/attempts','patient',{'task_id':second['task_id'],'quantity':2}).json()['data']
    assert wrong['correct'] is False
    assert wrong['action']=='help' and wrong['variant_id'] is None
    third=task(client,version)
    call(client,'POST','/teachback/attempts','patient',{'task_id':third['task_id'],'quantity':1})
    assert call(client,'POST','/teachback/tasks','patient',{'version_id':version,'item_id':'item-circle','dimension':'quantity'}).status_code==409
