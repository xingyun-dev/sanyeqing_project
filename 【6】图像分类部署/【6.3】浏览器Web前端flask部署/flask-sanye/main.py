# -*- coding: utf-8 -*-
"""服务器部署兼容入口（gunicorn_conf.py / uwsgi.ini 均可引用 main:app）。"""
from app_service import app  # noqa: F401
