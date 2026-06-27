#!/bin/bash
# DjangoBlog 重启脚本：先停再起
pkill -f "gunicorn.*djangoblog.wsgi" 2>/dev/null
sleep 2
cd "$(dirname "$0")"
source ~/python/env/djangoblog/bin/activate
exec gunicorn --workers 3 --threads 2 --bind 0.0.0.0:8000 djangoblog.wsgi:application
