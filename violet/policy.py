"""Trusted policy: model data is never a source of authorization."""
from dataclasses import dataclass

class PolicyDenied(PermissionError):
    """Refusal by Violet's own policy, not an operating system error."""

@dataclass(frozen=True)
class Rule:
    tools: frozenset[str]
    approval_required: bool = False

RULES = {
    "development": Rule(frozenset({"delegate", "summarize"})),
    "review": Rule(frozenset({"delegate", "summarize"}), True),
}

class Policy:
    def workflow(self, name):
        if name not in RULES:
            raise PolicyDenied("Workflow denied")
        return RULES[name]

    def authorize(self, workflow, tool, approved):
        rule = self.workflow(workflow)
        if tool not in rule.tools:
            raise PolicyDenied("Tool denied")
        if rule.approval_required and not approved:
            raise PolicyDenied("Approval required")
