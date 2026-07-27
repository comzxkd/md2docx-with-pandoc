# md2docx-with-pandoc

`md2docx-with-pandoc` 是一个面向 Agent 的可复用 Skill，用于指导 Agent 将 Markdown 文档基于用户指定的 Word 模板转换为格式规范、可阅读的 `.docx` 文档。

它不是一个只执行命令的机械转换器。Agent 负责确认输入、通读 Markdown、审查内容和格式问题，并进行必要的定点编辑；Pandoc 负责 Markdown 到 Word 的转换；`python-docx` 负责导出后的表格整理与结果验证。

## 适用场景

- 用户提供 Markdown 文档和自定义 `.docx` 模板，需要生成正式 Word 文档
- 导出前需要清理 Markdown 中不适合出现在 Word 里的格式痕迹
- 需要统一标题编号、检查章节编号连续性和处理 Markdown 分隔线
- 需要对 Word 表格做保守的样式、边框、对齐和表头处理
- 需要按顺序处理多个 Markdown 文件或一个 Markdown 文件夹

## Skill 入口

Agent 使用本 Skill 时，应首先读取 `SKILL.md`，并按照其中的任务列表逐步执行。`SKILL.md` 是本项目的主要行为规范，包含：

- 标准化输入确认：输入 Markdown、Word 模板、输出位置、资源路径和表格样式
- Agent 主导的 Markdown 预检：全文阅读、问题定位、定点编辑和用户确认边界
- 标题编号规范：使用“`1 标题`”“`1.1 标题`”的阿拉伯数字层级编号，并检查跳号、重复和回退
- Markdown 分隔线审查：根据上下文删除视觉分隔线，或转换为章节分页语义
- 单文件和多文件的严格任务顺序
- Pandoc 导出、`python-docx` 表格整理和 `.docx` 验证
- 成功后清理 clean Markdown、预检摘要和导出日志，最终只交付 `.docx`

不同 Agent 的 Skill 加载目录和任务工具名称可能不同，但应保留本目录结构，并将 `SKILL.md` 作为指令入口加载。`agents/openai.yaml` 是可选的 Agent 界面元数据，不是核心流程的唯一依赖。

## 工作分工

| 角色 | 负责内容 |
| --- | --- |
| Agent | 输入确认、全文审阅、问题清单、语义判断、定点编辑、用户确认和任务推进 |
| Pandoc | 根据 `reference-doc` 模板将 Markdown 转换为 Word |
| `python-docx` | 对导出后的表格进行保守格式整理并检查文档是否可读取 |
| 本 Skill | 提供标准流程、审查准则、反例、边界和验证要求 |

语义性预处理不应默认通过正则或批量清洗脚本完成。能通过阅读全文和定位修改解决的问题，应由 Agent 直接编辑临时 clean copy；脚本只用于确定性转换、重复验证和统计。

## 强制执行流程

单个 Markdown 文件必须按以下顺序执行：

1. 确认输入契约
2. 通读并预检 Markdown
3. 创建临时 clean copy，并进行必要的定点编辑
4. 使用 Pandoc 和用户模板导出 `.docx`
5. 使用 `python-docx` 验证文档和表格
6. 清理临时文件、预检摘要和日志
7. 向用户报告最终 `.docx`

多个 Markdown 文件或文件夹输入时，必须逐个完成一份文件的完整流程后，再开始下一份文件。不得把所有文件先扫描后批量导出，也不得跳过某个文件的输入确认或预检步骤。

## 目录结构

```text
md2docx-with-pandoc/
├─ SKILL.md                         # Agent 必须加载的主指令
├─ README.md                        # 项目和使用说明
├─ .gitignore
├─ agents/
│  └─ openai.yaml                   # 可选的 Agent 界面元数据
├─ references/
│  ├─ markdown-docx-preflight.md    # Markdown 预检准则和反例
│  └─ pandoc-docx-workflow.md       # Pandoc、模板和表格工作流说明
├─ scripts/
│  └─ export_docx.py                # 导出与表格后处理脚本
└─ tests/
   └─ test_export_docx.py           # 脚本测试
```

## 依赖

- Python 3.10+
- [Pandoc](https://pandoc.org/)
- `python-docx`
- `pytest`（用于运行测试）

安装 Python 依赖：

```bash
python -m pip install python-docx pytest
```

## 命令示例

完成 Agent 预检并生成 clean copy 后，可运行：

```bash
python scripts/export_docx.py \
  --input report.md \
  --reference-doc template.docx \
  --output report.docx \
  --resource-path . \
  --table-style "Table Grid"
```

有多个图片或资源目录时，重复使用 `--resource-path`。需要目录、引用文献等 Pandoc 参数时，重复使用 `--pandoc-arg`。

## 输出约定

成功导出并验证后，默认只保留最终 `.docx`。以下内容均为临时成果，除非导出失败、需要调试或用户明确要求，否则应删除：

- clean Markdown
- 预检摘要
- 导出日志

原始 Markdown 和用户提供的 Word 模板默认不覆盖、不改写。

## 验证

运行 Skill 自带测试：

```bash
python -m pytest tests/test_export_docx.py -v
```

发布或更新 Skill 前，还应使用 Skill Creator 的校验工具检查目录和元数据格式。

