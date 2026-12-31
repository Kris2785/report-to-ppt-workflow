# 运行说明

需要 Python 3.9 或更新版本，仅用标准库。在解压根目录打开终端。项目目录名称可自行替换，初始化只允许新目录。脚本不联网，不修改 PPTX。

    python 工具/init_project.py work
    python 工具/audit.py work
    python 工具/audit.py work final.pptx
    python check_pptx.py final.pptx --json review.json

第一步后先填写工作表，再运行后续命令。CSV 保留 UTF-8 编码和原始英文表头。建议使用表格编辑器，含换行和逗号的单元格保留正确引号。

- project.json 的 chapters 填按原顺序排列的章名字符串数组，minutes 填可用主讲分钟数或 null，research 为 true 时检查第二页动机，非研究项目可设 false。
- pages.csv 一页一行，按放映顺序。id 唯一，chapter 和登记章名一致，封面、目录和备查页可留空。role 用 cover、motivation、toc、method、model、result、conclusion、appendix 等。title 写实际标题，body 写上屏内容，封面可写副题。evidence 用竖线分隔证据 ID。visual 写完整绘图或组装规格，notes 写讲稿，seconds 为非负整数，备查页填 0。
- evidence.csv 一条依据一行。id 唯一，source 定位到文件与表格或原文，scope 写样本和限制。kind 为 pct 时依次填人数、有效分母及百分数，百分数不带百分号，保留想显示的小数位，按四舍五入核对。其他类型使用 text、mean、weighted 等，由人工核查。模型、结果、结论页要求有依据。
- assets.csv 与 changes.csv 供人工记录页 ID、素材路径、提示词、许可范围、修订反馈及受影响页，不参与自动判断。

audit 返回 1 表示有待核项。标题只在每页 XML 提取文字的前 160 字中查找，图片标题、对象次序和过长章节可能误报。请对照渲染页确认。工具不读取图中数字，也不验证引用真实性、图表缓存、实际遮挡和字体兼容。每次变更页序后重跑。
