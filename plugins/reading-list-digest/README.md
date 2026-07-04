# reading-list-digest

A Claude Code plugin that turns `DONE` items in an org-mode reading/watch
list into summarized reference notes.

Given an org file, a section heading (e.g. `Read/Review`), and an output
directory, it:

1. Parses the section and finds every `DONE [[url][title]]` item (script,
   deterministic).
2. Downloads any linked PDFs to a scratch directory (script, deterministic).
3. Dispatches one subagent per item, in parallel, to fetch the content
   (web page or PDF) and write a summary with tags (LLM).
4. Renders each summary into an org-mode note (`* Title` / `:PROPERTIES:`
   drawer with URL/DATE/TAGS / `**Summary:**` body) in the output directory
   (script, deterministic).

The source org file is never modified.

## Usage

```
/reading-list-digest:digest <org-file> <section-title> <output-dir>
```

Example:

```
/reading-list-digest:digest gtd/Next Actions.org "Read/Review" Reference/
```

See `skills/digest/SKILL.md` for the full procedure.

## Scripts

- `scripts/extract_done_items.py <org-file> <section-title>` — outputs JSON
- `scripts/download_pdf.sh <url> <out_path>`
- `scripts/render_reference_org.py <summary.json> <output-dir>`

Each can be run standalone for testing; none reference any particular
vault or file layout.
