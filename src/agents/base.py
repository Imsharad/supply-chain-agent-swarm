from dataclasses import dataclass, field
from typing import Any


@dataclass
class SpecialistAgent:
    """Base for a single-domain agent in the swarm.

    Each subclass overrides `name`, `system_prompt`, and `mcp_servers` —
    the orchestrator uses these to spawn the agent with the right toolset.
    """

    name: str
    system_prompt: str
    mcp_servers: list[str] = field(default_factory=list)
    write_tools: set[str] = field(default_factory=set)

    def requires_human_approval(self, tool_name: str) -> bool:
        return tool_name in self.write_tools
