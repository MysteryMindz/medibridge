"""One-time handoff for the single-process fictional demo.

Only token digests live in memory. All grant access occurs under the same
SQLite BEGIN IMMEDIATE lock as plan changes. Restarts invalidate every grant.
"""
from datetime import datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from typing import NamedTuple

from fastapi import APIRouter, Depends, Request
from pydantic import Field

from ..core.models import Model
from ..core.responses import Reply
from .workflow import Failure, current, event, identity, now, require, result

router = APIRouter(prefix="/api/v1")


class InviteRequest(Model):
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


def digest(token):
    return sha256(token.encode()).digest()


class Handoffs:
    def __init__(self):
        self.invites = {}
        self.credentials = {}

    def prune(self, instant):
        for store in (self.invites, self.credentials):
            for key, grant in list(store.items()):
                if grant.expires <= instant:
                    del store[key]

    def authenticate(self, request, token):
        with request.app.state.database.transaction() as db:
            self.prune(now(request))
            grant = self.credentials.get(digest(token))
            if not grant or not db.execute(
                "SELECT 1 FROM active WHERE patient=? AND version=?",
                (grant.patient, grant.version),
            ).fetchone():
                raise Failure("AUTH_REQUIRED", 401)
            return {"patient_id": grant.patient, "role": "patient",
                    "actor": "patient-invite", "granted_version": grant.version}


@router.post("/reviewer/invites", response_model=Reply[InviteView])
def issue(body: InviteRequest, request: Request, who=Depends(identity)):
    require(who, "reviewer")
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
        invites[digest(token)] = Grant(who["patient_id"], body.version_id, expires)
        return result(request, {"token": token, "expires_at": expires})


@router.post("/patient/redeem", response_model=Reply[PatientAccess])
def redeem(body: RedeemRequest, request: Request):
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
        credential = token_urlsafe(32)
        event(db, {"patient_id": grant.patient, "actor": "patient-invite"},
              "PATIENT_INVITE_REDEEMED", grant.version, instant)
        state.handoffs.credentials[digest(credential)] = Grant(
            grant.patient, grant.version, instant + timedelta(minutes=30))
        return result(request, {"credential": credential})
