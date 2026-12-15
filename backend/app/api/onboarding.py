"""One-time handoff for the single-process fictional demo.

Short grants live in memory. Personal device digests live in SQLite. All grant access occurs under the same
SQLite BEGIN IMMEDIATE lock as plan changes. Restarts invalidate short grants.
"""
from datetime import datetime, timedelta
from hashlib import sha256
from secrets import compare_digest, token_urlsafe
from threading import Lock
from ..core.pharmacists import verifier
from typing import NamedTuple
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field

from ..core.models import DraftInput, Item, Model
from ..core.responses import Reply
from .workflow import Failure, current, event, identity, now, require, result

router = APIRouter(prefix="/api/v1")


class InviteRequest(Model):
    personal: bool = False
    version_id: str = Field(min_length=1, max_length=128)


class InviteView(Model):
    token: str
    expires_at: datetime


class RedeemRequest(Model):
    token: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")


class PatientAccess(Model):
    credential: str


class Grant(NamedTuple):
    patient: str
    version: str
    expires: datetime
    personal: bool = False
    device: bytes | None = None


def digest(token):
    return sha256(token.encode()).digest()


class Handoffs:
    def __init__(self):
        self.invites = {}
        self.credentials = {}
        self.care_invites = {}
        self.care_sessions = {}
        self.review_sessions = {}
        self.login_lock = Lock()
        self.attempts = []
        self.judge_attempts = []

    def prune(self, instant):
        for store in (self.invites, self.credentials, self.care_invites, self.care_sessions, self.review_sessions):
            for key, grant in list(store.items()):
                if grant.expires <= instant:
                    del store[key]

    def authenticate(self, request, token):
        with request.app.state.database.transaction() as db:
            self.prune(now(request))
            review = self.review_sessions.get(digest(token))
            if review:
                return {"role": "reviewer", "patient_id": review.patient, "actor": review.actor,
                        "home": review.home, "judge": review.judge}
            caregiver = self.care_sessions.get(digest(token))
            grant = caregiver or self.credentials.get(digest(token))
            if not grant or not db.execute(
                "SELECT 1 FROM active WHERE patient=? AND version=?",
                (grant.patient, grant.version),
            ).fetchone():
                raise Failure("AUTH_REQUIRED", 401)
            if caregiver:
                return {"patient_id": grant.patient, "role": "caregiver",
                        "actor": "caregiver-invite", "granted_version": grant.version}
            if grant.device and not paired(db, grant.device, now(request)):
                raise Failure("AUTH_REQUIRED", 401)
            return {"device": grant.device, "patient_id": grant.patient, "role": "patient",
                    "actor": "patient-invite", "granted_version": grant.version}


@router.post("/reviewer/invites", response_model=Reply[InviteView])
def issue(body: InviteRequest, request: Request, who=Depends(identity)):
    require(who, "reviewer")
    if who.get("judge") and body.personal:
        raise Failure("TEMPORARY_ACCESS_ONLY", 403)
    state = request.app.state
    with state.database.transaction() as db:
        current(db, who, body.version_id)
        instant = now(request)
        state.handoffs.prune(instant)
        invites = state.handoffs.invites
        for key, grant in list(invites.items()):
            if grant.patient == who["patient_id"]:
                del invites[key]
        token = token_urlsafe(32)
        expires = instant + timedelta(minutes=3)
        event(db, who, "PATIENT_INVITE_CREATED", body.version_id, instant)
        invites[digest(token)] = Grant(who["patient_id"], body.version_id, expires, body.personal)
        return result(request, {"token": token, "expires_at": expires})


