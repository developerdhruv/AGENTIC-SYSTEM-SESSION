import os
from pathlib import Path
from typing import Type

from pydantic import BaseModel, Field

# Try CrewAI 1.x tool base
try:
    from crewai.tools import BaseTool
except ImportError:
    BaseTool = object  # fallback for type hints


class ReadFileInput(BaseModel):
    """Input for ReadFileTool."""

    file_path: str = Field(..., description="Path to the file to read (relative to project root or absolute)")


class ReadFileTool(BaseTool):
    """Read contents of a file. Use for loading documents, configs, or previous outputs."""

    name: str = "read_file"
    description: str = (
        "Read the full text contents of a file. Input: file_path (relative to project or absolute). "
        "Use for loading saved reports, notes, or source documents."
    )
    args_schema: Type[BaseModel] = ReadFileInput

    def _run(self, file_path: str) -> str:
        path = Path(file_path)
        if not path.is_absolute():
            root = Path(__file__).resolve().parent.parent
            path = root / file_path
        if not path.exists():
            return f"Error: File not found: {path}"
        if not path.is_file():
            return f"Error: Not a file: {path}"
        try:
            return path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"Error reading file: {e}"


class WriteFileInput(BaseModel):
    """Input for WriteFileTool."""

    file_path: str = Field(..., description="Path where to write the file")
    content: str = Field(..., description="Text content to write to the file")


class WriteFileTool(BaseTool):
    """Write text content to a file. Use to save reports, stories, or notes."""

    name: str = "write_file"
    description: str = (
        "Write text content to a file. Inputs: file_path (path to create/overwrite), content (string). "
        "Use to save final reports, story chapters, or any output that should be persisted."
    )
    args_schema: Type[BaseModel] = WriteFileInput

    def _run(self, file_path: str, content: str) -> str:
        path = Path(file_path)
        if not path.is_absolute():
            root = Path(__file__).resolve().parent.parent
            path = root / file_path
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return f"Successfully wrote {len(content)} characters to {path}"
        except Exception as e:
            return f"Error writing file: {e}"


class ListDirectoryInput(BaseModel):
    """Input for ListDirectoryTool."""

    directory_path: str = Field(
        default=".",
        description="Path to the directory to list (default: current project root)",
    )


class ListDirectoryTool(BaseTool):
    """List files and folders in a directory. Use to discover available files before reading."""

    name: str = "list_directory"
    description: str = (
        "List files and subdirectories in a directory. Input: directory_path (optional, default '.'). "
        "Use to see what files exist before reading or writing."
    )
    args_schema: Type[BaseModel] = ListDirectoryInput

    def _run(self, directory_path: str = ".") -> str:
        path = Path(directory_path)
        if not path.is_absolute():
            root = Path(__file__).resolve().parent.parent
            path = root / directory_path
        if not path.exists():
            return f"Error: Directory not found: {path}"
        if not path.is_dir():
            return f"Error: Not a directory: {path}"
        try:
            entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
            lines = [f"{'[DIR] ' if e.is_dir() else ''}{e.name}" for e in entries]
            return "\n".join(lines) if lines else "(empty directory)"
        except Exception as e:
            return f"Error listing directory: {e}"
