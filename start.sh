#!/usr/bin/env bash
# 启动研究库静态网站服务器
# 用法: cd /home/okman/website && ./start.sh

PORT=${1:-8080}
ROOT_DIR="/home/okman"

echo "🚀 启动研究库静态网站"
echo "📍 端口: $PORT"
echo "📂 根目录: $ROOT_DIR"
echo "🌐 访问地址: http://localhost:$PORT"
echo "按 Ctrl+C 停止"
echo ""

cd "$ROOT_DIR" || exit 1
python3 -m http.server $PORT
