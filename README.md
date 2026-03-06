# Multi-Agent System (CrewAI)

A Python multi-agent system built with [CrewAI](https://www.crewai.com/), with two crews and shared tools:

- **Research crew** — Researches a topic and produces a structured markdown report (Researcher → Analyst → Report Writer).
- **Story crew** — Turns a premise into a short story (Story Architect → Writer → Editor).

## Features

- **Role-based agents** with clear goals and tools
- **Custom tools**: file read/write, list directory, calculator, current datetime, shared scratchpad
- **Optional web search** for research (via [Serper](https://serper.dev) when `SERPER_API_KEY` is set)
- **Sequential process**: each crew runs tasks in order with context passed between agents

## Setup

1. **Python**: 3.10–3.13 recommended.

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment** (copy and edit):
   ```bash
   cp .env.example .env
   ```
   In `.env` set at least:
   - `OPENAI_API_KEY` — required for the LLM.
   - Optionally `SERPER_API_KEY` for web search in the research crew.

## Usage

**Research crew** (report on a topic):

```bash
python main.py research "Your topic here"
python main.py research "Python asyncio" --output reports/python-asyncio.md
```

**Story crew** (short story from a premise):

```bash
python main.py story "A detective finds a door that only opens at midnight"
python main.py story "A robot learns to garden" --output my_story.md
```

## Project layout

```
agents-bwai/
├── main.py              # CLI entry point
├── requirements.txt
├── .env.example
├── crews/
│   ├── __init__.py
│   ├── research_crew.py # Researcher, Analyst, Report Writer
│   └── story_crew.py   # Story Architect, Writer, Editor
└── tools/
    ├── __init__.py
    ├── file_tools.py   # read_file, write_file, list_directory
    ├── calc_tool.py    # calculator
    ├── datetime_tool.py# current_datetime
    └── notes_tool.py   # scratchpad (get/set by key)
```

## Tools

| Tool             | Description                    | Used by                    |
|------------------|--------------------------------|----------------------------|
| `read_file`      | Read file contents             | All agents that need input |
| `write_file`     | Write text to a file           | Writers, Editor            |
| `list_directory` | List files in a directory      | Researcher                 |
| `calculator`     | Safe math expressions          | Analyst                    |
| `current_datetime` | Current date/time (UTC)      | Researcher, Architect      |
| `scratchpad`     | Shared key-value notes         | Analyst, Architect, Writer |
| Serper (optional)| Web search                     | Researcher (if key set)    |

## License

MIT.
