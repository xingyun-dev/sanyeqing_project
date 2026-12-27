# -*- coding: utf-8 -*-
"""从 GitHub Release v1.0.0-models 下载模型权重并校验 SHA256（仅依赖标准库）。

用法：
    python scripts/download_models.py              # 下载全部到各目录
    python scripts/download_models.py model_cpu_97.18.pth model_cpu_97.18.onnx
    python scripts/download_models.py --list       # 仅列出可下载文件
"""
import argparse
import hashlib
import os
import sys
import urllib.request

BASE = "https://github.com/xingyun-dev/sanyeqing_project/releases/download/v1.0.0-models/"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FLASK = os.path.join(ROOT, "【6】图像分类部署", "【6.3】浏览器Web前端flask部署", "flask-sanye", "pytorch_model")
QT = os.path.join(ROOT, "【6】图像分类部署", "【6.5】使用pyqt界面化部署", "qt-sanyeqing_1.0.0")

# 文件名 -> 目标目录列表
TARGETS = {
    "mobilenet_v2_sanyeqing_weizhi_6_1_zheng.pth": [os.path.join(ROOT, "model_zheng_path")],
    "model_bests_97.07.pth": [os.path.join(ROOT, "model_zheng_path")],
    "model_best_canshu_97.07.pth": [os.path.join(ROOT, "model_zheng_path")],
    "model_best_canshu_97.18.pth": [os.path.join(ROOT, "model_zheng_path")],
    "model_cpu_11.pth": [os.path.join(ROOT, "model_zheng_path"), QT],
    "model_cpu_3.pth": [os.path.join(ROOT, "model_zheng_path"), QT],
    "model_cpu_97.18.pth": [os.path.join(ROOT, "model_zheng_path"), FLASK, QT],
    "model_cpu_11.onnx": [os.path.join(ROOT, "onnx_path"), QT],
    "model_cpu_3.onnx": [os.path.join(ROOT, "onnx_path"), QT],
    "model_cpu_97.18.onnx": [os.path.join(ROOT, "onnx_path"), QT],
    "test_features_data.csv": [os.path.join(ROOT, "【4】在测试集上评估模型精度")],
    "demo_camera_inference.mp4": [os.path.join(ROOT, "【6】图像分类部署", "【6.2】本地终端部署三叶青图像分类模型")],
}


def fetch(url, dest=None):
    req = urllib.request.Request(url, headers={"User-Agent": "sanyeqing-downloader"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        if dest is None:
            return resp.read()
        sha = hashlib.sha256()
        with open(dest, "wb") as f:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                sha.update(chunk)
        return sha.hexdigest()


def load_sums():
    text = fetch(BASE + "SHA256SUMS.txt").decode("utf-8", "replace")
    sums = {}
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            sums[parts[-1].lstrip("*")] = parts[0].lower()
    return sums


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="要下载的文件名，缺省为全部")
    ap.add_argument("--list", action="store_true", help="列出可下载文件")
    args = ap.parse_args()

    if args.list:
        for name, dirs in TARGETS.items():
            print(name, "->", ", ".join(os.path.relpath(d, ROOT) for d in dirs))
        return 0

    names = args.files or list(TARGETS)
    unknown = [n for n in names if n not in TARGETS]
    if unknown:
        print("未知文件：", ", ".join(unknown))
        return 2

    sums = load_sums()
    failed = 0
    for name in names:
        first = None
        for d in TARGETS[name]:
            os.makedirs(d, exist_ok=True)
            dest = os.path.join(d, name)
            if first is None:
                print("下载", name, "...")
                digest = fetch(BASE + name, dest)
                expect = sums.get(name)
                if expect and digest != expect:
                    print("  校验失败：", name)
                    os.remove(dest)
                    failed += 1
                    break
                print("  OK", digest[:12] if expect else "(未校验)")
                first = dest
            else:
                with open(first, "rb") as src, open(dest, "wb") as dst:
                    dst.write(src.read())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
