# 野生动物检测（7 类）· 使用说明

> 输入一张图片 → 弹窗显示检测结果（默认不生成新图片文件）。
> 类别：monkey / panda / wolf / bear / zebra / elephant / giraffe

## 快速开始

```powershell
cd D:\PyCharm\deeplearn\wildlife_detection
.venv_yolo\Scripts\python.exe infer.py --image 你的图片.jpg
```

或者双击 **运行检测.bat**，把图片拖进黑窗口回车。

PyCharm：解释器选 `.venv_yolo\Scripts\python.exe`，右键 `infer.py` → Parameters 填 `--image 你的图片.jpg`。

## 最终模型

`runs\ext_monkey\weights\best.pt`（yolov8s，7 类，从头训练 100 epoch）

| 指标 | 数值 |
|---|---|
| mAP@0.5 | 0.922 |
| mAP@0.5:0.95 | 0.706 |
| monkey / panda / wolf (AP@0.5) | 1.000 / 1.000 / 1.000 |
| bear / zebra / elephant / giraffe | 0.941 / 0.824 / 0.757 / 0.933 |

真实图实测：森林熊猫 panda 0.91、真实灰狼 wolf 0.51、真实熊猫 panda 0.77、翻拍 wolf/panda/monkey 0.84/0.79/0.90。

## 目录

```
wildlife_detection/
├─ wild_animals/        原始翻拍数据：image/ + xml/（2475 张）
├─ real_photos/         真实照片：monkey/ panda/ wolf/
├─ real_photos_voc/     上面这些照片转成的 VOC（自动标框 + 5 倍过采样）
├─ wolf_selected/       从原始数据挑的 120 张最清晰翻拍狼
├─ data_external/
│  ├─ coco_animals/     COCO 抽取的 bear/zebra/elephant/giraffe（314 张，带官方标注）
│  └─ negatives/        无目标背景图（48 张，负样本）
├─ data/                训练用 YOLO 数据集（2598 张，data.yaml / classes.json / splits.json）
├─ runs/ext_monkey/     最终模型
├─ docs/实验记录.md      各版本实验汇总（写报告用）
├─ build_dataset.py     构建数据集
├─ train.py             训练（支持 --lr0 微调、--resume 续训）
├─ infer.py             弹窗检测（--save 才存图，--no-show 只打印）
├─ 运行检测.bat          拖拽图片即测
├─ tools/               fetch_coco_subset.py / fetch_inat_monkey.py
├─ .venv_yolo/          PyTorch + Ultralytics 环境
└─ yolov8s.pt           COCO 预训练权重（供继续扩展用）
```

## 数据集构成

| 类别 | 数据来源 |
|---|---|
| monkey | 翻拍 + 真实照片（本地 14 张 + iNaturalist 26 张 + 手机截图裁剪 30 张） |
| panda | 翻拍 + 真实照片 24 张（含森林场景） |
| wolf | 精选翻拍 120 张（`wolf_selected`）+ 真实照片 17 张 |
| bear / zebra / elephant / giraffe | COCO val2017 抽取 314 张真实照片 |
| 负样本 | 48 张无动物背景图 |

划分：train 2079 / val 260 / test 259。类别顺序固定在 `data/classes.json`，新类只追加。

## 重新构建 / 训练（如以后要改）

```powershell
# 构建数据集
.venv_yolo\Scripts\python.exe build_dataset.py ^
  --extra data_external\coco_animals ^
  --extra real_photos_voc ^
  --extra wolf_selected ^
  --extra data_external\negatives ^
  --drop-orig-classes wolf

# 训练
.venv_yolo\Scripts\python.exe train.py --model yolov8s.pt --epochs 100 --name new_run
```

新增动物：图片 + VOC xml 放进 `wild_animals`（或单独目录用 `--extra`）→ 建数据集 → 训练。

## 已知局限

- 暗光/红土背景的猕猴（某段手机视频帧）可能误判成 bear；正常光线下的猴子识别正常。
- 过采样把同一张图复制 5 份，训练/验证可能含同一原图，mAP 偏乐观，真实图片实测更可信。
- 原始数据集（翻拍图）里的狼只保留了 120 张最清晰的，其余未使用。
