# 三叶青图像识别（产地分类）

基于迁移学习的三叶青块根 / 叶片图像分类项目：从数据集构建、模型训练、精度评估，到 ONNX 转换以及本地终端、Flask Web、微信小程序、PyQt 桌面端、树莓派等多种部署方式的完整记录。

- 文档站：<https://xingyun-dev.github.io/>
- 项目文档：[星云文档 · 三叶青图像识别项目](https://xingyun-dev.github.io/docs/三叶青图像识别项目/)
- 代码仓库：<https://github.com/xingyun-dev/sanyeqing_project>
- 数据集 / 训练竞赛：<https://www.kaggle.com/competitions/sanyeqing/data>

## 目录结构

| 目录 | 内容 |
| --- | --- |
| 【1】构建图像分类数据集 | 图像采集与整理、可视化、划分训练 / 验证集、统计类别数量 |
| 【2】模型训练准备 | 训练环境搭建（本地 GPU / Kaggle / 云 GPU）与记录 |
| 【3】迁移学习模型 | 多种预训练模型的迁移学习训练代码 |
| 【4】在测试集上评估模型精度 | 测试集评估指标、混淆矩阵、语义特征等 |
| 【5】可解释性分析、显著性分析 | 可解释性、显著性分析相关代码 |
| 【6】图像分类部署 | 6.1 ONNX 转换；6.2 本地终端；6.3 Flask Web；6.4 微信小程序；6.5 PyQt 界面 |
| 【7】树莓派图像分类部署 | 树莓派部署教程与学习笔记 |
| 【8】相关补充 | 实验记录、SNP 位点筛选及其他辅助脚本 |
| `model_zheng_path/` | PyTorch 权重存放目录（需从 Release 下载） |
| `onnx_path/` | ONNX 模型存放目录（需从 Release 下载） |
| `scripts/download_models.py` | 模型下载与 SHA256 校验脚本 |
| `kaggle_train.ipynb` | Kaggle 上的训练 Notebook |

## 模型下载

模型权重、ONNX 文件及较大的数据文件不再随仓库提交，统一发布在
[Release v1.0.0-models](https://github.com/xingyun-dev/sanyeqing_project/releases/tag/v1.0.0-models)，
直链格式：

```
https://github.com/xingyun-dev/sanyeqing_project/releases/download/v1.0.0-models/<文件名>
```

一键下载（纯标准库，自动校验 `SHA256SUMS.txt`，并复制到各部署目录）：

```bash
python scripts/download_models.py            # 全部文件
python scripts/download_models.py model_cpu_97.18.pth model_cpu_97.18.onnx
python scripts/download_models.py --list     # 查看文件及目标目录
```

| 文件 | 用途 |
| --- | --- |
| `model_cpu_97.18.pth` / `.onnx` | 当前最佳模型（验证集 97.18%），Flask / PyQt 默认使用 |
| `model_cpu_11.pth` / `.onnx`、`model_cpu_3.pth` / `.onnx` | PyQt 端使用的其他模型 |
| `model_best_canshu_97.18.pth`、`model_best_canshu_97.07.pth`、`model_bests_97.07.pth`、`mobilenet_v2_sanyeqing_weizhi_6_1_zheng.pth` | 训练过程中保存的权重 |
| `test_features_data.csv` | 【4】测试集特征数据（原 `data.csv`） |
| `demo_camera_inference.mp4` | 【6.2】摄像头推理演示视频 |

## 快速开始

```bash
git clone https://github.com/xingyun-dev/sanyeqing_project.git
cd sanyeqing_project
pip install -r requirements.txt
python scripts/download_models.py
```

### 1. 训练

在 Kaggle 或本地 GPU 环境中运行 `kaggle_train.ipynb`，或参考【3】迁移学习模型中的各模型 Notebook。

### 2. ONNX 推理

下载 `onnx_path/*.onnx` 后，运行【6.2】本地终端部署目录中的 Notebook（单张图像、摄像头 / 视频）。依赖 `onnxruntime`、`opencv-python`、`numpy`。

### 3. Flask Web 部署

```bash
cd "【6】图像分类部署/【6.3】浏览器Web前端flask部署/flask-sanye"
cp .env.example .env          # Windows 用 copy；然后编辑 .env 填写密钥、数据库、SMTP 等
python init_db.py             # 初始化数据库表（支持默认 SQLite 或 .env 中的 MySQL；也可手动导入 schema.sql）
python app_service.py         # 开发运行，默认端口 8000
```

`init_db.py` / `schema.sql` 覆盖 `users`、`photos`、`ecode` 三张表（幂等创建，不导入 `app.py` / PyTorch 模型）。服务器部署可参考同目录下的 `gunicorn_conf.py`、`uwsgi.ini`、`start.sh`。

`.env` 配置项（均通过环境变量读取，未配置时使用安全默认值）：

| 变量 | 说明 |
| --- | --- |
| `SECRET_KEY` / `JWT_SECRET_KEY` | 会话与 JWT 密钥；多进程部署须固定，缺省为每次启动随机生成 |
| `DATABASE_URL` | SQLAlchemy 连接串，缺省 `sqlite:///sanyeqing.db`；MySQL 例：`mysql+pymysql://user:pass@localhost:3306/sanye_qing?charset=utf8mb4` |
| `CORS_ORIGINS` | 允许的跨域来源，逗号分隔，缺省 `*` |
| `SMTP_HOST` / `SMTP_USER` / `SMTP_PASSWORD` | 邮箱验证码发送账号（QQ 邮箱使用 SMTP 授权码） |

上传接口限制单次请求 16MB，图片扩展名仅允许 `jpg / jpeg / png / bmp / webp`。**请勿将 `.env` 提交到仓库。**

### 4. 其他端

- 微信小程序：`【6.4】微信小程序部署/`（uniapp 工程，需自行配置后端地址）
- PyQt 桌面端：`【6.5】使用pyqt界面化部署/qt-sanyeqing_1.0.0/`，按目录内 README 放置模型后运行 `CIFAR10_main.py`；打包后的 exe 超过 100MB，需自行用 PyInstaller 生成

## 系列文章（CSDN）

- [【1】构建图像分类数据集](https://blog.csdn.net/2301_78630677/article/details/139665990)
- [【2】模型训练准备](https://blog.csdn.net/2301_78630677/article/details/139666026)
- [【3】迁移学习模型](https://blog.csdn.net/2301_78630677/article/details/139666046)
- [【4】在测试集上评估模型精度](https://blog.csdn.net/2301_78630677/article/details/139666057)
- [【6】图像分类部署](https://blog.csdn.net/2301_78630677/article/details/139666078)
- [【7】树莓派图像分类部署](https://blog.csdn.net/2301_78630677/article/details/139666087)
- [【8】相关补充](https://blog.csdn.net/2301_78630677/article/details/139666097)

## 参考资料

- 同济子豪兄：[合集·两天搞定人工智能毕业设计之【图像分类】](https://space.bilibili.com/1900783/channel/collectiondetail?sid=606800)
- [树莓派快速上手说明](https://doc.itprojects.cn/0007.zhishi.raspberrypi/02.doc/index.html#/README)

## 许可证

[MIT](LICENSE) © 2024-2026 xingyun-dev
