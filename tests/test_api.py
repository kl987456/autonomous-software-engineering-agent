from fastapi.testclient import TestClient
from backend.main import RUNS,app
client=TestClient(app)
def token():
    r=client.post("/api/auth/token",data={"username":"reviewer","password":"reviewer-demo-password"}); assert r.status_code==200; return r.json()["access_token"]
def test_health(): assert client.get("/healthz").json()=={"status":"ok"}
def test_requires_auth(): assert client.post("/api/runs",json={"issue":"Login fails for valid users"}).status_code==401
def test_run_and_approval():
    RUNS.clear(); h={"Authorization":f"Bearer {token()}"}; r=client.post("/api/runs",headers=h,json={"issue":"Login fails for valid users"}); assert r.status_code==201
    body=r.json(); assert body["stage"]=="reviewed" and len(body["artifacts"])==5
    assert body["requires_human_approval"] is True
    assert {event["agent"] for event in body["agent_trace"]} >= {"supervisor_agent","repository_analysis_agent","planning_agent","implementation_agent","testing_agent","code_review_agent"}
    a=client.post(f"/api/runs/{body['id']}/approval",headers=h,json={"approved":True,"comment":"Reviewed"}); assert a.json()["stage"]=="approved"
