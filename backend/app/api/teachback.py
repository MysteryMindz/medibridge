"""Server authority for tasks/attempts; C plugs in communication selection."""
import asyncio
from ..providers.local_selector import observe
import json
import secrets
from fastapi import APIRouter, Depends, Request
from ..core.models import Envelope
from ..core.responses import Reply, TaskView, AttemptView
from ..core.review_models import TaskInput, AttemptInput
from ..core.ports import SelectionContext, SelectionDecision
from .workflow import identity, require, current, item_in, scoped, result, event, now, pack, Failure

router=APIRouter(prefix="/api/v1")


def history(db, patient, version, item, dimension):
    rows=db.execute("SELECT result FROM attempts WHERE patient=? AND version=? AND item=? AND dimension=? ORDER BY rowid",(patient,version,item,dimension))
    return [json.loads(row["result"]) for row in rows]


@router.post("/teachback/tasks",response_model=Reply[TaskView])
def task(body: TaskInput, request: Request, who=Depends(identity)):
    require(who,"patient")
    with request.app.state.database.transaction() as db:
        plan=current(db,who,body.version_id)
        item=item_in(plan,body.item_id)
        prior=history(db,who["patient_id"],body.version_id,body.item_id,body.dimension)
        if len(prior)>=3: raise Failure("HELP_REQUIRED")
        pending=db.execute("SELECT * FROM tasks WHERE patient=? AND version=? AND item=? AND dimension=? AND json_extract(public,'$.language')=? AND id NOT IN (SELECT task FROM attempts)",(who["patient_id"],body.version_id,body.item_id,body.dimension,body.language)).fetchone()
        if pending: return result(request,json.loads(pending["public"]))
        identifier=secrets.token_urlsafe(18)
        public={"task_id":identifier,**body.model_dump(),"layout_seed":secrets.randbelow(100000),"options":[],"attempt_number":len(prior)+1}
        delay = recall_delay(db, who["patient_id"], body, now(request))
        if delay is not None:
            public["recall_delay_seconds"] = delay
        if body.dimension=="quantity":
            expected={"quantity":item["quantity"]}
            # A second format only after observed success, within the same attempt budget.
            if any(a.get("correct") is True for a in prior):
                public["interaction_mode"]="select_objects"
        else:
            options=[]
            if body.dimension=="package":
                # Illustrative distractors, never medication recommendations.
                correct=secrets.token_urlsafe(8)
                symbols=list(dict.fromkeys([item["symbol"],"circle","triangle","square"]))
                for symbol in symbols:
                    options.append({"choice_id":correct if symbol==item["symbol"] else secrets.token_urlsafe(8),"symbol":symbol})
            else:
                correct_times=[]
                slots=list(dict.fromkeys([*item["times"],"08:00","13:00","20:00"]))
                for slot in slots:
                    choice=secrets.token_urlsafe(8)
                    options.append({"choice_id":choice,"time":slot})
                    if slot in item["times"]: correct_times.append(choice)
            secrets.SystemRandom().shuffle(options)
            public["options"]=options
            expected={"choice_id":correct} if body.dimension=="package" else {"choice_ids":correct_times}
        db.execute("INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?)",(identifier,who["patient_id"],body.version_id,body.item_id,body.dimension,pack(public),pack(expected),now(request).isoformat()))
        return result(request,public)


