# -*- coding: utf-8 -*-
"""生成《野生动物检测 · 结果展示》讲稿 Word。"""
import sys
sys.stdout.reconfigure(encoding="utf-8")

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r"E:\机挖实训\展示汇报\野生动物检测_结果展示_讲稿.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.2)
sec.left_margin = sec.right_margin = Cm(2.2)
st = doc.styles["Normal"]
st.font.name = "宋体"; st.font.size = Pt(11)
st._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
st.paragraph_format.space_after = Pt(0)


def cn(r, name="宋体"):
    r.font.name = name
    r._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def h(text, size=12, before=10, after=3):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(size); cn(r, "黑体")


def page_head(num, name, t0, t1):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(2)
    r = p.add_run("P%02d　%s" % (num, name)); r.bold = True; r.font.size = Pt(12)
    r.font.color.rgb = RGBColor(0xB2, 0x3A, 0x2E); cn(r, "黑体")
    r2 = p.add_run("　　[%s – %s]" % (t0, t1)); r2.bold = False; r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r2)


def say(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.first_line_indent = Pt(22)
    r = p.add_run(text); r.font.size = Pt(11); cn(r)


def tip(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    r = p.add_run("提示：" + text); r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r)


def bullets(items, size=10.5):
    for it in items:
        p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(1)
        r = p.add_run(it); r.font.size = Pt(size); cn(r)


def table(headers, rows, widths=None, size=9.5):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hd in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        p = c.paragraphs[0]; r = p.add_run(hd); r.bold = True; r.font.size = Pt(size); cn(r, "黑体")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]; r = p.add_run(v); r.font.size = Pt(size); cn(r)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if ri == 0:
            trPr.append(OxmlElement("w:tblHeader"))


title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_after = Pt(2)
r = title.add_run("野生动物检测 · 结果展示"); r.bold = True; r.font.size = Pt(18); cn(r, "黑体")
t2 = doc.add_paragraph(); t2.alignment = WD_ALIGN_PARAGRAPH.CENTER; t2.paragraph_format.space_after = Pt(2)
r = t2.add_run("讲稿（对应 10 页 PPT，约 6 分钟）"); r.font.size = Pt(13); cn(r, "黑体")
m = doc.add_paragraph(); m.alignment = WD_ALIGN_PARAGRAPH.CENTER; m.paragraph_format.space_after = Pt(8)
r = m.add_run("语速按 240 字/分钟估算；方括号内是建议时间点"); r.font.size = Pt(9)
r.font.color.rgb = RGBColor(0x59, 0x59, 0x59); cn(r)

p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
r = p.add_run("用法：正常讲 6 分钟；若只有 5 分钟，P2、P5 各压 15 秒（跳过“反例”那一句即可）；"
              "若要讲 8 分钟，P6、P7 各多讲一张图的具体场景。")
r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r)

# ---------------- P1 ----------------
page_head(1, "章节页「04 结果展示」", "0:00", "0:20")
say("这一部分是我们实训的结果展示。我按四个问题来讲：数据怎么来、模型怎么训、效果怎么样、哪里还会错——"
    "所有数字都来自我们自己的训练记录，不是引用论文。")
say("最终系统覆盖 7 类动物，mAP@0.5 是 0.922，并且支持按“加数据、重建数据集、训练”三步继续扩展新类别。")
tip("开场别说“我讲得不好”之类；直接报结论，评委更容易进入状态。")

# ---------------- P2 ----------------
page_head(2, "实验设置：数据与训练配置", "0:20", "0:55")
say("先看数据。我们的数据有三个来源：第一是比赛给的原数据集 2475 张，这些其实是“照片打印出来再翻拍”的图，类别是猴子、熊猫、狼；"
    "第二是我们自己补的真实照片，猴子 70 张、熊猫 24 张、狼 17 张；第三是从 COCO 里按类别抽的真实照片 314 张，用来扩展熊、斑马、大象、长颈鹿。")
say("另外我们加了 48 张没有动物的背景图当负样本，专门压“把树叶、石头当成动物”的误检。")
say("训练用 YOLOv8s，输入 640，batch 16，SGD 加余弦退火，跑 100 轮，早停 20 轮；单卡 5060，单轮大概 20 秒。"
    "划分是 train 2079、val 260、test 259，划分结果存在 splits.json 里，以后重建数据集旧图不会乱跑。")
tip("“翻拍”这个词评委可能追问，一句话解释：就是拿着打印的动物照片在房间里拍，背景是桌子和积木。")

