# -*- coding: utf-8 -*-
"""生成《野生动物目标检测 · 结果展示》PPT（仿示例组的结果部分）。"""
import os

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = r"D:\PyCharm\deeplearn\wildlife_detection"
FIG = os.path.join(ROOT, "docs", "deck_figs")
RUN = os.path.join(ROOT, "runs", "ext_monkey")
OUT = r"E:\机挖实训\展示汇报\野生动物检测_结果展示.pptx"

BG = RGBColor(0xFA, 0xF6, 0xEC)
INK = RGBColor(0x1A, 0x1A, 0x1A)
BRICK = RGBColor(0xB2, 0x3A, 0x2E)
GREY = RGBColor(0x6B, 0x62, 0x57)
LINE = RGBColor(0xD8, 0xCF, 0xBC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SAND = RGBColor(0xE9, 0xE2, 0xD0)

W, H = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def cn(run, name="SimHei"):
    from pptx.oxml.ns import qn
    from lxml import etree
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", name)


def new_slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = BG
    return s


def box(s, x, y, w, h, fill=None, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(0.75)
    sh.shadow.inherit = False
    return sh


def text(s, x, y, w, h, blocks, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT,
         spacing=1.15, font="Microsoft YaHei"):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    if isinstance(blocks, str):
        blocks = [blocks]
    first = True
    for item in blocks:
        if isinstance(item, tuple):
            txt, opts = item
        else:
            txt, opts = item, {}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("after", 4))
        p.line_spacing = opts.get("spacing", spacing)
        r = p.add_run(); r.text = txt
        r.font.size = Pt(opts.get("size", size))
        r.font.bold = opts.get("bold", bold)
        r.font.color.rgb = opts.get("color", color)
        cn(r, opts.get("font", font))
    return tb


def header(s, kicker, title, page):
    text(s, 0.9, 0.45, 8.0, 0.3, kicker, size=12, color=GREY)
    text(s, 0.9, 0.75, 11.5, 0.6, title, size=28, color=INK, bold=True, font="SimHei")
    box(s, 0.92, 1.52, 1.1, 0.06, fill=BRICK)
    text(s, 12.2, 0.5, 0.7, 0.4, "%02d" % page, size=16, color=BRICK, bold=True, align=PP_ALIGN.RIGHT)


def footer(s):
    box(s, 0.9, 7.02, 11.55, 0.01, fill=LINE)
    text(s, 0.9, 7.08, 6.0, 0.3, "野生动物目标检测 · 结果展示", size=9, color=GREY)
    text(s, 7.6, 7.08, 4.8, 0.3, "机器学习与数据挖掘实训", size=9, color=GREY, align=PP_ALIGN.RIGHT)


def figure(s, path, x, y, w, h, caption=None):
    if not os.path.exists(path):
        return
    from PIL import Image
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    s.shapes.add_picture(path, Inches(x + (w - nw) / 2), Inches(y + (h - nh) / 2),
                         Inches(nw), Inches(nh))
    if caption:
        text(s, x, y + h + 0.06, w, 0.28, caption, size=9.5, color=GREY, align=PP_ALIGN.CENTER)


def table(s, x, y, w, rows, col_w, header_row=True, size=11, row_h=0.34):
    n_r, n_c = len(rows), len(rows[0])
    tb = s.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(w), Inches(row_h * n_r)).table
    for i, cw in enumerate(col_w):
        tb.columns[i].width = Inches(cw)
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.margin_left = Inches(0.08); cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if header_row and ri == 0:
                cell.fill.fore_color.rgb = SAND
            else:
                cell.fill.fore_color.rgb = WHITE
            tf = cell.text_frame
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci else PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(size)
            r.font.bold = header_row and ri == 0
            r.font.color.rgb = INK
            cn(r, "Microsoft YaHei")
    return tb


