# -*- coding: utf-8 -*-
"""从 iNaturalist 下载真实猴子照片（Macaca 属），用于补充 monkey 类真实数据。

图片来自 iNaturalist 开放数据（CC 授权），S3 可直接下载。

用法：
  .venv_yolo\\Scripts\\python.exe tools\\fetch_inat_monkey.py --n 60 --out real_photos\\monkey
"""
import argparse
import json
import os
import time
import urllib.request

API = "https://api.inaturalist.org/v1/observations"
S3 = "https://inaturalist-open-data.s3.amazonaws.com/photos/%s/large.jpg"


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--out", default=os.path.join("real_photos", "monkey"))
    ap.add_argument("--taxon", default="Macaca")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    got, seen = 0, set()
    page = 1
    while got < args.n and page <= 10:
        url = ("%s?taxon_name=%s&photos=true&quality_grade=research&per_page=30&page=%d"
               "&order_by=created_at&order=desc" % (API, args.taxon, page))
        try:
            data = get_json(url)
        except Exception as exc:  # noqa: BLE001
            print("API 失败:", exc)
            break
        results = data.get("results", [])
        if not results:
            break
        for obs in results:
            if got >= args.n:
                break
            for ph in obs.get("photos", []):
                if ph["id"] in seen:
                    continue
                seen.add(ph["id"])
                src = S3 % ph["id"]
                dst = os.path.join(args.out, "inat_%s.jpg" % ph["id"])
                if os.path.exists(dst):
                    continue
                try:
                    req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
                        f.write(r.read())
                    got += 1
                    print("[%d] %s" % (got, os.path.basename(dst)))
                except Exception as exc:  # noqa: BLE001
                    print("下载失败", ph["id"], exc)
                break
        page += 1
        time.sleep(0.5)
    print("完成，共下载:", got, "->", args.out)


if __name__ == "__main__":
    main()
