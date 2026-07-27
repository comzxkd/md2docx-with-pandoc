from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Sequence

try:
    from docx import Document
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt
except ImportError:
    Document = None
    WD_CELL_VERTICAL_ALIGNMENT = None
    WD_TABLE_ALIGNMENT = None
    OxmlElement = None
    qn = None
    Pt = None


class ExportError(RuntimeError):
    """Raised for user-fixable export failures."""


class ExportSummary:
    def __init__(
        self,
        input_path: Path,
        reference_doc: Path,
        output_path: Path,
        table_count: int,
        warnings: list[str],
    ) -> None:
        self.input_path = input_path
        self.reference_doc = reference_doc
        self.output_path = output_path
        self.table_count = table_count
        self.warnings = warnings

    def to_text(self) -> str:
        lines = [
            "DOCX export complete",
            f"Input: {self.input_path}",
            f"Reference doc: {self.reference_doc}",
            f"Output: {self.output_path}",
            f"Tables processed: {self.table_count}",
        ]
        if self.warnings:
            lines.append("Warnings:")
            lines.extend(f"- {warning}" for warning in self.warnings)
        return "\n".join(lines)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Convert Markdown to docx with Pandoc and normalize tables with "
            "python-docx."
        )
    )
    parser.add_argument("--input", required=True, type=Path, help="Input Markdown file.")
    parser.add_argument(
        "--reference-doc",
        required=True,
        type=Path,
        help="Pandoc reference docx template.",
    )
    parser.add_argument("--output", required=True, type=Path, help="Output docx file.")
    parser.add_argument(
        "--resource-path",
        action="append",
        type=Path,
        default=[],
        help="Resource search path for images and linked files. Repeat as needed.",
    )
    parser.add_argument(
        "--table-style",
        default="Table Grid",
        help="Word table style to apply after conversion.",
    )
    parser.add_argument(
        "--font-name",
        default=None,
        help="Optional font name to apply inside table cells.",
    )
    parser.add_argument(
        "--font-size",
        type=float,
        default=None,
        help="Optional font size in points to apply inside table cells.",
    )
    parser.add_argument(
        "--pandoc-arg",
        action="append",
        default=[],
        help="Extra Pandoc argument. Repeat for multiple arguments.",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Optional path for a plain-text export summary.",
    )
    return parser.parse_args(argv)


def validate_existing_file(path: Path, label: str) -> Path:
    if not path.is_file():
        raise ExportError(f"Missing {label}: {path}")
    return path


def require_python_docx() -> None:
    if Document is None:
        raise ExportError(
            "python-docx is not installed. Install it with: "
            "python -m pip install python-docx"
        )


def require_pandoc() -> str:
    pandoc_exe = shutil.which("pandoc")
    if pandoc_exe is None:
        raise ExportError(
            "Pandoc was not found on PATH. Install Pandoc and ensure the "
            "pandoc command is available."
        )

    try:
        subprocess.run(
            [pandoc_exe, "--version"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ExportError(f"Pandoc is installed but could not run: {exc}") from exc

    return pandoc_exe


def build_pandoc_command(
    pandoc_exe: str,
    input_path: Path,
    reference_doc: Path,
    output_path: Path,
    resource_paths: Sequence[Path],
    extra_args: Sequence[str],
) -> list[str]:
    command = [
        pandoc_exe,
        str(input_path),
        "--standalone",
        f"--reference-doc={reference_doc}",
        "-o",
        str(output_path),
    ]
    if resource_paths:
        joined_paths = os.pathsep.join(str(path) for path in resource_paths)
        command.append(f"--resource-path={joined_paths}")
    command.extend(extra_args)
    return command


def run_pandoc(command: Sequence[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "Pandoc failed."
        raise ExportError(message)


def normalize_docx_tables(
    docx_path: Path,
    table_style: str,
    font_name: str | None,
    font_size: float | None,
) -> tuple[int, list[str]]:
    require_python_docx()
    document = Document(str(docx_path))
    warnings: list[str] = []

    for table_index, table in enumerate(document.tables, start=1):
        try:
            table.style = table_style
        except Exception as exc:
            warnings.append(
                f"Table {table_index}: could not apply style '{table_style}': {exc}"
            )

        try:
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = True
        except Exception as exc:
            warnings.append(f"Table {table_index}: could not set table layout: {exc}")

        if table_has_merged_cells(table):
            warnings.append(
                f"Table {table_index}: merged cells detected; applied conservative "
                "formatting only."
            )

        for row_index, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                set_cell_borders(cell)
                normalize_cell_paragraphs(
                    cell=cell,
                    is_header=row_index == 0,
                    font_name=font_name,
                    font_size=font_size,
                )

    document.save(str(docx_path))
    return len(document.tables), warnings


def table_has_merged_cells(table) -> bool:
    for row in table.rows:
        cell_ids = [id(cell._tc) for cell in row.cells]
        if len(cell_ids) != len(set(cell_ids)):
            return True
    return False


def normalize_cell_paragraphs(
    cell,
    is_header: bool,
    font_name: str | None,
    font_size: float | None,
) -> None:
    for paragraph in cell.paragraphs:
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1

        for run in paragraph.runs:
            if is_header:
                run.bold = True
            if font_name:
                run.font.name = font_name
                if run._element.rPr is not None:
                    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
            if font_size is not None:
                run.font.size = Pt(font_size)


def set_cell_borders(cell) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.find(qn("w:tcBorders"))
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)

    for edge in ("top", "left", "bottom", "right"):
        tag = f"w:{edge}"
        element = tc_borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            tc_borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "auto")


def write_log(path: Path, summary: ExportSummary) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(summary.to_text() + "\n", encoding="utf-8")


def export_docx(args: argparse.Namespace) -> ExportSummary:
    input_path = validate_existing_file(args.input, "input Markdown")
    reference_doc = validate_existing_file(args.reference_doc, "reference docx")
    require_python_docx()
    pandoc_exe = require_pandoc()

    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = build_pandoc_command(
        pandoc_exe=pandoc_exe,
        input_path=input_path,
        reference_doc=reference_doc,
        output_path=output_path,
        resource_paths=args.resource_path,
        extra_args=args.pandoc_arg,
    )
    run_pandoc(command)

    table_count, warnings = normalize_docx_tables(
        docx_path=output_path,
        table_style=args.table_style,
        font_name=args.font_name,
        font_size=args.font_size,
    )
    summary = ExportSummary(
        input_path=input_path,
        reference_doc=reference_doc,
        output_path=output_path,
        table_count=table_count,
        warnings=warnings,
    )
    if args.log:
        write_log(args.log, summary)
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        summary = export_docx(args)
    except ExportError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(summary.to_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
