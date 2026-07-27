# Markdown Docx Preflight

## 目标

在 Pandoc 转换前，先以“报告编辑审校员”的视角检查 Markdown。目标是让导出的 Word 文档更像正式交付稿，而不是机械保留 Markdown 阅读习惯。

预检只整理表达形式，不改变事实内容。专利号、日期、申请人、技术结论、风险判断、数据表内容等不得擅自改写。

## 角色分工

- agent 是报告编辑审校员：负责通读、判断、定位问题、定点修改或提出修改建议。
- skill 是审校标准和反例库：提供哪些问题该看、怎么判断、什么时候应保留或提示用户确认。
- 脚本是转换器和验证器：负责 Pandoc 导出、docx 表格后处理、统计残留模式、检查依赖和输出文件，不负责替代编辑判断。

不要默认编写正则清洗器或批量改写脚本来完成语义性预处理。能通过阅读全文和定点修改解决的问题，应由 agent 直接在 clean copy 中修改；脚本只在需要重复验证、统计数量或执行确定性转换时使用。

## 基本流程

1. 通读原始 Markdown，识别标题、分隔线、表格、列表、图片、状态符号、草稿痕迹和章节编号问题。
2. 列出问题清单，尽量包含位置、问题、建议动作和理由；不要先跳到脚本实现。
3. 将问题分为“可直接改”“需用户确认”“仅提示风险”三类。
4. 如需改动，生成临时 clean copy，例如 `*.tmp.clean.md`，不要覆盖原文，除非用户明确要求。
5. 对可直接改的问题进行定点修改；对不确定结构问题，在预检摘要中提示。
6. 修改后再用工具做验证，例如检查残留 `---`、标题编号格式、编号连续性、表格数量和 Pandoc 导出结果。
7. 导出前在工作记录或简短摘要中说明修改、保留和建议人工确认的事项；默认不要把预检摘要作为最终文件交付。
8. docx 验证成功后，删除临时 clean copy、预检摘要文件和导出日志；最终交付物只保留 docx。

问题清单可使用以下格式：

```text
line/section | issue | action | reason
L42          | "一、" heading number | change to "1 " | formal Word heading numbering
L88          | heading jumps 2.1 -> 2.3 | ask/flag | possible deleted section
L120         | --- before chapter heading | convert/propose page break | chapter boundary
```

## 临时成果与测试轮次隔离

对同一目录中的多轮测试，必须避免被旧输出带偏：

- 每一轮都从原始 Markdown 开始生成新的 clean copy，不要把上一轮 `*.clean.md` 当成本轮输入。
- 使用带轮次含义的临时输出名，例如 `*.skilltest2.tmp.clean.md`、`*.skilltest2.docx`、`*.skilltest2.tmp.preflight.txt`。
- 旧 clean 文件只能在完成本轮独立判断后作为对照参考，不要先照抄旧文件的处理结果。
- 预检摘要可以先写入临时文件或工作记录，并记录本轮方法，例如“agent-led editorial preflight; no regex/bulk cleanup script was written for semantic edits”。
- 本轮 docx 验证成功后，删除临时 clean、临时预检摘要和导出日志；不要把这些文件作为最终成果留给用户。
- 如果本轮发现 skill 还缺少准则，先把准则补进 skill 或 reference，再用新文档验证。

## 标题编号规范

正式 Word 报告的标题编号统一为“阿拉伯数字层级编号 + 一个半角空格 + 标题文本”。

推荐格式：

```markdown
## 1 检索结果总览
## 2 固定料仓 + 运动探头
### 2.1 已发现的最接近专利
### 2.2 核心区别
### 2.3 风险评级
#### 2.3.1 授权风险
```

避免格式：

```markdown
## 一、固定料仓 + 运动探头
## 一 固定料仓 + 运动探头
## 1、固定料仓 + 运动探头
## 1	固定料仓 + 运动探头
## 六、⑥ 模块化分布式底座系统
```

可直接整理的情况：

```markdown
## 一、固定料仓 + 运动探头
```

整理为：

```markdown
## 1 固定料仓 + 运动探头
```

```markdown
## 六、⑥ 模块化分布式底座系统
```

