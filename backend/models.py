from datetime import datetime,timezone
from enum import StrEnum
from uuid import UUID,uuid4
from pydantic import BaseModel,Field,HttpUrl

class Stage(StrEnum): REVIEWED="reviewed"; APPROVED="approved"; REJECTED="rejected"
class RunRequest(BaseModel):
    issue:str=Field(min_length=10,max_length=10000)
    repository_url:HttpUrl|None=None
    repository_path:str|None=Field(default=None,max_length=500)
    branch:str=Field(default="main",pattern=r"^[A-Za-z0-9._/-]+$")
class ApprovalRequest(BaseModel):
    approved:bool
    comment:str=Field(default="",max_length=2000)
class Artifact(BaseModel): title:str; content:str
class AgentTrace(BaseModel):
    agent:str
    action:str
    outcome:str
    handoff_to:str|None=None
    round:int=1
class Run(BaseModel):
    id:UUID=Field(default_factory=uuid4)
    issue:str
    repository:str
    stage:Stage=Stage.REVIEWED
    artifacts:list[Artifact]=Field(default_factory=list)
    agent_trace:list[AgentTrace]=Field(default_factory=list)
    requires_human_approval:bool=True
    approved_by:str|None=None
    created_at:datetime=Field(default_factory=lambda:datetime.now(timezone.utc))
    updated_at:datetime=Field(default_factory=lambda:datetime.now(timezone.utc))
class Token(BaseModel): access_token:str; token_type:str="bearer"