# ---------------- P3 ----------------
page_head(3, "训练过程：损失与 mAP 曲线", "0:55", "1:35")
say("这张是训练曲线。红线是 mAP@0.5，灰线是 mAP@0.5:0.95，绿虚线是框回归损失。")
say("前 20 轮涨得最快，mAP@0.5 从 0.45 到 0.79，box loss 从 1.23 降到 0.64；第 20 到 60 轮进入精调，"
    "严格指标从 0.49 升到 0.66。第 54 轮 mAP@0.5 到 0.919，第 93 轮最好 0.922，最后 20 轮波动不到 0.02，没有过拟合。")
say("这里有一个我们踩过的坑：一开始想在老模型上小步微调来加熊猫数据，结果狼的置信度从 0.60 直接掉到 0，"
    "因为模型“学新忘旧”。最后改成全量数据从头训练，7 个类才一起提升。")
tip("这段是加分项：主动讲失败尝试，比只报好看的数字更可信。")

# ---------------- P4 ----------------
page_head(4, "整体指标：mAP 与分类别 AP", "1:35", "2:20")
say("这是最终指标。整体 mAP@0.5 是 0.922，mAP@0.5:0.95 是 0.706。")
say("分类别看，猴子、熊猫、狼的 AP@0.5 都是 1.000，严格指标在 0.75 到 0.87，其中狼 0.874 是七类里最高的——"
    "说明不只是“检出来”，框的位置也够准。")
say("扩展的四类里，熊 0.941、长颈鹿 0.933 比较好，大象 0.757、斑马 0.824 偏低，主要原因是样本少，每类只有 49 到 96 张，不是模型结构的问题。")
say("右边这张是归一化混淆矩阵。可以看到错误主要落在 background 这一列，也就是漏检，没有出现猴子判成熊猫这种严重混淆，说明类间区分度是够的。")
tip("如果被问“为什么核心三类都接近 1”，答：验证集里这三类的场景相对固定，真正难的是暗光、远距，放在 P8 讲。")

# ---------------- P5 ----------------
page_head(5, "迭代对比：六次版本", "2:20", "3:05")
say("这张图是我们六次迭代的对比。左边柱状图是每个版本的 mAP，右边表格是每一步改了什么。")
say("顺序不是随便堆模块，而是“先扩类、再修域、后补数据”：ext7 用 COCO 数据把 3 类扩到 7 类；ext7r 加真实照片和负样本，解决翻拍域的问题；"
    "ext_rw3 把 914 张翻拍狼筛成 120 张最清晰的，再配真实狼；ext_full 改成全量从头训练；最后 ext_monkey 补了 56 张猴子真实照片。")
say("中间也做过反例：把熊猫和猴子各缩到 120 张，结果真实狼从 0.60 掉到 0.01。这反过来说明，数据量不是主要矛盾，覆盖到的场景才是。")
say("每一版的改动、轮次和指标都记在实验记录里，可以复现。")
tip("5 分钟版：删掉“中间也做过反例”这一句，直接讲最后两版。")

# ---------------- P6 ----------------
page_head(6, "检测效果：核心三类", "3:05", "3:45")
say("下面看实际检测效果。这三张都是真实照片，不是训练集的翻拍图。")
say("左边猴子，晴天、树枝背景，置信度 0.96，框贴着身体轮廓；中间熊猫是监控视角，目标只占画面十分之一左右，置信度 0.96；"
    "右边灰狼，绿色灌木背景，置信度 0.89。")
say("特别说下熊猫这张：早期版本会把它判成熊或者大象，我们补了 11 张森林熊猫的真实照片之后才修好，现在稳定输出 panda。"
    "狼是七类里数据最少的，只有 120 张精选翻拍加 17 张真实照片，还能稳定检出。")
tip("讲图时用手或激光笔指框，不要只说“效果不错”。")

# ---------------- P7 ----------------
page_head(7, "检测效果：扩展四类", "3:45", "4:25")
say("这四类是扩展出来的：熊、斑马、大象、长颈鹿。它们不是手工标的，是从 COCO val2017 里按类别抽的，"
    "只保留画面里全是目标类、没有其他类干扰的图，直接用官方标注转成 VOC，所以标注质量有保证。")
say("每类样本量分别是 49、80、89、96 张。数量不多，但都是真实自然场景，和核心三类的翻拍数据正好互补。")
say("扩展机制很简单：类别顺序写在 classes.json，新类只追加、旧类 id 不变，所以加一类不用改代码，"
    "只要“放图片、建数据集、训练”三步——这条链路我们可以现场演示。")
tip("如果评委问“能识别多少种”，答：机制上没有上限，瓶颈是每类至少要有 50 到 100 张带标注的图。")

