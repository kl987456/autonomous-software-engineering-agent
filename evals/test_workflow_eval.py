from backend.config import Settings
from backend.models import RunRequest
from backend.workflow import Workflow
def test_complete_review_package(tmp_path):
    run=Workflow(Settings(mock_mode=True,allowed_repository_root=tmp_path)).execute(RunRequest(issue="Fix authentication response for expired sessions"))
    assert [a.title for a in run.artifacts]==["Repository analysis","Implementation plan","Proposed patch","Proposed tests","Code review"]
    assert run.agent_trace[-1].outcome == "paused for mandatory human approval"
