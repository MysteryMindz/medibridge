"""Experimental fictional-prop appearance only, not medicine identification."""
import io
import json
import secrets
import warnings
from PIL import Image
from fastapi import APIRouter, Depends, Request
from .workflow import identity, require, current, check_binding, scoped, now, result, Failure
from .review import bounded_body
from ..core.models import Envelope
router=APIRouter(prefix='/api/v1')

def fingerprint(raw):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as im:
                if im.format not in ('PNG','JPEG') or im.width*im.height>4_000_000 or max(im.size)>4096 or min(im.size)<32: raise ValueError()
                im.verify()
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                return list(im.convert('RGB').resize((16,16)).tobytes())
    except (ValueError,OSError,Image.DecompressionBombWarning,Image.DecompressionBombError):
        raise Failure('INVALID_IMAGE',422)

async def image(request):
    if request.headers.get('content-type','').split(';')[0] not in ('image/png','image/jpeg'): raise Failure('INVALID_IMAGE',422)
    return fingerprint(await bounded_body(request,2*1024*1024))

def binding_for(db,who,binding_id):
    b=scoped(db.execute('SELECT * FROM bindings WHERE id=?',(binding_id,)).fetchone(),who)
    current(db,who,b['version'])
    check_binding(db,who,b,b['version'],b['item'])
    return b

@router.post('/reviewer/package-appearance/{binding_id}',response_model=Envelope)
async def enroll(binding_id:str,request:Request,who=Depends(identity)):
    require(who,'reviewer')
    with request.app.state.database.transaction() as db: binding_for(db,who,binding_id)
    fp=await image(request)
    with request.app.state.database.transaction() as db:
        binding_for(db,who,binding_id)
        db.execute('INSERT OR REPLACE INTO appearance_references VALUES(?,?,?)',(binding_id,secrets.token_urlsafe(16),json.dumps(fp)))
    return result(request,{'enrolled':True,'scope':'fictional prop appearance only'})

@router.post('/patient/package-appearance/{validation_id}',response_model=Envelope)
async def compare(validation_id:str,request:Request,who=Depends(identity)):
    require(who,'patient')
    def permit(db):
        p=scoped(db.execute('SELECT * FROM validations WHERE id=?',(validation_id,)).fetchone(),who)
        if p['expires']<=now(request).timestamp(): raise Failure('VALIDATION_EXPIRED')
        binding_for(db,who,p['binding'])
        return p
    # Claim the newest request before decoding. A prior or superseded comparison
    # cannot authorize reporting while a newer comparison is pending or invalid.
    marker='pending:'+secrets.token_urlsafe(16)
    with request.app.state.database.transaction() as db:
        p=permit(db)
        ref=db.execute('SELECT revision FROM appearance_references WHERE binding=?',(p['binding'],)).fetchone()
        if not ref: raise Failure('REFERENCE_REQUIRED')
        expected_revision=ref['revision']
        db.execute('INSERT OR REPLACE INTO appearance_checks VALUES(?,?,0)',(validation_id,marker))
    fp=await image(request)
    with request.app.state.database.transaction() as db:
        p=permit(db)
        ref=db.execute('SELECT * FROM appearance_references WHERE binding=?',(p['binding'],)).fetchone()
        check=db.execute('SELECT revision FROM appearance_checks WHERE validation=?',(validation_id,)).fetchone()
        if not check or check['revision']!=marker: raise Failure('APPEARANCE_CHECK_SUPERSEDED')
        if not ref or ref['revision']!=expected_revision: raise Failure('VERSION_CONFLICT')
        distance=sum(abs(a-b) for a,b in zip(fp,json.loads(ref['fingerprint'])))/len(fp)
        consistent=distance<=12
        db.execute('INSERT OR REPLACE INTO appearance_checks VALUES(?,?,?)',(validation_id,ref['revision'],int(consistent)))
    return result(request,{'status':'consistent' if consistent else 'uncertain','scope':'Experimental appearance comparison only; not contents, authenticity or ingestion.'})

@router.get('/packages/appearance/{validation_id}',response_model=Envelope)
def reference_status(validation_id:str,request:Request,who=Depends(identity)):
    require(who,'patient')
    with request.app.state.database.transaction() as db:
        p=scoped(db.execute('SELECT * FROM validations WHERE id=?',(validation_id,)).fetchone(),who)
        if p['expires']<=now(request).timestamp(): raise Failure('VALIDATION_EXPIRED')
        binding_for(db,who,p['binding'])
        exists=db.execute('SELECT 1 FROM appearance_references WHERE binding=?',(p['binding'],)).fetchone()
        return result(request,{'reference_required':bool(exists)})
