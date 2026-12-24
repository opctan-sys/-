# -*- coding: utf-8 -*-
"""生成《野生动物目标检测 · 结果展示》PPT v2（带较完整文字说明）。"""
import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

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


def cn(run, name="Microsoft YaHei"):
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", name)


def new_slide():
    s = prs.slides.add_slide(BLANK)
    bg = s.background.fill
    bg.solid(); bg.fore_color.rgb = BG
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


def text(s, x, y, w, h, blocks, size=10.5, color=INK, bold=False,
         align=PP_ALIGN.LEFT, spacing=1.1, font="Microsoft YaHei", after=3):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    if isinstance(blocks, str):
        blocks = [blocks]
    first = True
    for item in blocks:
        txt, opts = item if isinstance(item, tuple) else (item, {})
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("after", after))
        p.line_spacing = opts.get("spacing", spacing)
        r = p.add_run(); r.text = txt
        r.font.size = Pt(opts.get("size", size))
        r.font.bold = opts.get("bold", bold)
        r.font.color.rgb = opts.get("color", color)
        cn(r, opts.get("font", font))
    return tb


def header(s, kicker, title, page):
    text(s, 0.9, 0.42, 8.0, 0.3, kicker, size=11.5, color=GREY)
    text(s, 0.9, 0.7, 11.5, 0.6, title, size=27, color=INK, bold=True, font="SimHei")
    box(s, 0.92, 1.45, 1.1, 0.055, fill=BRICK)
    text(s, 12.2, 0.45, 0.7, 0.4, "%02d" % page, size=16, color=BRICK, bold=True, align=PP_ALIGN.RIGHT)


def footer(s):
    box(s, 0.9, 7.06, 11.55, 0.008, fill=LINE)
    text(s, 0.9, 7.12, 6.0, 0.28, "野生动物目标检测 · 结果展示", size=8.5, color=GREY)
    text(s, 7.6, 7.12, 4.8, 0.28, "机器学习与数据挖掘实训", size=8.5, color=GREY, align=PP_ALIGN.RIGHT)


def figure(s, path, x, y, w, h, caption=None, cap_color=GREY):
    if not os.path.exists(path):
        return
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    s.shapes.add_picture(path, Inches(x + (w - nw) / 2), Inches(y + (h - nh) / 2),
                         Inches(nw), Inches(nh))
    if caption:
        text(s, x, y + h - 0.02, w, 0.26, caption, size=8.5, color=cap_color, align=PP_ALIGN.CENTER)


def table(s, x, y, w, rows, col_w, size=9, row_h=0.3):
    n_r, n_c = len(rows), len(rows[0])
    tb = s.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(w), Inches(row_h * n_r)).table
    for i, cw in enumerate(col_w):
        tb.columns[i].width = Inches(cw)
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.01); cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = SAND if ri == 0 else WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci else PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(size); r.font.bold = ri == 0
            r.font.color.rgb = INK
            cn(r)
    return tb


# ---------------- P1 ----------------
s = new_slide()
text(s, 1.0, 1.55, 3.0, 1.1, "04", size=66, color=BRICK, bold=True, font="SimHei")
text(s, 1.05, 2.85, 9.0, 0.7, "结果展示", size=40, color=INK, bold=True, font="SimHei")
box(s, 1.08, 3.7, 2.1, 0.055, fill=BRICK)
text(s, 1.05, 3.9, 10.5, 0.4, "野生动物目标检测 · YOLOv8 七类检测系统", size=16, color=GREY)
text(s, 1.05, 4.55, 11.2, 1.9, [
    "本部分围绕“数据怎么来、模型怎么训、效果怎么样、哪里还会错”四件事展开，所有指标均来自本次实训的实际训练结果。",
    "系统最终覆盖 7 类动物（monkey / panda / wolf / bear / zebra / elephant / giraffe），mAP@0.5 达到 0.922，"
    "并支持按“加数据 → 重建数据集 → 训练”三步继续扩展新类别。",
], size=11.5, spacing=1.25)
footer(s)

