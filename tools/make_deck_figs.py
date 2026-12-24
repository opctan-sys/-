# -*- coding: utf-8 -*-
"""为结果展示 PPT 生成图表与检测效果图。"""
import os
import sys

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from ultralytics import YOLO

ROOT = r"D:\PyCharm\deeplearn\wildlife_detection"
OUT = os.path.join(ROOT, "docs", "deck_figs")
os.makedirs(OUT, exist_ok=True)

# 中文字体
for cand in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"):
    if os.path.exists(cand):
        font_manager.fontManager.addfont(cand)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=cand).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False

model = YOLO(os.path.join(ROOT, "runs", "ext_monkey", "weights", "best.pt"))


def curve_png():
    import pandas as pd
    rows = pd.read_csv(os.path.join(ROOT, "runs", "ext_monkey", "results.csv"))
    ep = rows["epoch"].values
    fig, ax1 = plt.subplots(figsize=(9, 4.2), dpi=200)
    ax1.plot(ep, rows["metrics/mAP50(B)"].values, color="#B23A2E", lw=2, label="mAP@0.5")
    ax1.plot(ep, rows["metrics/mAP50-95(B)"].values, color="#8C7B64", lw=2, label="mAP@0.5:0.95")
    ax1.set_xlabel("epoch"); ax1.set_ylabel("mAP"); ax1.set_ylim(0, 1)
    ax1.grid(alpha=.25)
    ax2 = ax1.twinx()
    ax2.plot(ep, rows["train/box_loss"].values, color="#2E6F4E", lw=1.2, ls="--", label="box loss")
    ax2.set_ylabel("box loss")
    l1, n1 = ax1.get_legend_handles_labels(); l2, n2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, n1 + n2, loc="center right", fontsize=9)
    ax1.set_title("训练过程：mAP 与 box loss（yolov8s，100 epoch）", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "curves.png")); plt.close(fig)


def exp_png():
    names = ["base3\n(3类)", "ext7\n(+COCO 4类)", "ext7r\n(+真实照片)", "ext_rw3\n(+精选狼)",
             "ext_full\n(从头训练)", "ext_monkey\n(+猴子数据)"]
    m50 = [1.000, 0.861, 0.863, 0.863, 0.919, 0.922]
    m5095 = [0.685, 0.590, 0.599, 0.608, 0.678, 0.706]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(9.2, 3.8), dpi=200)
    ax.bar(x - .19, m50, .38, color="#B23A2E", label="mAP@0.5")
    ax.bar(x + .19, m5095, .38, color="#8C7B64", label="mAP@0.5:0.95")
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylim(0, 1.12); ax.grid(axis="y", alpha=.25)
    for i, v in enumerate(m50):
        ax.text(i - .19, v + .02, "%.3f" % v, ha="center", fontsize=7.5)
    for i, v in enumerate(m5095):
        ax.text(i + .19, v + .02, "%.3f" % v, ha="center", fontsize=7.5)
    ax.legend(fontsize=9); ax.set_title("各版本迭代对比（验证集）", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "exp_compare.png")); plt.close(fig)


def predict_save(path, out_name):
    r = model.predict(path, conf=0.25, device="0", verbose=False)[0]
    im = r.plot()
    cv2.imwrite(os.path.join(OUT, out_name), im)
    dets = [(model.names[int(b.cls)], round(float(b.conf), 2)) for b in r.boxes]
    return dets


def collect(cands):
    """cands: list of (path, out_name)；返回预测结果"""
    res = {}
    for p, name in cands:
        if os.path.exists(p):
            res[name] = predict_save(p, name)
    return res


def main():
    curve_png(); exp_png()
    coco = os.path.join(ROOT, "data_external", "coco_animals", "image")
    rp = os.path.join(ROOT, "real_photos")
    picks = []
    # 真实照片：每类挑一张
    for cls in ("monkey", "panda", "wolf"):
        d = os.path.join(rp, cls)
        files = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".jpeg", ".png")))
        if files:
            picks.append((os.path.join(d, files[0]), "det_%s.jpg" % cls))
    # COCO 新类
    for cls, kw in (("bear", "bear"), ("zebra", "zebra"), ("elephant", "elephant"), ("giraffe", "giraffe")):
        files = [f for f in os.listdir(coco) if f.endswith(".jpg")][:60]
        for f in files:
            p = os.path.join(coco, f)
            r = model.predict(p, conf=0.5, device="0", verbose=False)[0]
            names = [model.names[int(b.cls)] for b in r.boxes]
            if kw in names:
                picks.append((p, "det_%s.jpg" % cls)); break
    res = collect(picks)
    for k, v in res.items():
        print(k, v[:3])
    print("figs ->", OUT)


if __name__ == "__main__":
    main()
