"""In-memory scratchpad for agents to share notes during a run."""

from typing import Dict, Type

from pydantic import BaseModel, Field

try:
    from crewai.tools import BaseTool
except ImportError:
    BaseTool = object

# Shared scratchpad storage (per process)
_scratchpad: Dict[str, str] = {}


class ScratchpadInput(BaseModel):
    """Input for ScratchpadTool."""

    key: str = Field(..., description="Key to get, set, or delete (e.g. 'research_bullets', 'outline')")
    value: str = Field(
        default="",
        description="Value to set. Omit or leave empty to read; use special value '__DELETE__' to remove the key.",
    )


class ScratchpadTool(BaseTool):
    """Get, set, or delete a note in a shared scratchpad. Use to pass structured info between steps (e.g. outline, bullet list)."""

    name: str = "scratchpad"
    description: str = (
        "Shared scratchpad: get/set/delete a note by key. Inputs: key (required), value (optional). "
        "If value is provided and not '__DELETE__', the key is set. If value is empty, returns current value. "
        "Use to store outlines, bullet points, or intermediate results for the next agent."
    )
    args_schema: Type[BaseModel] = ScratchpadInput

    def _run(self, key: str, value: str = "") -> str:
        key = key.strip()
        if not key:
            return "Error: key cannot be empty"
        if value == "__DELETE__":
            _scratchpad.pop(key, None)
            return f"Deleted key: {key}"
        if value:
            _scratchpad[key] = value
            return f"Set '{key}' ({len(value)} chars)"
        return _scratchpad.get(key, f"(no value for key: {key})")
