# -*- coding: utf-8 -*-
"""集中读取运行配置：优先环境变量，其次项目根目录下的 .env（需安装 python-dotenv，可选）。"""
import os
import re
import secrets

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))
except ImportError:  # 未安装 python-dotenv 时仅读取系统环境变量
    pass

# 多进程部署（gunicorn/uwsgi 多 worker）务必在环境变量中固定 SECRET_KEY / JWT_SECRET_KEY，
# 否则每个进程会生成不同的随机密钥，导致会话与令牌互相失效。
SECRET_KEY = os.getenv('SECRET_KEY') or os.urandom(24)
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY') or secrets.token_hex(32)

# 例：mysql+pymysql://用户名:密码@localhost:3306/sanye_qing?charset=utf8mb4
SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL') or 'sqlite:///sanyeqing.db'

# 逗号分隔的允许来源；默认 * 表示不限制，生产环境请改为实际域名
CORS_ORIGINS = [o.strip() for o in os.getenv('CORS_ORIGINS', '*').split(',') if o.strip()] or ['*']

MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 单次请求体上限 16MB

ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'bmp', 'webp'}

SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.qq.com')
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')  # QQ 邮箱使用 SMTP 授权码，而非登录密码
SMTP_SENDER_NAME = os.getenv('SMTP_SENDER_NAME', '三叶识青')


def allowed_image(filename):
    """文件扩展名是否在白名单内。"""
    return bool(filename) and '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


def safe_name(name, default='unknown'):
    """净化客户端传入的名称，去掉路径分隔符、.. 及控制字符，只保留文件名部分。"""
    name = os.path.basename(str(name or '').replace('\\', '/'))
    name = re.sub(r'[\x00-\x1f<>:"|?*]', '', name).replace('..', '').strip(' .')
    return name or default


def apply_config(app):
    """把配置写入 Flask 应用并设置 CORS。"""
    from flask_cors import CORS
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
    CORS(app, origins=CORS_ORIGINS)
