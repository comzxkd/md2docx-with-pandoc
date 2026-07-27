# Pandoc DOCX Workflow Reference

## Pandoc Command Pattern

Use `--reference-doc` to apply Word styles from a user-provided template:

```powershell
pandoc report.md `
  --standalone `
  --reference-doc=reference.docx `
  --resource-path=. `
  -o report.docx
```

The reference document controls named styles such as headings, normal text, captions, and table styles. It does not guarantee every table property, so table cleanup happens after conversion with `python-docx`.

## Output Contract

The standard final deliverable is the generated `.docx` only.

- Do not create `--log` output unless debugging or the user asks.
- Treat clean Markdown, preflight notes, and export logs as temporary files.
- After the `.docx` loads successfully and verification passes, delete temporary clean/preflight/log files.
- Keep temporary files only when export fails, verification fails, or the user explicitly asks to keep them.
- Report only the final docx path, template path, table count, and concise warnings.

## Template Rules

- Preserve the user's `reference.docx`; never edit it in place.
- Ask for the template path when the user only says "use my Word template".
- Prefer a real `.docx` template over trying to recreate formatting in code.
- If the requested table style does not exist, let the script warn and keep the generated table.

## Resource Paths

Use `--resource-path` for images or linked resources referenced from Markdown.

For a report project, useful values often include:

```text
.
⑥-附图
⑥-附表
```

Repeat `--resource-path` in the script command for multiple folders.

## Verification on Non-ASCII Paths

On Windows, Chinese paths can be corrupted when inline Python is piped through PowerShell with the wrong encoding. If a path appears as `????` or the docx cannot be found even though export succeeded:

- Pass paths through environment variables and read them with `os.environ` inside Python.
- Or run a saved UTF-8 script file instead of piping inline code.
- Prefer quoted absolute paths in Pandoc/export commands.
- Treat encoding/path failures as verification-tool failures, not as evidence that the docx export failed.

## Markdown Table Limits

Pandoc handles ordinary Markdown pipe tables well. It is less reliable for tables that need nested tables, precise column widths, complex merged cells, or spreadsheet-like formulas.

For complex tables:

- Keep the Markdown source simple.
- Prefer source data files for calculations.
- Use `python-docx` only for safe formatting.
- Warn the user when manual Word review is still needed.

## Common Failures

| Symptom | Likely Cause | Fix |
| --- | --- | --- |
| `Pandoc was not found` | Pandoc is not installed or not on PATH | Install Pandoc and reopen the terminal |
| Images missing | Resource path does not include image folder | Add repeated `--resource-path` values |
| Table style warning | Style name is absent from `reference.docx` | Use an existing Word table style name |
| Garbled paths | Shell quoting or encoding issue | Use quoted absolute paths |
| Output docx missing | Pandoc failed before post-processing | Read the script error and Pandoc stderr |

## Multi-Part Report Integration

For a multi-part report workflow, keep merge orchestration as a separate workflow:

```text
章节分区/*.md
  -> merge to merged.md
  -> scripts/export_docx.py
  -> output .docx and export log
```

The skill can guide that integration, but this skill should remain usable for a single Markdown file.