@router.post("/teachback/attempts",response_model=Reply[AttemptView])
async def attempt(body: AttemptInput, request: Request, who=Depends(identity)):
    require(who,"patient")
    submitted=pack(body.model_dump())
    with request.app.state.database.transaction() as db:
        task=scoped(db.execute("SELECT * FROM tasks WHERE id=?",(body.task_id,)).fetchone(),who)
        current(db,who,task["version"])
        old=db.execute("SELECT * FROM attempts WHERE task=?",(body.task_id,)).fetchone()
        if old:
            if old["submitted"]!=submitted: raise Failure("ATTEMPT_CONFLICT")
            return result(request,json.loads(old["result"]))
        prior=history(db,who["patient_id"],task["version"],task["item"],task["dimension"])
        if len(prior)>=3: raise Failure("HELP_REQUIRED")
        public=json.loads(task["public"])
        expected=json.loads(task["expected"])
        if task["dimension"]=="quantity":
            if body.quantity is None or body.choice_id is not None or body.choice_ids is not None: raise Failure("INVALID_REQUEST",422)
            correct=body.quantity==expected["quantity"]
        elif task["dimension"]=="package":
            if body.quantity is not None or body.choice_ids is not None or body.choice_id not in {o["choice_id"] for o in public["options"]}: raise Failure("INVALID_REQUEST",422)
            correct=body.choice_id==expected["choice_id"]
        else:
            choices=body.choice_ids
            if choices is None or body.quantity is not None or body.choice_id is not None or len(set(choices))!=len(choices) or not set(choices)<={o["choice_id"] for o in public["options"]}: raise Failure("INVALID_REQUEST",422)
            correct=set(choices)==set(expected["choice_ids"])
        seen={p.get("variant_id") for p in prior}
        variants=db.execute("SELECT v.id,v.audio,a.hash FROM variants v JOIN assets a ON a.id=v.audio AND a.patient=v.patient AND a.mime='audio/wav' WHERE v.patient=? AND v.version=? AND v.item=? AND v.dimension=? AND v.language=? AND v.approved=1 ORDER BY v.id",(who["patient_id"],task["version"],task["item"],task["dimension"],public["language"]))
        variants=list(variants)
        hashes={row["id"]:row["hash"] for row in variants}
        clips={row["id"]:row["audio"] for row in variants if row["id"] not in seen}
        allowed=list(clips)
        # Prefer a reviewed explanation the initial plan did not offer.
        allowed.sort(key=lambda variant_id: not variant_id.endswith("-02-retry"))
    decision=None
    mode="rules"
    provider_fallback=False
    if not correct and len(prior)<2 and allowed and public.get("interaction_mode","construct")=="construct":
        decision=allowed[0]  # Minimal validated fallback, not a learned policy.
        selector=request.app.state.selector
        if selector is not None:
            try:
                context=SelectionContext(version_id=task["version"],item_id=task["item"],dimension=task["dimension"],language=public.get("language","ta"),attempts=prior+[{"correct":False}],allowed_variant_ids=allowed,
                                         error=observe(body,public,expected),clip_hashes=hashes)
                selected=SelectionDecision.model_validate(await asyncio.wait_for(selector.select(context),timeout=2))
                if selected.variant_id is not None and selected.variant_id not in clips: raise ValueError("disallowed variant")
                decision,mode=selected.variant_id,selected.mode
            except Exception:
                provider_fallback=True
    data={"task_id":body.task_id,"version_id":task["version"],"item_id":task["item"],"dimension":task["dimension"],"correct":correct,"attempt_number":len(prior)+1,"action":"passed" if correct else "explain" if decision else "help","variant_id":decision,"policy_mode":mode,"provider_fallback":provider_fallback,"observed_at":now(request).isoformat(),"interaction_mode":public.get("interaction_mode","construct")}
    if "recall_delay_seconds" in public:
        data["recall_delay_seconds"] = public["recall_delay_seconds"]
    with request.app.state.database.transaction() as db:
        current(db,who,task["version"])
        old=db.execute("SELECT * FROM attempts WHERE task=?",(body.task_id,)).fetchone()
        if old:
            if old["submitted"]!=submitted: raise Failure("ATTEMPT_CONFLICT")
            return result(request,json.loads(old["result"]))
        # Language switching can create independent unanswered tasks, but cannot
        # reset or bypass the single attempt budget for this version/dimension.
        live_prior=history(db,who["patient_id"],task["version"],task["item"],task["dimension"])
        if len(live_prior)!=len(prior):
            raise Failure("HELP_REQUIRED" if len(live_prior)>=3 else "ATTEMPT_CONFLICT")
        # The selector ran outside this transaction. A damaged restore must not
        # offer a now-missing clip as a usable retry.
        if decision and not db.execute("""SELECT 1 FROM variants v JOIN assets a
            ON a.id=v.audio AND a.patient=v.patient AND a.mime='audio/wav'
            WHERE v.id=? AND v.patient=? AND v.version=? AND v.approved=1
            AND v.item=? AND v.dimension=? AND v.language=? AND v.audio=? AND a.hash=?""",
            (decision,who["patient_id"],task["version"],task["item"],task["dimension"],public["language"],clips[decision],hashes[decision])).fetchone():
            data.update(action="help",variant_id=None,policy_mode="rules",provider_fallback=True)
        db.execute("INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?)",(body.task_id,who["patient_id"],task["version"],task["item"],task["dimension"],submitted,pack(data),now(request).isoformat()))
        event(db,who,"TEACHBACK_PASSED" if correct else "TEACHBACK_ERROR",body.task_id,now(request))
        if data["action"]=="help":
            identifier=secrets.token_urlsafe(18)
            help_data={"version_id":task["version"],"item_id":task["item"],"reason":"comprehension"}
            db.execute("INSERT INTO help_requests VALUES(?,?,?,?,?,NULL)",(identifier,who["patient_id"],task["version"],pack(help_data),now(request).isoformat()))
            event(db,who,"HELP_REQUESTED",identifier,now(request))
        return result(request,data)


