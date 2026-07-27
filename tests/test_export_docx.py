from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "export_docx.py"


def load_export_module():
    spec = importlib.util.spec_from_file_location("export_docx", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_pandoc_command_includes_template_output_and_resource_path():
    export_docx = load_export_module()

    command = export_docx.build_pandoc_command(
        pandoc_exe="pandoc",
        input_path=Path("report.md"),
        reference_doc=Path("template.docx"),
        output_path=Path("report.docx"),
        resource_paths=[Path("."), Path("images")],
        extra_args=["--toc"],
    )

    assert command[:2] == ["pandoc", "report.md"]
    assert "--standalone" in command
    assert "--reference-doc=template.docx" in command
    assert "-o" in command
    assert "report.docx" in command
    assert any(arg.startswith("--resource-path=") for arg in command)
    assert "--toc" in command


def test_validate_existing_file_reports_missing_path(tmp_path):
    export_docx = load_export_module()

    with pytest.raises(export_docx.ExportError) as excinfo:
        export_docx.validate_existing_file(tmp_path / "missing.md", "input Markdown")

    assert "Missing input Markdown" in str(excinfo.value)


def test_require_pandoc_reports_missing_dependency(monkeypatch):
    export_docx = load_export_module()
    monkeypatch.setattr(export_docx.shutil, "which", lambda name: None)

    with pytest.raises(export_docx.ExportError) as excinfo:
        export_docx.require_pandoc()

    assert "Pandoc was not found" in str(excinfo.value)


def test_normalize_docx_tables_formats_header_and_cells(tmp_path):
    pytest.importorskip("docx")
    from docx import Document
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT

    export_docx = load_export_module()
    docx_path = tmp_path / "table.docx"
    document = Document()
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Header A"
    table.cell(0, 1).text = "Header B"
    table.cell(1, 0).text = "Value A"
    table.cell(1, 1).text = "Value B"
    document.save(docx_path)

    table_count, warnings = export_docx.normalize_docx_tables(
        docx_path=docx_path,
        table_style="Table Grid",
        font_name="Arial",
        font_size=10.5,
    )

    assert table_count == 1
    assert warnings == []

    updated = Document(docx_path)
    updated_table = updated.tables[0]
    header_run = updated_table.cell(0, 0).paragraphs[0].runs[0]
    body_run = updated_table.cell(1, 0).paragraphs[0].runs[0]
    assert header_run.bold is True
    assert body_run.bold in (None, False)
    assert (
        updated_table.cell(0, 0).vertical_alignment
        == WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )
