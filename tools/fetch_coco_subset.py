# -*- coding: utf-8 -*-
"""从 COCO 2017 val 集抽取指定类别的动植物图片，生成 VOC 格式（image/ + xml/）。

用途：为"扩展新动物类别"提供带真实标注的训练数据，无需手工标框。

用法：
  .venv_yolo\\Scripts\\python.exe tools\\fetch_coco_subset.py ^
      --ann data_external\\annotations\\instances_val2017.json ^
      --out data_external\\coco_animals --classes bear zebra giraffe elephant --per-class 120
"""
import argparse
import json
import os
import urllib.request

IMG_BASE = "http://images.cocodataset.org/val2017/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ann", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--classes", nargs="+", required=True)
    ap.add_argument("--per-class", type=int, default=120)
    ap.add_argument("--strict", action="store_true", help="跳过含其他类别目标的图（默认开启语义为严格）")
    args = ap.parse_args()

    data = json.load(open(args.ann, encoding="utf-8"))
    cats = {c["id"]: c["name"] for c in data["categories"]}
    want = {cid for cid, name in cats.items() if name in args.classes}
    if not want:
        raise SystemExit("类别名不匹配，可用类别: " + ", ".join(sorted(set(cats.values()))))
    print("目标类别:", {cats[c] for c in want})

    by_img = {}
    for a in data["annotations"]:
        by_img.setdefault(a["image_id"], []).append(a)
    imgs = {im["id"]: im for im in data["images"]}

    picked, per_class = [], {c: 0 for c in want}
    for img_id, anns in by_img.items():
        img_cats = {a["category_id"] for a in anns}
        if args.strict and not img_cats <= want:
            continue
        if not img_cats & want:
            continue
        # 每类配额
        primary = max(img_cats & want, key=lambda c: sum(1 for a in anns if a["category_id"] == c))
        if per_class[primary] >= args.per_class:
            continue
        per_class[primary] += 1
        picked.append(img_id)

    print("选中图片:", len(picked), "每类:", {cats[k]: v for k, v in per_class.items()})
    os.makedirs(os.path.join(args.out, "image"), exist_ok=True)
    os.makedirs(os.path.join(args.out, "xml"), exist_ok=True)

    ok = 0
    for i, img_id in enumerate(picked, 1):
        im = imgs[img_id]
        name = im["file_name"]
        dst_img = os.path.join(args.out, "image", name)
        if not os.path.exists(dst_img):
            try:
                urllib.request.urlretrieve(IMG_BASE + name, dst_img)
            except Exception as exc:  # noqa: BLE001
                print("下载失败", name, exc)
                continue
        boxes = [a for a in by_img[img_id] if a["category_id"] in want]
        xml = ["<annotation>",
               "<filename>%s</filename>" % name,
               "<size><width>%d</width><height>%d</height><depth>3</depth></size>"
               % (im["width"], im["height"])]
        for a in boxes:
            x, y, w, h = a["bbox"]
            xml.append("<object><name>%s</name><bndbox><xmin>%.1f</xmin><ymin>%.1f</ymin>"
                       "<xmax>%.1f</xmax><ymax>%.1f</ymax></bndbox></object>"
                       % (cats[a["category_id"]], x, y, x + w, y + h))
        xml.append("</annotation>")
        open(os.path.join(args.out, "xml", os.path.splitext(name)[0] + ".xml"), "w",
             encoding="utf-8").write("\n".join(xml))
        ok += 1
        if i % 50 == 0:
            print("  %d/%d" % (i, len(picked)))
    print("完成:", ok, "张 ->", args.out)


if __name__ == "__main__":
    main()
