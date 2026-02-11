#!/bin/bash

cd "$(dirname "$0")"

echo "🚀 启动 应用..."
export PYTHONUNBUFFERED=1
export DEEPSEEK_API_KEY=
./.venv/bin/python ./main.py