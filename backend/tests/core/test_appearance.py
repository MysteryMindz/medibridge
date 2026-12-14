import io
from PIL import Image
from test_workflow import client, prepared, call

def picture(color):
    b=io.BytesIO();Image.new('RGB',(64,64),color).save(b,format='PNG');return b.getvalue()

def upload(c,path,role,color='red',raw=None):
    return c.post('/api/v1'+path,headers={'Authorization':'Bearer '+role,'Content-Type':'image/png'},content=raw if raw is not None else picture(color))

def test_reference_gate_and_scope(client):
    _,binding,body=prepared(client)
    enroll='/reviewer/package-appearance/'+binding['binding_id']
    compare='/patient/package-appearance/'+body['validation_id']
    assert upload(client,enroll,'patient').status_code==403
    assert upload(client,compare,'other').status_code==404
    assert upload(client,enroll,'reviewer').status_code==200
    assert call(client,'POST','/reports','patient',body,'a').json()['code']=='APPEARANCE_UNCERTAIN'
    assert upload(client,compare,'patient','blue').json()['data']['status']=='uncertain'
    assert call(client,'POST','/reports','patient',body,'b').status_code==409
    assert upload(client,compare,'patient').json()['data']['status']=='consistent'
    assert upload(client,enroll,'reviewer').status_code==200
    assert call(client,'POST','/reports','patient',body,'c').status_code==409
    assert upload(client,compare,'patient').status_code==200
    assert upload(client,compare,'patient',raw=b'bad').status_code==422
    assert call(client,'POST','/reports','patient',body,'d').status_code==409
    assert upload(client,compare,'patient').status_code==200
    assert call(client,'POST','/reports','patient',body,'e').status_code==200
