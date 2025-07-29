#!/bin/bash

# 日志目录设置为当前路径下 logs 文件夹
LOG_DIR="./logs"
mkdir -p "$LOG_DIR"

# 初始化 pyenv
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"

# 切换到虚拟环境
pyenv activate cdr_server

# 启动 uvicorn 到后台，并将输出写入日志
echo "启动 uvicorn 到后台..."
nohup uvicorn main:app --host 0.0.0.0 --port 18001 --reload > "$LOG_DIR/uvicorn.out" 2>&1 &
echo "uvicorn 已在后台运行，日志写入 $LOG_DIR/uvicorn.out"
