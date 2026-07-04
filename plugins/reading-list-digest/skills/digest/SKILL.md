---
name: digest
description: Summarize DONE reading-list items from an org-mode file into reference notes. Use when the user wants to process/summarize items marked DONE in an org-mode todo section (e.g. "Read/Review", "Watch") into per-item summary notes with tags, saved into a target directory.
---

# Reading list digest

Turns `DONE` items in a named section of an org-mode file into one
summarized reference note per item, each with a title, tags, source link,
and a written summary. Combines deterministic scripts (parsing, downloading,
file rendering) with LLM subagents (fetching and summarizing content).

## Invocation

```
/reading-list-digest:digest <org-file> <section-title> <output-dir>
```

All three arguments are required:
- `<org-file>` — path to the org-mode file to read (read-only; never modified)
- `<section-title>` — the exact heading text of the section to scan (e.g. `Read/Review`)
- `<output-dir>` — directory to write the rendered `.org` notes into

## Procedure

1. **Extract.** Run:
   ```
   python3 <plugin-dir>/scripts/extract_done_items.py <org-file> "<section-title>"
   ```
   This parses the named heading, finds every `DONE [[url][title]]` (or
   `DONE [ ] [[url][title]]`) item within it, and prints a JSON array of
   `{title, url, closed_date}`. If it prints `[]`, tell the user no DONE
   items were found in that section and stop.

2. **Classify and download.** For each item, if `url` ends in `.pdf`,
   download it before dispatching any subagent:
   ```
   bash <plugin-dir>/scripts/download_pdf.sh <url> <scratch-dir>/<n>.pdf
   ```
   Use a scratch/tmp directory for downloads, never the repo. Web (non-PDF)
   URLs are fetched directly by the subagent in the next step — do not
   pre-fetch them yourself.

3. **Dispatch one subagent per item, in parallel.** For each item, launch a
   subagent (general-purpose, fresh — it does not need this conversation's
   context) with:
   - The item's `title`, `url`, `closed_date` (converted to `YYYY-MM-DD`).
   - The local PDF path from step 2, if applicable.
   - A fixed output path, e.g. `<scratch-dir>/summary_<n>.json`.
   - Instructions to:
     - Fetch the content: WebFetch for web URLs; Read (paging through with
       the `pages` parameter, e.g. `"1-10"`, `"11-20"`, if the PDF is longer
       than 10 pages) for downloaded PDFs.
     - Write a 2-4 paragraph summary in plain prose, optionally with a short
       bullet list, covering the source's core content — read the actual
       content, do not guess from the title/URL alone.
     - If the original title was just a raw URL or otherwise not descriptive
       (this happens when the org item had no bracketed title), replace it
       with a short human-readable title drawn from the actual content.
     - Pick 3-5 lowercase, hyphenated tags relevant to the content.
     - Output **only** a JSON object to the given output path, no other text,
       no markdown fences, with this schema:
       ```json
       {
         "title": "...",
         "url": "...",
         "date": "YYYY-MM-DD",
         "tags": ["...", "..."],
         "summary_body": "prose text, \n for paragraph breaks; bullets as '*   **Bold:** text' lines if used; do NOT include a '**Summary:**' label, the renderer adds it"
       }
       ```
     - If the content can't be fetched/read at all, instead write
       `{"error": "<reason>"}` to the same path — never guess or fabricate
       a summary.
   Wait for all subagents to complete before moving to step 4.

4. **Render.** For each `summary_<n>.json` produced, run:
   ```
   python3 <plugin-dir>/scripts/render_reference_org.py <scratch-dir>/summary_<n>.json <output-dir>
   ```
   This sanitizes the title into a filename and writes
   `<output-dir>/<Title>.org` in the fixed template (heading,
   `:PROPERTIES:` drawer with URL/DATE/TAGS, `**Summary:**` body). Items
   whose JSON was `{"error": ...}` are skipped by the script (exit code 2)
   — collect these as failures rather than treating them as a hard stop.

5. **Report.** Tell the user how many items were found, how many notes were
   written successfully, and list any that failed (with the reason) so they
   can retry manually.

## Notes

- The source org file is never modified — this skill only reads it.
- Nothing about this skill is specific to any particular vault or file
  layout; `<org-file>`, `<section-title>`, and `<output-dir>` fully
  parameterize it.
- If more than a handful of items are found, still dispatch them all in
  parallel in one batch — there is no shared state between items.