# ---------------- P2 ----------------
s = new_slide()
header(s, "4.1 实验设置", "数据与训练配置", 2)
table(s, 0.9, 1.7, 5.5, [
    ["类别", "数据来源", "训练框"],
    ["monkey", "翻拍 + 真实照片 70 张", "963"],
    ["panda", "翻拍 + 真实照片 24 张", "669"],
    ["wolf", "精选翻拍 120 + 真实 17 张", "162"],
    ["bear", "COCO 真实照片 49 张", "49"],
    ["zebra", "COCO 真实照片 80 张", "220"],
    ["elephant", "COCO 真实照片 89 张", "199"],
    ["giraffe", "COCO 真实照片 96 张", "190"],
], [0.95, 2.85, 1.0], size=8.5, row_h=0.31)
table(s, 6.9, 1.7, 5.5, [
    ["配置", "取值"],
    ["模型 / 参数量", "YOLOv8s，11.13 M"],
    ["计算量", "28.4 GFLOPs"],
    ["输入 / batch", "640×640 / 16"],
    ["优化器 / 学习率", "SGD + 余弦退火，lr0=0.01"],
    ["训练轮次", "100 epoch，早停 patience=20"],
    ["数据增强", "Mosaic / MixUp / HSV / 翻转"],
    ["硬件", "RTX 5060 Laptop 8 GB"],
], [1.45, 4.0], size=8.5, row_h=0.31)
text(s, 0.9, 4.35, 11.55, 2.5, [
    ("① 数据来源", {"bold": True, "size": 10, "color": BRICK}),
    "原始比赛数据集 2475 张（照片打印后翻拍的“照片里的照片”，含 monkey/panda/wolf）；自己补充的真实照片（monkey 70、panda 24、wolf 17）；"
    "从 COCO val2017 抽取的真实照片 314 张，用于扩展 bear/zebra/elephant/giraffe；另有 48 张无动物背景图作负样本。",
    ("② 预处理与划分", {"bold": True, "size": 10, "color": BRICK}),
    "图片统一缩放到 960×540，标注按 XML 原始尺寸归一化；train 2079 / val 260 / test 259，按类别分层抽样，"
    "划分写入 splits.json，重建数据集时旧图划分保持不变。",
], size=9.2, spacing=1.12)
text(s, 0.9, 5.95, 11.55, 0.4,
     "数据集总量 2598 张（含过采样副本）；每张图统一 960×540，训练时随机缩放/裁剪到 640×640。",
     size=9, color=GREY)
footer(s)

# ---------------- P3 ----------------
s = new_slide()
header(s, "4.2 训练过程", "损失与 mAP 曲线", 3)
figure(s, os.path.join(FIG, "curves.png"), 0.9, 1.65, 6.9, 3.35,
       "图 4-1  mAP@0.5 / mAP@0.5:0.95 与 box loss 曲线")
text(s, 8.05, 1.7, 4.4, 4.6, [
    ("收敛情况", {"bold": True, "size": 11, "color": BRICK}),
    "前 20 轮 mAP@0.5 从 0.45 升到 0.79，box loss 从 1.23 降到 0.64；第 20–60 轮进入精调，mAP@0.5:0.95 由 0.49 升到 0.66。",
    "第 54 轮 mAP@0.5 达到 0.919，第 93 轮最好 0.922；最后 20 轮波动小于 0.02，无 loss 反弹、无过拟合。",
], size=9.5, spacing=1.15)
box(s, 0.9, 5.15, 11.55, 1.0, fill=WHITE, line=LINE)
text(s, 1.05, 5.28, 11.25, 0.8, [
    ("结论：", {"bold": True, "size": 10, "color": BRICK}),
    ("从头训练（不用增量微调）比“老模型上继续训”更稳——之前微调版本在加熊猫数据后 wolf 置信度从 0.60 掉到 0，"
     "从头训练则 7 类同步提升。", {"size": 9.8}),
], spacing=1.12)
text(s, 0.9, 6.3, 11.55, 0.6,
     "推理速度：GPU 下单张图预处理 1.8 ms、前向 2.3 ms，含后处理端到端约 15–20 ms。",
     size=9.2, color=GREY)
