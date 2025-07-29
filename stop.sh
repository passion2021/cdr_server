#!/bin/bash

PORT=18001

# 查找监听端口的所有进程
pid=$(lsof -i :$PORT -sTCP:LISTEN -nP | awk 'NR>1 {print $2}' | uniq)

if [ -z "$pid" ]; then
  echo "🔍 没有找到监听端口 $PORT 的进程"
else
  echo "🛑 发现监听端口 $PORT 的进程 PID: $pid，正在终止..."
  kill -9 $pid
  echo "✅ 已终止占用端口 $PORT 的服务"
fi
