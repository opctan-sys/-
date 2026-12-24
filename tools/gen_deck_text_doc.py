# -*- coding: utf-8 -*-
"""生成《结果展示 PPT · 每页可补充文字》Word 文档。"""
import sys
sys.stdout.reconfigure(encoding="utf-8")

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

OUT = r"E:\机挖实训\展示汇报\野生动物检测_结果展示_补充文字.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.2)
sec.left_margin = sec.right_margin = Cm(2.2)
st = doc.styles["Normal"]
st.font.name = "宋体"; st.font.size = Pt(10.5)
st._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
st.paragraph_format.space_after = Pt(0)


def cn(r, name="宋体"):
    r.font.name = name
    r._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def title(text, size=18):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(size); cn(r, "黑体")


def sub(text, size=10):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text); r.font.size = Pt(size); r.font.color.rgb = RGBColor(0x59, 0x59, 0x59); cn(r)


def page_head(num, name):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(4)
    r = p.add_run("P%02d　%s" % (num, name)); r.bold = True; r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0xB2, 0x3A, 0x2E); cn(r, "黑体")


def where(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    r = p.add_run("放哪里："); r.bold = True; r.font.size = Pt(9.5); cn(r, "黑体")
    r2 = p.add_run(text); r2.font.size = Pt(9.5); r2.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r2)


def para(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text); r.font.size = Pt(10.5); cn(r)


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(2)
        r = p.add_run(it); r.font.size = Pt(10.5); cn(r)


def note(text):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    r = p.add_run("提示：" + text); r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r)


title("野生动物检测 · 结果展示 PPT")
title("每页可补充文字", 14)
sub("对应《野生动物检测_结果展示.pptx》共 10 页　|　文字可直接复制进对应幻灯片")

p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
r = p.add_run("说明：下面按页给出“放哪里 + 可补充的文字”。每页文字量控制在 4–8 行，"
              "加到副标题下、图注旁或页脚上方即可；若排版放不下，优先保留带 ★ 的段落。")
r.font.size = Pt(10); r.font.color.rgb = RGBColor(0x6B, 0x62, 0x57); cn(r)

# ---------------- P1 ----------------
page_head(1, "章节页「04 结果展示」")
where("主标题下方、那行小字说明的位置，替换成下面两行")
para("★ 本部分围绕“数据怎么来、模型怎么训、效果怎么样、哪里还会错”四件事展开，所有指标均来自本次实训的实际训练结果。")
para("★ 系统最终覆盖 7 类动物（monkey / panda / wolf / bear / zebra / elephant / giraffe），mAP@0.5 达到 0.922，"
     "并支持按“加数据 → 重建数据集 → 训练”三步继续扩展新类别。")
note("原来那句“数据集构建 · 模型训练 · 指标对比 · 检测效果 · 失败案例分析”可以保留，放在这两行下面当目录。")

# ---------------- P2 ----------------
page_head(2, "实验设置：数据与训练配置")
where("左侧表格下方或整页底部，加 3 段说明，替换原来单薄的“数据要点”")
para("★ 数据分三类来源：①原始比赛数据集 2475 张（照片打印后翻拍的“照片里的照片”，含 monkey/panda/wolf）；"
     "②自己补充的真实照片（monkey 70 张、panda 24 张、wolf 17 张）；③从 COCO val2017 按类别抽取的真实照片 314 张，"
     "用于扩展 bear/zebra/elephant/giraffe。")
para("★ 预处理：统一缩放到 960×540，标注按 XML 原始尺寸归一化；另加入 48 张“无动物背景图”当负样本，用来压制把树叶、石头误检成动物的假阳性。")
para("★ 训练配置：YOLOv8s（11.13 M 参数、28.4 GFLOPs），输入 640×640，batch 16，SGD + 余弦退火，"
     "初始学习率 0.01，100 轮，早停 patience=20；单卡 RTX 5060 8 GB，单轮约 20 秒。")
para("数据划分：train 2079 / val 260 / test 259，按类别分层抽样，划分结果写入 splits.json，保证每次重建数据集时旧图划分不变。")
note("表格里“训练框”一列可补一句：monkey 963、panda 669、wolf 162、bear 49、zebra 220、elephant 199、giraffe 190。")