# ---------------- P1 章节页 ----------------
s = new_slide()
text(s, 1.0, 2.0, 3.0, 1.2, "04", size=72, color=BRICK, bold=True, font="SimHei")
text(s, 1.05, 3.35, 9.0, 0.8, "结果展示", size=44, color=INK, bold=True, font="SimHei")
box(s, 1.08, 4.25, 2.2, 0.06, fill=BRICK)
text(s, 1.05, 4.45, 10.0, 0.5, "野生动物目标检测 · YOLOv8 七类检测系统", size=18, color=GREY)
text(s, 1.05, 5.15, 11.0, 0.4,
     "数据集构建  ·  模型训练  ·  指标对比  ·  检测效果  ·  失败案例分析",
     size=13, color=GREY)
footer(s)

# ---------------- P2 实验设置 ----------------
s = new_slide()
header(s, "4.1 实验设置", "数据与训练配置", 2)
table(s, 0.9, 1.85, 5.6, [
    ["类别", "数据来源", "训练框"],
    ["monkey", "翻拍 + 真实照片 70 张", "963"],
    ["panda", "翻拍 + 真实照片 24 张", "669"],
    ["wolf", "精选翻拍 120 + 真实 17 张", "162"],
    ["bear", "COCO 真实照片", "49"],
    ["zebra", "COCO 真实照片", "220"],
    ["elephant", "COCO 真实照片", "199"],
    ["giraffe", "COCO 真实照片", "190"],
], [1.0, 2.9, 1.2], size=10, row_h=0.36)
table(s, 7.0, 1.85, 5.4, [
    ["配置", "取值"],
    ["模型", "YOLOv8s（检测头 7 类）"],
    ["输入 / batch", "640×640 / 16"],
    ["优化器 / 学习率", "SGD，余弦退火，lr0=0.01"],
    ["训练轮次", "100 epoch（早停 patience=20）"],
    ["数据增强", "Mosaic / MixUp / HSV / 随机翻转"],
    ["硬件", "RTX 5060 Laptop 8 GB"],
    ["数据划分", "train 2079 / val 260 / test 259"],
], [1.5, 3.9], size=10, row_h=0.4)
text(s, 0.9, 5.35, 11.6, 0.9,
     [("数据要点：", {"bold": True, "size": 12, "color": BRICK}),
      ("原始数据是“照片里的照片”（打印后翻拍），与真实场景差异大；因此按类补充真实照片，"
       "并对 wolf 只保留 120 张最清晰的翻拍图，避免域偏移。", {"size": 11.5})])
footer(s)

# ---------------- P3 训练过程 ----------------
s = new_slide()
header(s, "4.2 训练过程", "损失与 mAP 曲线", 3)
figure(s, os.path.join(FIG, "curves.png"), 0.9, 1.85, 7.6, 3.55,
       "图 4-1  mAP@0.5 / mAP@0.5:0.95 与 box loss 曲线")
text(s, 8.8, 1.9, 3.7, 3.4, [
    ("收敛情况", {"bold": True, "size": 13, "color": BRICK}),
    "前 20 轮 mAP 快速爬升（0.45→0.79），box loss 从 1.23 降到 0.64。",
    "第 54 轮达到 mAP@0.5 = 0.919，第 93 轮最好 0.922。",
    "后 20 轮指标波动 <0.02，训练稳定，未见过拟合。",
], size=11)
box(s, 0.9, 5.65, 11.6, 0.9, fill=WHITE, line=LINE)
text(s, 1.05, 5.78, 11.3, 0.7,
     "结论：从头训练（不用增量微调）比“老模型上继续训”更稳——之前微调版本在加熊猫数据后 wolf 置信度从 0.60 掉到 0，"
     "从头训练则 7 类同步提升。", size=11)
footer(s)

