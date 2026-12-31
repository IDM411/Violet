"""Trusted policy: model data is never a source of authorization."""
from dataclasses import dataclass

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
            raise PermissionError("Workflow denied")
        return RULES[name]

    def authorize(self, workflow, tool, approved):
        rule = self.workflow(workflow)
        if tool not in rule.tools:
            raise PermissionError("Tool denied")
        if rule.approval_required and not approved:
            raise PermissionError("Approval required")