# ---------------- P3 ----------------
page_head(3, "训练过程：损失与 mAP 曲线")
where("右侧“收敛情况”下面，补 3 条观察；底部结论框保留")
para("★ 前 20 轮 mAP@0.5 从 0.45 爬到 0.79，box loss 从 1.23 降到 0.64，属于正常收敛速度；"
     "第 20–60 轮进入精调阶段，mAP@0.5:0.95 由 0.49 升到 0.66。")
para("★ 第 54 轮 mAP@0.5 达到 0.919，第 93 轮达到最好 0.922；最后 20 轮波动小于 0.02，没有出现 loss 反弹或过拟合。")
para("★ 训练稳定性上做过对比：在旧模型上小步微调（加熊猫数据）会让 wolf 的识别能力从 0.60 掉到 0，"
     "而从头训练时 7 个类同步提升——所以最终版本采用“全量数据 + 从头训练”。")
para("推理速度：GPU 下单张图预处理 1.8 ms、前向 2.3 ms，加上后处理端到端约 15–20 ms，满足实时检测需求。")

# ---------------- P4 ----------------
page_head(4, "整体指标：最终模型 mAP 与分类别 AP")
where("左侧表格右下方空白处，补“怎么读这张表”的两段；混淆矩阵图注保持")
para("★ 核心三类（monkey/panda/wolf）AP@0.5 均为 1.000，AP@0.5:0.95 在 0.75–0.87，说明不仅检出、框得也准；"
     "其中 wolf 的 0.874 是七类里最高的。")
para("★ 扩展四类里 bear 0.941、giraffe 0.933 较好，elephant 0.757、zebra 0.824 偏低——"
     "主要原因是训练样本少（每类只有 49–96 张），而不是模型结构问题。")
para("★ 混淆矩阵上可以直观看到：对角线（正确分类）之外，错误主要集中在 background 一列，也就是“漏检”，"
     "没有出现 monkey↔panda 这类严重混淆，说明类间区分度是够的。")
note("如果被问“为什么 mAP@0.5 都接近 1”，回答：验证集里的核心三类场景相对固定（主体较大、光线均匀），"
     "真正难的是暗光、远距、遮挡，这部分放在 P8 失败案例里讲。")

# ---------------- P5 ----------------
page_head(5, "迭代对比：六次版本迭代")
where("柱状图下方或表格下面，补一段“迭代逻辑”；两条经验可保留")
para("★ 整个迭代过程不是“堆模块”，而是按“先扩类、再修域、后补数据”的顺序推进："
     "ext7 用 COCO 数据把类别从 3 类扩到 7 类；ext7r 加真实照片和负样本解决“翻拍域”问题；"
     "ext_rw3 把狼的 914 张翻拍图筛成 120 张最清晰的，再配真实狼；ext_full 改为全量从头训练；"
     "ext_monkey 补充 56 张猴子真实照片（含手机截图裁剪）。")
para("★ 过程中也做过反例：把 panda/monkey 各缩到 120 张（ext_small），结果真实狼从 0.60 掉到 0.01，"
     "说明“数据量”不是主要矛盾，覆盖到的场景才是——这个反例也写进了实验记录。")
para("每一版的改动、epoch 数、最好轮次、mAP 都记录在 docs/实验记录.md，可复现、可追溯。")

# ---------------- P6 ----------------
page_head(6, "检测效果：核心三类")
where("三张图下方那句总结的位置，扩成 3 段")
para("★ 左图猴子：真实场景、晴天、树枝背景，置信度 0.96；模型对毛发纹理和面部结构比较敏感，框贴合身体轮廓。")
para("★ 中图熊猫：红外/监控视角、森林背景、目标只占画面约 1/10，置信度 0.96；这张是补充森林熊猫数据后修复的典型案例，"
     "早期版本会判成 bear 或 elephant。")
para("★ 右图狼：真实灰狼、绿色灌木背景，置信度 0.89；训练时狼只用了 120 张精选翻拍 + 17 张真实照片，"
     "属于七类里数据最少的一类，仍能稳定检出。")
para("共同点：三类核心动物的置信度都在 0.89–0.96，框与目标贴合；翻拍数据（原始比赛数据集）同样能检出，说明同一类别下两种拍摄域都已覆盖。")

# ---------------- P7 ----------------
page_head(7, "检测效果：扩展四类")
where("四张图下方“扩展方式”那段，补成 3 段")
para("★ 这四类不是手工标注的，而是从 COCO val2017 里按类别抽取：只保留“画面里全是目标类、没有其他类干扰”的图，"
     "直接用官方标注框转成 VOC，因此标注质量有保证。")
