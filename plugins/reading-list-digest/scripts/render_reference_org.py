#!/usr/bin/env python3
"""Render an org-mode reference note from structured JSON: a heading, a
:PROPERTIES: drawer (URL/DATE/TAGS), and a **Summary:** body.

Usage: render_reference_org.py <summary.json> <output-dir>
Prints the path of the written file to stdout.

Input JSON schema:
{
  "title": str,
  "url": str,
  "date": "YYYY-MM-DD",
  "tags": [str, ...],
  "summary_body": str   # org-formatted prose/bullets, no indentation needed
}
On error (e.g. the summarizer couldn't fetch the source), the input JSON may
instead be {"error": "..."}; this script then skips rendering and exits 2.
"""
import datetime
import json
import re
import sys
from pathlib import Path

INVALID_CHARS_RE = re.compile(r'[/:*?"<>|]')


def sanitize_filename(title):
    name = INVALID_CHARS_RE.sub("", title)
    name = re.sub(r"\s+", " ", name).strip()
    name = name.rstrip(". ")
    return name


def format_date(date_str):
    dt = datetime.date.fromisoformat(date_str)
    return f"[{dt.isoformat()} {dt.strftime('%a')}]"


def indent_body(summary_body):
    lines = summary_body.splitlines()
    out = []
    for line in lines:
        if line.strip() == "":
            out.append("")
        else:
            out.append("  " + line)
    return "\n".join(out)


def render(data):
    title = data["title"]
    url = data["url"]
    date_str = format_date(data["date"])
    tags = " ".join(data.get("tags", []))
    body = indent_body(data["summary_body"])
    return (
        f"* {title}\n"
        f"  :PROPERTIES:\n"
        f"  :URL: {url}\n"
        f"  :DATE: {date_str}\n"
        f"  :TAGS: {tags}\n"
        f"  :END:\n"
        f"  **Summary:**\n"
        f"{body}\n"
    )


def main():
    if len(sys.argv) != 3:
        print("Usage: render_reference_org.py <summary.json> <output-dir>", file=sys.stderr)
        sys.exit(1)
    summary_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])

    with summary_path.open(encoding="utf-8") as f:
        data = json.load(f)

    if data.get("error"):
        print(f"SKIPPED (error reported): {data['error']}", file=sys.stderr)
        sys.exit(2)

    content = render(data)
    filename = sanitize_filename(data["title"]) + ".org"
    out_path = output_dir / filename
    out_path.write_text(content, encoding="utf-8")
    print(str(out_path))


if __name__ == "__main__":
    main()
