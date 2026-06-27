#!/bin/bash
# DjangoBlog 启动脚本（gunicorn）
cd "$(dirname "$0")"
source ~/python/env/djangoblog/bin/activate
exec gunicorn --workers 3 --threads 2 --bind 0.0.0.0:8000 djangoblog.wsgi:application