# ---------------- P4 整体指标 ----------------
s = new_slide()
header(s, "4.3 整体指标", "最终模型 mAP 与分类别 AP", 4)
table(s, 0.9, 1.9, 6.3, [
    ["类别", "AP@0.5", "AP@0.5:0.95"],
    ["monkey", "1.000", "0.791"],
    ["panda", "1.000", "0.751"],
    ["wolf", "1.000", "0.874"],
    ["bear", "0.941", "0.719"],
    ["zebra", "0.824", "0.578"],
    ["elephant", "0.757", "0.560"],
    ["giraffe", "0.933", "0.673"],
    ["全部", "0.922", "0.706"],
], [1.6, 2.3, 2.4], size=11, row_h=0.4)
for i, (val, label, color) in enumerate([
        ("0.922", "mAP@0.5", BRICK), ("0.706", "mAP@0.5:0.95", GREY)]):
    x = 7.6 + i * 2.5
    box(s, x, 1.95, 2.2, 1.25, fill=WHITE, line=LINE)
    text(s, x, 2.05, 2.2, 0.6, val, size=26, color=color, bold=True, align=PP_ALIGN.CENTER)
    text(s, x, 2.72, 2.2, 0.35, label, size=10, color=GREY, align=PP_ALIGN.CENTER)
figure(s, os.path.join(RUN, "confusion_matrix_normalized.png"), 7.55, 3.55, 4.6, 2.95,
       "图 4-2  归一化混淆矩阵（对角线越亮越好）")
text(s, 7.55, 6.72, 4.7, 0.3, "扩展类（bear/zebra/elephant）样本少，AP 略低。", size=9.5, color=GREY)
footer(s)

# ---------------- P5 迭代对比 ----------------
s = new_slide()
header(s, "4.4 迭代对比", "六次版本迭代：每一步改了什么", 5)
figure(s, os.path.join(FIG, "exp_compare.png"), 0.9, 1.75, 7.7, 3.35,
       "图 4-3  各版本验证集 mAP 对比")
rows = [
    ["版本", "改动", "结果"],
    ["base3", "3 类翻拍数据", "1.000 / 0.685"],
    ["ext7", "+COCO 4 类", "0.861 / 0.590"],
    ["ext7r", "+真实照片 44 张 +负样本", "0.868 / 0.599"],
    ["ext_rw3", "+精选翻拍狼 120 张", "0.863 / 0.608"],
    ["ext_full", "全量从头训练", "0.919 / 0.678"],
    ["ext_monkey", "+猴子真实照片 56 张", "0.922 / 0.706"],
]
table(s, 8.9, 1.8, 3.5, rows, [1.0, 1.5, 1.0], size=8.5, row_h=0.42)
text(s, 0.9, 5.35, 11.6, 1.2, [
    ("经验 1：", {"bold": True, "size": 11.5, "color": BRICK}),
    "数据域比数据量重要——把 914 张翻拍狼换成“120 精选翻拍 + 真实照片”，真实狼从检不出提升到 0.60。",
    ("经验 2：", {"bold": True, "size": 11.5, "color": BRICK}),
    "小步微调会“学新忘旧”，扩类后应从头训练或用极低学习率。",
], size=11)
footer(s)

# ---------------- P6 检测效果（核心三类） ----------------
s = new_slide()
header(s, "4.5 检测效果", "核心三类：monkey / panda / wolf", 6)
for i, (name, cap) in enumerate([
        ("det_monkey.jpg", "monkey"),
        ("det_panda.jpg", "panda"),
        ("det_wolf.jpg", "wolf")]):
    x = 0.9 + i * 4.0
    figure(s, os.path.join(FIG, name), x, 1.8, 3.7, 3.25)
    text(s, x, 5.12, 3.7, 0.3, cap, size=10, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.9, 5.55, 11.6, 1.2,
     "三类核心动物在真实照片上均能正确检出，置信度 0.89–0.96；"
     "翻拍数据（原始比赛数据集）同样稳定，说明模型对同一类别内两种拍摄域都有覆盖。", size=11.5)
footer(s)

# ---------------- P7 检测效果（扩展四类） ----------------
s = new_slide()
header(s, "4.5 检测效果", "扩展四类：bear / zebra / elephant / giraffe", 7)
for i, (name, cap) in enumerate([
        ("det_bear.jpg", "bear"),
        ("det_zebra.jpg", "zebra"),
        ("det_elephant.jpg", "elephant"),
        ("det_giraffe.jpg", "giraffe")]):
    x = 0.9 + i * 3.0
    figure(s, os.path.join(FIG, name), x, 1.8, 2.8, 2.45)
    text(s, x, 4.32, 2.8, 0.3, cap, size=10, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.9, 4.85, 11.6, 1.6,
     [("扩展方式：", {"bold": True, "size": 12, "color": BRICK}),
      ("从 COCO val2017 按类别抽取带官方标注的真实照片（每类 49–96 张），转成 VOC 后与主数据合并；"
       "类别顺序写入 classes.json，新类只追加，旧 class id 不变，因此可以持续扩展。", {"size": 11.5})])
