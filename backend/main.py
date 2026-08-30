import logging
from datetime import datetime,timezone
from uuid import UUID
import structlog
from fastapi import Depends,FastAPI,HTTPException,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from .config import Settings,get_settings
from .models import ApprovalRequest,Artifact,Run,RunRequest,Stage,Token
from .security import authenticate,current_user,issue_token
from .workflow import Workflow

logging.basicConfig(level=logging.INFO,format="%(message)s"); log=structlog.get_logger(); RUNS:dict[UUID,Run]={}
app=FastAPI(title="ForgeGuard Engineering Agent",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000"],allow_methods=["*"],allow_headers=["*"])
@app.middleware("http")
async def access_log(request:Request,call_next):
    response=await call_next(request); log.info("request",method=request.method,path=request.url.path,status=response.status_code); return response
@app.exception_handler(ValueError)
async def bad_request(_:Request,exc:ValueError): return JSONResponse(status_code=400,content={"detail":str(exc)})
@app.get("/healthz")
def health(): return {"status":"ok"}
@app.post("/api/auth/token",response_model=Token)
def login(form:OAuth2PasswordRequestForm=Depends(),s:Settings=Depends(get_settings)):
    if not authenticate(form.username,form.password): raise HTTPException(401,"Invalid credentials")
    return Token(access_token=issue_token(form.username,s))
@app.post("/api/runs",response_model=Run,status_code=201)
def create_run(payload:RunRequest,_:str=Depends(current_user),s:Settings=Depends(get_settings)):
    run=Workflow(s).execute(payload); RUNS[run.id]=run; return run
@app.get("/api/runs",response_model=list[Run])
def list_runs(_:str=Depends(current_user)): return sorted(RUNS.values(),key=lambda x:x.created_at,reverse=True)
@app.get("/api/runs/{run_id}",response_model=Run)
def get_run(run_id:UUID,_:str=Depends(current_user)):
    if run_id not in RUNS: raise HTTPException(404,"Run not found")
    return RUNS[run_id]
@app.post("/api/runs/{run_id}/approval",response_model=Run)
def approve(run_id:UUID,d:ApprovalRequest,user:str=Depends(current_user)):
    if run_id not in RUNS: raise HTTPException(404,"Run not found")
    run=RUNS[run_id]; run.stage=Stage.APPROVED if d.approved else Stage.REJECTED; run.approved_by=user; run.updated_at=datetime.now(timezone.utc); run.artifacts.append(Artifact(title="Human decision",content=d.comment or run.stage.value)); return run
