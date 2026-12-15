"""Deterministic workflow. No provider can approve a plan or record a report."""
import hashlib
import json
import re
import secrets
from datetime import timedelta
from zoneinfo import ZoneInfo
from fastapi import APIRouter, Depends, Header, Request
from ..core.responses import Reply, DraftView, PlanView, PatientPlanView, BindingView, ValidationView, ReportView
from ..core.review_models import Language
from ..core.models import DraftInput, DraftPatch, Approval, Enrollment, Validation, ReportInput, Revoke, Envelope


class Failure(Exception):
    def __init__(self, code, status=409, details=None):
        self.code, self.status, self.details = code, status, details or []


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


# Explicitly limit the public reviewer to the seeded exercise and its handoffs.
# Match FastAPI route templates, so encoded paths cannot change the permission.
JUDGE_WRITES = {
    "/api/v1/drafts/{draft_id}/approve",
    "/api/v1/packages/enroll", "/api/v1/packages/{binding_id}/revoke",
    "/api/v1/reviewer/invites", "/api/v1/reviewer/caregiver-invites",
    "/api/v1/reviewer/revoke-devices", "/api/v1/reviewer/revoke-caregivers",
    "/api/v1/help/{help_id}/resolve", "/api/v1/reviewer/logout",
}


def identity(request: Request, authorization: str = Header(default='')):
    token = authorization.removeprefix('Bearer ')
    sessions = request.app.state.sessions
    if not authorization.startswith('Bearer ') or not token:
        raise Failure('AUTH_REQUIRED', 401)
    who = sessions.get(token)
    if who is None:
        who = request.app.state.handoffs.authenticate(request, token)
    if who.get("judge") and request.method != "GET":
        if request.method != "POST" or request.scope["route"].path not in JUDGE_WRITES:
            raise Failure("EXERCISE_ONLY", 403)
    request.state.identity = who
    return who


def require(who, *roles):
    if who['role'] not in roles:
        raise Failure('FORBIDDEN', 403)


def scoped(row, who):
    if not row or row['patient'] != who['patient_id']:
        raise Failure('NOT_FOUND', 404)
    return row


def now(request):
    return request.app.state.clock()


def event(db, who, kind, ref, at):
    db.execute('INSERT INTO events(patient,kind,ref,at,actor) VALUES(?,?,?,?,?)', (who['patient_id'], kind, ref, at.isoformat(), who['actor']))


def current(db, who, version=None):
    row = db.execute('SELECT version FROM active WHERE patient=?', (who['patient_id'],)).fetchone()
    if not row:
        raise Failure('REVIEW_REQUIRED')
    if who.get("device") and not db.execute(
        "SELECT 1 FROM paired_devices WHERE digest=? AND patient=?",
        (who["device"], who["patient_id"]),
    ).fetchone():
        raise Failure("AUTH_REQUIRED", 401)
    if who.get('granted_version', row['version']) != row['version']:
        raise Failure('AUTH_REQUIRED', 401)
    if version is not None and row['version'] != version:
        raise Failure('VERSION_CONFLICT')
    return json.loads(db.execute('SELECT data FROM plans WHERE id=?', (row['version'],)).fetchone()['data'])


def item_in(plan, item_id):
    for item in plan['items']:
        if item['item_id'] == item_id:
            return item
    raise Failure('WRONG_PACKAGE')


def occurrence(item, occurrence_id):
    # Occurrences returned by the server are exact approved date/time combinations.
    from datetime import date
    try:
        day, hour = occurrence_id.split('T')
        parsed = date.fromisoformat(day)
        if parsed.isoformat() != day or hour not in item['times']:
            raise ValueError()
        if not date.fromisoformat(item['start_date']) <= parsed <= date.fromisoformat(item['end_date']):
            raise ValueError()
    except (ValueError, TypeError):
        raise Failure('INVALID_OCCURRENCE', 422)


