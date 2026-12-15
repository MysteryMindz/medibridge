from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from test_workflow import SESSIONS, approve, call, draft


@pytest.fixture
def demo(tmp_path):
    clock = [datetime(2026, 12, 15, tzinfo=timezone.utc)]
    with TestClient(create_app(tmp_path / "test.db", SESSIONS, lambda: clock[0])) as client:
        yield client, clock


def issue(client, version, role="reviewer"):
    return call(client, "POST", "/reviewer/invites", role, {"version_id": version})


def redeem(client, token):
    return client.post("/api/v1/patient/redeem", json={"token": token})


def test_one_time_atomic_patient_only_and_no_token_in_audit(demo):
    client, _ = demo
    assert issue(client, "absent").json()["code"] == "REVIEW_REQUIRED"
    version = approve(client, draft(client)).json()["data"]["version_id"]
    for role in ("patient", "caregiver"):
        assert issue(client, version, role).status_code == 403
    assert issue(client, "stale").json()["code"] == "VERSION_CONFLICT"
    invite = issue(client, version)
    assert invite.headers["cache-control"] == "no-store"
    token = invite.json()["data"]["token"]
    assert call(client, "GET", "/patient/plan", token).status_code == 401
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: redeem(client, token), range(2)))
    assert sorted(r.status_code for r in results) == [200, 401]
    assert all("set-cookie" not in r.headers for r in results)
    credential = next(r.json()["data"]["credential"] for r in results if r.is_success)
    assert call(client, "GET", "/patient/plan", credential).json()["data"]["version_id"] == version
    assert call(client, "GET", "/reviewer/plan", credential).status_code == 403
    assert call(client, "GET", "/caregiver/summary", credential).status_code == 403
    assert redeem(client, credential).status_code == 401
    timeline = call(client, "GET", "/reviewer/timeline").text
    assert "PATIENT_INVITE_REDEEMED" in timeline
    assert token not in timeline and credential not in timeline
    assert token not in SESSIONS and credential not in SESSIONS


def test_replacement_and_expiry(demo):
    client, clock = demo
    version = approve(client, draft(client)).json()["data"]["version_id"]
    first = issue(client, version).json()["data"]["token"]
    second = issue(client, version).json()["data"]["token"]
    assert redeem(client, first).status_code == 401
    credential = redeem(client, second).json()["data"]["credential"]
    third = issue(client, version).json()["data"]["token"]
    clock[0] += timedelta(minutes=3)
    assert redeem(client, third).status_code == 401
    assert call(client, "GET", "/session", credential).status_code == 200
    clock[0] += timedelta(minutes=27)
    assert call(client, "GET", "/session", credential).status_code == 401


def test_version_change_invalidates_invites_and_sessions(demo):
    client, _ = demo
    version = approve(client, draft(client)).json()["data"]["version_id"]
    token = issue(client, version).json()["data"]["token"]
    credential = redeem(client, token).json()["data"]["credential"]
    pending = issue(client, version).json()["data"]["token"]
    assert approve(client, draft(client), version).is_success
    assert redeem(client, pending).status_code == 401
    assert call(client, "GET", "/patient/plan", credential).status_code == 401


def test_personal_return_and_revocation(demo):
    client, clock = demo
    client.base_url = "https://testserver"
    version = approve(client, draft(client)).json()["data"]["version_id"]
    headers = {"X-MB-Return": "1"}
    url = "/api/v1/patient/resume"
    assert client.post(url, headers=headers).status_code == 401
    for revoke in (True, False):
        invite = call(client, "POST", "/reviewer/invites", "reviewer",
                      {"version_id": version, "personal": True})
        response = redeem(client, invite.json()["data"]["token"])
        cookie = response.headers["set-cookie"].lower()
        assert all(flag in cookie for flag in ("secure", "httponly", "samesite=strict"))
        clock[0] += timedelta(minutes=31)
        assert client.post(url).status_code == 403
        auth = client.post(url, headers=headers).json()["data"]["credential"]
        assert call(client, "GET", "/patient/plan", auth).is_success
        if revoke:
            assert call(client, "POST", "/reviewer/revoke-devices", "caregiver", {}).status_code == 403
            assert call(client, "POST", "/reviewer/revoke-devices", "reviewer", {}).is_success
        else:
            clock[0] += timedelta(days=7)
        assert client.post(url, headers=headers).status_code == 401
        assert call(client, "GET", "/patient/plan", auth).status_code == 401