footer(s)

# ---------------- P4 ----------------
s = new_slide()
header(s, "4.3 整体指标", "最终模型 mAP 与分类别 AP", 4)
table(s, 0.9, 1.7, 5.6, [
    ["类别", "AP@0.5", "AP@0.5:0.95"],
    ["monkey", "1.000", "0.791"],
    ["panda", "1.000", "0.751"],
    ["wolf", "1.000", "0.874"],
    ["bear", "0.941", "0.719"],
    ["zebra", "0.824", "0.578"],
    ["elephant", "0.757", "0.560"],
    ["giraffe", "0.933", "0.673"],
    ["全部", "0.922", "0.706"],
], [1.5, 2.0, 2.1], size=9.5, row_h=0.33)
for i, (val, label, color) in enumerate([("0.922", "mAP@0.5", BRICK), ("0.706", "mAP@0.5:0.95", GREY)]):
    x = 6.95 + i * 2.75
    box(s, x, 1.7, 2.5, 1.05, fill=WHITE, line=LINE)
    text(s, x, 1.76, 2.5, 0.55, val, size=23, color=color, bold=True, align=PP_ALIGN.CENTER)
    text(s, x, 2.33, 2.5, 0.3, label, size=9, color=GREY, align=PP_ALIGN.CENTER)
figure(s, os.path.join(RUN, "confusion_matrix_normalized.png"), 6.95, 2.95, 4.9, 3.0,
       "图 4-2  归一化混淆矩阵（对角线越亮越好）")
text(s, 0.9, 4.85, 5.75, 1.9, [
    ("怎么读这张表", {"bold": True, "size": 10, "color": BRICK}),
    "核心三类 AP@0.5 全为 1.000，AP@0.5:0.95 在 0.75–0.87，说明不仅检出、框得也准；wolf 的 0.874 为七类最高。",
    "扩展四类中 bear 0.941、giraffe 0.933 较好，elephant 0.757、zebra 0.824 偏低，主因是样本少（每类 49–96 张）。",
], size=8.8, spacing=1.1)
text(s, 6.95, 6.15, 4.95, 0.6,
     "错误主要集中在 background 一列（漏检），未出现 monkey↔panda 这类严重混淆，说明类间区分度够。",
     size=8.8, color=GREY)
footer(s)

# ---------------- P5 ----------------
s = new_slide()
header(s, "4.4 迭代对比", "六次版本迭代：每一步改了什么", 5)
figure(s, os.path.join(FIG, "exp_compare.png"), 0.9, 1.6, 7.4, 3.15,
       "图 4-3  各版本验证集 mAP 对比")
table(s, 8.6, 1.65, 3.85, [
    ["版本", "改动", "mAP@0.5 / :0.95"],
    ["base3", "3 类翻拍数据", "1.000 / 0.685"],
    ["ext7", "+COCO 4 类", "0.861 / 0.590"],
    ["ext7r", "+真实照片、负样本", "0.868 / 0.599"],
    ["ext_rw3", "+精选翻拍狼 120 张", "0.863 / 0.608"],
    ["ext_full", "全量从头训练", "0.919 / 0.678"],
    ["ext_monkey", "+猴子真实照片 56 张", "0.922 / 0.706"],
], [0.95, 1.75, 1.15], size=7.8, row_h=0.42)
text(s, 0.9, 4.95, 11.55, 1.9, [
    "★ 迭代不是“堆模块”，而是按“扩类 → 修域 → 筛数据 → 从头训练 → 补猴子”的顺序推进：ext7 把类别扩到 7 类；"
    "ext7r 加真实照片与负样本解决翻拍域问题；ext_rw3 把 914 张翻拍狼筛成 120 张最清晰的；ext_full 改为全量从头训练；ext_monkey 补 56 张猴子真实照片。",
    "★ 也做过反例：把 panda/monkey 各缩到 120 张（ext_small），真实狼从 0.60 掉到 0.01——说明“数据量”不是主要矛盾，覆盖到的场景才是，这个反例已写入实验记录。",
    "每一版的改动、epoch 数、最好轮次与 mAP 都记录在 docs/实验记录.md，可复现、可追溯。",
], size=9.2, spacing=1.15)
footer(s)