footer(s)

# ---------------- P8 失败案例 ----------------
s = new_slide()
header(s, "4.6 失败案例", "模型会在哪里出错", 8)
figure(s, os.path.join(RUN, "confusion_matrix.png"), 0.9, 1.85, 5.2, 3.6,
       "图 4-4  混淆矩阵（绝对数量）")
text(s, 6.5, 1.85, 6.0, 3.9, [
    ("案例 1：暗光猕猴 → bear", {"bold": True, "size": 12.5, "color": BRICK}),
    "手机视频帧、暗光、红土背景，模型给出 bear 0.17，始终没有 monkey 候选；"
    "正常光线下的猴子置信度 0.9 以上。",
    ("案例 2：远距森林熊猫（已修复）", {"bold": True, "size": 12.5, "color": BRICK}),
    "早期版本判成 bear 0.80 / elephant 0.51；补充 11 张森林熊猫真实照片后，"
    "现在输出 panda 0.91。",
    ("原因归纳", {"bold": True, "size": 12.5, "color": BRICK}),
    "训练数据以“近距、主体大、光线均匀”为主；远距、暗光、强纹理背景属于分布外输入，"
    "模型会倒向最近的“真实照片类”。",
    ("混淆矩阵补充", {"bold": True, "size": 12.5, "color": BRICK}),
    "zebra 漏检 104 次、elephant 漏检 60 次，都落在 background；"
    "这两类样本量最少，是后续补数据的优先项。",
], size=11)
footer(s)

# ---------------- P9 结论 ----------------
s = new_slide()
header(s, "4.7 结论", "做到了什么、还没做到什么", 9)
text(s, 0.9, 1.85, 5.6, 4.4, [
    ("做到", {"bold": True, "size": 14, "color": BRICK}),
    "7 类动物检测，mAP@0.5 = 0.922，mAP@0.5:0.95 = 0.706；",
    "同一份数据训练，翻拍与真实照片两种域都能检出；",
    "类别可扩展：加数据 + 建数据集 + 训练三步，类别顺序与划分自动保持；",
    "一套轻量推理链：一张图输入，弹窗输出带框结果，不落盘。",
], size=11.5)
text(s, 7.1, 1.85, 5.4, 4.4, [
    ("没做到", {"bold": True, "size": 14, "color": BRICK}),
    "远距红外相机帧（小目标 + 低照度）仍不稳定；",
    "扩展类样本少（49–96 张），AP@0.5:0.95 偏低；",
    "过采样让验证集指标偏乐观，需更多独立真实图验证；",
    "未做端侧部署（ONNX / 量化）与速度评测。",
], size=11.5)
box(s, 0.9, 5.6, 11.6, 1.0, fill=WHITE, line=LINE)
text(s, 1.05, 5.75, 11.3, 0.8,
     "改进方向：按类别补充“难例”（暗光、远距、遮挡），用难例挖掘重新训练；对扩展类增加到 200 张以上；"
     "导出 ONNX 做端侧速度测试。", size=11)
footer(s)

# ---------------- P10 总结 ----------------
s = new_slide()
text(s, 1.0, 1.9, 11.2, 0.6, "谢谢", size=44, color=INK, bold=True, font="SimHei")
box(s, 1.03, 2.75, 2.2, 0.06, fill=BRICK)
text(s, 1.0, 3.0, 11.0, 1.2, [
    "野生动物目标检测 · YOLOv8 七类检测系统",
    "mAP@0.5 = 0.922　|　mAP@0.5:0.95 = 0.706　|　7 类可扩展",
], size=13, color=GREY)
text(s, 1.0, 4.4, 11.0, 0.5, "代码、数据、实验记录已整理在项目目录中，欢迎提问。", size=11, color=GREY)
footer(s)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides))