def test_caregiver_consent_separation_and_revocation(demo):
    client, clock = demo
    version = approve(client, draft(client)).json()["data"]["version_id"]
    def invite(consent=True, role="reviewer"):
        return call(client, "POST", "/reviewer/caregiver-invites", role,
                    {"version_id": version, "consent_confirmed": consent})

    def accept(token):
        return client.post("/api/v1/caregiver/redeem", json={"token": token})

    assert invite(False).status_code == 400
    assert invite(role="patient").status_code == 403
    patient = issue(client, version).json()["data"]["token"]
    assert accept(patient).status_code == 401
    old = invite().json()["data"]["token"]
    code = invite().json()["data"]["token"]
    assert accept(old).status_code == 401
    assert redeem(client, code).status_code == 401
    credential = accept(code).json()["data"]["credential"]
    assert accept(code).status_code == 401
    assert call(client, "GET", "/caregiver/summary", credential).is_success
    assert call(client, "GET", "/patient/plan", credential).status_code == 403
    assert issue(client, version, credential).status_code == 403
    pending = invite().json()["data"]["token"]
    assert call(client, "POST", "/reviewer/revoke-caregivers", "reviewer", {}).is_success
    assert accept(pending).status_code == 401
    assert call(client, "GET", "/caregiver/summary", credential).status_code == 401
    assert redeem(client, patient).is_success
    expired = invite().json()["data"]["token"]
    clock[0] += timedelta(minutes=4)
    assert accept(expired).status_code == 401


def test_reviewer_profile_boundaries(demo):
    client, _ = demo
    client.app.state.sessions["second"] = dict(SESSIONS["reviewer"], actor="second")
    path = "/reviewer/profiles"
    assert call(client, "POST", path, "patient", {}).status_code == 403
    patient = call(client, "POST", path, "reviewer", {}).json()["data"]["patient_id"]
    assert patient not in call(client, "GET", path, "second").json()["data"]["patients"]
    choice = {"patient_id": patient}
    select = "/reviewer/select-profile"
    assert call(client, "POST", select, "second", choice).status_code == 403
    token = call(client, "POST", select, "reviewer", choice).json()["data"]["credential"]
    draft(client)
    assert call(client, "GET", "/reviewer/drafts", token).json()["data"]["drafts"] == []
    assert call(client, "GET", "/session", token).json()["data"]["patient_id"] == patient
    assert len(call(client, "GET", "/reviewer/drafts").json()["data"]["drafts"]) == 1


def test_pharmacist_sign_in_switch_logout_and_expiry(demo):
    from secrets import token_urlsafe
    from app.core.pharmacists import provision
    client, clock = demo
    email = "staff@example.invalid"
    password = token_urlsafe(22)
    provision(client.app.state.database, email, password)

    def login(secret):
        return client.post("/api/v1/reviewer/login", json={"email": email.upper(), "password": secret})

    assert login("wrong").status_code == 401
    auth = login(password).json()["data"]["credential"]
    who = call(client, "GET", "/session", auth).json()["data"]
    assert who["role"] == "reviewer" and who["patient_id"] != "demo-patient"
    profile = call(client, "POST", "/reviewer/profiles", auth, {}).json()["data"]
    scoped = call(client, "POST", "/reviewer/select-profile", auth, profile).json()["data"]["credential"]
    assert call(client, "GET", "/session", auth).status_code == 401
    assert call(client, "POST", "/reviewer/logout", scoped, {}).is_success
    assert call(client, "GET", "/session", scoped).status_code == 401
    again = login(password).json()["data"]["credential"]
    assert profile["patient_id"] in call(client, "GET", "/reviewer/profiles", again).json()["data"]["patients"]
    clock[0] += timedelta(minutes=31)
    assert call(client, "GET", "/session", again).status_code == 401
    for _ in range(5):
        assert login("wrong").status_code == 401
    assert login(password).status_code == 429


