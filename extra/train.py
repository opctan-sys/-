# -*- coding: utf-8 -*-
"""训练/继续训练 YOLO 检测模型。

首次训练：
  .venv_yolo\\Scripts\\python.exe train.py --model yolov8s.pt --epochs 100

新增动物后继续训练（在旧模型基础上扩展）：
  .venv_yolo\\Scripts\\python.exe build_dataset.py --extra D:\\new_animals
  .venv_yolo\\Scripts\\python.exe train.py --model runs/detect/train/weights/best.pt --epochs 60
"""
import argparse
import os

from ultralytics import YOLO

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="yolov8s.pt", help="预训练权重，或上次的 best.pt")
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "data.yaml"))
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default="0", help="0 表示第一块 GPU；没有 GPU 用 cpu")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--name", default="train")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--lr0", type=float, default=None, help="初始学习率，微调时可用 0.001")
    args = ap.parse_args()

    extra = {}
    if args.lr0:
        extra["lr0"] = args.lr0

    model = YOLO(args.model)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        project=os.path.join(ROOT, "runs"),
        name=args.name,
        exist_ok=True,
        resume=args.resume,
        amp=True,
        patience=20,
        seed=0,
        **extra,
    )
    save_dir = getattr(results, "save_dir", None)
    print("训练完成，权重目录:", save_dir)
    print("最好权重:", os.path.join(str(save_dir), "weights", "best.pt") if save_dir else "runs/")


if __name__ == "__main__":
    main()
