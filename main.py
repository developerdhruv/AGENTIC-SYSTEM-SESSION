import argparse
import os
import sys
from pathlib import Path

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Project root so imports work when run as script
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def run_research(topic: str, output_file: str) -> None:
    from crews.research_crew import create_research_crew
    crew = create_research_crew()
    inputs = {"topic": topic, "output_file": output_file}
    result = crew.kickoff(inputs=inputs)
    print("\n--- Research crew finished ---")
    if result and hasattr(result, "raw"):
        print(result.raw if isinstance(result.raw, str) else str(result.raw)[:2000])
    print(f"Report written to: {output_file}")


def run_story(premise: str, draft_file: str, output_file: str) -> None:
    from crews.story_crew import create_story_crew
    crew = create_story_crew()
    inputs = {"premise": premise, "draft_file": draft_file, "output_file": output_file}
    result = crew.kickoff(inputs=inputs)
    print("\n--- Story crew finished ---")
    if result and hasattr(result, "raw"):
        print(result.raw if isinstance(result.raw, str) else str(result.raw)[:2000])
    print(f"Draft: {draft_file}, Final story: {output_file}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Multi-Agent System: Research (report) or Story (short story) crews.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py research "Climate change and renewable energy"
  python main.py research "Python asyncio" --output reports/python-asyncio.md
  python main.py story "A detective finds a door that only opens at midnight"
  python main.py story "A robot learns to garden" --output my_story.md
        """,
    )
    sub = parser.add_subparsers(dest="mode", required=True, help="Crew mode")

    research_p = sub.add_parser("research", help="Run the research crew and produce a report")
    research_p.add_argument("topic", help="Topic to research")
    research_p.add_argument("--output", default="report.md", help="Output report path (default: report.md)")

    story_p = sub.add_parser("story", help="Run the story crew and produce a short story")
    story_p.add_argument("premise", help="Story premise (e.g. 'A chef discovers a secret ingredient')")
    story_p.add_argument("--draft", default="draft.md", help="First draft path (default: draft.md)")
    story_p.add_argument("--output", default="story.md", help="Final story path (default: story.md)")

    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY not set. Set it in .env or environment.", file=sys.stderr)

    if args.mode == "research":
        run_research(args.topic, args.output)
    else:
        run_story(args.premise, args.draft, args.output)


if __name__ == "__main__":
    main()
