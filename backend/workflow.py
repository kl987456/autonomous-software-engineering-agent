import re
from dataclasses import dataclass, field

from .config import Settings
from .models import AgentTrace, Artifact, Run, RunRequest
from .repository import inventory, resolve_safe_repository


@dataclass
class EngineeringState:
    request: RunRequest
    repository: str
    files: list[str] = field(default_factory=list)
    artifacts: list[Artifact] = field(default_factory=list)
    trace: list[AgentTrace] = field(default_factory=list)
    round: int = 1

    def record(self, agent: str, action: str, outcome: str, handoff: str | None = None) -> None:
        self.trace.append(AgentTrace(agent=agent, action=action, outcome=outcome, handoff_to=handoff, round=self.round))


class RepositoryAnalysisAgent:
    name = "repository_analysis_agent"
    def run(self, state: EngineeringState, settings: Settings) -> None:
        if state.request.repository_path:
            state.files = inventory(resolve_safe_repository(state.request.repository_path, settings.allowed_repository_root))
        signals = ", ".join(sorted(set(re.findall(r"[A-Za-z_]{4,}", state.request.issue.lower())))[:12])
        state.artifacts.append(Artifact(title="Repository analysis", content=f"Issue signals: {signals}. Inventoried {len(state.files)} eligible text files."))
        state.record(self.name, "inventory_and_understand", f"files={len(state.files)}", "planning_agent")


class PlanningAgent:
    name = "planning_agent"
    def run(self, state: EngineeringState) -> None:
        state.artifacts.append(Artifact(title="Implementation plan", content="1. Reproduce with existing tests.\n2. Trace the smallest affected boundary.\n3. Add a regression test.\n4. Make a minimal change.\n5. Review security and rollback impact."))
        state.record(self.name, "decompose_issue", "minimal bounded plan produced", "implementation_agent")


class ImplementationAgent:
    name = "implementation_agent"
    def run(self, state: EngineeringState) -> None:
        state.artifacts.append(Artifact(title="Proposed patch", content="# Preview only — no repository files changed.\n# An approved provider adapter may generate a unified diff inside an isolated worker."))
        state.record(self.name, "propose_patch", "side-effect-free diff preview", "testing_agent")


class TestingAgent:
    name = "testing_agent"
    def run(self, state: EngineeringState) -> None:
        state.artifacts.append(Artifact(title="Proposed tests", content="pytest -q  # proposed command; intentionally not executed\n# Add regression coverage for the reported behavior."))
        state.record(self.name, "propose_regression_tests", "execution withheld", "code_review_agent")


class CodeReviewAgent:
    name = "code_review_agent"
    def run(self, state: EngineeringState) -> bool:
        checklist = "Verify authorization, input validation, compatibility, observability, and rollback before approval."
        state.artifacts.append(Artifact(title="Code review", content=checklist))
        complete = len(state.artifacts) == 5 and bool(state.request.issue.strip())
        state.record(self.name, "review_package", "approved for human review" if complete else "revision required", "human_approval" if complete else "planning_agent")
        return complete


class Workflow:
    """Autonomous analysis/review team; all side effects remain human-gated."""
    def __init__(self, settings: Settings, max_revision_rounds: int = 2):
        self.settings, self.max_revision_rounds = settings, max_revision_rounds

    def execute(self, request: RunRequest) -> Run:
        repository = str(request.repository_url or request.repository_path or "mock/example")
        if request.repository_url and not self.settings.mock_mode:
            raise ValueError("Remote repositories require an explicit approved GitHub adapter")
        state = EngineeringState(request=request, repository=repository)
        state.record("supervisor_agent", "risk_classification", "repository writes and execution require approval", "repository_analysis_agent")
        RepositoryAnalysisAgent().run(state, self.settings)
        for revision in range(1, self.max_revision_rounds + 1):
            state.round = revision
            before = len(state.artifacts)
            PlanningAgent().run(state)
            ImplementationAgent().run(state)
            TestingAgent().run(state)
            if CodeReviewAgent().run(state): break
            state.artifacts = state.artifacts[:before]
        else:
            raise ValueError("Review package revision budget exhausted")
        state.record("supervisor_agent", "checkpoint", "paused for mandatory human approval")
        return Run(issue=request.issue, repository=repository, artifacts=state.artifacts, agent_trace=state.trace, requires_human_approval=True)