@router.post("/patient/redeem", response_model=Reply[PatientAccess])
def redeem(body: RedeemRequest, request: Request, response: Response):
    state = request.app.state
    with state.database.transaction() as db:
        instant = now(request)
        state.handoffs.prune(instant)
        grant = state.handoffs.invites.pop(digest(body.token), None)
        if not grant or not db.execute(
            "SELECT 1 FROM active WHERE patient=? AND version=?",
            (grant.patient, grant.version),
        ).fetchone():
            raise Failure("INVITE_INVALID", 401)
        if paired(db, cookie_digest(request), instant):
            raise Failure("DEVICE_ALREADY_PAIRED", 409)
        device = None
        if grant.personal:
            secret = token_urlsafe(32)
            device = digest(secret)
            db.execute("DELETE FROM paired_devices WHERE expires<=?", (instant.timestamp(),))
            db.execute("INSERT INTO paired_devices VALUES(?,?,?)",
                       (device, grant.patient, instant.timestamp() + WEEK))
            response.set_cookie(COOKIE, secret, max_age=WEEK, secure=True,
                                httponly=True, samesite="strict", path="/")
        event(db, {"patient_id": grant.patient, "actor": "patient-invite"},
              "PATIENT_INVITE_REDEEMED", grant.version, instant)
        return session(request, grant.patient, grant.version, instant, device)


COOKIE = "__Host-mb-return"
WEEK = 7 * 86400


def cookie_digest(request):
    return digest(request.cookies.get(COOKIE, ""))


def paired(db, key, instant):
    return db.execute("SELECT patient FROM paired_devices WHERE digest=? AND expires>?",
                      (key, instant.timestamp())).fetchone()


def session(request, patient, version, instant, device):
    credential = token_urlsafe(32)
    request.app.state.handoffs.credentials[digest(credential)] = Grant(
        patient, version, instant + timedelta(minutes=30), device=device)
    return result(request, {"credential": credential})


def require_same_origin(request):
    if request.headers.get("x-mb-return") != "1" or request.headers.get("sec-fetch-site", "same-origin") != "same-origin":
        raise Failure("FORBIDDEN", 403)


@router.post("/patient/disconnect")
def disconnect(request: Request, response: Response):
    """Forget only this browser. Also works when its short session expired."""
    require_same_origin(request)
    device = cookie_digest(request)
    state = request.app.state
    with state.database.transaction() as db:
        db.execute("DELETE FROM paired_devices WHERE digest=?", (device,))
        credentials = state.handoffs.credentials
        bearer = request.headers.get("authorization", "")
        for key, grant in list(credentials.items()):
            if grant.device == device or (grant.device is None and bearer.startswith("Bearer ")
                                          and key == digest(bearer[7:])):
                del credentials[key]
    response.delete_cookie(COOKIE, path="/", secure=True, httponly=True, samesite="strict")
    return result(request, {"disconnected": True})


@router.post("/patient/resume", response_model=Reply[PatientAccess])
def resume(request: Request):
    require_same_origin(request)
    with request.app.state.database.transaction() as db:
        instant = now(request)
        request.app.state.handoffs.prune(instant)
        device = cookie_digest(request)
        row = paired(db, device, instant)
        active = row and db.execute("SELECT version FROM active WHERE patient=?", (row["patient"],)).fetchone()
        if not active:
            raise Failure("AUTH_REQUIRED", 401)
        return session(request, row["patient"], active["version"], instant, device)


