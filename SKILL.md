---
name: md2docx-with-pandoc
description: Use when converting Markdown .md files to Word .docx with Pandoc reference-doc templates, standardized input confirmation, agent-led Markdown preflight cleanup, final DOCX-only delivery, python-docx table cleanup, image/resource paths, or Markdown-to-Word export workflows
---

# md2docx-with-pandoc

## Core Rule

Use Pandoc for conversion and `python-docx` only for conservative post-processing. During Markdown Preflight, the agent or assistant is the editor; scripts assist with export and verification, not editorial judgment.

## Quick Workflow

1. Confirm the Input Contract. Ask the user if any required value is missing or ambiguous.
2. Perform agent-led Markdown Preflight. Use a temporary clean copy only when edits are needed. Read `references/markdown-docx-preflight.md` for cleanup rules.
3. Run `scripts/export_docx.py`. Do not create an export log unless debugging or the user asks.
4. Verify the `.docx`, delete temporary clean, preflight, and log files, then report only the final `.docx` path, template path, table count, and concise warnings.
5. Read `references/pandoc-docx-workflow.md` for advanced template, image path, Pandoc argument, or table issues.

## Task Management (Mandatory)

Before starting any conversion, create a task list using the task or todo tool available in the current agent environment. Each task must be marked `in_progress` when started and `completed` when done. Do not batch-complete multiple tasks at once.

### For a single file

Create and complete these tasks in order:

```text
1. Confirm input contract
2. Preflight: read and check Markdown
3. Preflight: create clean copy and apply edits
4. Export: run export_docx.py
5. Verify: check docx output
6. Clean up temp files
7. Report to user
```

### For multiple files

Create one top-level task per file, with the full step list inside each:

```text
1. Convert file_A.md
   - Confirm input contract for file A
   - Preflight: read and check file A
   - Preflight: create clean copy and apply edits
   - Export file A
   - Verify file A docx
   - Clean up temp files for file A
   - Report progress for file A
2. Convert file_B.md
   - Repeat the same steps
3. Convert file_C.md
   - Repeat the same steps
```

Rules:

- Only one task may be `in_progress` at any time.
- Do not skip steps even if the Markdown looks clean; preflight must still read and confirm.
- Do not combine multiple files into a single preflight pass. Each file is a separate editorial review.
- Do not write a batch cleanup script for semantic preflight edits. Each edit must be a targeted modification at a specific location.
- Mark a task as `completed` only when that file's docx is verified and temporary files are cleaned.

## Input Contract

Confirm these fields before export:

- `input_md`: source Markdown file.
- `reference_docx`: Word reference template.
- `output_docx` or `output_dir`: final destination; derive the filename from `input_md` when only a directory is given.
- `resource_paths`: image or link folders; default to the input file's directory when unclear.
- `table_style`: requested Word table style; use an existing template style when known, otherwise use `Table Grid` and explain warnings.
- `cleanup_temps`: default `yes`; keep temp files only on failure, debugging, or explicit request.

## Multi-File Workflow

When the user provides multiple Markdown files or a directory, process each file through the complete workflow before starting the next one:

```text
For each .md file, in order:
  1. Add a task for this file
  2. Confirm the input values for this file
  3. Read the file and perform preflight inspection
  4. If edits are needed, create .tmp.clean.md and apply targeted edits
  5. Run export_docx.py for this file
  6. Verify the generated .docx
  7. Delete this file's temporary artifacts
  8. Mark this file's task completed
  9. Report progress to the user
```

Do not:

- Scan all files at once and batch-process them later.
- Run export on all files in a single command when preflight editing is required.
- Delay all user feedback until the very end; report per-file progress and final summary.

## Command

```powershell
python path\to\md2docx-with-pandoc\scripts\export_docx.py `
  --input report.md `
  --reference-doc reference.docx `
  --output report.docx `
  --resource-path . `
  --table-style "Table Grid"
```

Use repeated `--resource-path` values for image folders. Use repeated `--pandoc-arg` values for extra Pandoc options such as `--toc`.

## Guardrails

- Never modify `reference.docx` or rewrite source Markdown during export.
- During Preflight, edit a temporary clean copy or show proposed edits; preserve the original unless the user asks to overwrite it.
- Do not default to regex or bulk-cleanup scripts for editorial cleanup. Read, locate issues, and edit directly unless automation is requested.
- For repeated tests, use run-specific output names and start from original Markdown, not a previous clean copy.
- Treat clean Markdown, preflight summaries, and export logs as temporary artifacts; delete them after success unless asked to keep them.
- Use scripts or checks after preflight to verify residual patterns, counts, dependencies, and docx output.
- Verify Pandoc and `python-docx` dependencies before conversion.
- Keep merged cells and existing table text intact.
- Do not infer complex table semantics; emit a warning instead.
- For multi-part report workflows, export a final merged Markdown file first and keep merge orchestration outside this skill.

## Verification

After export, open the generated `.docx` with `python-docx` when possible and confirm:

- The document loads without errors.
- The table count is plausible.
- Table headers are bold.
- Warnings are explained to the user.