# ---------------- P8 ----------------
page_head(8, "失败案例", "4:25", "5:10")
say("这一页讲模型会在哪里出错，我们认为比只讲成绩更重要。")
say("第一个案例：暗光下的猕猴，手机视频帧、红土背景，模型给出的是熊 0.17，始终没有猴子的候选；同一只猴子在正常光线下置信度 0.9 以上。"
    "说明它对“低照度加强色偏”这种组合没有覆盖。")
say("第二个案例是远距森林熊猫，早期判成熊 0.80、大象 0.51，补了 11 张真实照片之后现在是熊猫 0.91——这类“补数据就能修”的问题，是最值得优先做的。")
say("从混淆矩阵看，斑马漏检 104 次、长颈鹿 86 次、大象 60 次、熊 25 次，全部落在 background；狼只漏了 1 次。漏检量和训练样本量明显负相关。")
say("总结原因：训练数据以近距、主体大、光线均匀为主，远距、暗光、强纹理背景属于分布外输入，模型会退而求其次，倒向它见过的“真实照片类”。")
tip("主动讲局限，评委反而不会再追着问；讲完立刻接下一页的改进方向。")

# ---------------- P9 ----------------
page_head(9, "结论", "5:10", "5:50")
say("最后总结。做到的部分：七类检测，mAP@0.5 是 0.922；同一份数据训练，翻拍和真实照片两种域都能检出；类别可扩展，加数据就行；"
    "推理链是完整的，一张图进去、弹窗出带框结果，默认不落盘。")
say("没做到的部分：暗光、远距的小目标还不稳；扩展类样本少，严格指标偏低；过采样会让验证指标偏乐观，需要更多独立真实图复核；还没做端侧部署和耗时评测。")
say("三条结论：第一，数据域比数据量重要；第二，全量从头训练比小步微调稳；第三，扩展成本低，三步就能加一类。")
say("下一步优先级：先补难例，也就是暗光、远距、遮挡，收益最大成本最低；再把扩展类补到 200 张以上；最后做模型压缩和 ONNX 导出。")

# ---------------- P10 ----------------
page_head(10, "致谢", "5:50", "6:00")
say("我们的汇报到这里，谢谢各位老师，欢迎提问。")

# ---------------- 时间表 ----------------
h("附一：时间控制表")
table(["页", "内容", "起止", "时长"], [
    ["P1", "章节页", "0:00–0:20", "20 s"],
    ["P2", "数据与配置", "0:20–0:55", "35 s"],
    ["P3", "训练曲线", "0:55–1:35", "40 s"],
    ["P4", "整体指标", "1:35–2:20", "45 s"],
    ["P5", "迭代对比", "2:20–3:05", "45 s"],
    ["P6", "核心三类效果", "3:05–3:45", "40 s"],
    ["P7", "扩展四类效果", "3:45–4:25", "40 s"],
    ["P8", "失败案例", "4:25–5:10", "45 s"],
    ["P9", "结论", "5:10–5:50", "40 s"],
    ["P10", "致谢", "5:50–6:00", "10 s"],
], [1.4, 5.0, 4.2, 2.4])

# ---------------- Q&A ----------------
h("附二：可能被问到的问题")
table(["问题", "回答要点"], [
    ["为什么用 YOLOv8 不用 YOLO11？",
     "v8 权重可从 ModelScope 稳定获取、生态成熟；本任务 v8s 已到 0.922，v11 提升不明显；代码模型无关，换 v11 只改 --model。"],
    ["mAP 0.922 是不是因为数据太简单？",
     "验证集里核心三类场景确实偏固定；难例（暗光、远距）单独在 P8 说明，且不回避失败。"],
    ["为什么狼不用原始翻拍数据？",
     "914 张翻拍狼与真实狼域差异太大，混在一起会互相拉低；筛 120 张最清晰的再加真实照片，真实狼从检不出提升到 0.60。"],
    ["过采样会不会导致验证集泄漏？",
     "会，同一张图复制 5 份可能分到 train 和 val；所以 mAP 只作参考，真实图实测更可信，这一点写进了局限。"],
    ["扩展一类具体怎么做、需要多少数据？",
     "图片 + VOC xml 放入目录 → build_dataset.py --extra → train.py --model 上次 best.pt；每类 50–100 张起步，200 张以上更稳。"],
    ["暗光猴子怎么解决？",
     "补暗光、远距、红土背景这类难例；也可做低照度增强或红外数据，代价是需要重新标注。"],
    ["推理速度和部署？",
     "GPU 单图前向 2.3 ms，端到端约 15–20 ms；端侧未做，下一步是 ONNX 导出和量化评测。"],
    ["和 COCO 预训练模型什么关系？",
     "只用它做过辅助标框（猴/狼被认成 bear/dog，但框位置可用），最终推理用我们自己的 7 类模型。"],
], widths=[5.0, 11.0])

doc.save(OUT)
print("saved:", OUT)