para("★ 每类样本量：bear 49、zebra 80、elephant 89、giraffe 96（抽 100 张后按“只含目标类”过滤，剩下的数量不同）。"
     "数量不多，但都是真实自然场景照片，和核心三类的翻拍数据形成互补。")
para("★ 扩展机制：类别顺序写在 data/classes.json，新类只追加到末尾，旧类 id 不变；"
     "因此“加一类”不需要改任何代码，只要：放图片 + 建数据集 + 训练。演示时可以直接现场加一类。")
note("如果有人问“能不能识别更多动物”，回答：可以，这个流程就是为扩展设计的；限制在于每类至少要有 50–100 张带标注图片。")

# ---------------- P8 ----------------
page_head(8, "失败案例：模型会在哪里出错")
where("右侧文字区，补“漏检统计”和“为什么”两段；混淆矩阵图注保持")
para("★ 案例 1（暗光猕猴）：手机视频帧、暗光、红土背景，模型给出 bear 0.17，始终没有 monkey 候选；"
     "同一只猴子在正常光线下置信度 0.9 以上。说明模型对“低照度 + 强色偏”的组合没有覆盖。")
para("★ 案例 2（远距森林熊猫，已修复）：早期版本判成 bear 0.80 / elephant 0.51；补充 11 张森林熊猫真实照片后，"
     "现在输出 panda 0.91——这类“补数据就能修”的问题，是最值得优先做的。")
para("★ 漏检统计：混淆矩阵里 zebra 漏检 104 次、giraffe 漏检 86 次、elephant 漏检 60 次、bear 漏检 25 次，"
     "全部落在 background；而 wolf 只漏检 1 次。漏检量与训练样本量明显负相关。")
para("原因归纳：训练数据以“近距、主体大、光线均匀”为主，远距、暗光、强纹理背景属于分布外输入；"
     "模型会退而求其次，倒向训练里见过的“真实照片类”，于是出现“熊猫→熊”“猕猴→熊”这类错误。")

# ---------------- P9 ----------------
page_head(9, "结论：做到了什么、还没做到什么")
where("左右两栏各补 2 条；“改进方向”框里再补一句优先级")
para("★ 做到（补充）：①同一份数据同时覆盖翻拍与真实照片两种域；②类别可扩展，加数据即可，不用改代码；"
     "③推理链完整：一张图输入 → 弹窗输出带框结果，默认不落盘，符合“只看结果”的使用习惯。")
para("★ 没做到（补充）：①暗光/远距小目标仍不稳定，属于数据覆盖问题；②扩展类样本少，AP@0.5:0.95 偏低；"
     "③过采样（同一图复制 5 份）会让验证指标偏乐观，需要更多独立真实图复核；④未做端侧部署和推理耗时评测。")
para("改进优先级：先补“难例”（暗光、远距、遮挡）——收益最大且成本最低；其次把扩展类样本补到 200 张以上；"
     "最后再做模型压缩与 ONNX 导出。")
note("这一页适合主动说“我们的局限”，比被老师问出来更好；同时给出“下一步怎么做”，显得思路完整。")

# ---------------- P10 ----------------
page_head(10, "致谢页")
where("“谢谢”下方说明文字处，补两行")
para("★ 本次实训完成了从数据清洗、数据构建、模型训练到结果验证的完整流程；"
     "代码、数据集划分、实验记录都保留在项目目录，可复现每一步。")
para("★ 后续如果继续做，会优先补充难例数据与端侧部署，把“能检出”推进到“能落地”。")

# ---------------- 附：排版建议 ----------------
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(16)
r = p.add_run("附：加文字时的排版建议"); r.bold = True; r.font.size = Pt(13); cn(r, "黑体")
bullets([
    "每页正文控制在 6–9 行、每行 28–34 字；超过就拆成两段，或缩小字号到 10–11 pt。",
    "加在图旁边的文字，优先放在图右侧或下方空白处，不要压住检测框。",
    "数字要统一：mAP@0.5 写 0.922，不要混用 92.2%；置信度写 0.89–0.96。",
    "★ 标记的段落是必留内容；其余可按时长删减。",
    "如果现场讲 5 分钟，建议 P1、P4、P6、P7、P9 各留 2–3 段，其余页只留一句结论。",
])

doc.save(OUT)
print("saved:", OUT)
