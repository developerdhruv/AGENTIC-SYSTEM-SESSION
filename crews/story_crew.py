from crewai import Agent, Crew, Process, Task

from tools import (
    CurrentDateTimeTool,
    ReadFileTool,
    ScratchpadTool,
    WriteFileTool,
)

_architect_tools = [CurrentDateTimeTool(), ScratchpadTool(), ReadFileTool()]
_writer_tools = [ReadFileTool(), WriteFileTool(), ScratchpadTool()]
_editor_tools = [ReadFileTool(), WriteFileTool(), ScratchpadTool()]


def create_story_crew() -> Crew:
    """Create a Story crew: Story Architect -> Writer -> Editor (no YAML)."""

    story_architect = Agent(
        role="Story Architect",
        goal="Turn a story premise into a clear outline: setting, characters, plot beats, and tone.",
        backstory=(
            "You are a creative story architect. You use the current_datetime tool when the story needs a time period. "
            "You write a concise outline (acts/scenes, main characters, key events) into the scratchpad under 'story_outline' "
            "so the writer can draft the prose."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_architect_tools,
    )

    writer = Agent(
        role="Story Writer",
        goal="Draft an engaging short story following the architect's outline, with vivid prose and dialogue.",
        backstory=(
            "You are an experienced fiction writer. You read the scratchpad 'story_outline' and any context, "
            "then write the full story. You use write_file to save the first draft to the draft file path given in the task."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_writer_tools,
    )

    editor = Agent(
        role="Story Editor",
        goal="Polish the draft: fix pacing, clarity, and consistency; suggest a title; produce the final story.",
        backstory=(
            "You are a careful editor. You read the draft file, improve prose and structure without changing the plot, "
            "then save the final version to the output file path given in the task. Add a title at the top."
        ),
        verbose=True,
        allow_delegation=False,
        tools=_editor_tools,
    )

    outline_task = Task(
        description=(
            "Create a story outline from this premise: {premise}. "
            "Use current_datetime if the story needs a time setting. "
            "Store the outline in the scratchpad under key 'story_outline'. "
            "Include: setting, main characters, 3–5 plot beats, and tone (e.g. dark, humorous)."
        ),
        expected_output="An outline stored in scratchpad 'story_outline' with setting, characters, plot beats, and tone.",
        agent=story_architect,
    )

    draft_task = Task(
        description=(
            "Read the scratchpad 'story_outline' and write the full short story (about 500–800 words). "
            "Save the first draft to the file: {draft_file}. Write in plain prose, no code fences."
        ),
        expected_output="A complete first draft saved to the draft file.",
        agent=writer,
        context=[outline_task],
        output_file="draft.md",
    )

    edit_task = Task(
        description=(
            "Read the draft from {draft_file}. Edit for clarity, pacing, and consistency. "
            "Add a compelling title at the top. Save the final story to: {output_file}. No code fences."
        ),
        expected_output="A polished short story with title, saved to the output file.",
        agent=editor,
        context=[outline_task, draft_task],
        output_file="story.md",
    )

    return Crew(
        agents=[story_architect, writer, editor],
        tasks=[outline_task, draft_task, edit_task],
        process=Process.sequential,
        verbose=True,
    )
