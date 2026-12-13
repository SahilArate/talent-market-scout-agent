import argparse
from pathlib import Path

from langgraph.types import Command

from scout.graph.builder import build_graph
from scout.schemas.request import HiringRequest
from scout.services.report import to_markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Talent Market Scout Agent")
    parser.add_argument("role")
    parser.add_argument("location")
    parser.add_argument("--country", help="two-letter code, e.g. in or us")
    parser.add_argument("--currency", help="e.g. INR or USD")
    parser.add_argument("--seniority", choices=["junior", "mid", "senior", "lead"])
    parser.add_argument("--work-mode", choices=["onsite", "hybrid", "remote"])
    parser.add_argument("--save", help="folder name under samples/")
    args = parser.parse_args()

    request = HiringRequest(
        role=args.role,
        location=args.location,
        country=args.country,
        currency=args.currency,
        seniority=args.seniority,
        work_mode=args.work_mode,
    )
    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}, "max_concurrency": 2}
    result = graph.invoke({"request": request}, config)

    asked: list[str] = []
    while "__interrupt__" in result:
        questions = result["__interrupt__"][0].value["questions"]
        print("\n".join(f"- {q}" for q in questions))
        answer = input("Your answer: ")
        asked += [*(f"- Question: {q}" for q in questions), f"- Answer: {answer}"]
        result = graph.invoke(Command(resume=answer), config)

    brief = result["brief"]
    report = to_markdown(brief, f"Market brief: {args.role}, {args.location}")
    print(report)

    if args.save:
        folder = Path("samples") / args.save
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "brief.json").write_text(brief.model_dump_json(indent=2), encoding="utf-8")
        (folder / "brief.md").write_text(report, encoding="utf-8")
        questions_log = "\n".join(asked) or "No clarifying questions were needed."
        (folder / "questions.md").write_text(questions_log + "\n", encoding="utf-8")
        print(f"Saved to {folder}")


if __name__ == "__main__":
    main()