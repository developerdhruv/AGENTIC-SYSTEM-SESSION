from datetime import datetime, timezone
from typing import Type

from pydantic import BaseModel

try:
    from crewai.tools import BaseTool
except ImportError:
    BaseTool = object


class CurrentDateTimeInput(BaseModel):
    """No arguments required; present for schema compatibility."""

    pass


class CurrentDateTimeTool(BaseTool):
    """Return the current date and time in ISO format. Use when you need 'today' or 'current year' for research or stories."""

    name: str = "current_datetime"
    description: str = (
        "Returns the current date and time (UTC) in ISO format. "
        "Use when you need to know the current date, year, or time for reports or narrative context."
    )
    args_schema: Type[BaseModel] = CurrentDateTimeInput

    def _run(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