# ---------------- P6 ----------------
s = new_slide()
header(s, "4.5 检测效果", "核心三类：monkey / panda / wolf", 6)
for i, (name, cap) in enumerate([("det_monkey.jpg", "monkey"), ("det_panda.jpg", "panda"), ("det_wolf.jpg", "wolf")]):
    x = 0.9 + i * 4.0
    figure(s, os.path.join(FIG, name), x, 1.65, 3.7, 2.95)
    text(s, x, 4.66, 3.7, 0.28, cap, size=9, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.9, 5.05, 11.55, 1.8, [
    "★ 猴子：真实场景、晴天、树枝背景，置信度 0.96；模型对毛发纹理与面部结构敏感，框贴合身体轮廓。",
    "★ 熊猫：监控视角、森林背景、目标仅占画面约 1/10，置信度 0.96；这是补充森林熊猫数据后修复的典型案例，早期版本会判成 bear 或 elephant。",
    "★ 狼：真实灰狼、绿色灌木背景，置信度 0.89；狼只用 120 张精选翻拍 + 17 张真实照片，是七类里数据最少的，仍能稳定检出。",
], size=9.2, spacing=1.12)
footer(s)

# ---------------- P7 ----------------
s = new_slide()
header(s, "4.5 检测效果", "扩展四类：bear / zebra / elephant / giraffe", 7)
for i, (name, cap) in enumerate([("det_bear.jpg", "bear"), ("det_zebra.jpg", "zebra"),
                                 ("det_elephant.jpg", "elephant"), ("det_giraffe.jpg", "giraffe")]):
    x = 0.9 + i * 3.0
    figure(s, os.path.join(FIG, name), x, 1.6, 2.8, 2.3)
    text(s, x, 3.94, 2.8, 0.26, cap, size=9, color=GREY, align=PP_ALIGN.CENTER)
text(s, 0.9, 4.35, 11.55, 2.5, [
    "★ 这四类不是手工标注：从 COCO val2017 按类别抽取，只保留“画面里全是目标类、没有其他类干扰”的图，直接用官方标注框转 VOC，标注质量有保证。",
    "★ 每类样本量：bear 49、zebra 80、elephant 89、giraffe 96（抽 100 张后按“只含目标类”过滤，数量不同）。数量不多，但都是真实自然场景照片，与核心三类的翻拍数据互补。",
    "★ 扩展机制：类别顺序写在 data/classes.json，新类只追加、旧类 id 不变；加一类不需要改代码，只要“放图片 → 建数据集 → 训练”，可以现场演示加类。",
    "现场演示三步：python build_dataset.py --extra 新数据目录 → python train.py --model runs/ext_monkey/weights/best.pt --epochs 60 → python infer.py 验证。",
], size=9.2, spacing=1.15)
footer(s)

# ---------------- P8 ----------------
s = new_slide()
header(s, "4.6 失败案例", "模型会在哪里出错", 8)
figure(s, os.path.join(RUN, "confusion_matrix.png"), 0.9, 1.7, 4.9, 3.4,
       "图 4-4  混淆矩阵（绝对数量）")
