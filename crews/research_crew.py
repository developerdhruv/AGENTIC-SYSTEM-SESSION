import os
from crewai import Agent, Crew, Process, Task

from tools import (
    CalculatorTool,
    CurrentDateTimeTool,
    ListDirectoryTool,
    ReadFileTool,
    ScratchpadTool,
    WriteFileTool,
)

# Optional web search (requires SERPER_API_KEY)
try:
    from crewai_tools import SerperDevTool
    _serper = SerperDevTool() if os.environ.get("SERPER_API_KEY") else None
except Exception:
    _serper = None

_researcher_tools = [ReadFileTool(), ListDirectoryTool(), CurrentDateTimeTool()]
if _serper:
    _researcher_tools.append(_serper)

_analyst_tools = [
    CalculatorTool(),
    ReadFileTool(),
    ScratchpadTool(),
    CurrentDateTimeTool(),
]
_writer_tools = [
    ReadFileTool(),
    WriteFileTool(),
    ScratchpadTool(),
]


def create_research_crew() -> Crew:
    """Create a Research crew: Researcher -> Analyst -> Report Writer (no YAML)."""

    researcher = Agent(
        role="Senior Researcher",
        goal="Uncover accurate, up-to-date information on the given topic and produce a clear bullet-point summary.",
        backstory=(
            "You are a seasoned researcher with a knack for finding the most relevant and reliable information. "
            "You use tools to check the current date, search or read sources, and list files when needed. "
            "You always cite sources when possible and distinguish facts from assumptions."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_researcher_tools,
    )

    analyst = Agent(
        role="Data Analyst",
        goal="Turn research findings into structured insights, identify patterns, and validate numbers with calculations.",
        backstory=(
            "You are a meticulous analyst. You use the calculator for any statistics or percentages, "
            "and the scratchpad to pass an outline or key points to the report writer. "
            "You ensure data is consistent and clearly organized."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_analyst_tools,
    )

    report_writer = Agent(
        role="Report Writer",
        goal="Produce a well-structured, professional markdown report from the analyst's insights and research context.",
        backstory=(
            "You are an experienced technical writer. You read the scratchpad and any context from the analyst, "
            "then write a full report with sections, headings, and clear formatting. "
            "You use write_file to save the final report."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_writer_tools,
    )

    research_task = Task(
        description=(
            "Conduct thorough research on: {topic}. "
            "Use the current_datetime tool to know today's date. "
            "If web search is available, use it; otherwise use your knowledge and any provided files. "
            "Produce a list of at least 8–10 bullet points with the most relevant and accurate information."
        ),
        expected_output="A clear bullet-point list of key findings about the topic, with brief context for each.",
        agent=researcher,
    )

    analysis_task = Task(
        description=(
            "Review the researcher's bullet points. Identify main themes, patterns, and any numbers or statistics. "
            "Use the calculator for any numeric checks. "
            "Write an outline (sections and key points) into the scratchpad under key 'report_outline' "
            "so the report writer can expand it into a full report."
        ),
        expected_output="A structured outline stored in the scratchpad under 'report_outline', plus any numeric validation done.",
        agent=analyst,
        context=[research_task],
    )

    report_task = Task(
        description=(
            "Read the scratchpad key 'report_outline' and the research/analysis context. "
            "Write a full markdown report with an introduction, sections matching the outline, and a conclusion. "
            "Save the report to the file: {output_file}. Do not wrap the content in code fences."
        ),
        expected_output="A complete markdown report saved to the specified output file.",
        agent=report_writer,
        context=[research_task, analysis_task],
        output_file="report.md",
    )

    return Crew(
        agents=[researcher, analyst, report_writer],
        tasks=[research_task, analysis_task, report_task],
        process=Process.sequential,
        verbose=True,
    )
