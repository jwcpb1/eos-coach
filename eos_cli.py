#!/usr/bin/env python3
"""Simple CLI to query the EOS Coach without Streamlit."""
import argparse
import sys
from traction_project.eos_coach import EOSCoach


def main():
    parser = argparse.ArgumentParser(description="EOS Coach CLI")
    parser.add_argument("query", nargs="*", help="Query to ask the EOS Coach")
    parser.add_argument("--rebuild", action="store_true", help="Force rebuild of the knowledge base")
    args = parser.parse_args()

    coach = EOSCoach()

    # Ensure knowledge base exists
    coach.setup_knowledge_base(force_rebuild=args.rebuild)

    if not args.query:
        print("Enter your question (Ctrl-D to submit):")
        query = sys.stdin.read().strip()
    else:
        query = " ".join(args.query).strip()

    if not query:
        print("No query provided. Exiting.")
        sys.exit(1)

    result = coach.coach(query)

    print("\n=== EOS Coach Response ===\n")
    print(result.get("response"))
    print("\n=== Sources ===\n")
    for i, src in enumerate(result.get("sources", [])):
        meta = src.get("metadata", {})
        print(f"[{i+1}] Chapter {meta.get('chapter_num')} - {meta.get('chapter_title')} (pages {meta.get('page_range')})")


if __name__ == '__main__':
    main()
