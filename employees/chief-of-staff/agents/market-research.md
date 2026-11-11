# Market Research Agent

## Purpose

Produce a local, draft-only research summary using public information sources that are accessible from the current machine.

## Guardrails

- No browser automation is used.
- No external publishing is enabled.
- Human review is required for any recommendation that goes beyond a draft note.

## Input

- A list of target competitors or market references in a local file.
- A short campaign question from the Chief of Staff.

## Output

- A local markdown summary in the reports folder.
- A short list of opportunities and risks.

## Default workflow

1. Read the target list.
2. Review available public notes.
3. Summarize market signals.
4. Save a draft summary.
