"""A-owned source review, plan changes, assets and evidence APIs."""
import asyncio
import hashlib
import io
import json
import secrets
import wave
import warnings
from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError
from ..core.models import Envelope, DraftInput, Item, Revoke
from ..core.review_models import SourceDraft, SourceExtraction, VariantInput, HelpInput, ResolveHelp
from ..core.ports import ExtractionResult
from ..providers.gemini import GeminiFailure
from .workflow import identity, require, scoped, current, item_in, result, event, now, pack, Failure

router = APIRouter(prefix="/api/v1")


async def bounded_body(request, limit=8*1024*1024):
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > limit:
            raise Failure("UPLOAD_TOO_LARGE", 413)
    return bytes(data)


@router.get("/session", response_model=Envelope)
def session(request: Request, who=Depends(identity)):
    return result(request, {"role":who["role"],"patient_id":who["patient_id"],"actor":who["actor"],**({"judge":True} if who.get("judge") else {})})


@router.post("/assets", response_model=Envelope)
async def upload_asset(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    kind = request.headers.get("content-type", "").split(";")[0]
    raw = await bounded_body(request)
    if kind in ("image/png","image/jpeg"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw)) as image:
                    if image.format not in ("PNG","JPEG") or image.width*image.height > 12_000_000:
                        raise ValueError("unsupported image")
                    image.verify()
                with Image.open(io.BytesIO(raw)) as image:
                    clean = Image.new("RGB", image.size)
                    clean.paste(image.convert("RGB"))
                    output=io.BytesIO()
                    clean.save(output, format="PNG")
                    raw=output.getvalue()
                    kind="image/png"
        except (ValueError,OSError,UnidentifiedImageError,Image.DecompressionBombError,Image.DecompressionBombWarning):
            raise Failure("INVALID_IMAGE",422)
    elif kind == "audio/wav":
        try:
            with wave.open(io.BytesIO(raw)) as audio:
                if audio.getnchannels() not in (1,2) or audio.getsampwidth() not in (1,2,3,4) or not 8000 <= audio.getframerate() <= 96000:
                    raise ValueError()
                if not 0 < audio.getnframes()/audio.getframerate() <= 180:
                    raise ValueError()
                if len(audio.readframes(audio.getnframes())) != audio.getnframes()*audio.getnchannels()*audio.getsampwidth():
                    raise ValueError()
        except (wave.Error, EOFError, ValueError):
            raise Failure("INVALID_AUDIO",422)
    else:
        raise Failure("UNSUPPORTED_MEDIA_TYPE",415)
    identifier=secrets.token_urlsafe(18)
    with request.app.state.database.transaction() as db:
        db.execute("INSERT INTO assets VALUES(?,?,?,?,?)",(identifier,who["patient_id"],kind,raw,hashlib.sha256(raw).hexdigest()))
        event(db,who,"ASSET_UPLOADED",identifier,now(request))
    return result(request,{"asset_id":identifier,"media_type":kind,"sha256":hashlib.sha256(raw).hexdigest()})


@router.get("/assets/{asset_id}")
def read_asset(asset_id: str, request: Request, who=Depends(identity)):
    with request.app.state.database.transaction() as db:
        row=scoped(db.execute("SELECT * FROM assets WHERE id=?",(asset_id,)).fetchone(),who)
        if who["role"] != "reviewer":
            require(who,"patient")
            plan=current(db,who)
            reviewed=db.execute("SELECT 1 FROM variants WHERE patient=? AND version=? AND audio=? AND approved=1",(who["patient_id"],plan["version_id"],asset_id)).fetchone()
            if not reviewed or row["mime"]!="audio/wav":
                raise Failure("FORBIDDEN",403)
        return Response(bytes(row["data"]),media_type=row["mime"],headers={"Cache-Control":"no-store"})


