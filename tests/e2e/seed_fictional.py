import io,json,os,sys,wave
import qrcode
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from fastapi.testclient import TestClient
root=Path(sys.argv[1]).resolve(); root.mkdir()
os.environ["MEDIBRIDGE_DATA_DIR"]=str(root)
from app.main import create_app
sessions={r:{"role":r,"patient_id":"demo-patient","actor":"smoke-"+r} for r in ("reviewer","patient","caregiver")}
(root/"sessions.json").write_text(json.dumps(sessions))
with TestClient(create_app(root/"medibridge.db",sessions)) as c:
    def call(method,path,body=None):
        r=c.request(method,"/api/v1"+path,headers={"Authorization":"Bearer reviewer"},json=body)
        assert r.status_code==200,r.text
        return r.json()["data"]
    data=json.loads(Path("contracts/fixtures/complete-draft.json").read_text())
    today=datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    data["items"][0].update(start_date=today,end_date=today,times=["08:00"])
    d=call("POST","/drafts",data)
    p=call("POST",f"/drafts/{d['id']}/approve",{"expected_revision":1,"confirmed":True})
    scope={"version_id":p["version_id"],"item_id":"item-circle"}
    tag=call("POST","/packages/enroll",scope)["token"]
    signal=io.BytesIO()
    with wave.open(signal,"wb") as w:
        w.setparams((1,2,8000,0,"NONE",""))
        w.writeframes(b"\x00\x00"*4000)
    asset=c.post("/api/v1/assets",content=signal.getvalue(),headers={"Authorization":"Bearer reviewer","Content-Type":"audio/wav"})
    assert asset.status_code==200,asset.text
    for dim in ["package","quantity","time"]:
        call("POST","/variants",{**scope,"dimension":dim,"variant_id":"fixture-"+dim,"script":"Synthetic silence for software test only; no Tamil content.","audio_asset_id":asset.json()["data"]["asset_id"],"confirmed":True})
    for name,payload in [("qr-package",tag),("qr-unenrolled","X"*43),("qr-url","https://example.invalid/do-not-open")]:
        qrcode.make(payload).save(root/(name+".png"))
    (root/"smoke.json").write_text(json.dumps({"tag":tag}))