整理为：

```markdown
## 6 模块化分布式底座系统
```

```markdown
### 6.1 检索结果
```

保留为：

```markdown
### 6.1 检索结果
```

不要改表格中的编号：

```markdown
| ⑥ | 模块化分布式底座系统 | 无风险 |
```

这里的 `⑥` 是数据内容，不是标题编号。

## 标题编号连续性检查

预检时检查标题编号是否连续、是否回退、是否重复。

应提示的问题：

```markdown
## 1 项目概况
## 3 技术方案
```

提示：一级标题从 `1` 跳到 `3`，疑似缺少 `2` 或删除章节后未更新编号。

```markdown
### 2.1 检索结果
### 2.3 风险评级
```

提示：`2.2` 缺失，疑似小节编号不连续。

```markdown
## 10 更新后的综合风险评估矩阵
## 9 需要持续关注的动态专利
```

提示：一级标题编号从 `10` 回退到 `9`，应人工确认章节顺序。

处理边界：

- 明确的中文编号、圈号编号可整理为阿拉伯数字编号。
- 编号不连续、重复或回退时，不要静默重排全文。
- 如果上下文非常明确，可以提出建议改法，但必须写进预检摘要。

## 分隔线处理

Markdown 中的 `---` 经常只是视觉分隔，不一定适合进入 Word。

按上下文判断：

```markdown
---
## 2 固定料仓 + 运动探头
```

可考虑转为 Word 分页语义，尤其是后面是一级或二级主章节。

```markdown
---
### 2.2 核心区别
```

通常删除，不建议强制分页，因为这更像小节内视觉分隔。

```markdown
---
> 总结：...
```

通常删除，除非用户明确希望总结另起一页。

不要把所有 `---` 机械转分页，也不要全部删除。记录处理数量和判断依据。

## 状态符号与口语化标记

根据报告正式程度处理 emoji、星级、勾叉、颜色状态。

示例：

```markdown
### 2.3 风险评级：🟢 无风险
```

可整理为：

```markdown
### 2.3 风险评级：无风险
```

表格中如 `✅ 无冲突`、`⭐⭐⭐⭐` 可按用户偏好保留或转为文字。若未确认，优先保留，并在预检摘要中提示“存在状态符号，建议确认是否正式化”。

## 表格保护规则

表格是数据，不要为了标题编号规则而改表格内容。

不要擅自改：

- 表格中的 `①②③`
- 专利号，例如 `CN115339819A`
- 日期、状态、申请人、风险结论
- 技术方案描述

可提示的问题：

- 表格列数很多，Word 中可能过宽。
- 表头为空。
- 表格内有大量 emoji 或星级符号。
- 同类表格字段命名不一致。

## 草稿痕迹检查

查找并提示：

- `TODO`
- `待补充`
- `这里补`
- `草稿`
- `暂定`
- HTML 注释
- 明显给作者自己的提示语

只有在明显是草稿标记时才删除；否则提示用户确认。

## 预检摘要模板

导出前可以在工作记录或临时文件中保留简短摘要：

```text
Markdown Preflight Summary
- Heading numbering: normalized to "1 Title / 1.1 Title"
- Heading sequence issues: 2 suspected gaps, 1 backward jump
- Horizontal rules: 12 converted or proposed as page breaks, 3 removed as visual separators
- Symbols: emoji/status markers found; kept unless clearly decorative
- Tables: 20 tables preserved; data content not changed
- Temp clean file: path/to/report.tmp.clean.md
- Needs review: section order around chapters 9 and 10
```

如果没有生成 clean copy，也要在工作记录中说明：

```text
No clean copy generated; source Markdown was already suitable for export.
```

这些摘要默认不作为最终成果交付。成功导出并验证 docx 后，应清理摘要文件；失败或用户要求复盘时才保留。

## 判断原则

- 读者体验优先，但事实内容不可损坏。
- 明确格式问题可改，不确定结构问题要提示。
- 修改越智能，记录越清楚。
- 保留原始 Markdown，可追溯、可复查。
- agent 先做编辑判断，脚本只辅助验证和转换。
- 能通过阅读和定点修改完成的，不要先写正则清洗器。