def test_disconnect_forgets_only_this_phone(demo):
    client, clock = demo
    client.base_url = "https://testserver"
    version = approve(client, draft(client)).json()["data"]["version_id"]
    headers = {"X-MB-Return": "1"}
    url = "/api/v1/patient/disconnect"
    def pair():
        invite = call(client, "POST", "/reviewer/invites", "reviewer",
                      {"version_id": version, "personal": True})
        return redeem(client, invite.json()["data"]["token"]).json()["data"]["credential"]
    other = pair()
    client.cookies.clear()
    first = pair()
    resumed = client.post("/api/v1/patient/resume", headers=headers).json()["data"]["credential"]
    assert client.post(url, headers={**headers, "Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert call(client, "GET", "/patient/plan", first).is_success
    assert client.post(url, headers=headers).is_success
    assert not client.cookies
    for credential in (first, resumed):
        assert call(client, "GET", "/patient/plan", credential).status_code == 401
    assert call(client, "GET", "/patient/plan", other).is_success
    pair()
    clock[0] += timedelta(minutes=31)
    assert client.post(url, headers=headers).is_success
    assert client.post("/api/v1/patient/resume", headers=headers).status_code == 401

def test_judge_demo_is_explicit_scoped_and_temporary(demo):
    client, clock = demo
    login = {"email": "judge@medibridge.example", "password": "TryMediBridge"}
    url = "/api/v1/reviewer/login"
    assert client.post(url, json=login).status_code == 401
    client.app.state.judge_demo = True
    assert client.post(url, json={**login, "password": "wrong"}).status_code == 401
    a, b = [client.post(url, json=login).json()["data"]["credential"] for _ in range(2)]

    def example(auth):
        drafts = call(client, "GET", "/reviewer/drafts", auth).json()["data"]["drafts"]
        assert len(drafts) == 1 and not drafts[0]["approved"]
        return drafts[0]

    first, second = example(a), example(b)
    assert first["patient_id"] != second["patient_id"]
    assert len(first["items"]) == 2
    assert call(client, "GET", "/reviewer/plan", a).status_code == 409
    assert call(client, "GET", "/drafts/" + second["id"], a).status_code == 404
    staff = draft(client)
    assert call(client, "GET", "/drafts/" + staff["id"], a).status_code == 404
    for path, body in [
        ("/reviewer/select-profile", {"patient_id": "demo-patient"}),
        ("/reviewer/profiles", {}), ("/assets", {}),
        ("/drafts/" + first["id"] + "/extract", {"expected_revision": 1}),
    ]:
        assert call(client, "POST", path, a, body).status_code == 403
    approve_path = "/drafts/" + first["id"] + "/approve"
    approval = {"expected_revision": 1, "confirmed": True}
    assert call(client, "POST", approve_path, b, approval).status_code == 404
    plan = call(client, "POST", approve_path, a, approval).json()["data"]
    version = plan["version_id"]
    assert call(client, "POST", "/reviewer/invites", a, {"version_id": version, "personal": True}).status_code == 403
    invite = issue(client, version, a).json()["data"]["token"]
    patient = redeem(client, invite).json()["data"]["credential"]
    assert call(client, "GET", "/patient/plan", patient).json()["data"]["version_id"] == version
    assert call(client, "GET", "/reviewer/plan", b).status_code == 409
    clock[0] += timedelta(minutes=31)
    assert call(client, "GET", "/session", a).status_code == 401
