# -*- coding: utf-8 -*-
"""从 VOC 标注构建 YOLO 数据集（支持随时新增动物类别）。

特点
----
* 类别顺序持久化在 ``classes.json``：新增类别只追加到末尾，旧类别 id 不变，
  因此可以在旧模型基础上继续训练 / 扩展。
* 自动扫描 ``wild_animals/xml/*.xml`` 里的 <name>，新增的动物会自动加入。
* 图片统一缩放到 960x540（与原标注同一尺度），加快训练。

用法
----
  .venv_yolo\\Scripts\\python.exe build_dataset.py
  .venv_yolo\\Scripts\\python.exe build_dataset.py --extra D:\\new_animals   # 额外数据目录（含 image/ 与 xml/）
"""
import argparse
import json
import os
import random
import shutil
import xml.etree.ElementTree as ET

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_SIZE = (960, 540)


def collect(xml_dirs, img_dirs):
    """返回 {图片名或相对键: (图片路径, [(类别名, x1,y1,x2,y2), ...])}"""
    samples = {}
    for img_dir in img_dirs:
        if not os.path.isdir(img_dir):
            continue
        for name in os.listdir(img_dir):
            if name.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
                samples.setdefault(os.path.splitext(name)[0], {})["image"] = os.path.join(img_dir, name)

    for xml_dir in xml_dirs:
        if not os.path.isdir(xml_dir):
            continue
        for name in os.listdir(xml_dir):
            if not name.lower().endswith(".xml"):
                continue
            stem = os.path.splitext(name)[0]
            if stem not in samples:
                continue
            root = ET.parse(os.path.join(xml_dir, name)).getroot()
            size = root.find("size")
            xml_w = float(size.findtext("width", 0)) if size is not None else 0
            xml_h = float(size.findtext("height", 0)) if size is not None else 0
            samples[stem]["size"] = (xml_w, xml_h)
            boxes = []
            for obj in root.findall("object"):
                cls = (obj.findtext("name") or "").strip()
                bb = obj.find("bndbox")
                if not cls or bb is None:
                    continue
                boxes.append((cls,
                              float(bb.findtext("xmin")), float(bb.findtext("ymin")),
                              float(bb.findtext("xmax")), float(bb.findtext("ymax"))))
            samples[stem]["boxes"] = boxes
    return samples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.join(ROOT, "wild_animals"))
    ap.add_argument("--extra", action="append", default=[], help="额外数据目录（可多次指定）")
    ap.add_argument("--out", default=os.path.join(ROOT, "data"))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--ratio", default="0.8,0.1,0.1")
    ap.add_argument("--drop-orig-classes", nargs="*", default=[],
                    help="从 --root 原始数据中剔除这些类别（例如 wolf），只用外部真实照片训练该类")
    args = ap.parse_args()

    img_dirs = [os.path.join(args.root, "image")]
    xml_dirs = [os.path.join(args.root, "xml")]
    for extra in args.extra:
        img_dirs.append(os.path.join(extra, "image"))
        xml_dirs.append(os.path.join(extra, "xml"))

    samples = collect(xml_dirs, img_dirs)
    samples = {k: v for k, v in samples.items() if v.get("image") and "boxes" in v}
    if args.drop_orig_classes:
        root_imgs = set()
        for name in os.listdir(os.path.join(args.root, "image")):
            root_imgs.add(os.path.splitext(name)[0])
        drop = set(args.drop_orig_classes)
        before = len(samples)
        kept = {}
        for k, v in samples.items():
            is_from_root = k in root_imgs
            only_dropped = bool(v["boxes"]) and all(b[0] in drop for b in v["boxes"])
            if is_from_root and only_dropped:
                continue
            kept[k] = v
        samples = kept
        print("按 --drop-orig-classes 剔除 %d 个原始样本（%s）" % (before - len(samples), ",".join(sorted(drop))))
    print("样本数:", len(samples))

    # 类别顺序：优先沿用旧 classes.json，其次 label_list.txt，最后按出现顺序
    classes_file = os.path.join(args.out, "classes.json")
    cls_path = os.path.join(args.root, "label_list.txt")
    old_classes = json.load(open(classes_file, encoding="utf-8")) if os.path.exists(classes_file) else []
    if old_classes:
        classes = list(old_classes)
    elif os.path.exists(cls_path):
        classes = [x.strip() for x in open(cls_path, encoding="utf-8") if x.strip()]
    else:
        classes = []
    seen = set(classes)
    for v in samples.values():
        for cls, *_ in v["boxes"]:
            if cls not in seen:
                classes.append(cls)
                seen.add(cls)
    new = [c for c in classes if c not in old_classes] if old_classes else []
    os.makedirs(args.out, exist_ok=True)
    json.dump(classes, open(classes_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("类别(%d):" % len(classes), classes, ("新增: %s" % new) if new else "")

    # 划分：优先沿用已有 splits.json，保证新增类别时旧图划分不变
    splits_file = os.path.join(args.out, "splits.json")
    old_split = json.load(open(splits_file, encoding="utf-8")) if os.path.exists(splits_file) else {}
    r1, r2, _ = [float(x) for x in args.ratio.split(",")]
    split_of = {k: v for k, v in old_split.items() if k in samples}

    new_keys = sorted(k for k in samples if k not in split_of)
    random.seed(args.seed)
    random.shuffle(new_keys)
    counts = {"train": 0, "val": 0, "test": 0}
    for v in split_of.values():
        counts[v] = counts.get(v, 0) + 1
    for k in new_keys:
        total = sum(counts.values()) + 1
        target_train = r1 * total
        if counts["train"] < target_train:
            split_of[k] = "train"
        elif counts["val"] < r2 * total:
            split_of[k] = "val"
        else:
            split_of[k] = "test"
        counts[split_of[k]] += 1
    json.dump(split_of, open(splits_file, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    n_train, n_val, n_test = counts["train"], counts["val"], counts["test"]
    n = len(split_of)

    # 先清空旧的 images/labels，避免上次的残留文件混进来
    for sub in ("images", "labels"):
        shutil.rmtree(os.path.join(args.out, sub), ignore_errors=True)
    for split in ("train", "val", "test"):
        os.makedirs(os.path.join(args.out, "images", split), exist_ok=True)
        os.makedirs(os.path.join(args.out, "labels", split), exist_ok=True)

    for k, v in samples.items():
        split = split_of[k]
        im = Image.open(v["image"]).convert("RGB").resize(IMG_SIZE)
        im.save(os.path.join(args.out, "images", split, k + ".jpg"), quality=92)
        W, H = v.get("size") or im.size
        if not W or not H:
            W, H = im.size
        lines = []
        for cls, x1, y1, x2, y2 in v["boxes"]:
            cx, cy = (x1 + x2) / 2 / W, (y1 + y2) / 2 / H
            bw, bh = (x2 - x1) / W, (y2 - y1) / H
            if not (0 <= cx <= 1 and 0 <= cy <= 1) or bw <= 0 or bh <= 0:
                continue
            lines.append("%d %.6f %.6f %.6f %.6f" % (classes.index(cls), cx, cy, bw, bh))
        open(os.path.join(args.out, "labels", split, k + ".txt"), "w", encoding="utf-8").write("\n".join(lines))

    yaml = os.path.join(args.out, "data.yaml")
    with open(yaml, "w", encoding="utf-8") as f:
        f.write("path: %s\n" % args.out.replace("\\", "/"))
        f.write("train: images/train\nval: images/val\ntest: images/test\n")
        f.write("names:\n")
        for i, c in enumerate(classes):
            f.write("  %d: %s\n" % (i, c))
    print("输出:", args.out)
    print("划分: train %d / val %d / test %d" % (n_train, n_val, n_test))
    print("data.yaml:", yaml)


if __name__ == "__main__":
    main()
