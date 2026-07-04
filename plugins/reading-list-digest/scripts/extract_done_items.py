#!/usr/bin/env python3
"""Extract DONE items with a single link from a named section of an org file.

Usage: extract_done_items.py <path-to-org-file> <section-title>
Prints a JSON array of {title, url, closed_date} to stdout.

Matches org headings of the form:
  **** DONE [[url][title]]
  **** DONE [ ] [[url][title]]
within the named heading (e.g. "Read/Review"), stopping at the next
heading of equal or shallower level.
"""
import json
import re
import sys

DONE_LINE_RE = re.compile(
    r"^\*+\s+DONE\s+(?:\[ \]\s+)?\[\[(?P<url>[^\]]+)\]\[(?P<title>[^\]]+)\]\]"
)
CLOSED_RE = re.compile(r"CLOSED:\s*\[(?P<date>\d{4}-\d{2}-\d{2})[^\]]*\]")


def extract_section(lines, section_title):
    start = None
    start_level = 0
    for i, line in enumerate(lines):
        m = re.match(r"^(\*+)\s+" + re.escape(section_title) + r"\s*$", line)
        if m:
            start = i + 1
            start_level = len(m.group(1))
            break
    if start is None:
        return []
    end = len(lines)
    for i in range(start, len(lines)):
        m = re.match(r"^(\*+)\s+\S", lines[i])
        if m and len(m.group(1)) <= start_level:
            end = i
            break
    return lines[start:end]


def parse_done_items(section_lines):
    items = []
    for i, line in enumerate(section_lines):
        m = DONE_LINE_RE.match(line.strip())
        if not m:
            continue
        url = m.group("url").strip()
        title = m.group("title").strip()
        closed_date = None
        for j in range(i + 1, min(i + 3, len(section_lines))):
            cm = CLOSED_RE.search(section_lines[j])
            if cm:
                closed_date = cm.group("date")
                break
        items.append({"title": title, "url": url, "closed_date": closed_date})
    return items


def main():
    if len(sys.argv) != 3:
        print(
            "Usage: extract_done_items.py <path-to-org-file> <section-title>",
            file=sys.stderr,
        )
        sys.exit(1)
    path, section_title = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    section_lines = extract_section(lines, section_title)
    items = parse_done_items(section_lines)
    print(json.dumps(items, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