@router.post("/reviewer/revoke-devices")
def revoke_devices(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    state = request.app.state
    with state.database.transaction() as db:
        patient = who["patient_id"]
        db.execute("DELETE FROM paired_devices WHERE patient=?", (patient,))
        for store in (state.handoffs.invites, state.handoffs.credentials):
            for key, grant in list(store.items()):
                if grant.patient == patient:
                    del store[key]
        event(db, who, "PATIENT_DEVICES_REVOKED", patient, now(request))
        return result(request, {"revoked": True})


class CareInvite(Model):
    version_id: str = Field(min_length=1, max_length=128)
    consent_confirmed: bool


def clear_patient(store, patient):
    for key, grant in list(store.items()):
        if grant.patient == patient:
            del store[key]


@router.post("/reviewer/caregiver-invites", response_model=Reply[InviteView])
def invite_caregiver(body: CareInvite, request: Request, who=Depends(identity)):
    require(who, "reviewer")
    if not body.consent_confirmed:
        raise Failure("CONSENT_REQUIRED", 400)
    handoffs = request.app.state.handoffs
    with request.app.state.database.transaction() as db:
        current(db, who, body.version_id)
        instant = now(request)
        handoffs.prune(instant)
        clear_patient(handoffs.care_invites, who["patient_id"])
        token = token_urlsafe(32)
        expires = instant + timedelta(minutes=3)
        handoffs.care_invites[digest(token)] = Grant(who["patient_id"], body.version_id, expires)
        event(db, who, "CAREGIVER_INVITED", body.version_id, instant)
        return result(request, {"token": token, "expires_at": expires})


@router.post("/caregiver/redeem", response_model=Reply[PatientAccess])
def accept_caregiver(body: RedeemRequest, request: Request):
    handoffs = request.app.state.handoffs
    with request.app.state.database.transaction() as db:
        instant = now(request)
        handoffs.prune(instant)
        grant = handoffs.care_invites.pop(digest(body.token), None)
        if not grant:
            raise Failure("INVITE_INVALID", 401)
        who = {"patient_id": grant.patient, "actor": "caregiver-invite"}
        current(db, who, grant.version)
        credential = token_urlsafe(32)
        handoffs.care_sessions[digest(credential)] = Grant(
            grant.patient, grant.version, instant + timedelta(minutes=30))
        event(db, who, "CAREGIVER_ACCEPTED", grant.version, instant)
        return result(request, {"credential": credential})


@router.post("/reviewer/revoke-caregivers")
def revoke_caregivers(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    handoffs = request.app.state.handoffs
    with request.app.state.database.transaction() as db:
        patient = who["patient_id"]
        clear_patient(handoffs.care_invites, patient)
        clear_patient(handoffs.care_sessions, patient)
        event(db, who, "CAREGIVER_ACCESS_REVOKED", patient, now(request))
        return result(request, {"revoked": True})


class ReviewSession(NamedTuple):
    patient: str
    home: str
    actor: str
    expires: datetime
    judge: bool = False


def assigned(db, who):
    home = who.get("home", who["patient_id"])
    rows = db.execute("SELECT patient FROM demo_profiles WHERE owner=? AND home=? ORDER BY rowid",
                      (who["actor"], home))
    return [home, *(row["patient"] for row in rows)]


@router.get("/reviewer/profiles")
def profiles(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    with request.app.state.database.transaction() as db:
        return result(request, {"patients": assigned(db, who)})


@router.post("/reviewer/profiles")
def add_profile(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    home = who.get("home", who["patient_id"])
    with request.app.state.database.transaction() as db:
        if len(assigned(db, who)) >= 10:
            raise Failure("DEMO_PROFILE_LIMIT")
        patient = "fictional-" + token_urlsafe(16)
        db.execute("INSERT INTO demo_profiles VALUES(?,?,?)", (patient, who["actor"], home))
        return result(request, {"patient_id": patient})


class ProfileChoice(Model):
    patient_id: str = Field(min_length=1, max_length=80)


@router.post("/reviewer/select-profile")
def select_profile(body: ProfileChoice, request: Request, who=Depends(identity)):
    require(who, "reviewer")
    with request.app.state.database.transaction() as db:
        patients = assigned(db, who)
        if body.patient_id not in patients:
            raise Failure("FORBIDDEN", 403)
        handoffs = request.app.state.handoffs
        instant = now(request)
        handoffs.prune(instant)
        credential = token_urlsafe(32)
        old = handoffs.review_sessions.pop(digest(request.headers["authorization"][7:]), None)
        handoffs.review_sessions[digest(credential)] = ReviewSession(
            body.patient_id, patients[0], who["actor"], old.expires if old else instant + timedelta(minutes=30))
        return result(request, {"credential": credential})


def judge_workspace(request, instant):
    """Public entry issues a private, short-lived grant for one fixed fictional draft."""
    state = request.app.state
    handoffs = state.handoffs
    recent = [t for t in handoffs.judge_attempts if t > instant - timedelta(minutes=1)]
    if len(recent) >= 12:
        raise Failure("LOGIN_THROTTLED", 429)
    handoffs.judge_attempts = recent + [instant]
    patient = "exercise-" + token_urlsafe(16)
    actor = "judge-" + token_urlsafe(12)
    day = instant.astimezone(ZoneInfo("Asia/Kolkata")).date()
    draft = DraftInput(
        patient_id=patient,
        source_reference=f"Exercise card · {day} · after food. A: circle, 1 tablet at 08:00. B: square, 2 tablets at 20:00.",
        items=[
            Item(item_id="item-" + symbol, medicine="Fictional medicine " + label,
                 symbol=symbol, form="tablet", unit="tablet", quantity=count, times=[hour],
                 start_date=day, end_date=day, food_instruction="after", evidence="Exercise card " + label)
            for label, symbol, count, hour in [("A", "circle", 1, "08:00"), ("B", "square", 2, "20:00")]
        ],
    )
    credential = token_urlsafe(32)
    with state.database.transaction() as db:
        handoffs.prune(instant)
        if sum(grant.judge for grant in handoffs.review_sessions.values()) >= 60:
            raise Failure("LOGIN_THROTTLED", 429)
        identifier = token_urlsafe(18)
        db.execute("INSERT INTO drafts(id,patient,revision,data) VALUES(?,?,1,?)",
                   (identifier, patient, draft.model_dump_json()))
        event(db, {"patient_id": patient, "actor": actor}, "DRAFT_CREATED", identifier, instant)
        handoffs.review_sessions[digest(credential)] = ReviewSession(
            patient, patient, actor, instant + timedelta(minutes=30), judge=True)
    return result(request, {"credential": credential})


class StaffLogin(Model):
    email: str = Field(max_length=254)
    password: str = Field(max_length=256)


@router.post("/reviewer/login")
def pharmacist_login(body: StaffLogin, request: Request):
    state = request.app.state
    handoffs = state.handoffs
    email = body.email.strip().lower()
    # Bound expensive password checks without holding the SQLite write lock.
    with handoffs.login_lock:
        instant = now(request)
        # This public pair is a demo selector, never a staff password or bearer token.
        if getattr(state, "judge_demo", False) and email == "judge@medibridge.example":
            if body.password != "TryMediBridge":
                raise Failure("LOGIN_FAILED", 401)
            return judge_workspace(request, instant)
        recent = [entry for entry in handoffs.attempts if entry[0] > instant - timedelta(minutes=1)]
        if len(recent) >= 20 or sum(key == email for _, key in recent) >= 5:
            raise Failure("LOGIN_THROTTLED", 429)
        handoffs.attempts = recent + [(instant, email)]
        with state.database.transaction() as db:
            row = db.execute("SELECT * FROM pharmacists WHERE email=?", (email,)).fetchone()
        candidate = verifier(body.password, row["salt"] if row else bytes(16))
        if not row or not compare_digest(candidate, row["verifier"]):
            raise Failure("LOGIN_FAILED", 401)
        with state.database.transaction() as db:
            handoffs.prune(instant)
            credential = token_urlsafe(32)
            handoffs.review_sessions[digest(credential)] = ReviewSession(
                row["home"], row["home"], row["actor"], instant + timedelta(minutes=30))
            return result(request, {"credential": credential})


@router.post("/reviewer/logout")
def pharmacist_logout(request: Request, who=Depends(identity)):
    require(who, "reviewer")
    with request.app.state.database.transaction():
        request.app.state.handoffs.review_sessions.pop(digest(request.headers["authorization"][7:]), None)
    return result(request, {"closed": True})