def validate_draft(data):
    missing = list(data['unresolved_flags'])
    ids = set()
    symbols = set()
    for item in data['items']:
        name = item['item_id']
        if name in ids:
            missing.append('duplicate_item_id')
        ids.add(name)
        if item["symbol"] in symbols: missing.append("duplicate_package_symbol")
        symbols.add(item["symbol"])
        for field in ('medicine','form','quantity','unit','times','start_date','end_date','food_instruction','evidence'):
            if not item[field] or (isinstance(item[field], str) and not item[field].strip()):
                missing.append(f'{name}.{field}')
        if item['form'] not in (None, 'tablet', 'capsule') or item['unit'] not in (None, 'tablet', 'capsule'):
            raise Failure('UNSUPPORTED_REGIMEN')
        if item['form'] and item['unit'] and item['form'] != item['unit']:
            missing.append(f'{name}.unit')
        if len(set(item['times'])) != len(item['times']) or any(not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', t) for t in item['times']):
            missing.append(f'{name}.times')
        if item['start_date'] and item['end_date']:
            from datetime import date
            days = (date.fromisoformat(item['end_date']) - date.fromisoformat(item['start_date'])).days
            if days < 0 or days > 30:
                missing.append(f'{name}.date_range')
    if missing:
        raise Failure('REVIEW_REQUIRED', details=missing)


router = APIRouter(prefix='/api/v1', responses={401: {'description':'Authentication required'},409:{'description':'Workflow conflict'}})


def result(request, data):
    return {'request_id': request.state.request_id, 'data': data}


@router.post('/drafts', response_model=Reply[DraftView])
def create_draft(body: DraftInput, request: Request, who=Depends(identity)):
    require(who, 'reviewer')
    if body.patient_id != who['patient_id']:
        raise Failure('FORBIDDEN', 403)
    identifier = secrets.token_urlsafe(18)
    with request.app.state.database.transaction() as db:
        if body.source_reference.startswith('asset:'):
            scoped(db.execute('SELECT * FROM assets WHERE id=?',(body.source_reference[6:],)).fetchone(),who)
        db.execute('INSERT INTO drafts(id,patient,revision,data) VALUES(?,?,1,?)', (identifier, body.patient_id, body.model_dump_json()))
        event(db, who, 'DRAFT_CREATED', identifier, now(request))
    return result(request, {'id': identifier, 'revision': 1, 'approved': False, **body.model_dump(mode='json')})


@router.get('/drafts/{draft_id}', response_model=Reply[DraftView])
def get_draft(draft_id: str, request: Request, who=Depends(identity)):
    require(who, 'reviewer')
    with request.app.state.database.transaction() as db:
        row = scoped(db.execute('SELECT * FROM drafts WHERE id=?', (draft_id,)).fetchone(), who)
        return result(request, {'id':draft_id,'revision':row['revision'],'approved':bool(row['approved']),**json.loads(row['data'])})


@router.patch('/drafts/{draft_id}', response_model=Reply[DraftView])
def patch_draft(draft_id: str, body: DraftPatch, request: Request, who=Depends(identity)):
    require(who, 'reviewer')
    with request.app.state.database.transaction() as db:
        row = scoped(db.execute('SELECT * FROM drafts WHERE id=?', (draft_id,)).fetchone(), who)
        if body.patient_id != who['patient_id']:
            raise Failure('FORBIDDEN',403)
        if row['approved'] or row['revision'] != body.expected_revision:
            raise Failure('VERSION_CONFLICT')
        data = body.model_dump(mode='json', exclude={'expected_revision'})
        if data['source_reference'].startswith('asset:'):
            scoped(db.execute('SELECT * FROM assets WHERE id=?',(data['source_reference'][6:],)).fetchone(),who)
        db.execute('UPDATE drafts SET revision=revision+1,data=? WHERE id=?', (pack(data),draft_id))
        event(db,who,'DRAFT_CORRECTED',draft_id,now(request))
        return result(request, {'id':draft_id,'revision':row['revision']+1,'approved':False,**data})


@router.post('/drafts/{draft_id}/approve', response_model=Reply[PlanView])
def approve(draft_id: str, body: Approval, request: Request, who=Depends(identity)):
    require(who,'reviewer')
    with request.app.state.database.transaction() as db:
        row = scoped(db.execute('SELECT * FROM drafts WHERE id=?',(draft_id,)).fetchone(),who)
        previous = db.execute('SELECT version FROM active WHERE patient=?',(who['patient_id'],)).fetchone()
        previous_id = previous['version'] if previous else None
        if row['approved'] or row['revision'] != body.expected_revision or previous_id != body.expected_current_version:
            raise Failure('VERSION_CONFLICT')
        if not body.confirmed:
            raise Failure('REVIEW_REQUIRED')
        data = json.loads(row['data'])
        validate_draft(data)
        version = secrets.token_urlsafe(18)
        plan = {**data, 'version_id':version,'predecessor_id':previous_id,'reviewer':who['actor'],'approved_at':now(request).isoformat(),'timezone':'Asia/Kolkata','content_hash':hashlib.sha256(pack(data).encode()).hexdigest()}
        db.execute('INSERT INTO plans VALUES(?,?,?)',(version,who['patient_id'],pack(plan)))
        db.execute('INSERT INTO active VALUES(?,?) ON CONFLICT(patient) DO UPDATE SET version=excluded.version',(who['patient_id'],version))
        db.execute('UPDATE drafts SET approved=1 WHERE id=?',(draft_id,))
        event(db,who,'PLAN_APPROVED',version,now(request))
        return result(request,plan)


@router.get('/patient/reminder', response_model=Envelope)
def reminder(request: Request, version_id: str, who=Depends(identity)):
    """Return a generic review cue only during an unreported scheduled minute."""
    require(who, 'patient')
    with request.app.state.database.transaction() as db:
        plan = current(db, who, version_id)
        local = now(request).astimezone(ZoneInfo(plan['timezone']))
        day, hour = local.date().isoformat(), local.strftime('%H:%M')
        slot = f'{day}T{hour}'
        for item in plan['items']:
            if not (item['start_date'] <= day <= item['end_date'] and hour in item['times']):
                continue
            if not db.execute(
                'SELECT 1 FROM reports WHERE patient=? AND version=? AND item=? AND occurrence=?',
                (who['patient_id'], version_id, item['item_id'], slot),
            ).fetchone():
                return result(request, {'slot': slot})
        return result(request, {'slot': None})


@router.get('/patient/plan', response_model=Reply[PatientPlanView])
def patient_plan(request: Request, language: Language = "ta", who=Depends(identity)):
    require(who,'patient')
    with request.app.state.database.transaction() as db:
        plan = current(db,who)
        items = []
        for item in plan['items']:
            from datetime import date
            first, last = date.fromisoformat(item['start_date']),date.fromisoformat(item['end_date'])
            occurrences = [f'{(first+timedelta(days=d)).isoformat()}T{hour}' for d in range((last-first).days+1) for hour in item['times']]
            variants=list(db.execute("SELECT v.id,v.dimension,v.audio FROM variants v JOIN assets a ON a.id=v.audio AND a.patient=v.patient AND a.mime='audio/wav' WHERE v.patient=? AND v.version=? AND v.item=? AND v.language=? AND v.approved=1 ORDER BY v.id",(who['patient_id'],plan['version_id'],item['item_id'],language)))
            # Retry-specific clips are served only after a server-evaluated wrong answer.
            variants=[v for v in variants if not v['id'].endswith('-02-retry')]
            dimensions={v['dimension'] for v in variants}
            audio_status='available' if dimensions=={'package','quantity','time'} else 'partial' if variants else 'unavailable'
            items.append({'form':item['form'],'item_id':item['item_id'],'symbol':item['symbol'],'quantity':item['quantity'],'times':item['times'],'food_instruction':item['food_instruction'],'occurrences':occurrences,'audio_status':audio_status,'audio_asset_ids':[v['audio'] for v in variants],'explanation_variants':[{'variant_id':v['id'],'dimension':v['dimension'],'audio_asset_id':v['audio']} for v in variants]})
        return result(request,{'version_id':plan['version_id'],'timezone':plan['timezone'],'items':items})


@router.post('/packages/enroll', response_model=Reply[BindingView])
def enroll(body: Enrollment, request: Request, who=Depends(identity)):
    require(who,'reviewer')
    with request.app.state.database.transaction() as db:
        item_in(current(db,who,body.version_id),body.item_id)
        identifier, token = secrets.token_urlsafe(18),secrets.token_urlsafe(32)
        db.execute('INSERT INTO bindings(id,token_hash,patient,version,item) VALUES(?,?,?,?,?)',(identifier,hashlib.sha256(token.encode()).hexdigest(),who['patient_id'],body.version_id,body.item_id))
        event(db,who,'PACKAGE_ENROLLED',identifier,now(request))
        import qrcode
        from qrcode.image.svg import SvgPathFillImage
        svg=qrcode.make(token,image_factory=SvgPathFillImage).to_string(encoding='unicode')
        return result(request,{'binding_id':identifier,'token':token,'qr_svg':svg,**body.model_dump()})


@router.post('/packages/{binding_id}/revoke', response_model=Envelope)
def revoke(binding_id: str, body: Revoke, request: Request, who=Depends(identity)):
    require(who,'reviewer')
    with request.app.state.database.transaction() as db:
        scoped(db.execute('SELECT * FROM bindings WHERE id=?',(binding_id,)).fetchone(),who)
        db.execute('UPDATE bindings SET revoked=1 WHERE id=?',(binding_id,))
        event(db,who,'PACKAGE_REVOKED',binding_id,now(request))
        return result(request,{'revoked':True})


def check_binding(db,who,binding,version,item):
    if not binding or binding['patient'] != who['patient_id']:
        raise Failure('UNKNOWN_TAG')
    if binding['revoked']:
        raise Failure('TAG_REVOKED')
    if binding['version'] != version:
        raise Failure('VERSION_CONFLICT')
    if binding['item'] != item:
        raise Failure('WRONG_PACKAGE')


@router.post('/packages/validate', response_model=Reply[ValidationView])
def validate(body: Validation, request: Request, who=Depends(identity)):
    require(who,'patient')
    with request.app.state.database.transaction() as db:
        item = item_in(current(db,who,body.version_id),body.item_id)
        occurrence(item,body.occurrence_id)
        binding = db.execute('SELECT * FROM bindings WHERE token_hash=?',(hashlib.sha256(body.token.encode()).hexdigest(),)).fetchone()
        check_binding(db,who,binding,body.version_id,body.item_id)
        identifier = secrets.token_urlsafe(24)
        expires = now(request).timestamp()+120
        db.execute('INSERT INTO validations VALUES(?,?,?,?,?,?,?)',(identifier,binding['id'],who['patient_id'],body.version_id,body.item_id,body.occurrence_id,expires))
        return result(request,{'validation_id':identifier,'expires_at':expires})


@router.post('/reports', response_model=Reply[ReportView])
def report(body: ReportInput, request: Request, idempotency_key: str = Header(min_length=1,max_length=128), who=Depends(identity)):
    require(who,'patient')
    payload = pack(body.model_dump())
    with request.app.state.database.transaction() as db:
        old = db.execute('SELECT * FROM idempotency WHERE patient=? AND key=?',(who['patient_id'],idempotency_key)).fetchone()
        if old:
            if old['payload'] != payload:
                raise Failure('IDEMPOTENCY_CONFLICT')
            saved = db.execute('SELECT data FROM reports WHERE id=?',(old['report'],)).fetchone()
            return result(request,json.loads(saved['data']))
        item = item_in(current(db,who,body.version_id),body.item_id)
        occurrence(item,body.occurrence_id)
        proof = db.execute('SELECT * FROM validations WHERE id=?',(body.validation_id,)).fetchone()
        if not proof or proof['patient'] != who['patient_id'] or proof['expires'] <= now(request).timestamp():
            raise Failure('VALIDATION_EXPIRED')
        if (proof['version'],proof['item'],proof['occurrence']) != (body.version_id,body.item_id,body.occurrence_id):
            raise Failure('WRONG_PACKAGE')
        binding = db.execute('SELECT * FROM bindings WHERE id=?',(proof['binding'],)).fetchone()
        check_binding(db,who,binding,body.version_id,body.item_id)
        reference = db.execute('SELECT revision FROM appearance_references WHERE binding=?',(binding['id'],)).fetchone()
        if reference:
            visual = db.execute('SELECT * FROM appearance_checks WHERE validation=?',(proof['id'],)).fetchone()
            if not visual or not visual['consistent'] or visual['revision'] != reference['revision']:
                raise Failure('APPEARANCE_UNCERTAIN')
        saved = db.execute('SELECT * FROM reports WHERE patient=? AND version=? AND item=? AND occurrence=?',(who['patient_id'],body.version_id,body.item_id,body.occurrence_id)).fetchone()
        if saved:
            data=json.loads(saved['data'])
        else:
            data={'id':secrets.token_urlsafe(18),'event_type':'PATIENT_REPORTED','version_id':body.version_id,'item_id':body.item_id,'occurrence_id':body.occurrence_id,'reported_at':now(request).isoformat()}
            db.execute('INSERT INTO reports VALUES(?,?,?,?,?,?)',(data['id'],who['patient_id'],body.version_id,body.item_id,body.occurrence_id,pack(data)))
            event(db,who,'PATIENT_REPORTED',data['id'],now(request))
        db.execute('INSERT INTO idempotency VALUES(?,?,?,?)',(who['patient_id'],idempotency_key,payload,data['id']))
        return result(request,data)


@router.get('/caregiver/summary', response_model=Envelope)
def summary(request: Request, who=Depends(identity)):
    require(who,'caregiver')
    with request.app.state.database.transaction() as db:
        reports=[json.loads(row['data']) for row in db.execute('SELECT data FROM reports WHERE patient=?',(who['patient_id'],))]
        active=db.execute('SELECT version FROM active WHERE patient=?',(who['patient_id'],)).fetchone()
        version=active['version'] if active else None
        attempts=[json.loads(r['result']) for r in db.execute('SELECT result FROM attempts WHERE patient=? AND version=? ORDER BY rowid',(who['patient_id'],version))]
        latest={}
        for a in attempts: latest[(a['item_id'],a['dimension'])]=a
        unresolved=[{'item_id':key[0],'dimension':key[1]} for key,a in latest.items() if not a['correct']]
        return result(request,{'reports':reports,'comprehension_status':'observations_available' if attempts else 'not_assessed','unresolved_dimensions':unresolved if attempts else None,'attempts':attempts,'active_version_id':version})
