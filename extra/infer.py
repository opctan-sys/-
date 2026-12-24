# -*- coding: utf-8 -*-
"""输入一张图片，直接在 PyCharm 里弹出检测结果窗口（默认不生成新图片）。

用法：
  .venv_yolo\\Scripts\\python.exe infer.py --image D:\\a.jpg
  .venv_yolo\\Scripts\\python.exe infer.py --image D:\\a.jpg --save   # 需要时才保存
"""
import argparse
import os

import cv2
from ultralytics import YOLO

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--weights", default=os.path.join(ROOT, "runs", "ext_monkey", "weights", "best.pt"))
    ap.add_argument("--conf", type=float, default=0.12)
    ap.add_argument("--save", action="store_true", help="保存带框图片（默认只在窗口显示）")
    ap.add_argument("--no-show", action="store_true", help="只打印结果、不弹窗（测试用）")
    ap.add_argument("--device", default="0")
    args = ap.parse_args()

    if not os.path.exists(args.image):
        raise SystemExit("图片不存在: " + args.image)
    if not os.path.exists(args.weights):
        raise SystemExit("权重不存在: %s\n先训练，或用 --weights 指定" % args.weights)

    model = YOLO(args.weights)
    results = model.predict(args.image, conf=args.conf, device=args.device, verbose=False)
    r = results[0]
    print("检测到 %d 个目标" % len(r.boxes))
    for b in r.boxes:
        cls = model.names[int(b.cls)]
        print("  %-8s %.3f  %s" % (cls, float(b.conf), [round(v, 1) for v in b.xyxy[0].tolist()]))

    shown = r.plot()  # BGR 带框图：类别 + 置信度
    if args.save:
        out = os.path.splitext(args.image)[0] + "_result.jpg"
        cv2.imwrite(out, shown)
        print("已保存:", out)

    if args.no_show:
        return

    cv2.namedWindow("detection", cv2.WINDOW_NORMAL)
    cv2.imshow("detection", shown)
    print("按任意键关闭窗口…")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
