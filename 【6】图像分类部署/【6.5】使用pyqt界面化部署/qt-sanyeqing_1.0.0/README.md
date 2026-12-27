# PyQt 桌面端

运行前需把模型文件放到本目录。文件不随仓库提交，从 [Release v1.0.0-models](https://github.com/xingyun-dev/sanyeqing_project/releases/tag/v1.0.0-models) 下载：

直链格式：`https://github.com/xingyun-dev/sanyeqing_project/releases/download/v1.0.0-models/<文件名>`

| 文件名 |
| --- |
| model_cpu_97.18.pth / model_cpu_97.18.onnx |
| model_cpu_11.pth / model_cpu_11.onnx |
| model_cpu_3.pth / model_cpu_3.onnx |

或在仓库根目录运行 `python scripts/download_models.py`（自动校验 SHA256，并复制到本目录）。

打包后的 exe 超过 100MB，未随仓库提供，可用 PyInstaller 基于 `CIFAR10_main.spec` 自行生成。