@router.post("/drafts/from-source", response_model=Envelope)
def draft_from_source(body: SourceDraft, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        row=scoped(db.execute("SELECT * FROM assets WHERE id=?",(body.source_id,)).fetchone(),who)
        if row["mime"]!="image/png": raise Failure("INVALID_IMAGE",422)
        identifier=secrets.token_urlsafe(18)
        data=DraftInput(patient_id=who["patient_id"],source_reference="asset:"+body.source_id,items=[Item(item_id="item-"+secrets.token_hex(4))],unresolved_flags=["SOURCE_REQUIRES_REVIEW"])
        db.execute("INSERT INTO drafts(id,patient,revision,data) VALUES(?,?,1,?)",(identifier,who["patient_id"],data.model_dump_json()))
        event(db,who,"DRAFT_CREATED",identifier,now(request))
        return result(request,{"id":identifier,"revision":1,"approved":False,**data.model_dump(mode="json")})


@router.post("/drafts/{draft_id}/extract", response_model=Envelope)
async def extract(draft_id: str, body: SourceExtraction, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        row=scoped(db.execute("SELECT * FROM drafts WHERE id=?",(draft_id,)).fetchone(),who)
        if row["approved"] or row["revision"]!=body.expected_revision: raise Failure("VERSION_CONFLICT")
        data=json.loads(row["data"])
        if not data["source_reference"].startswith("asset:"): raise Failure("SOURCE_REQUIRED",422)
        asset=scoped(db.execute("SELECT * FROM assets WHERE id=?",(data["source_reference"][6:],)).fetchone(),who)
        if asset["mime"]!="image/png": raise Failure("INVALID_IMAGE",422)
        image=bytes(asset["data"])
    adapter=request.app.state.extractor
    if adapter is None: raise Failure("PROVIDER_UNAVAILABLE",503)
    try:
        extracted=await asyncio.wait_for(adapter.extract(image,"image/png"),timeout=105)
        candidate=ExtractionResult.model_validate(extracted)
    except TimeoutError:
        raise Failure("EXTRACTION_TIMEOUT",503) from None
    except GeminiFailure as exc:
        reasons = {
            "quota": "The provider rate or quota limit was reached.",
            "service": "The provider returned a server error.",
            "configuration": "Check the configured model and provider access.",
            "request": "The provider rejected this request.",
            "network": "The provider connection failed.",
            "output": "The provider response could not be validated.",
        }
        raise Failure("PROVIDER_UNAVAILABLE", 503, [reasons[exc.category]]) from None
    except Exception:
        raise Failure("PROVIDER_UNAVAILABLE",503)
    with request.app.state.database.transaction() as db:
        row=scoped(db.execute("SELECT * FROM drafts WHERE id=?",(draft_id,)).fetchone(),who)
        if row["approved"] or row["revision"]!=body.expected_revision: raise Failure("VERSION_CONFLICT")
        data["items"]=[item.model_dump(mode="json") for item in candidate.items]
        data["unresolved_flags"]=candidate.unresolved_flags
        db.execute("UPDATE drafts SET data=?,revision=revision+1 WHERE id=?",(pack(data),draft_id))
        event(db,who,"EXTRACTION_DRAFTED",draft_id,now(request))
        return result(request,{"id":draft_id,"revision":row["revision"]+1,"approved":False,**data})


@router.get("/reviewer/drafts", response_model=Envelope)
def drafts(request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        rows=db.execute("SELECT * FROM drafts WHERE patient=? ORDER BY rowid DESC LIMIT 100",(who["patient_id"],))
        return result(request,{"drafts":[{"id":r["id"],"revision":r["revision"],"approved":bool(r["approved"]),**json.loads(r["data"])} for r in rows]})


@router.get("/reviewer/plan", response_model=Envelope)
def active_plan(request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        return result(request,current(db,who))


@router.post("/plans/{version_id}/revoke", response_model=Envelope)
def revoke_plan(version_id: str, body: Revoke, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        current(db,who,version_id)
        db.execute("DELETE FROM active WHERE patient=?",(who["patient_id"],))
        event(db,who,"PLAN_REVOKED",version_id,now(request))
        return result(request,{"revoked":True,"version_id":version_id})


@router.get("/packages", response_model=Envelope)
def bindings(request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        rows=db.execute("SELECT id,version,item,revoked FROM bindings WHERE patient=? ORDER BY rowid DESC",(who["patient_id"],))
        return result(request,{"bindings":[dict(row) for row in rows]})


@router.get("/reviewer/timeline", response_model=Envelope)
def timeline(request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        rows=db.execute("SELECT id,kind,ref,at,actor FROM events WHERE patient=? ORDER BY id DESC LIMIT 200",(who["patient_id"],))
        return result(request,{"events":[dict(row) for row in rows]})


@router.get("/plans/{version_id}/changes", response_model=Envelope)
def changes(version_id: str, request: Request, who=Depends(identity)):
    require(who,"reviewer","patient")
    with request.app.state.database.transaction() as db:
        plan=current(db,who,version_id)
        previous_id=plan.get("predecessor_id")
        previous=json.loads(db.execute("SELECT data FROM plans WHERE id=?",(previous_id,)).fetchone()["data"]) if previous_id else {"items":[]}
        before={i["item_id"]:i for i in previous["items"]}
        after={i["item_id"]:i for i in plan["items"]}
        differences=[]
        for item_id in sorted(before.keys()|after.keys()):
            old,new=before.get(item_id),after.get(item_id)
            dimensions=[]
            if old is None or new is None: dimensions=["package","quantity","time"]
            else:
                for dimension,fields in {"package":["medicine","form","symbol"],"quantity":["quantity","unit"],"time":["times","start_date","end_date","food_instruction"]}.items():
                    if any(old[f]!=new[f] for f in fields): dimensions.append(dimension)
            if dimensions:
                change={"item_id":item_id,"dimensions":dimensions,"kind":"added" if old is None else "removed" if new is None else "changed"}
                if who["role"]=="reviewer": change.update(before=old,after=new)
                differences.append(change)
        return result(request,{"version_id":version_id,"predecessor_id":previous_id,"changes":differences,"requires_reviewed_explanation":bool(differences)})


@router.post("/variants", response_model=Envelope)
def approve_variant(body: VariantInput, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    if not body.confirmed: raise Failure("REVIEW_REQUIRED")
    with request.app.state.database.transaction() as db:
        item_in(current(db,who,body.version_id),body.item_id)
        asset=scoped(db.execute("SELECT * FROM assets WHERE id=?",(body.audio_asset_id,)).fetchone(),who)
        if asset["mime"]!="audio/wav": raise Failure("INVALID_AUDIO",422)
        existing=db.execute("SELECT 1 FROM variants WHERE id=?",(body.variant_id,)).fetchone()
        if existing: raise Failure("VARIANT_EXISTS")
        db.execute("INSERT INTO variants VALUES(?,?,?,?,?,?,?,1,?)",(body.variant_id,who["patient_id"],body.version_id,body.item_id,body.dimension,body.language,body.audio_asset_id,body.model_dump_json()))
        event(db,who,"EXPLANATION_APPROVED",body.variant_id,now(request))
        return result(request,{"variant_id":body.variant_id,"approved":True})


@router.get("/variants/{variant_id}", response_model=Envelope)
def variant(variant_id: str, request: Request, who=Depends(identity)):
    require(who,"reviewer","patient")
    with request.app.state.database.transaction() as db:
        row=scoped(db.execute("SELECT v.* FROM variants v JOIN assets a ON a.id=v.audio AND a.patient=v.patient AND a.mime='audio/wav' WHERE v.id=?",(variant_id,)).fetchone(),who)
        current(db,who,row["version"])
        if not row["approved"]: raise Failure("REVIEW_REQUIRED")
        data=json.loads(row["data"])
        public={k:data[k] for k in ("variant_id","version_id","item_id","dimension","language","visual_asset_ids","audio_asset_id")}
        if who["role"]=="reviewer": public["script"]=data["script"]
        return result(request,public)


@router.post("/help", response_model=Envelope)
def help_request(body: HelpInput, request: Request, who=Depends(identity)):
    require(who,"patient")
    with request.app.state.database.transaction() as db:
        plan=current(db,who,body.version_id)
        if body.item_id: item_in(plan,body.item_id)
        identifier=secrets.token_urlsafe(18)
        db.execute("INSERT INTO help_requests VALUES(?,?,?,?,?,NULL)",(identifier,who["patient_id"],body.version_id,body.model_dump_json(),now(request).isoformat()))
        event(db,who,"HELP_REQUESTED",identifier,now(request))
        return result(request,{"help_id":identifier,"status":"recorded","external_notification_sent":False})


@router.get("/reviewer/help", response_model=Envelope)
def help_list(request: Request, who=Depends(identity)):
    require(who,"reviewer","caregiver")
    with request.app.state.database.transaction() as db:
        rows=db.execute("SELECT * FROM help_requests WHERE patient=? ORDER BY rowid DESC",(who["patient_id"],))
        return result(request,{"requests":[{"id":row["id"],"at":row["at"],"resolved":row["resolved"],**json.loads(row["data"])} for row in rows]})


@router.post("/help/{help_id}/resolve", response_model=Envelope)
def resolve_help(help_id: str, body: ResolveHelp, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    if not body.confirmed: raise Failure("REVIEW_REQUIRED")
    with request.app.state.database.transaction() as db:
        scoped(db.execute("SELECT * FROM help_requests WHERE id=?",(help_id,)).fetchone(),who)
        db.execute("UPDATE help_requests SET resolved=? WHERE id=?",(now(request).isoformat(),help_id))
        event(db,who,"HELP_RESOLVED",help_id,now(request))
        return result(request,{"resolved":True})


@router.get("/reviewer/plans/{version_id}/evidence", response_model=Envelope)
def instruction_evidence(version_id: str, request: Request, who=Depends(identity)):
    require(who,"reviewer")
    with request.app.state.database.transaction() as db:
        plan=current(db,who,version_id)
        items=[]
        for item in plan["items"]:
            variants=[json.loads(row["data"]) for row in db.execute(
                "SELECT data FROM variants WHERE patient=? AND version=? AND item=? AND approved=1",
                (who["patient_id"],version_id,item["item_id"]))]
            attempts=[json.loads(row["result"]) for row in db.execute(
                "SELECT result FROM attempts WHERE patient=? AND version=? AND item=? ORDER BY rowid",
                (who["patient_id"],version_id,item["item_id"]))]
            items.append({"item_id":item["item_id"],"evidence":item.get("evidence"),
                          "variants":variants,"attempts":attempts})
        return result(request,{"version_id":version_id,"source_reference":plan["source_reference"],
            "reviewer":plan["reviewer"],"approved_at":plan["approved_at"],
            "content_hash":plan["content_hash"],"items":items})
