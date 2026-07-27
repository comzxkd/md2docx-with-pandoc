# md2docx-with-pandoc

将 Markdown 文档转换为格式较规范的 Word `.docx`，核心流程基于 Pandoc 的 `reference-doc` 模板机制，并使用 `python-docx` 对表格做保守后处理。

## 功能概览

- 使用用户提供的 `.docx` 模板控制 Word 样式
- 在导出前执行 agent 主导的 Markdown 预检与清理
- 统一标题编号格式并检查编号连续性
- 按上下文处理 Markdown 分隔线
- 对导出后的 Word 表格执行保守格式整理
- 支持单文件和多文件顺序处理

## 目录结构

```text
md2docx-with-pandoc/
├─ SKILL.md
├─ README.md
├─ .gitignore
├─ agents/
│  └─ openai.yaml
├─ references/
│  ├─ markdown-docx-preflight.md
│  └─ pandoc-docx-workflow.md
├─ scripts/
│  └─ export_docx.py
└─ tests/
   └─ test_export_docx.py
```

## 依赖

- Python 3.10+
- [Pandoc](https://pandoc.org/)
- `python-docx`
- `pytest`（用于测试）

安装 Python 依赖示例：

```bash
python -m pip install python-docx pytest
```

## 命令示例

```bash
python scripts/export_docx.py \
  --input report.md \
  --reference-doc template.docx \
  --output report.docx \
  --resource-path . \
  --table-style "Table Grid"
```

## 工作原则

- 原始 Markdown 和模板文件默认不直接改写
- 预处理优先由 agent 基于全文语义做定点编辑
- 脚本用于导出、表格整理和结果验证，不替代编辑判断
- 成功导出后默认只保留最终 `.docx`

## 测试

```bash
python -m pytest tests/test_export_docx.py -v
```

## 适用场景

- 基于现有 Word 模板批量生成正式文档
- 需要在导出前清理 Markdown 中不适合进入 Word 的格式痕迹
- 需要尽量保持表格在 Word 中可读、规整