def recall_delay(db, patient, body, checked_at):
    """Measure from latest same-language success to fresh task issuance."""
    from datetime import datetime
    row = db.execute("""SELECT a.result FROM attempts a JOIN tasks t ON t.id=a.task
        WHERE a.patient=? AND a.version=? AND a.item=? AND a.dimension=?
        AND json_extract(t.public,'$.language')=? ORDER BY a.rowid DESC LIMIT 1""",
        (patient, body.version_id, body.item_id, body.dimension, body.language)).fetchone()
    if not row:
        return None
    last = json.loads(row["result"])
    if not last.get("correct") or last.get("recall_delay_seconds") is not None:
        return None
    stamp = last.get("observed_at")
    if recall_eligibility([stamp], checked_at)["eligible"]:
        return int((checked_at - datetime.fromisoformat(stamp)).total_seconds())
    return None


def recall_eligibility(success_times, checked_at):
    """Read-only readiness; does not grant a task or reset practice budgets."""
    from datetime import datetime, timedelta
    valid = []
    for value in success_times:
        try:
            timestamp = datetime.fromisoformat(value)
            if timestamp.tzinfo is not None and timestamp <= checked_at:
                valid.append(timestamp)
        except (ValueError, TypeError):
            continue
    eligible_at = min(valid) + timedelta(minutes=20) if valid else None
    eligible = eligible_at is not None and checked_at >= eligible_at
    return {"eligible": eligible, "reason": "eligible" if eligible else "waiting" if eligible_at else "no_success",
            "eligible_at": eligible_at.isoformat() if eligible_at else None,
            "delay_minutes": 20, "challenge_available": False}


@router.post("/teachback/recall-status")
def recall_status(body: TaskInput, request: Request, who=Depends(identity)):
    require(who, "patient")
    with request.app.state.database.transaction() as db:
        plan = current(db, who, body.version_id)
        item_in(plan, body.item_id)
        rows = db.execute("""SELECT a.result FROM attempts a JOIN tasks t ON t.id=a.task
            AND t.patient=a.patient AND t.version=a.version AND t.item=a.item AND t.dimension=a.dimension
            WHERE a.patient=? AND a.version=? AND a.item=? AND a.dimension=?
            AND json_extract(t.public,'$.language')=?""",
            (who["patient_id"], body.version_id, body.item_id, body.dimension, body.language))
        records = [json.loads(row["result"]) for row in rows]
        times = [r.get("observed_at") for r in records if r.get("correct") is True]
        checked = now(request)
        status = recall_eligibility(times, checked)
        delay = recall_delay(db, who["patient_id"], body, checked)
        pending = db.execute("""SELECT public FROM tasks WHERE patient=? AND version=? AND item=?
            AND dimension=? AND json_extract(public,'$.language')=?
            AND id NOT IN (SELECT task FROM attempts)""",
            (who["patient_id"], body.version_id, body.item_id, body.dimension, body.language)).fetchone()
        if pending:
            delay = json.loads(pending["public"]).get("recall_delay_seconds")
        attempts = history(db, who["patient_id"], body.version_id, body.item_id, body.dimension)
        status["challenge_available"] = delay is not None and len(attempts)<3
        return result(request, status)