text(s, 6.1, 1.7, 6.35, 5.2, [
    ("案例 1：暗光猕猴 → bear", {"bold": True, "size": 10, "color": BRICK}),
    "手机视频帧、暗光、红土背景，模型给出 bear 0.17，始终没有 monkey 候选；同一只猴子在正常光线下置信度 0.9 以上。",
    ("案例 2：远距森林熊猫（已修复）", {"bold": True, "size": 10, "color": BRICK}),
    "早期版本判成 bear 0.80 / elephant 0.51；补充 11 张森林熊猫真实照片后，现在输出 panda 0.91——这类“补数据就能修”的问题最值得优先做。",
    ("漏检统计（混淆矩阵）", {"bold": True, "size": 10, "color": BRICK}),
    "zebra 漏检 104 次、giraffe 86 次、elephant 60 次、bear 25 次，全部落在 background；wolf 只漏 1 次。漏检量与训练样本量明显负相关。",
    ("原因归纳", {"bold": True, "size": 10, "color": BRICK}),
    "训练数据以“近距、主体大、光线均匀”为主，远距、暗光、强纹理背景属分布外输入；模型会倒向训练里见过的“真实照片类”，于是出现“熊猫→熊”“猕猴→熊”。",
], size=9.2, spacing=1.12)
footer(s)

# ---------------- P9 ----------------
s = new_slide()
header(s, "4.7 结论", "做到了什么、还没做到什么", 9)
text(s, 0.9, 1.7, 5.6, 4.4, [
    ("做到", {"bold": True, "size": 12, "color": BRICK}),
    "7 类动物检测，mAP@0.5 = 0.922，mAP@0.5:0.95 = 0.706；",
    "同一份数据训练，翻拍与真实照片两种域都能检出；",
    "类别可扩展：加数据 + 建数据集 + 训练三步，类别顺序与划分自动保持；",
    "推理链完整：一张图输入 → 弹窗输出带框结果，默认不落盘。",
], size=9.8, spacing=1.15)
text(s, 6.9, 1.7, 5.6, 4.4, [
    ("没做到", {"bold": True, "size": 12, "color": BRICK}),
    "暗光 / 远距小目标仍不稳定，属数据覆盖问题；",
    "扩展类样本少（49–96 张），AP@0.5:0.95 偏低；",
    "过采样让验证指标偏乐观，需更多独立真实图复核；",
    "未做端侧部署（ONNX / 量化）与推理耗时评测。",
], size=9.8, spacing=1.15)
text(s, 0.9, 3.25, 11.55, 2.0, [
    ("三条结论", {"bold": True, "size": 11, "color": BRICK}),
    "① 数据域比数据量重要：把 914 张翻拍狼换成“120 精选翻拍 + 17 张真实照片”，真实狼从检不出提升到 0.60。",
    "② 全量从头训练比小步微调稳：微调会“学新忘旧”，扩类后应重训或使用极低学习率。",
    "③ 扩展成本低：类别顺序与划分持久化，加一类只需放数据、重建、训练三步。",
], size=9.8, spacing=1.15)
box(s, 0.9, 5.55, 11.55, 1.0, fill=WHITE, line=LINE)
text(s, 1.05, 5.67, 11.25, 0.8,
     [("改进优先级：", {"bold": True, "size": 10, "color": BRICK}),
      ("先补“难例”（暗光、远距、遮挡）——收益最大且成本最低；其次把扩展类样本补到 200 张以上；最后做模型压缩与 ONNX 导出。", {"size": 9.5})],
     spacing=1.12)
footer(s)

# ---------------- P10 ----------------
s = new_slide()
text(s, 1.0, 1.8, 11.2, 0.6, "谢谢", size=42, color=INK, bold=True, font="SimHei")
box(s, 1.03, 2.6, 2.1, 0.055, fill=BRICK)
text(s, 1.0, 2.85, 11.0, 1.0, [
    "野生动物目标检测 · YOLOv8 七类检测系统",
    "mAP@0.5 = 0.922　|　mAP@0.5:0.95 = 0.706　|　7 类可扩展",
], size=12, color=GREY, spacing=1.2)
text(s, 1.0, 4.3, 11.2, 1.6, [
    "本次实训完成了从数据清洗、数据构建、模型训练到结果验证的完整流程；代码、数据集划分、实验记录都保留在项目目录，可复现每一步。",
    "后续如果继续做，会优先补充难例数据与端侧部署，把“能检出”推进到“能落地”。",
], size=9.8, color=GREY, spacing=1.2)
footer(s)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides))
